import sys,json
from playwright.sync_api import sync_playwright
tag=sys.argv[1]
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8771/gt/site/index.html');pg.wait_for_timeout(1500)
  r=pg.evaluate("""async(tag)=>{const m=await (await fetch('models.json')).json();const buf=await (await fetch('http://localhost:8771/gt/run/'+tag+'.f32')).arrayBuffer();const audio=new Float32Array(buf);
    const w=new Worker('js/worker.js',{type:'module'});const base=new URL('./',location.href).href;
    return await new Promise((res,rej)=>{w.onmessage=e=>{if(e.data.type==='done'){const r=e.data.result;delete r.gp5;res(r);}else if(e.data.type==='error')rej(e.data.message);};w.onerror=e=>rej('worker error '+e.message);
      w.postMessage({type:'transcribe',audio,base,opts:{model:m.tab_models[0],beatModel:m.beat_model,chordModel:m.chord_model,capo:0,tempo:'auto',fingering:'model',grid:240,name:'x',onset:null,backend:'wasm'}});});}""",tag)
  json.dump(r,open('/tmp/gt/gt_%s.json'%tag,'w'))
  print({k:(v if not isinstance(v,list) else len(v)) for k,v in r.items()},errs);b.close()
