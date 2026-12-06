"""Per-song finder choice from pick density: strum fraction = share of Guitab notes sitting in a cluster of >=3 notes within 60 ms."""
import json,sys
exec(open('guitab_score.py').read().split("data,tag=")[0])
def near(n,L,tol=0.06):return any(abs(x[0]-n[0])<=tol and x[2]==n[2] for x in L)
sets=json.load(open('/tmp/sweep_sets.json'));rows=[]
for name,(truthf,tag,bpf) in sets.items():
    if truthf=='TYSK':
        sg=json.load(open('/tmp/tysk_full_song.json'));TR=[(sg['recEvT'][i],0.3,n['midi']) for i,e in enumerate(sg['events']) for n in e['notes']]
    else:TR=json.load(open(truthf))
    truth=[x for x in TR if x[0]<59];bp=[(t,d,m) for t,d,m in json.load(open(bpf))['clean'] if t<60]
    gt=sorted((n['onset'],n['offset']-n['onset'],n['pitch'],n['score']) for n in json.load(open('/tmp/gt/gt_%s.json'%tag))['noteList'] if n['onset']<60)
    inclu=0;i=0
    while i<len(gt):
        j=i
        while j+1<len(gt) and gt[j+1][0]-gt[i][0]<=0.06:j+=1
        if j-i+1>=3:inclu+=j-i+1
        i=j+1
    sf=inclu/len(gt);f=lambda e:score(truth,e)['F1']
    G=[x[:3] for x in gt];C=[x[:3] for x in gt if near(x,bp)];M=[x[:3] for x in gt if x[3]>=0.6 or near(x,bp)]
    rows.append((name,sf,f(G),f(C),f(M),len(C)/len(G)))
print('%-11s %7s %7s %7s %7s %7s'%('song','strumF','Guitab','confirm','mix.6','agree'))
for r in sorted(rows,key=lambda r:r[5]):print('%-11s %7.2f %7.3f %7.3f %7.3f %7.2f'%r)
for T in (0.3,0.4,0.45,0.5,0.55,0.6,0.7):
    pick=[(r[2] if r[5]<T else r[3]) for r in rows];print('agreement<%.2f -> Guitab else confirm-only: mean %.3f'%(T,sum(pick)/len(pick)))
n=len(rows);print('mix.6 %.3f Guitab %.3f confirm %.3f oracle-per-song %.3f'%(sum(r[4] for r in rows)/n,sum(r[2] for r in rows)/n,sum(r[3] for r in rows)/n,sum(max(r[2],r[3]) for r in rows)/n))
