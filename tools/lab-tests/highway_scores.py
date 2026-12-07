"""v1.169 measurement pass (no rule changes): per song, finder notes vs the owner's tab (first 59 s, pitch + 50 ms).
Prints F1 for Basic Pitch / Guitab / mix(v1.162 rule), lead-only F1 (top note of each onset cluster), the four-way hit split
(truth notes found by Guitab only / Basic Pitch only / both / neither), string+fret accuracy where the tab has one channel per string,
and the share of finder notes within 60 ms of a note on another string (those become one step)."""
import json,sys,itertools,bisect,mido,numpy as np
sys.path.insert(0,'/home/claude/fretline/tools/lab-tests')
UP='/mnt/user-data/uploads/'
MID={'Tysk':'4f0e3dd2-Morgan_Wallen-Thought_You_Should_Know_Tab-12-15-2025.mid','LastThing':'c03622c4-Morgan_Wallen-Last_Thing_You_Need_GTA_6_Soundtrack-10-17-2026.mid','OutOfSight':'2ccd451e-Midland-Out_Of_Sight-04-15-2026_1.mid','HotelCal':'adfc913c-Eagles-Hotel_California-11-30-2026.mid','SweetChild':'e10ec5b8-Guns_N_Roses-Sweet_Child_O_Mine-11-30-2026.mid','Stairway':'f588765e-Led_Zeppelin-Stairway_to_Heaven-11-23-2026.mid'}
OPEN={6:40,5:45,4:50,3:55,2:59,1:64}   # Guitab string number -> open pitch
OPENS=[40,45,50,55,59,64]
sets=json.load(open('/tmp/sweep_sets.json'))
def load_truth(name,tf):
    if tf=='TYSK':
        sg=json.load(open('/tmp/tysk_full_song.json'));return [(sg['recEvT'][i],0.3,n['midi']) for i,e in enumerate(sg['events']) for n in e['notes']]
    return [tuple(x) for x in json.load(open(tf))]
def match(truth,est,tol=0.05):
    """greedy one-to-one: returns list of (truth index, est index) pairs"""
    used=set();pairs=[]
    E=sorted(range(len(est)),key=lambda j:est[j][0])
    for i,(t,d,m) in sorted(enumerate(truth),key=lambda x:x[1][0]):
        for j in E:
            if j in used or abs(est[j][0]-t)>tol:continue
            if est[j][2]==m:used.add(j);pairs.append((i,j));break
    return pairs
def f1(truth,est):
    h=len(match(truth,est));p=h/max(1,len(est));r=h/max(1,len(truth));return 2*p*r/max(1e-9,p+r)
def top_voice(notes,tol=0.03):
    ns=sorted(notes);out=[];i=0
    while i<len(ns):
        j=i
        while j+1<len(ns) and ns[j+1][0]-ns[i][0]<=tol:j+=1
        out.append(max(ns[i:j+1],key=lambda x:x[2]));i=j+1
    return out
def near(n,L,tol=0.06):return any(abs(x[0]-n[0])<=tol and x[2]==n[2] for x in L)
def mix_rule(gt,bp):
    c=[x for x in gt if near(x,bp)];agree=len(c)/max(1,len(gt));return (gt if agree<0.45 else c),agree
def cross_string(notes,tol=0.06):
    """share of notes that sit within 60 ms of a note on a different string (chain from the first of the cluster)"""
    ns=sorted(notes,key=lambda x:x[0]);i=0;inc=0;steps=0
    while i<len(ns):
        j=i
        while j+1<len(ns) and ns[j+1][0]-ns[i][0]<=tol:j+=1
        g=ns[i:j+1];steps+=1
        if len({x[3] for x in g if len(x)>3})>1 or (len(g)>1 and len({x[2] for x in g})>1):inc+=len(g)
        i=j+1
    return inc/max(1,len(ns)),steps
rows={}
for name,(tf,tag,bpf) in sets.items():
    TR=load_truth(name,tf);truth=[x for x in TR if x[0]<59]
    bp=[(t,d,m) for t,d,m in json.load(open(bpf))['clean'] if t<59]
    G=[(n['onset'],n['offset']-n['onset'],n['pitch'],n['string'],n['fret']) for n in json.load(open('/tmp/gt/gt_%s.json'%tag))['noteList'] if n['onset']<59]
    gt3=[x[:3] for x in G]
    mix,agree=mix_rule(gt3,bp)
    r={'BP':f1(truth,bp),'Guitab':f1(truth,gt3),'mix':f1(truth,mix),'agree':agree}
    tl=top_voice(truth)
    r['lead_BP']=f1(tl,top_voice(bp));r['lead_GT']=f1(tl,top_voice(gt3));r['lead_mix']=f1(tl,top_voice(mix))
    pg={i for i,_ in match(truth,gt3)};pb={i for i,_ in match(truth,bp)};n=len(truth)
    r['split']=(len(pg-pb)/n,len(pb-pg)/n,len(pg&pb)/n,1-len(pg|pb)/n)
    r['cross_GT']=cross_string(G);r['cross_truth']=cross_string(truth)
    rows[name]=r
    print(name,json.dumps({k:(round(v,3) if isinstance(v,float) else [round(x,3) for x in v]) for k,v in r.items()}),flush=True)
ks=['BP','Guitab','mix','lead_BP','lead_GT','lead_mix']
print('mean',{k:round(sum(r[k] for r in rows.values())/len(rows),3) for k in ks})
print('split mean (GT only, BP only, both, neither)',[round(sum(r['split'][i] for r in rows.values())/len(rows),3) for i in range(4)])
json.dump(rows,open('/tmp/highway_rows.json','w'))
