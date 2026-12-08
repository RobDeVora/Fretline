"""v1.171: the 'Guitab found under half as many notes as Basic Pitch' rule fires on Crazy Train and on none of the 7 scoring songs."""
import json,sys
from playwright.sync_api import sync_playwright
URL='http://localhost:8769/lab/stems.html?ortbase=http://localhost:8771/ortw/node_modules/onnxruntime-web/dist/&modelurl=http://localhost:8771/dummy.onnx'
tags=sys.argv[1:] or ['tyskfull60','lty','oos','synth60','hc','scom','stair','crazy_iso','crazy_sep']
out={}
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(service_workers='block');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_timeout(2500)
  for tag in tags:
    r=pg.evaluate("""async(u)=>{const y=new Float32Array(await (await fetch(u)).arrayBuffer());const n=await transcribeGuitab(y,null);let bp=await transcribe(y);
      return {gt:n.length,bp:bp.length,low:GT_LOW?GT_LOW.length:null,fires:!!(GT_LOW&&n.length<0.45*bp.length&&GT_LOW.length>n.length),notes:(GT_LOW&&n.length<0.35*bp.length?GT_LOW:n).map(x=>[x.t,x.d,x.midi])}}""",'http://localhost:8771/gt/run/%s.f32'%tag)
    out[tag]=r;print(tag,'Guitab',r['gt'],'Basic Pitch (raw)',r['bp'],'ratio %.2f'%(r['gt']/max(1,r['bp'])),'sensitive',r['low'],'FIRES' if r['fires'] else '-',flush=True)
  print('errors',errs);b.close()
json.dump(out,open('/tmp/sens_rule.json','w'))
fire={t for t,r in out.items() if r['fires']};ok=fire<= {'crazy_iso','crazy_sep'} and ('crazy_iso' in fire or 'crazy_iso' not in out)
print('ALL OK' if ok and not errs else 'FAIL')
