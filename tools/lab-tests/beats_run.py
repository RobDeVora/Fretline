"""beats_run.py <tag>: Beat This! beats/downbeats (as the Lab finds them) for /tmp/gt/run/<tag>.f32 -> /tmp/gt/beats_<tag>.json"""
import sys,json
from playwright.sync_api import sync_playwright
URL='http://localhost:8769/lab/stems.html?ortbase=http://localhost:8771/ortw/node_modules/onnxruntime-web/dist/&modelurl=http://localhost:8771/dummy.onnx'
tag=sys.argv[1]
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(service_workers='block');pg.goto(URL);pg.wait_for_timeout(2500)
  r=pg.evaluate("""async(u)=>{const y=new Float32Array(await (await fetch(u)).arrayBuffer());const bt=await findBeatsBest(y);return {beats:Array.from(bt.beatT),downs:Array.from(bt.downT),bpm:bt.bpm}}""",'http://localhost:8771/gt/run/%s.f32'%tag)
  json.dump(r,open('/tmp/gt/beats_%s.json'%tag,'w'));print(tag,len(r['beats']),'beats, bpm',r['bpm'],'first',r['beats'][:3]);b.close()
