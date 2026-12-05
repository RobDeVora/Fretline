"""v1.155: does combining Basic Pitch (+cleanNotes) and Guitab beat either alone? Needs /tmp/score_last.json (DATA=tysk score_transcribe.py 60) and /tmp/gt/gt_%s.json'%TAG+'.
Same scorer/truth as guitab_score.py (pitch + onset within 50 ms, first 59 s)."""
import json,sys
import os;TAG=os.environ.get('TAG','tyskfull60');sys.argv=['x','tysk',TAG]
exec(open('guitab_score.py').read().split("data,tag=")[0])
TR=json.load(open(os.environ['TRUTH'])) if os.environ.get('TRUTH') else [(sg['recEvT'][i],0.3,n['midi']) for sg in [json.load(open('/tmp/tysk_full_song.json'))] for i,e in enumerate(sg['events']) for n in e['notes']];truth=[x for x in TR if x[0]<59]
bp=[(t,d,m) for t,d,m in json.load(open('/tmp/score_last.json'))['clean'] if t<60]
gtn=json.load(open('/tmp/gt/gt_%s.json'%TAG+''))['noteList'];gt=[(n['onset'],n['offset']-n['onset'],n['pitch'],n['score']) for n in gtn if n['onset']<60]
def near(n,L,tol=0.06):return any(abs(x[0]-n[0])<=tol and x[2]==n[2] for x in L)
def S(name,est):print('%-34s'%name,score(truth,est))
S('Basic Pitch+clean',bp);S('Guitab',[x[:3] for x in gt])
S('union (dedupe)',bp+[x[:3] for x in gt if not near(x,bp)])
S('both agree (BP kept)',[x for x in bp if near(x,gt)])
for th in (0.7,0.8,0.9):
    S('Guitab, +BP-confirmed low-conf <%.1f'%th,[x[:3] for x in gt if x[3]>=th or near(x,bp)])
    S('Guitab hi-conf + BP-only confirmed',[x[:3] for x in gt if x[3]>=th]+[x for x in bp if near(x,gt) and not near(x,[g for g in gt if g[3]>=th])]) if th==0.8 else None
S('BP kept if Guitab agrees, + Guitab hi-conf>=.9',[x for x in bp if near(x,gt)]+[x[:3] for x in gt if x[3]>=0.9 and not near(x,bp)])
S('Guitab notes BP confirms (no conf. rule)',[x[:3] for x in gt if near(x,bp)])
S('Guitab hi-conf>=.95 or BP confirms',[x[:3] for x in gt if x[3]>=0.95 or near(x,bp)])
