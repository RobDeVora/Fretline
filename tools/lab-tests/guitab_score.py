"""Score Guitab's notes (guitab_run.py output /tmp/gt/gt_<tag>.json) against the same truth and tolerance as score_transcribe.py (pitch + onset within 50 ms).
python3 guitab_score.py tysk tyskfull60   |   python3 guitab_score.py synth synth60      (first 60 s; audio resampled to 22.05 kHz in /tmp/gt/run/<tag>.f32)"""
import json,sys
OPEN={6:40,5:45,4:50,3:55,2:59,1:64}
def score(truth,est,tol=0.05):
    est=sorted(est);tr=sorted(truth);used=set();tp=oct_=0
    for t,d,m in tr:
        for j,(et,ed,em) in enumerate(est):
            if j in used:continue
            if abs(et-t)<=tol and em==m:used.add(j);tp+=1;break
    for t,d,m in tr:
        for j,(et,ed,em) in enumerate(est):
            if j in used:continue
            if abs(et-t)<=tol and em%12==m%12:used.add(j);oct_+=1;break
    p=tp/max(1,len(est));r=tp/max(1,len(tr));f=2*p*r/max(1e-9,p+r)
    return dict(truth=len(tr),est=len(est),hit=tp,octave_err=oct_,precision=round(p,3),recall=round(r,3),F1=round(f,3))
data,tag=sys.argv[1],sys.argv[2]
if data=='tysk':
    sg=json.load(open('/tmp/tysk_full_song.json'));TR=[(sg['recEvT'][i],0.3,n['midi']) for i,e in enumerate(sg['events']) for n in e['notes']]
else: TR=json.load(open('/tmp/score_truth.json'))
truth=[x for x in TR if x[0]<59]
g=json.load(open('/tmp/gt/gt_%s.json'%tag))['noteList']
print('Guitab',data,score(truth,[(n['onset'],n['offset']-n['onset'],OPEN[n['string']]+n['fret']) for n in g if n['onset']<60]))
