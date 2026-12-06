"""v1.163: the Chords ✎ editor: change a chord name, remove a chord, edits saved with the song."""
import json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(service_workers='block',viewport={'width':390,'height':780});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8769/index.html');pg.wait_for_timeout(1500)
  r=pg.evaluate("""()=>{const names=['G','D','Em','C','G','D'];const ev=names.map((n,i)=>strumEvent(n,i*4,4,'D'));
    const d={id:'tchord1',cat:'mine',kind:'rec',title:'Chord edit test',events:ev,recEvT:names.map((n,i)=>i*2),bpm:120,capo:0,recOffset:0,builtTuning:'std'};
    mySongs.push(d);store.set('songs',mySongs);openSong(d);return {btn:getComputedStyle($('#chBtn')).display,n:G.def.events.length}}""")
  print('open:',r)
  pg.click('#chBtn');pg.wait_for_selector('#msgBody .chPick');
  chips=pg.eval_on_selector_all('#msgBody .chPick','els=>els.map(e=>e.textContent.trim())');print('chips',chips)
  pg.click('#msgBody .chPick[data-k="2"]');pg.select_option('#chRoot','A');pg.select_option('#chQual','m7');print('preview name',pg.text_content('#chName'));pg.click('#chGo');pg.wait_for_timeout(600)
  d=pg.evaluate("()=>{const x=mySongs.find(s=>s.id==='tchord1');return {labels:x.events.map(e=>e.label),shape:x.events[2].shape,saved:store.get('songs',[]).some(s=>s.id==='tchord1'&&s.events[2].label==='Am7'),open:G.def.events[2].label}}")
  print('after change:',d)
  ok=d['labels'][2]=='Am7' and d['saved'] and d['open']=='Am7' and d['shape']==pg.evaluate("()=>chordShape('Am7')")
  pg.click('#chBtn');pg.wait_for_selector('#msgBody .chPick');pg.click('#msgBody .chPick[data-k="4"]');pg.click('#chDel');pg.wait_for_timeout(600)
  d2=pg.evaluate("()=>{const x=mySongs.find(s=>s.id==='tchord1');return {labels:x.events.map(e=>e.label),rec:x.recEvT.length}}");print('after remove:',d2)
  ok=ok and d2['labels']==['G','D','Am7','C','D'] and d2['rec']==5
  # heard voicing survives a retune (capo) when it fits, falls back otherwise
  r3=pg.evaluate("""()=>{const e=strumEvent('G',0,4,'D');e.snotes=[{s:0,f:3,midi:OPEN[0]+3},{s:1,f:5,midi:OPEN[1]+5},{s:2,f:5,midi:OPEN[2]+5},{s:3,f:4,midi:OPEN[3]+4}];e.shape=[3,5,5,4,-1,-1];e.heard=true;
     const a=retuneEvents([e])[0];const bad={...e,snotes:[{s:0,f:3,midi:99}]};const c=retuneEvents([bad])[0];return {kept:JSON.stringify(a.shape)===JSON.stringify(e.shape),fellBack:JSON.stringify(c.shape)===JSON.stringify(chordShape('G'))}}""")
  print('heard voicing retune:',r3);ok=ok and r3['kept'] and r3['fellBack']
  print('errors',errs);print('ALL OK' if ok and not errs else 'FAIL');b.close()
