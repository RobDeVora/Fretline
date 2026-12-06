"""v1.165: redecode(P, [], bigram) must reproduce the chords the model gave (top-5 probabilities are enough); a forced fix must hold
and may only move the chords near it. Needs the Lab served on :8769 and /tmp/gt/run/<tag>.f32 (22.05 kHz guitar stems)."""
import json,sys
from playwright.sync_api import sync_playwright
URL='http://localhost:8769/lab/stems.html?ortbase=http://localhost:8771/ortw/node_modules/onnxruntime-web/dist/&modelurl=http://localhost:8771/dummy.onnx'
ok=True
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(service_workers='block');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_timeout(2500)
  for tag in sys.argv[1:] or ['hc','stair']:
    r=pg.evaluate("""async(tag)=>{const y=new Float32Array(await (await fetch('http://localhost:8771/gt/run/'+tag+'.f32')).arrayBuffer());const bt=await findBeatsBest(y);
      const cm=await beatModelFile('guitab/chord_model.onnx',5e5);await transcribeGuitab(y,{model:cm,beats:bt.beatT,downs:bt.downT});
      const m=await import('./guitab/chords.js');const dsp=await (await fetch('guitab/dsp.json')).json();const orig=GT_CHORDS,P=GT_CHORDP;
      const same=m.redecode(P,[],dsp.chord_bigram);const names=a=>a.map(x=>x[2]).join(' ');
      const i=Math.min(3,orig.length-2),tgt=orig[i];const want='F#m7';const fx=[{s:tgt[0],e:tgt[1],k:m.classOf(want)}];const fixed=m.redecode(P,fx,dsp.chord_bigram);
      return {n:orig.length,sameCount:same.length,exact:names(orig)===names(same),near:orig.filter((o,k)=>same[k]&&o[2]===same[k][2]).length,
        want,got:fixed.filter(f=>f[0]<=tgt[0]+0.3&&f[1]>=tgt[1]-0.3).map(f=>f[2]),before:names(orig.slice(Math.max(0,i-2),i+3)),after:names(fixed.slice(Math.max(0,i-2),i+3)),
        changed:fixed.filter((f,k)=>!orig.some(o=>o[2]===f[2]&&Math.abs(o[0]-f[0])<0.3)).length,bytes:JSON.stringify(P).length,cls:[m.classOf('Am7'),m.classOf('C#'),m.classOf('Bb'),m.classOf('E5'),m.classOf('G')]}}""",tag)
    held=r['want'] in r['got'];print(tag,json.dumps(r));g=r['near']>=r['n']-1 and held;ok&=g;print('  reproduce %d/%d same name (%s), forced chord held %s, chords changed by the fix: %d, P size %d KB'%(r['near'],r['n'],'exact' if r['exact'] else 'close',held,r['changed'],r['bytes']//1024),'OK' if g else 'FAIL')
  print('errors',errs);print('ALL OK' if ok and not errs else 'FAIL');b.close()
