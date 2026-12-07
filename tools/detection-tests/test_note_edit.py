"""v1.168: Fix notes: delete a note, move a note to another string/fret, saved, and kept through a tempo change."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(service_workers='block',viewport={'width':390,'height':780});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8769/index.html');pg.wait_for_timeout(1500)
  r=pg.evaluate("""()=>{const mids=[64,62,60,59,57,55,52,50],bpm=100,spb=0.6;
    const raw=mids.map((m,i)=>({midi:m,t:0.5+i*spb,d:0.5,a:0.7}));const nt=raw.map((n,r)=>({midi:n.midi,beat:Math.round((n.t-0.5)/spb*48)/48,dur:0.8,v:r%2?0.9:0.5,r}));
    const d={id:'tnote1',cat:'mine',kind:'rec',title:'Note edit test',recNotes:nt,recRaw:raw,bpm,recOffset:0.5,bpb:4,recFinder:'guitab'};
    mySongs.push(d);store.set('songs',mySongs);openSong(d);return {btn:getComputedStyle($('#nBtn')).display,chbtn:getComputedStyle($('#chBtn')).display,ev:G.def.events?G.def.events.length:-1}}""")
  print('open:',r)
  btn=pg.inner_text('#nBtn');print('button:',btn);ok0='?' in btn
  pg.click('#nBtn');pg.wait_for_selector('#nList .nPick');q=pg.eval_on_selector_all('#nList .nPick','e=>e.filter(x=>x.textContent.includes("?")).length');print('unsure chips in bar 1:',q);ok0=ok0 and q>0 and pg.is_visible('#nUns');chips=pg.eval_on_selector_all('#nList .nPick','e=>e.map(x=>x.textContent.trim())');print('chips',chips)
  pg.click('#nList .nPick[data-k="3"]');opts=pg.eval_on_selector_all('#nPos option','e=>e.map(x=>x.textContent)');print('options for B3',opts)
  pg.select_option('#nPos','3,4');pg.click('#nGo');pg.wait_for_timeout(600)
  d=pg.evaluate("()=>{const x=mySongs.find(s=>s.id==='tnote1');return {v:x.recNotes[3].v,s:x.recNotes[3].s,f:x.recNotes[3].f,raw:x.recRaw[3].s+','+x.recRaw[3].f,saved:store.get('songs',[]).find(s=>s.id==='tnote1').recNotes[3].s}}");print('moved:',d)
  ok=ok0 and d['v']>=0.95 and d['s']==3 and d['f']==4 and d['raw']=='3,4'
  pg.click('#nBtn');pg.wait_for_selector('#nList .nPick');pg.click('#nList .nPick[data-k="0"]');pg.click('#nDel');pg.wait_for_timeout(600)
  d2=pg.evaluate("""()=>{const x=mySongs.find(s=>s.id==='tnote1');const out=recRetime(x,80);return {n:x.recNotes.length,rawx:x.recRaw.filter(r=>r.x).length,midis:x.recNotes.map(n=>n.midi),re:out.recNotes.length,reMoved:out.recNotes.find(n=>n.midi===59).s+','+out.recNotes.find(n=>n.midi===59).f,gone:!out.recNotes.some(n=>n.midi===64),ev:G.def.events?G.def.events.length:G.base&&G.base.events.length}}""");print('after delete + tempo change:',d2)
  ok=ok and d2['n']==7 and d2['rawx']==1 and d2['re']==7 and d2['reMoved']=='3,4' and d2['gone']
  print('errors',errs);print('ALL OK' if ok and not errs else 'FAIL');b.close()
