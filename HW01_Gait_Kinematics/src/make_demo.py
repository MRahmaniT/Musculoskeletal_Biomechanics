"""Deterministic synthetic marker data ONLY for software verification."""
import numpy as np
from scipy.spatial.transform import Rotation
from biomech import save_csv
from pathlib import Path

def generate(t,static=False,noise=0.):
    n=len(t); p={}; rng=np.random.default_rng(2026)
    def rot(x,y=0,z=0): return Rotation.from_euler('XYZ',np.column_stack([np.broadcast_to(v,(n,)) for v in (x,y,z)]),degrees=True).as_matrix()
    def move(origin,r,offset): return origin+np.einsum('nij,j->ni',r,np.array(offset))
    def add(k,o,r,v): p[k]=move(o,r,v)
    w=2*np.pi*t/1.1; zero=np.zeros(n); base=np.column_stack([.012*np.sin(w),zero,.98+.018*np.cos(2*w)]) if not static else np.tile([0,0,.98],(n,1)); rp=rot(0,0,0)
    for k,v in {'LASI':[-.13,.09,0],'RASI':[.13,.09,0],'SACR':[0,-.10,.01]}.items(): add(k,base,rp,v)
    for s in ['R','L']:
        side=1 if s=='R' else -1; phase=w+(0 if s=='R' else np.pi)
        hip=zero if static else 8+22*np.cos(phase)
        knee=zero if static else 5+52*np.maximum(0,np.sin(phase-.6))**2+12*np.maximum(0,-np.sin(phase+.6))**4
        dorsi=zero if static else 2+12*np.sin(phase+.9); yaw=zero if static else side*4*np.sin(phase)
        rt=rp@rot(hip); rs=rt@rot(-knee); rf=rs@rot(dorsi,0,yaw)
        h=move(base,rp,[side*.10,0,-.04]); k=move(h,rt,[0,0,-.43]); a=move(k,rs,[0,0,-.43]);
        add(s+'GTR',h,rt,[side*.06,0,0]); add(s+'LEP',k,rt,[side*.045,0,0]); add(s+'MEP',k,rt,[-side*.045,0,0]);
        add(s+'LML',a,rs,[side*.035,0,0]); add(s+'MML',a,rs,[-side*.035,0,0]);
        for tag,o,r in [('TH',h,rt),('SH',k,rs)]:
            for i,v in enumerate([[side*.07,0,-.12],[side*.07,.055,-.23],[side*.065,-.035,-.28]],1): add(s+tag+str(i),o,r,v)
        add(s+'CAL',a,rf,[0,-.07,-.04]); add(s+'5TH',a,rf,[side*.035,.14,-.04])
    for k in p: p[k]+=rng.normal(0,noise,p[k].shape)
    return p

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]; d=root/'data/demo'; d.mkdir(exist_ok=True,parents=True)
    fs=120; save_csv(d/'synthetic_walk.csv',generate(np.arange(8*fs+1)/fs,noise=.00055),fs)
    save_csv(d/'synthetic_static.csv',generate(np.arange(fs)/fs,static=True),fs)
    print('Synthetic data written; NOT measured human gait.')
