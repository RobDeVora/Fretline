"""guitab_sweep.py <tag> ...: runs the Lab's Guitab core once per audio (/tmp/gt/run/<tag>.f32, 22.05 kHz mono), keeps the model output
and re-extracts notes for each threshold setting -> /tmp/sweep/<tag>.json = {setting name: [[onset, offset, pitch, string, fret, score], ...]}"""
import sys,json,os
from playwright.sync_api import sync_playwright
SET={'cur':{'onset':0.45},'o35':{'onset':0.35},'o25':{'onset':0.25},'o15':{'onset':0.15},'o35f4':{'onset':0.35,'frame':0.4},'o25f4o':{'onset':0.25,'frame':0.4,'orphan':True},'o45f4':{'onset':0.45,'frame':0.4},'o6':{'onset':0.6}}
URL='http://localhost:8769/lab/stems.html?ortbase=http://localhost:8771/ortw/node_modules/onnxruntime-web/dist/&modelurl=http://localhost:8771/dummy.onnx'
os.makedirs('/tmp/sweep',exist_ok=True)
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(service_workers='block');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_timeout(2500)
  for tag in sys.argv[1:]:
    if os.path.exists('/tmp/sweep/%s.json'%tag):continue
    r=pg.evaluate("""async([u,S])=>{const y=new Float32Array(await (await fetch(u)).arrayBuffer());const core=await import('./guitab/core.js'),nt=await import('./guitab/notes.js');
      const model=new Uint8Array(await (await fetch('guitab/guitab_e25.onnx')).arrayBuffer());let done=null;
      await core.runGuitab({audio:y,ortBase:'http://localhost:8771/ortw/node_modules/onnxruntime-web/dist/',model,threads:2,dumpProbs:true,params:{onset:0.45}},m=>{if(m.type==='done')done=m;if(m.type==='error')throw new Error(m.message);});
      const out={};for(const [k,pr] of Object.entries(S)){out[k]=nt.extractNotes(done.probs,pr).map(n=>[n.onset,n.offset,n.pitch,n.string,n.fret,n.score]);}return out}""",['http://localhost:8771/gt/run/%s.f32'%tag,SET])
    json.dump(r,open('/tmp/sweep/%s.json'%tag,'w'));print(tag,{k:len(v) for k,v in r.items()},flush=True)
  print('errors',errs);b.close()
