"""v1.169: Guitab on a GuitarSet sample (CC BY 4.0; exact string+fret truth, no alignment needed).
Needs /tmp/gs (GuitarSet annotation + *_mic.wav), /tmp/gs_sel.json and /tmp/gt/gt_<tag>.json from guitab_run.py.
Prints per kind (comp = accompaniment, solo = lead): note F1 (pitch + 50 ms), string accuracy of matched notes, string+fret F1,
and whether Guitab's own score marks the wrong notes (low third vs top third)."""
import json,sys
PFX=sys.argv[1] if len(sys.argv)>1 else ''   # 'band_' scores the Demucs-separated band mixes against the same truth
ONLY=set(sys.argv[2:])
import numpy as np
sel=json.load(open('/tmp/gs_sel.json'));rows=[];allm=[]
def truth(jf):
    j=json.load(open(jf));out=[]
    for a in j['annotations']:
        if a['namespace']!='note_midi':continue
        s=int(a['annotation_metadata']['data_source'])
        for d in a['data']:out.append((d['time'],d['duration'],int(round(d['value'])),s))
    return sorted(out)
for tag,wav in sel:
    if ONLY and tag not in ONLY:continue
    try:g=json.load(open('/tmp/gt/gt_%s%s.json'%(PFX,tag)))
    except Exception:continue
    T=truth(wav.replace('_mic.wav','.jams'));N=[(n['onset'],n['offset']-n['onset'],n['pitch'],6-n['string'],n['fret'],n['score']) for n in g['noteList']]
    used=set();pairs=[]
    for i,t in enumerate(T):
        for j,n in enumerate(N):
            if j in used or abs(n[0]-t[0])>0.05 or n[2]!=t[2]:continue
            used.add(j);pairs.append((i,j));break
    f=lambda h:(lambda p,r:2*p*r/max(1e-9,p+r))(h/max(1,len(N)),h/max(1,len(T)))
    hs=sum(1 for i,j in pairs if T[i][3]==N[j][3])
    rows.append((tag,'comp' if '_comp' in tag else 'solo',len(T),len(N),f(len(pairs)),len(pairs),hs,f(hs)))
    hit={j for _,j in pairs}
    for j,n in enumerate(N):allm.append((j in hit,n[5]))
for kind in ('comp','solo','all'):
    R=[r for r in rows if kind=='all' or r[1]==kind]
    if not R:continue
    m=sum(r[5] for r in R);print('%-5s songs %2d truth notes %5d | note F1 %.3f | string right on matched notes %.1f%% | string+fret F1 %.3f'%(kind,len(R),sum(r[2] for r in R),np.mean([r[4] for r in R]),100*sum(r[6] for r in R)/max(1,m),np.mean([r[7] for r in R])))
if allm:
    sc=np.array([x[1] for x in allm]);q=np.quantile(sc,[.33,.66]);c=lambda s:'%.0f%% right of %d'%(100*np.mean([x[0] for x in allm if s(x[1])]),sum(1 for x in allm if s(x[1])))
    print('Guitab score: low third',c(lambda v:v<=q[0]),'| middle',c(lambda v:q[0]<v<=q[1]),'| top third',c(lambda v:v>q[1]),'(cut points %.2f / %.2f; app marks < .70)'%tuple(q))
