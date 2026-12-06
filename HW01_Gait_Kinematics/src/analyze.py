"""Run all five homework parts. Real and synthetic outputs never mix."""
from pathlib import Path
import argparse,hashlib,json,shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, FFMpegWriter, PillowWriter
from scipy.signal import welch,find_peaks
from biomech import *
ROOT=Path(__file__).resolve().parents[1]
plt.rcParams.update({'figure.dpi':100,'savefig.dpi':140,'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.22})
LOC={'LASI':'Left anterior superior iliac spine','RASI':'Right anterior superior iliac spine','SACR':'Sacrum','LAC':'Left acromion','RAC':'Right acromion','LWR':'Left wrist','RWR':'Right wrist','LEP':'Left elbow epicondyle','REP':'Right elbow epicondyle'}
for s in SIDES:
    side='Right' if s=='R' else 'Left'
    for tag,desc in {'GTR':'greater trochanter','LEP':'lateral femoral epicondyle','MEP':'medial femoral epicondyle','LML':'lateral malleolus','MML':'medial malleolus','CAL':'calcaneus','5TH':'fifth metatarsal head'}.items(): LOC[s+tag]=side+' '+desc
    for seg in ['TH','SH']:
        for i in [1,2,3]: LOC[s+seg+str(i)]=side+' '+('thigh' if seg=='TH' else 'shank')+f' cluster marker {i}'
def save(fig,path):
    fig.tight_layout(); fig.savefig(path,bbox_inches='tight'); plt.close(fig)
def variant_dirs(out):
    brief=out/'figures'/'brief'; complete=out/'figures'/'complete'
    for d in (brief,complete):
        (d/'angles').mkdir(parents=True,exist_ok=True); (d/'velocity').mkdir(parents=True,exist_ok=True); (d/'acceleration').mkdir(parents=True,exist_ok=True)
    (out/'animations'/'brief').mkdir(parents=True,exist_ok=True); (out/'animations'/'complete').mkdir(parents=True,exist_ok=True)
    return brief,complete
def sync_analytic_figures(out,brief,complete):
    """Keep legacy report paths, and mirror analytical plots into both variants."""
    for src in (out/'figures').rglob('*.png'):
        if 'brief' in src.parts or 'complete' in src.parts: continue
        rel=src.relative_to(out/'figures')
        (brief/rel.parent).mkdir(parents=True,exist_ok=True); (complete/rel.parent).mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,brief/rel)
        if rel.as_posix() not in {'01_marker_locations.png', '02_trajectories.png', '03_local_frames.png'}:
            shutil.copy2(src,complete/rel)
def visualize(p,fs,out,tag,no_animation):
    brief,complete=variant_dirs(out)
    keys=list(p); xyz=np.stack([p[k] for k in keys],axis=1); n=len(xyz)
    valid=xyz[np.isfinite(xyz).all(axis=2)]; lo=valid.min(0); hi=valid.max(0); span=np.maximum(hi-lo,.1); mid=(lo+hi)/2
    colors=['#d97706' if k.startswith('R') else '#1976b5' if k.startswith('L') else '#555555' for k in keys]
    links=[('LASI','RASI'),('RASI','SACR'),('LASI','SACR')]
    for s in SIDES:
        for a,b in [('GTR','LEP'),('LEP','LML'),('LML','CAL'),('CAL','5TH'),('5TH','LML'),('TH1','TH2'),('TH2','TH3'),('TH3','TH1'),('SH1','SH2'),('SH2','SH3'),('SH3','SH1')]: links.append((s+a,s+b))
    links=[(keys.index(a),keys.index(b)) for a,b in links if a in keys and b in keys]
    def setup(ax):
        for j,setter in enumerate([ax.set_xlim,ax.set_ylim,ax.set_zlim]): setter(mid[j]-span[j]*.56,mid[j]+span[j]*.56)
        ax.set_box_aspect(span); ax.set(xlabel='Right X (m)',ylabel='Anterior Y (m)',zlabel='Superior Z (m)'); ax.view_init(elev=15,azim=-55)
    fig=plt.figure(figsize=(10,7)); ax=fig.add_subplot(111,projection='3d'); setup(ax); q=xyz[n//2]; ax.scatter(*q.T,c=colors,s=20)
    for a,b in links: ax.plot(*q[[a,b]].T,c='#85919a',lw=1)
    ax.set_title(tag+' | Marker locations | brief'); save(fig,out/'figures/01_marker_locations.png'); shutil.copy2(out/'figures/01_marker_locations.png',brief/'01_marker_locations.png')
    fig=plt.figure(figsize=(13,9)); ax=fig.add_subplot(111,projection='3d'); setup(ax); ax.scatter(*q.T,c=colors,s=28)
    for a,b in links: ax.plot(*q[[a,b]].T,c='#85919a',lw=1.2)
    for i,k in enumerate(keys):
        if np.isfinite(q[i]).all(): ax.text(*q[i],k,fontsize=7,ha='left',va='bottom',bbox=dict(boxstyle='round,pad=.15',fc='white',alpha=.65,ec='none'))
    ax.set_title(tag+' | Marker locations | complete annotation'); save(fig,complete/'01_marker_locations.png')
    fig,axes=plt.subplots(1,2,figsize=(11,6))
    for ax,(u,v,name) in zip(axes,[(0,2,'Frontal'),(1,2,'Sagittal')]):
        for i,k in enumerate(keys):
            ax.plot(xyz[:,i,u],xyz[:,i,v],color=colors[i],alpha=.3,lw=.6)
            if np.isfinite(q[i]).all(): ax.scatter(q[i,u],q[i,v],c=colors[i],s=12)
        ax.set_title(name); ax.set_aspect('equal'); ax.set_xlabel('Position (m)'); ax.set_ylabel('Height (m)')
    fig.suptitle(tag+' | Marker trajectories | brief'); save(fig,out/'figures/02_trajectories.png'); shutil.copy2(out/'figures/02_trajectories.png',brief/'02_trajectories.png')
    fig,axes=plt.subplots(1,2,figsize=(14,7))
    for ax,(u,v,name) in zip(axes,[(0,2,'Frontal'),(1,2,'Sagittal')]):
        for i,k in enumerate(keys):
            ax.plot(xyz[:,i,u],xyz[:,i,v],color=colors[i],alpha=.3,lw=.6)
            if np.isfinite(q[i]).all(): ax.scatter(q[i,u],q[i,v],c=colors[i],s=16); ax.annotate(k,(q[i,u],q[i,v]),fontsize=7,xytext=(4,4),textcoords='offset points',bbox=dict(boxstyle='round,pad=.12',fc='white',alpha=.65,ec='none'))
        ax.set_title(name); ax.set_aspect('equal'); ax.set_xlabel('Position (m)'); ax.set_ylabel('Height (m)')
    fig.suptitle(tag+' | Marker trajectories | complete annotation'); save(fig,complete/'02_trajectories.png')
    if no_animation: return
    def animation(path, annotated):
        fig=plt.figure(figsize=(8 if annotated else 7,7)); ax=fig.add_subplot(111,projection='3d'); setup(ax); scat=ax.scatter(*xyz[0].T,c=colors,s=22); lines=[ax.plot([],[],[],c='#85919a',lw=1)[0] for _ in links]; title=ax.set_title(''); labels=[]
        if annotated:
            labels=[ax.text(*xyz[0,i],k,fontsize=6,bbox=dict(boxstyle='round,pad=.1',fc='white',alpha=.6,ec='none')) for i,k in enumerate(keys)]
        def update(i):
            q=xyz[frames[i]]; scat._offsets3d=tuple(q.T)
            for line,(a,b) in zip(lines,links): line.set_data_3d(*q[[a,b]].T)
            for label,point in zip(labels,q): label.set_position((point[0],point[1])); label.set_3d_properties(point[2],'z')
            title.set_text(f'{tag} | {"complete" if annotated else "brief"} | t = {i/fps:.2f} s'); return [scat,title,*lines,*labels]
        anim=FuncAnimation(fig,update,frames=len(frames),interval=1000/fps,blit=False)
        if shutil.which('ffmpeg'): anim.save(path,writer=FFMpegWriter(fps=fps,codec='libx264',extra_args=['-pix_fmt','yuv420p']),dpi=90)
        else: anim.save(path.with_suffix('.gif'),writer=PillowWriter(fps=fps),dpi=90)
        plt.close(fig)
    fps=30 if shutil.which('ffmpeg') else 25; frames=np.minimum(np.rint(np.arange(5*fps)*fs/fps).astype(int),n-1)
    animation(out/'animations/gait_1x.mp4',False); animation(out/'animations/brief/gait_1x.mp4',False); animation(out/'animations/complete/gait_1x.mp4',True)
def frames_plot(p,r,out,tag):
    brief,complete=variant_dirs(out); i=len(next(iter(p.values())))//2
    fig=plt.figure(figsize=(9,7)); ax=fig.add_subplot(111,projection='3d')
    for k,markers in TRIPLE.items():
        o=np.mean([p[a][i] for a in markers],axis=0); ax.scatter(*o,c='#555555',s=12); ax.text(*o,k,fontsize=9)
        for j,c in enumerate(['#c33','#298b3a','#2368b4']): ax.quiver(*o,*r[k][i,:,j],length=.12,color=c,normalize=True)
    ax.set(xlabel='X (m)',ylabel='Y (m)',zlabel='Z (m)',title=tag+' | local axes (X red, Y green, Z blue) | brief'); ax.set_box_aspect((.65,.65,1)); ax.view_init(12,-55); save(fig,out/'figures/03_local_frames.png'); shutil.copy2(out/'figures/03_local_frames.png',brief/'03_local_frames.png')
    fig=plt.figure(figsize=(12,9)); ax=fig.add_subplot(111,projection='3d')
    for k,markers in TRIPLE.items():
        o=np.mean([p[a][i] for a in markers],axis=0); ax.scatter(*o,c='#555555',s=18); ax.text(*o,k,fontsize=8,bbox=dict(boxstyle='round,pad=.15',fc='white',alpha=.7,ec='none'))
        for j,c in enumerate(['#c33','#298b3a','#2368b4']): ax.quiver(*o,*r[k][i,:,j],length=.12,color=c,normalize=True)
    ax.set(xlabel='X (m)',ylabel='Y (m)',zlabel='Z (m)',title=tag+' | local axes | complete annotation'); ax.set_box_aspect((.65,.65,1)); ax.view_init(12,-55); save(fig,complete/'03_local_frames.png')
def force_onsets(path, raw, fs, offset, n):
    """Return contact onsets for the two belts in the Van der Zee C3D."""
    import ezc3d

    c3d = ezc3d.c3d(str(path), extract_forceplat_data=True)
    analog_rate = float(c3d['parameters']['ANALOG']['RATE']['value'][0])
    platforms = c3d['data']['platform']
    if len(platforms) != 2 or analog_rate < fs:
        raise ValueError('Force events require two synchronized treadmill belts')
    # Assign the two belt centers to the same lateral ordering as the heels.
    ordered_belts = sorted(enumerate(platforms, 1), key=lambda belt: belt[1]['corners'][0].mean())
    ordered_sides = sorted(SIDES, key=lambda side: np.nanmedian(raw[side+'CAL'][:, 0]))
    start, end = offset/fs, (offset+n-1)/fs
    onsets = {}
    for side, (belt_number, platform) in zip(ordered_sides, ordered_belts):
        vertical = np.asarray(platform['force'][2])
        if platform['unit_force'] != 'N' or not np.isclose(len(vertical)/analog_rate, c3d['data']['points'].shape[2]/fs):
            raise ValueError('Unexpected force unit or time base')
        above = lowpass(vertical, analog_rate, 20.) > 20.
        edges = np.diff(np.r_[False, above, False].astype(int))
        rising, falling = np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
        times = rising[(falling-rising)/analog_rate >= .15] / analog_rate
        onsets[side] = (belt_number, times[(times >= start) & (times <= end)] - start)
    return onsets


def knee_cycles(p,r,q,fs,out,tag,contacts=None):
    fig,ax=plt.subplots(1,2,figsize=(11,4),sharey=True); records=[]; rows=[]
    events = []
    phase = np.arange(101)
    time = np.arange(len(q))/fs
    for si,s in enumerate(SIDES):
        heel=lowpass(np.sum((p[s+'CAL']-p['SACR'])*r['pelvis'][:,:,1],axis=1),fs,5)
        peaks,_=find_peaks(heel,distance=round(.65*fs),prominence=max(.025,.12*np.ptp(heel))); idx=si*4+1; cycles=[]; periods=[]
        if contacts is None:
            strikes = time[peaks]
        else:
            belt, candidates = contacts[s]
            strikes = []
            used = set()
            for peak in time[peaks]:
                if not len(candidates):
                    break
                nearest = int(np.argmin(np.abs(candidates-peak)))
                onset = candidates[nearest]
                if nearest not in used and abs(onset-peak) <= .12:
                    used.add(nearest)
                    strikes.append(onset)
                    events.append(dict(side=s, belt=belt, force_onset_s=onset,
                                       heel_peak_s=peak, difference_ms=1000*(onset-peak)))
        for a,b in zip(strikes[:-1],strikes[1:]):
            if .65<=b-a<=1.8:
                # Preserve the sub-frame analog timing when normalizing marker angles.
                cy=np.interp(np.linspace(a,b,101),time,q[:,idx]); cycles.append(cy); periods.append(b-a); ax[si].plot(phase,cy,color='#8a9ba8',alpha=.5,lw=.9)
        if cycles:
            y=np.array(cycles); m=y.mean(0); sd=y.std(0); ax[si].plot(np.arange(101),m,c='#154c79',lw=2,label='Mean'); ax[si].fill_between(np.arange(101),m-sd,m+sd,color='#154c79',alpha=.15,label='±1 SD'); ax[si].legend(fontsize=8)
            records.append(dict(side=s,cycles=len(y),mean_peak_deg=float(m.max()),mean_min_deg=float(m.min()),peak_phase_percent=int(m.argmax()),mean_period_s=float(np.mean(periods))))
            for j in range(101): rows.append(dict(side=s,cycle_percent=j,mean_deg=m[j],sd_deg=sd[j]))
        else: ax[si].text(.5,.5,'No complete detected cycles',transform=ax[si].transAxes,ha='center')
        ax[si].set_title(s+' knee'); ax[si].set_xlabel('Gait cycle (%)' if contacts is not None else 'Approx. gait cycle (%)'); ax[si].set_ylabel('Flexion (deg)')
    event_label = 'force onset matched to heel motion' if contacts is not None else 'heel-position event proxy'
    fig.suptitle(tag+' | Knee flexion | '+event_label); save(fig,out/'figures/06_knee_cycles.png')
    pd.DataFrame(events,columns=['side','belt','force_onset_s','heel_peak_s','difference_ms']).to_csv(out/'tables/gait_events.csv',index=False,float_format='%.6f')
    pd.DataFrame(records,columns=['side','cycles','mean_peak_deg','mean_min_deg','peak_phase_percent','mean_period_s']).to_csv(out/'tables/knee_cycle_metrics.csv',index=False)
    pd.DataFrame(rows,columns=['side','cycle_percent','mean_deg','sd_deg']).to_csv(out/'tables/knee_cycles.csv',index=False)
    return records, events

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--mode',choices=['demo','real'],required=True); ap.add_argument('--walk',type=Path); ap.add_argument('--static',type=Path); ap.add_argument('--start',type=float,default=1.); ap.add_argument('--cutoff',type=float); ap.add_argument('--no-animation',action='store_true')
    ap.add_argument('--force-events', action='store_true', help='Use synchronized force onsets from a Van der Zee C3D')
    args=ap.parse_args()
    if args.start<0: ap.error('--start must be nonnegative')
    if args.force_events and args.mode != 'real': ap.error('--force-events requires real mode')
    mode=args.mode; out=ROOT/'results'/mode; tag='SYNTHETIC DEMO' if mode=='demo' else 'MEASURED C3D'
    for d in ['figures/angles','figures/velocity','figures/acceleration','animations','tables','processed']: (out/d).mkdir(parents=True,exist_ok=True)
    brief,complete=variant_dirs(out)
    if mode=='demo':
        walk=ROOT/'data/demo/synthetic_walk.csv'; static=ROOT/'data/demo/synthetic_static.csv'; p,fs=read_csv(walk); st,fs0=read_csv(static)
    else:
        if not args.walk or not args.static: ap.error('Real mode requires --walk and --static from same participant')
        walk,static=args.walk,args.static; p,fs=read_c3d(walk); st,fs0=read_c3d(static)
    fs,fs0=round(fs,4),round(fs0,4)
    if not 25<=fs<=1000: raise ValueError(f'Unexpected marker sample rate {fs}')
    raw={k:v.copy() for k,v in p.items()}; p,ng=fill_short(p,REQUIRED,fs); st,ng0=fill_short(st,STATIC_REQUIRED,fs0)
    for k in STATIC_REQUIRED:
        if np.count_nonzero(np.isfinite(st[k]).all(axis=1))<max(3,len(st[k])*.5): raise ValueError('Insufficient static marker '+k)
        st[k][~np.isfinite(st[k]).all(axis=1)]=np.nan
    whole,win,offset=valid_slice(p,REQUIRED,fs,args.start,5.)
    input_window = slice(offset, offset+win.stop-win.start)
    window_repairs = int(sum(np.count_nonzero(~np.isfinite(raw[k][input_window]).all(axis=1)) for k in REQUIRED))
    p={k:v[whole] for k,v in p.items()}
    # Fixed reference axes from the static pelvis; preserve original C3D coordinates separately.
    ref=pelvis({k:np.nanmedian(v,axis=0) for k,v in st.items()}); p={k:v@ref for k,v in p.items()}; st={k:v@ref for k,v in st.items()}; q,r,mat=joint_angles(p,st)
    fcgrid=np.arange(2.,min(20.,fs/2-1)+.01,.5); residual=np.array([np.sqrt(np.mean((q-lowpass(q,fs,f))**2,axis=0)) for f in fcgrid]); meanres=np.sqrt(np.mean(residual**2,axis=1)); tail=fcgrid>=.7*fcgrid[-1]; coeff=np.polyfit(fcgrid[tail],meanres[tail],1); intercept=coeff[1]; fc_est=float(fcgrid[np.argmin(np.abs(meanres-intercept))]); fc=float(args.cutoff if args.cutoff is not None else np.clip(fc_est,4,10))
    qs=lowpass(q,fs,fc); v=deriv(q,fs); vpre=deriv(qs,fs); vpost=lowpass(v,fs,fc); a=deriv(v,fs); apre=deriv(vpre,fs); apost=lowpass(a,fs,fc)
    fig,ax=plt.subplots(figsize=(8,4.2))
    for i,k in enumerate(PARAMS): ax.plot(fcgrid,residual[:,i],alpha=.45,lw=.8,label=k)
    ax.plot(fcgrid,meanres,color='black',lw=2,label='Combined RMS'); ax.plot(fcgrid,np.polyval(coeff,fcgrid),'--',color='gray',label='Tail fit'); ax.axhline(intercept,c='gray',ls=':'); ax.axvline(fc,c='#c33',ls='--',label=f'Used {fc:.1f} Hz'); ax.set(xlabel='Effective cutoff (Hz)',ylabel='Residual RMS (deg)',title=tag+' | cutoff selection'); ax.legend(ncol=3,fontsize=7); save(fig,out/'figures/04_residual_analysis.png')
    fig,ax=plt.subplots(figsize=(8,4.2)); f,power=welch(q,fs=fs,nperseg=min(512,len(q)),axis=0); _,power2=welch(qs,fs=fs,nperseg=min(512,len(q)),axis=0); ax.semilogy(f,np.mean(power,axis=1),label='Raw angles'); ax.semilogy(f,np.mean(power2,axis=1),label='Filtered angles'); ax.axvline(fc,ls='--',c='#c33'); ax.set(xlim=(0,min(40,fs/2)),xlabel='Frequency (Hz)',ylabel='PSD (deg²/Hz)',title=tag+' | average power spectrum'); ax.legend(); save(fig,out/'figures/05_spectrum.png')
    t=np.arange(len(q[win]))/fs; P={k:v[win] for k,v in p.items()}; R={k:v[win] for k,v in r.items()}; rawwin={k:v[offset:offset+len(t)] for k,v in raw.items()}; save_csv(out/'processed/raw_window_m.csv',rawwin,fs); save_csv(out/'processed/reference_window_m.csv',P,fs); visualize({k:v@ref for k,v in rawwin.items()},fs,out,tag,args.no_animation); frames_plot(P,R,out,tag)
    for i,k in enumerate(PARAMS):
        for folder,signals,labels,unit in [('angles',[q,qs],['Raw angle','Filtered angle'],'deg'),('velocity',[v,vpre,vpost],['Raw derivative','Filter then differentiate','Differentiate then filter'],'deg/s'),('acceleration',[a,apre,apost],['Raw second derivative','Filter then differentiate twice','Differentiate twice then filter'],'deg/s²')]:
            fig,ax=plt.subplots(figsize=(8,3.8))
            for j,(s,l) in enumerate(zip(signals,labels)): ax.plot(t,s[win,i],label=l,lw=1.6 if j else .85,alpha=1 if j else .62)
            ax.set(xlabel='Time (s)',ylabel=unit,title=tag+' | '+k.replace('_',' ')); ax.legend(loc='best',fontsize=8); save(fig,out/'figures'/folder/(k+'.png'))
    for name,y,unit in [('angles',qs,'deg'),('velocity',vpre,'deg/s'),('acceleration',apre,'deg/s²')]:
        fig,ax=plt.subplots(4,2,figsize=(11,10),sharex=True)
        for i,k in enumerate(PARAMS): a0=ax[i%4,i//4]; a0.plot(t,y[win,i],color='#d97706' if i<4 else '#1976b5'); a0.set_title(k); a0.set_ylabel(unit)
        for a0 in ax[-1]: a0.set_xlabel('Time (s)')
        fig.suptitle(tag+' | '+name); save(fig,out/'figures'/('overview_'+name+'.png'))
    for name,signal in [('angles_raw',q),('angles_filtered',qs),('velocity_raw',v),('velocity_filter_first',vpre),('velocity_filter_last',vpost),('acceleration_raw',a),('acceleration_filter_first',apre),('acceleration_filter_last',apost)]:
        df=pd.DataFrame(signal[win],columns=PARAMS); df.insert(0,'time_s',t); df.to_csv(out/'tables'/(name+'.csv'),index=False,float_format='%.6f')
    np.savez_compressed(out/'processed/rotation_matrices.npz',time_s=t,**{k:x[win] for k,x in mat.items()},**R)
    rms=lambda x:np.sqrt(np.mean(x*x,axis=0)); rows=[]; i0=round(.25*fs); sl=slice(win.start+i0,win.stop-i0)
    for i,k in enumerate(PARAMS): rows.append(dict(parameter=k,min_deg=float(qs[win,i].min()),max_deg=float(qs[win,i].max()),rom_deg=float(np.ptp(qs[win,i])),velocity_raw_rms=float(rms(v[sl])[i]),velocity_filtered_rms=float(rms(vpre[sl])[i]),velocity_method_difference_rms=float(rms((vpre-vpost)[sl])[i]),acc_raw_rms=float(rms(a[sl])[i]),acc_method_difference_rms=float(rms((apre-apost)[sl])[i]),acc_filtered_rms=float(rms(apre[sl])[i])))
    pd.DataFrame(rows).to_csv(out/'tables/summary.csv',index=False,float_format='%.5f'); pd.DataFrame({'cutoff_hz':fcgrid,'combined_rms_deg':meanres,**{k:residual[:,i] for i,k in enumerate(PARAMS)}}).to_csv(out/'tables/cutoff_residuals.csv',index=False)
    pd.DataFrame([{'marker':k,'location':LOC.get(k,'Check paper Table 3 / C3D description'),'valid_fraction':float(np.isfinite(v).all(axis=1).mean()),'used_in_tracking':k in REQUIRED} for k,v in raw.items()]).to_csv(out/'tables/marker_inventory.csv',index=False)
    contacts = force_onsets(walk, rawwin, fs, offset, len(t)) if args.force_events else None
    cycles, events = knee_cycles(P,R,qs[win],fs,out,tag,contacts)
    if args.force_events and len(cycles) != len(SIDES):
        raise ValueError('The selected window lacks a complete force-matched cycle for each leg')
    rotations = (*R.values(), *(x[win] for x in mat.values()))
    orth_error = max(np.max(np.abs(x.transpose(0,2,1)@x-np.eye(3))) for x in rotations)
    det_error = max(np.max(np.abs(np.linalg.det(x)-1)) for x in rotations)
    if max(orth_error, det_error) > 1e-8:
        raise ValueError('Segment or joint matrices are not proper rotations')
    if mode == 'real':
        with (ROOT/'data/van_der_zee_provenance.json').open(encoding='utf-8') as file:
            specification = json.load(file)
        provenance = dict(name='Van der Zee, Mundinger & Kuo (2022)', doi=specification['dataset_doi'],
                          publication_doi=specification['publication_doi'],
                          license=specification['license'], marker_rate_hz=specification['marker_sampling_rate_hz'])
    else:
        provenance = dict(name='Deterministic synthetic test fixture', generator='src/make_demo.py')
    meta=dict(mode=mode,walk=walk.name,static=static.name,sample_rate_hz=fs,
              walk_sha256=hashlib.sha256(walk.read_bytes()).hexdigest(),
              static_sha256=hashlib.sha256(static.read_bytes()).hexdigest(),
              window_start_s=offset/fs,window_duration_s=float(t[-1]),samples=len(t),
              raw_marker_labels=len(raw),tracking_marker_labels=len(REQUIRED),
              interpolated_marker_frames_total=ng,interpolated_marker_frames_window=window_repairs,
              static_interpolated_marker_frames=ng0,cutoff_estimate_hz=fc_est,effective_cutoff_hz=fc,
              single_pass_order=2,rotation_orthogonality_error=float(orth_error),rotation_determinant_error=float(det_error),
              event_method='vertical belt force matched to ipsilateral heel peak' if args.force_events else 'heel-position proxy',
              matched_force_onsets=len(events),figure_variants={'brief':'figures/brief/','complete':'figures/complete/'},
              dataset_provenance=provenance,limitations=['GTR hip proxy','foot triangle includes ankle marker','Cardan rates not angular velocity vector'])
    (out/'tables/metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    with (out/'report_values.tex').open('w',encoding='utf-8') as f0:
        scalar_values = dict(DataMode=tag, ResultMode=mode, Fs=f'{fs:g}', Fc=f'{fc:.2f}', FcEstimate=f'{fc_est:.2f}',
                             NFrames=len(t), NMarkers=len(raw), NTracking=len(REQUIRED), WindowStart=f'{offset/fs:.2f}',
                             WindowEnd=f'{(offset+len(t)-1)/fs:.2f}', WindowDuration=f'{t[-1]:.2f}',
                             Interpolated=window_repairs, OrthError=f'{orth_error:.2e}', DetError=f'{det_error:.2e}',
                             ForceEventCount=len(events), ForceMaxDelta=f'{max((abs(x["difference_ms"]) for x in events), default=0):.0f}')
        for key, value in scalar_values.items(): f0.write(f'\\newcommand{{\\{key}}}{{{value}}}\n')
        f0.write('\\newcommand{\\WalkFile}{'+walk.name.replace('_',r'\_')+'}\n'); f0.write('\\newcommand{\\StaticFile}{'+static.name.replace('_',r'\_')+'}\n')
        f0.write('\\newcommand{\\SummaryRows}{%\n')
        for row in rows: f0.write(r'\lr{'+row['parameter'].replace('_',r'\_')+'} & '+ ' & '.join(f'{row[k]:.2f}' for k in ['min_deg','max_deg','rom_deg','velocity_method_difference_rms','acc_method_difference_rms'])+r'\\'+'\n')
        f0.write('}\n\\newcommand{\\KneeRows}{%\n')
        for rec in cycles: f0.write(r'\lr{'+rec['side']+'} & '+' & '.join(f'{rec[k]:.2f}' if isinstance(rec[k],float) else str(rec[k]) for k in ['cycles','mean_min_deg','mean_peak_deg','peak_phase_percent','mean_period_s'])+r'\\'+'\n')
        if not cycles: f0.write(r'\multicolumn{6}{c}{No complete cycles}\\'+'\n')
        f0.write('}\n')
    sync_analytic_figures(out,brief,complete)
    print(json.dumps(meta,indent=2)); print('Saved:',out)
if __name__=='__main__': main()
