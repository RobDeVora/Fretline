"""sweep_score.py: F1 (pitch + 50 ms) of each Guitab threshold setting (/tmp/sweep/<tag>.json) on three groups:
songs (the 7 scoring songs, first 59 s), distorted (Crazy Train isolated + separated, first 60 s, tab aligned by beats), clean (GuitarSet clips)."""
import json,glob,sys,numpy as np
sets=json.load(open('/tmp/sweep_sets.json'))
def f1(truth,est,tol=0.05):
    used=set();h=0
    E=sorted(range(len(est)),key=lambda j:est[j][0])
    for t,d,m in sorted(truth):
        for j in E:
            if j in used or abs(est[j][0]-t)>tol:continue
            if est[j][2]==m:used.add(j);h+=1;break
    p=h/max(1,len(est));r=h/max(1,len(truth));return 2*p*r/max(1e-9,p+r),p,r
def gstruth(jf):
    j=json.load(open(jf));return [(d['time'],d['duration'],int(round(d['value']))) for a in j['annotations'] if a['namespace']=='note_midi' for d in a['data']]
groups={'songs (7, mean)':[],'distorted (Crazy Train, 2)':[],'clean (GuitarSet, 15)':[]}
for name,(tf,tag,bpf) in sets.items():
    import os
    if not os.path.exists('/tmp/sweep/%s.json'%tag):continue
    if tf=='TYSK':
        sg=json.load(open('/tmp/tysk_full_song.json'));T=[(sg['recEvT'][i],0.3,n['midi']) for i,e in enumerate(sg['events']) for n in e['notes']]
    else:T=[tuple(x) for x in json.load(open(tf))]
    groups['songs (7, mean)'].append(([x for x in T if x[0]<59],'/tmp/sweep/%s.json'%tag,59))
for tag in ('crazy_iso','crazy_sep'):
    if os.path.exists('/tmp/sweep/%s.json'%tag):groups['distorted (Crazy Train, 2)'].append(([tuple(x) for x in json.load(open('/tmp/%s_truth.json'%tag))],'/tmp/sweep/%s.json'%tag,60))
sel=json.load(open('/tmp/gs_sel.json'))
for tag,wav in sel:
    if os.path.exists('/tmp/sweep/%s.json'%tag):groups['clean (GuitarSet, 15)'].append((gstruth(wav.replace('_mic.wav','.jams')),'/tmp/sweep/%s.json'%tag,60))
ks=['o6','cur','o45f4','o35','o35f4','o25','o25f4o','o15']
print('%-30s'%'F1 by setting ->',' '.join('%7s'%k for k in ks))
for g,L in groups.items():
    if not L:continue
    row=[]
    for k in ks:
        v=[f1(T,[(n[0],n[1]-n[0],n[2]) for n in json.load(open(fj))[k] if n[0]<lim])[0] for T,fj,lim in L];row.append(np.mean(v))
    print('%-30s'%g,' '.join('%7.3f'%x for x in row))
    if g.startswith('dist'):
        for T,fj,lim in L:print('   ',fj.split('/')[-1],' '.join('%7.3f'%f1(T,[(n[0],n[1]-n[0],n[2]) for n in json.load(open(fj))[k] if n[0]<lim])[0] for k in ks))
print('(cur = what the Lab uses now: onset .45; o6 = Guitab default .6; f4 = frame .4; o = also keep orphan notes)')
