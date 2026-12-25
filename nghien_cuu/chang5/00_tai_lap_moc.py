import time

import numpy as np
from src.config import load_config
from src.hpc_compare import load, run_mechanism
from src.feedback_novelty import f1_of, seq_max
from src.bgl_compare import RARE
cfg=load_config('configs/config_hpc.yaml')
def rare_flat(d):
    m=int(d.flat.max())+1; df=np.zeros(m)
    for i in d.train: df[np.unique(d.seqs[i])]+=1
    return (df[d.flat]<=RARE).astype(float)
for kind in ('global','node'):
    t0=time.time(); d,c,delay,key=load(cfg,'BGL',kind); f=rare_flat(d); days=np.ptp(d.end[d.ev])/86400
    a0=seq_max(d,f)>=.5; print(kind,'n_ev',d.ev.sum(),'anom',d.y[d.ev].sum(),'days',round(days,1),'khong hoi',f1_of(a0[d.ev],d.y[d.ev]))
    for m in ('hỏi một lần','hỏi xác nhận','tự điều chỉnh'):
        al,q,la=run_mechanism(m,d,f,.5,key,delay,c,cfg['adaptive'],0,0,0)
        tp=al&d.ev&(d.y==1)
        print(kind,m,[round(x,4) for x in f1_of(al[d.ev],d.y[d.ev])],'asked ev',q[d.ev].sum(),'hist',q[d.hist].sum(),'perday',round(q[d.ev].sum()/days,2),'late',round((la[tp]>0).mean(),3), round(time.time()-t0,1),'s')
