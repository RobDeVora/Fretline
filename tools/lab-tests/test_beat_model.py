"""v1.153: the Lab's beat model (Beat This!, lab/beat_this_small.onnx) against known tempos. Needs onnxruntime-web (npm i onnxruntime-web in /tmp/ortw)
and 22.05 kHz mono float32 dumps in /tmp/gt/run/<tag>.f32 (see beat_this_check.py). Run: /tmp/withsrv.sh python3 test_beat_model.py
Expected: Last Thing You Need ~73 (tab 145 = x2), TYSK ~71 (tab 140), Marlboro ~71; the fallback path runs when the model file is missing."""
import json,sys
from playwright.sync_api import sync_playwright
exp={'mix':(72.5,0.03),'tysk':(70.0,0.04),'marl':(71.4,0.04)}
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8769/lab/stems.html?ortbase=http://localhost:8771/ortw/node_modules/onnxruntime-web/dist/&modelurl=http://localhost:8771/dummy.onnx');pg.wait_for_timeout(2500)
  ok=True
  for tag,(want,tol) in exp.items():
    r=pg.evaluate("""async(tag)=>{const buf=await (await fetch('http://localhost:8771/gt/run/'+tag+'.f32')).arrayBuffer();const y=new Float32Array(buf);const t=performance.now();
      const r=await findBeatsBest(y);return {bpm:r.bpm,first:r.first,nn:!!r.nn,beats:r.beats,bars:r.bars,s:Math.round(performance.now()-t)/1000};}""",tag)
    good=r['nn'] and abs(r['bpm']-want)/want<tol;ok&=good;print(tag,r,'OK' if good else 'FAIL (want ~%s)'%want)
  # fallback: the model file cannot load
  pg.evaluate("_beatSess=null;window.beatModelFile=async()=>{throw new Error('missing')};0")
  r=pg.evaluate("""async()=>{const buf=await (await fetch('http://localhost:8771/gt/run/tysk.f32')).arrayBuffer();const r=await findBeatsBest(new Float32Array(buf));return {bpm:r.bpm,nn:!!r.nn}}""")
  print('fallback',r,'OK' if not r['nn'] and r['bpm']>0 else 'FAIL');ok&=(not r['nn'])
  print('errors',errs);print('ALL OK' if ok and not errs else 'PROBLEM');b.close()
