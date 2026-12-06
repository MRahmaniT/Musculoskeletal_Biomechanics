"""Marker-based educational gait analysis. All rotations map local to global.
Convention: local X right, Y anterior, Z superior; SciPy's extrinsic XYZ Cardan.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from scipy.signal import butter, sosfiltfilt

SIDES = ('R','L')
SEGMENTS = ('pelvis','Rthigh','Rshank','Rfoot','Lthigh','Lshank','Lfoot')
PARAMS = [s+'_'+k for s in SIDES for k in ('hip_flex','knee_flex','ankle_dorsi','ankle_add')]
# Three markers => three pairs, only two independent.
TRIPLE = {'pelvis': ('LASI','RASI','SACR')}
for s in SIDES:
    TRIPLE.update({s+'thigh':tuple(s+'TH'+str(i) for i in (1,2,3)),
                   s+'shank':tuple(s+'SH'+str(i) for i in (1,2,3)),
                   s+'foot':(s+'CAL',s+'5TH',s+'LML')})
REQUIRED = set(sum((list(v) for v in TRIPLE.values()),[]))
STATIC_REQUIRED = REQUIRED | {s+k for s in SIDES for k in ('GTR','LEP','MEP','LML','MML')}

def unit(v):
    n=np.linalg.norm(v,axis=-1,keepdims=True)
    if np.any(~np.isfinite(n)) or np.any(n<1e-8): raise ValueError('Degenerate marker geometry / missing coordinates')
    return v/n

def xy(x,y):
    x=unit(x); z=unit(np.cross(x,unit(y))); y=np.cross(z,x)
    return np.stack((x,y,z),axis=-1)

def zx(z,x):
    z=unit(z); y=unit(np.cross(z,unit(x))); x=np.cross(y,z)
    return np.stack((x,y,z),axis=-1)

def triangle(p,a,b,c):
    # a->b, a->c and b->c; last vector is linearly dependent.
    return xy(p[b]-p[a],p[c]-p[a])

def pelvis(p):
    return xy(p['RASI']-p['LASI'],(p['RASI']+p['LASI'])/2-p['SACR'])

def technical(p):
    return {k:triangle(p,*v) for k,v in TRIPLE.items()}

def anatomical_static(p):
    out={'pelvis':pelvis(p)}
    for s in SIDES:
        sign=1 if s=='R' else -1
        knee=(p[s+'LEP']+p[s+'MEP'])/2
        ankle=(p[s+'LML']+p[s+'MML'])/2
        # GTR is a surface proxy, not the true femoral head centre.
        out[s+'thigh']=zx(p[s+'GTR']-knee,sign*(p[s+'LEP']-p[s+'MEP']))
        out[s+'shank']=zx(knee-ankle,sign*(p[s+'LML']-p[s+'MML']))
        out[s+'foot']=xy(sign*(p[s+'LML']-p[s+'MML']),p[s+'5TH']-p[s+'CAL'])
    return out

def orientations(p,static):
    st={k:np.nanmedian(v,axis=0) for k,v in static.items()}
    tech0=technical(st); anat0=anatomical_static(st); tech=technical(p)
    out={k:tech[k] @ (tech0[k].T @ anat0[k]) for k in SEGMENTS}
    for k,r in out.items():
        if np.max(np.abs(np.swapaxes(r,-1,-2)@r-np.eye(3)))>1e-8 or np.min(np.linalg.det(r))<0.999999: raise AssertionError(k)
    return out,anat0

def cardan(r):
    # R=Rx(phi)Ry(theta)Rz(psi); matches lecture 4 intrinsic XYZ.
    q=Rotation.from_matrix(r).as_euler('XYZ',degrees=False)
    if np.any(np.abs(np.cos(q[...,1]))<0.05):
        print('WARNING: near Cardan singularity (middle angle near 90 deg)')
    return np.rad2deg(np.unwrap(q,axis=0) if q.ndim==2 else q)

def joint_angles(p,static):
    r,r0=orientations(p,static); values={}; matrices={}
    for s in SIDES:
        for joint,a,b in [('hip','pelvis',s+'thigh'),('knee',s+'thigh',s+'shank'),('ankle',s+'shank',s+'foot')]:
            rel=np.swapaxes(r[a],-1,-2)@r[b]
            zero=cardan(r0[a].T@r0[b]); q=cardan(rel)-zero
            matrices[s+'_'+joint]=rel
            if joint=='hip': values[s+'_hip_flex']=q[:,0]
            if joint=='knee': values[s+'_knee_flex']=-q[:,0]
            if joint=='ankle':
                values[s+'_ankle_dorsi']=q[:,0]
                values[s+'_ankle_add']=(1 if s=='R' else -1)*q[:,2]
    return np.column_stack([values[k] for k in PARAMS]),r,matrices

def read_c3d(path):
    import ezc3d
    c=ezc3d.c3d(str(path)); point=c['parameters']['POINT']; fs=float(point['RATE']['value'][0]); labels=point['LABELS']['value']
    units=point['UNITS']['value'][0].strip().lower(); scale={'mm':.001,'cm':.01,'m':1.}[units]
    arr=np.asarray(c['data']['points']); res=np.asarray(c['data']['meta_points']['residuals'])[0]
    p={}
    for i,label in enumerate(labels):
        k=str(label).split(':')[-1].strip().upper()
        if not k or k in p: continue
        v=arr[:3,i,:].T.copy()*scale
        v[(res[i]<0)|~np.isfinite(v).all(axis=1)|np.all(v==0,axis=1)]=np.nan
        p[k]=v
    return p,fs

def read_csv(path):
    d=pd.read_csv(path); t=d['time_s'].to_numpy(); fs=1/np.median(np.diff(t)); p={}
    for k in d.columns:
        if k.endswith('_x'): p[k[:-2]]=d[[k,k[:-2]+'_y',k[:-2]+'_z']].to_numpy()
    return p,fs

def save_csv(path,p,fs):
    d={'time_s':np.arange(len(next(iter(p.values()))))/fs}
    for k,v in p.items():
        for j,c in enumerate('xyz'): d[k+'_'+c]=v[:,j]
    pd.DataFrame(d).to_csv(path,index=False,float_format='%.8f')

def fill_short(p,required,fs,max_gap_s=.10):
    missing=required-set(p)
    if missing: raise ValueError('Missing required marker labels: '+', '.join(sorted(missing))+'; available: '+', '.join(p))
    out={k:v.copy() for k,v in p.items()}; count=0
    for k in required:
        v=out[k]; bad=~np.isfinite(v).all(axis=1); idx=np.flatnonzero(bad)
        for run in np.split(idx,np.where(np.diff(idx)>1)[0]+1):
            if not len(run): continue
            a,b=run[0],run[-1];
            if a==0 or b==len(v)-1 or len(run)>round(max_gap_s*fs): continue
            for j in range(3): v[run,j]=np.interp(run,[a-1,b+1],[v[a-1,j],v[b+1,j]])
            count+=len(run)
    return out,count

def valid_slice(p,required,fs,start,duration):
    ok=np.logical_and.reduce([np.isfinite(p[k]).all(axis=1) for k in required]); i=np.flatnonzero(ok)
    runs=np.split(i,np.where(np.diff(i)>1)[0]+1); need=round(duration*fs)+1
    target=round(start*fs)
    candidates=[r for r in runs if len(r)>=need and r[-1]>=target+need-1]
    if not candidates: raise ValueError('No valid continuous 5-second window after start; try another trial/start.')
    r=candidates[0]; a=max(int(r[0]),target); b=a+need
    return slice(int(r[0]),int(r[-1])+1),slice(a-int(r[0]),b-int(r[0])),a

def lowpass(x,fs,fc,order=2):
    if not 0<fc<fs/2: raise ValueError('Cutoff must be below Nyquist')
    # Compensate single-pass Butterworth so combined amplitude is -3 dB at fc.
    target=np.tan(np.pi*fc/fs)/(np.sqrt(2)-1)**(1/(2*order))
    design=fs/np.pi*np.arctan(target)
    return sosfiltfilt(butter(order,design,fs=fs,output='sos'),x,axis=0)

def deriv(q,fs): return np.gradient(q,1/fs,axis=0,edge_order=2)
