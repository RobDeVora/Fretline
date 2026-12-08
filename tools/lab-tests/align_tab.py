"""align_tab.py <beats tag> <guitab tag> <bp json> [secs]: aligns a tab (.mid, lead+rhythm guitar tracks) to a recording bar by bar.
Tab beat positions are mapped onto the recording's beat times (Beat This!), so tempo drift does not matter; only an integer
beat shift is searched (hits against the union of Guitab and Basic Pitch notes). Prints F1 per finder for the first `secs`."""
import sys,json,bisect,mido,numpy as np
MID='/mnt/user-data/uploads/45a7be68-Crazy_Train-Ozzy_Osbourne-06-08-2026.mid'
btag,gtag,bpj=sys.argv[1:4];SECS=float(sys.argv[4]) if len(sys.argv)>4 else 120
B=np.array(json.load(open('/tmp/gt/beats_%s.json'%btag))['beats'])
m=mido.MidiFile(MID);tpb=m.ticks_per_beat;tab=[]
for ti in (0,1):
    tick=0
    for x in m.tracks[ti]:
        tick+=x.time
        if x.type=='note_on' and x.velocity>0:tab.append((tick/tpb,x.note,ti))
G=[(n['onset'],n['pitch']) for n in json.load(open('/tmp/gt/gt_%s.json'%gtag))['noteList']]
BP=[(a,c) for a,b,c,d in json.load(open(bpj))]
U=sorted(G+BP);idx=np.arange(len(B))
def tmap(x,c):  # tab beat position -> audio seconds (linear between audio beats; extrapolate with the end gaps)
    return np.interp(x+c,idx,B,left=np.nan,right=np.nan)
ud={}
for e,p in U:ud.setdefault(p,[]).append(e)
for a in ud.values():a.sort()
def hits(tr,tol=0.06):
    h=0
    for t,p in tr:
        a=ud.get(p)
        if a and not np.isnan(t):
            i=bisect.bisect_left(a,t-tol)
            if i<len(a) and a[i]<=t+tol:h+=1
    return h
best=max((hits([(tmap(x,c),p) for x,p,ti in tab if ti==0 and tmap(x,c)<SECS]),c) for c in range(-150,150));c=best[1]
print('best beat shift',c,'hits vs union',best[0],'| first tab note (beat %.1f) -> %.2f s'%(tab[0][0] if False else min(x for x,_,t in tab if t==0),tmap(min(x for x,_,t in tab if t==0),c)))
tr=[(float(tmap(x,c)),p,ti) for x,p,ti in tab];tr=[t for t in tr if not np.isnan(t[0]) and t[0]<SECS]
def f1(truth,est,tol=0.05):
    used=set();h=0
    for t,p,_ in truth:
        for j,(e,q) in enumerate(est):
            if j in used or abs(e-t)>tol or q!=p:continue
            used.add(j);h+=1;break
    pr=h/max(1,len(est));rc=h/max(1,len(truth));return h,pr,rc,2*pr*rc/max(1e-9,pr+rc)
Gs=[x for x in G if x[0]<SECS];Bs=[x for x in BP if x[0]<SECS]
for lab,truth in (('lead guitar track',[t for t in tr if t[2]==0]),):
    print(lab,'truth notes',len(truth))
    for n,E in (('Guitab',Gs),('Basic Pitch',Bs)):
        h,p,r,f=f1(truth,E);print('  %-12s notes %4d hits %4d precision %.2f recall %.2f F1 %.3f'%(n,len(E),h,p,r,f))
# per 10 s window: best extra shift in seconds (should be near 0 if the alignment is tight)
for w in range(20,int(SECS),20):
    tw=[(t,p) for t,p,ti in tr if w<=t<w+20 and ti==0]
    if len(tw)<10:continue
    res=max((sum(1 for t,p in tw if (a:=ud.get(p)) and (i:=bisect.bisect_left(a,t+o-0.06))<len(a) and a[i]<=t+o+0.06),o) for o in np.arange(-0.5,0.5,0.01))
    print('  %3d-%3d s: %3d tab notes, best extra offset %+.2f s, hits %d (%.0f%%)'%(w,w+20,len(tw),res[1],res[0],100*res[0]/len(tw)))
