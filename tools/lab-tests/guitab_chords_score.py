import sys,json,numpy as np
sys.path.insert(0,__import__('os').path.dirname(__file__));import chord_eval as ce
from playwright.sync_api import sync_playwright
URL='http://localhost:8769/lab/stems.html?ortbase=http://localhost:8771/ortw/node_modules/onnxruntime-web/dist/&modelurl=http://localhost:8771/dummy.onnx'
tag,f32,truthf=sys.argv[1:4]
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(service_workers='block');pg.goto(URL);pg.wait_for_timeout(2500)
  r=pg.evaluate("""async(u)=>{const y=new Float32Array(await (await fetch(u)).arrayBuffer());const bt=await findBeatsBest(y);const cm=await beatModelFile('guitab/chord_model.onnx',5e5);
   await transcribeGuitab(y,{model:cm,beats:bt.beatT,downs:bt.downT});return {bpm:bt.bpm,ch:GT_CHORDS}}""",'http://localhost:8771/'+f32);b.close()
est=[]
for a,e,n in r['ch'] or []:
  q=ce.parse(n)
  if q:est.append((a,e,q[0],q[1]))
truth=ce.truth_segments(truthf)
z=ce.agree(est,truth,60,0.0);pm1=max((ce.agree(est,truth,60,o) for o in np.arange(-1,1.01,0.1)),key=lambda x:x[0])
print(tag,'bpm',r['bpm'],'chords',len(est),'OFFSET 0: chord %.2f root %.2f frames %d | within +-1 s: chord %.2f root %.2f'%(z[0],z[1],z[2],pm1[0],pm1[1]));print([c[2] for c in (r['ch'] or [])][:30])
