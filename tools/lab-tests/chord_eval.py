import json,sys,numpy as np,pretty_midi as pm,warnings;warnings.filterwarnings('ignore')
from playwright.sync_api import sync_playwright
PC=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];ENH={'Db':'C#','Eb':'D#','Gb':'F#','Ab':'G#','Bb':'A#'}
def parse(name):
    n=name.split('/')[0];r=n[:2] if len(n)>1 and n[1] in '#b' else n[:1];q=n[len(r):];r=ENH.get(r,r)
    if r not in PC:return None
    return PC.index(r),('min' if q.startswith('m') and not q.startswith('maj') else 'maj')
def truth_segments(path):
    m=pm.PrettyMIDI(path);ev={}
    for i in m.instruments:
        for n in i.notes:ev.setdefault(round(n.start,1),[]).append(n)
    segs=[]
    tmpl={'maj':[0,4,7],'min':[0,3,7]}
    for t in sorted(ev):
        pcs=[n.pitch%12 for n in ev[t]];end=max(n.end for n in ev[t]);best=None
        for r in range(12):
            for q,iv in tmpl.items():
                sc=sum(1 for p in set(pcs) if (p-r)%12 in iv)-0.5*sum(1 for p in set(pcs) if (p-r)%12 not in iv)+(0.3 if min(pcs,key=lambda p:0)==r else 0)
                bass=min(ev[t],key=lambda n:n.pitch).pitch%12
                if bass==(r+iv[0])%12:sc+=0.4
                if best is None or sc>best[0]:best=(sc,r,q)
        segs.append((t,end,best[1],best[2]))
    return segs
def frames(segs,T,step=0.25):
    out=[]
    for t in np.arange(0,T,step):
        lab=None
        for a,b,r,q in segs:
            if a<=t<max(b,a+0.1):lab=(r,q)
        out.append(lab)
    return out
def agree(est,truth,T,off):
    # est: list of (a,b,r,q)
    fe=frames(est,T);ft=frames([(a+off,b+off,r,q) for a,b,r,q in truth],T)
    n=ok=okr=0
    for x,y in zip(fe,ft):
        if x is None or y is None:continue
        n+=1;ok+=(x==y);okr+=(x[0]==y[0])
    return (ok/max(n,1),okr/max(n,1),n)
if __name__=='__main__':
    tag,truthf=sys.argv[1],sys.argv[2]
    g=json.load(open('gt_%s.json'%tag));est=[]
    for a,b,n in g['chordList']:
        p=parse(n)
        if p:est.append((a,b,p[0],p[1]))
    truth=truth_segments(truthf);T=60
    print('  at offset 0: chord %.2f; best within ±1 s: %.2f'%(agree(est,truth,T,0)[0],max(agree(est,truth,T,o)[0] for o in np.arange(-1,1.01,0.1))))
    best=max(((agree(est,truth,T,o),o) for o in np.arange(-25,25,0.1)),key=lambda x:x[0][0]+0.2*x[0][1])
    print(tag,'Guitab chord model: chord(root+maj/min) %.2f, root %.2f over %d frames at offset %+.1f s; truth segs %d, est %d'%(best[0][0],best[0][1],best[0][2],best[1],len(truth),len(est)))
