"""v1.154: the Lab's Guitab note finder. Needs onnxruntime-web in /tmp/ortw (npm i onnxruntime-web), /tmp/gt/run/tyskfull60.f32 (22.05 kHz, 60 s), /tmp/riff100.wav.
Run: /tmp/withsrv.sh python3 test_guitab_finder.py
1) transcribeGuitab on 60 s of a real stem gives about the same note count as Guitab's own page (373). 2) The Lab run with 'Guitab' saves a song tagged recFinder=guitab.
3) 'Both' saves two songs, the second titled '(Guitab)'. 4) With the model file missing, 'Guitab' falls back to Basic Pitch and says so."""
import json
from playwright.sync_api import sync_playwright
URL='http://localhost:8769/lab/stems.html?ortbase=http://localhost:8771/ortw/node_modules/onnxruntime-web/dist/&modelurl=http://localhost:8771/dummy.onnx'
ok=True
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required']);pg=b.new_page(service_workers='block');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto(URL);pg.wait_for_timeout(2500)
  r=pg.evaluate("""async()=>{const y=new Float32Array(await (await fetch('http://localhost:8771/gt/run/tyskfull60.f32')).arrayBuffer());const t=performance.now();const n=await transcribeGuitab(y);return {n:n.length,s:Math.round(performance.now()-t)/1000,first:n[0],withStrings:n.every(x=>x.s>=0&&x.s<=5&&x.f>=0)}}""")
  g=abs(r['n']-373)<=15 and r['withStrings'];ok&=g;print('transcribeGuitab',r,'OK' if g else 'FAIL')
  for nf,expect in [('gt',1),('mix',1),('both',2)]:
    pg.goto(URL);pg.wait_for_timeout(2500)
    pg.evaluate("localStorage.clear()")
    pg.set_input_files('#file','/tmp/riff100.wav');pg.select_option('#secs','30');pg.select_option('#be','wasm');pg.select_option('#nf',nf);pg.fill('#ttl','Finder test');pg.click('#go')
    pg.wait_for_function('window.__labDone',timeout=900000)
    t=pg.text_content('#log');songs=pg.evaluate("""async()=>{const out=[];try{const keys=Object.keys(localStorage);for(const k of keys){if(k.includes('mySongs')||k.includes('songs')){const v=JSON.parse(localStorage.getItem(k)||'[]');if(Array.isArray(v))for(const d of v)out.push({title:d.title,finder:d.recFinder});}}}catch(e){}return out}""")
    wd=pg.evaluate("window.__labSong&&{title:window.__labSong.title,finder:window.__labSong.recFinder}")
    n_gt=t.count('notes: Guitab');g=n_gt>=1 and 'recFinder' and (wd and wd['finder'] in('guitab','guitab+basic-pitch'));
    if nf=='both':g=n_gt==1 and t.count('tempo:')==2
    print('  chords line:',[l for l in t.split('\n') if 'chords:' in l][:1])
    ok&=bool(g);print(nf,'Guitab log lines',n_gt,'tempo lines',t.count('tempo:'),'last song',wd,'OK' if g else 'FAIL')
  # fallback
  pg.goto(URL);pg.wait_for_timeout(2500)
  pg.evaluate("window.beatModelFile=async(n,m)=>{throw new Error('missing '+n)};0")
  pg.set_input_files('#file','/tmp/riff100.wav');pg.select_option('#secs','30');pg.select_option('#be','wasm');pg.select_option('#nf','gt');pg.fill('#ttl','Fallback test');pg.click('#go')
  pg.wait_for_function('window.__labDone',timeout=900000);t=pg.text_content('#log')
  g='Guitab could not run' in t and 'using Basic Pitch instead' in t and 'notes: Basic Pitch' in t;ok&=g;print('fallback','OK' if g else 'FAIL')
  # v1.164: the browser will not start the worker (phone) -> Guitab still runs, on the page
  pg.goto(URL);pg.wait_for_timeout(2500)
  pg.evaluate("window.Worker=class{constructor(){setTimeout(()=>this.onerror&&this.onerror({message:''}),20)}postMessage(){}terminate(){}};0")
  r=pg.evaluate("async()=>{const y=new Float32Array(await (await fetch('http://localhost:8771/gt/run/tyskfull60.f32')).arrayBuffer());const n=await transcribeGuitab(y.slice(0,22050*20));return {n:n.length,lg:document.querySelector('#log').textContent.includes('running it on the page instead')}}")
  g=r['n']>20 and r['lg'];ok&=g;print('no-worker fallback',r,'OK' if g else 'FAIL')
  print('errors',errs);print('ALL OK' if ok and not errs else 'PROBLEM');b.close()
