import json,sys,os
exec(open('guitab_score.py').read().split("data,tag=")[0])
def near(n,L,tol=0.06):return any(abs(x[0]-n[0])<=tol and x[2]==n[2] for x in L)
sets=json.load(open('/tmp/sweep_sets.json'))
rows={}
for name,(truthf,tag,bpf) in sets.items():
    if truthf=='TYSK':
        sg=json.load(open('/tmp/tysk_full_song.json'));TR=[(sg['recEvT'][i],0.3,n['midi']) for i,e in enumerate(sg['events']) for n in e['notes']]
    else:TR=json.load(open(truthf))
    truth=[x for x in TR if x[0]<59];bp=[(t,d,m) for t,d,m in json.load(open(bpf))['clean'] if t<60]
    gt=[(n['onset'],n['offset']-n['onset'],n['pitch'],n['score']) for n in json.load(open('/tmp/gt/gt_%s.json'%tag))['noteList'] if n['onset']<60]
    r={'BP':bp,'Guitab':[x[:3] for x in gt],'confirm':[x[:3] for x in gt if near(x,bp)]}
    for th in (0.5,0.6,0.7,0.8,0.9):r['th%.1f'%th]=[x[:3] for x in gt if x[3]>=th or near(x,bp)]
    def cluster(minc,th=0.8,tol=0.06):
        out=[];gs=sorted(gt);i=0
        while i<len(gs):
            j=i
            while j+1<len(gs) and gs[j+1][0]-gs[i][0]<=tol:j+=1
            grp=gs[i:j+1]
            if len(grp)>=minc:out+=[x[:3] for x in grp]
            else:out+=[x[:3] for x in grp if x[3]>=th or near(x,bp)]
            i=j+1
        return out
    for mc in (2,3,4):r['clu%d'%mc]=cluster(mc)
    rows[name]={k:score(truth,v)['F1'] for k,v in r.items()}
keys=list(next(iter(rows.values())).keys());print('%-8s'%''+' '.join('%7s'%k for k in keys))
for n,r in rows.items():print('%-8s'%n+' '.join('%7.3f'%r[k] for k in keys))
print('%-8s'%'mean'+' '.join('%7.3f'%(sum(r[k] for r in rows.values())/len(rows)) for k in keys))
