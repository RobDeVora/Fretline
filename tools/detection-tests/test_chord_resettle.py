"""v1.165: after one chord fix the neighbours are re-read from the saved chord-model probabilities; the fix holds and is saved."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(service_workers='block',viewport={'width':390,'height':780});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8769/index.html');pg.wait_for_timeout(1500)
  r=pg.evaluate("""async()=>{const m=await import('./lab/guitab/chords.js');const names=['G','D','Em','C'];const cl=names.map(m.classOf);
    const b=[0,2,4,6,8],top=cl.map((k,i)=>[k,9000,(k+1)%100,500]);top[1]=[cl[1],5000,m.classOf('Bm'),4500]; /* D is ambiguous with Bm */
    const ev=names.map((n,i)=>strumEvent(n,i*4,4,'D'));
    const d={id:'tresettle',cat:'mine',kind:'rec',title:'Resettle test',events:ev,recEvT:[0,2,4,6],bpm:120,capo:0,recOffset:0,builtTuning:'std',recChordP:{b,top}};
    mySongs.push(d);store.set('songs',mySongs);openSong(d);
    chApply(2,'Am7');await new Promise(r=>setTimeout(r,1500));
    const x=mySongs.find(s=>s.id==='tresettle');
    const d2={...JSON.parse(JSON.stringify(d)),id:'tresettle2',recEvT:[-1,0,2,4,6]};d2.events=names.map((n,i)=>strumEvent(n,i*4,4,'D')); /* songs from before v1.167 kept the time of a step dropped before bar 1 */
    mySongs.push(d2);store.set('songs',mySongs);openSong(d2);chApply(2,'Am7');await new Promise(r=>setTimeout(r,1500));const y=mySongs.find(s=>s.id==='tresettle2');
    const cf=await (async()=>{G.def=mySongs.find(s=>s.id==='tresettle');return await chConfs();})();
    return {cf:cf&&cf.map(x=>x==null?null:Math.round(x*100)/100),old:y.events.map(e=>e.label),labels:x.events.map(e=>e.label),fixes:(x.recFixes||[]).length,saved:store.get('songs',[]).find(s=>s.id==='tresettle').events[2].label,cls:cl}}""")
  print(r);ok=r['cf'] is not None and r['cf'][2]==1 and r['cf'][0]>0.85 and r['labels'][2]=='Am7' and r['fixes']==1 and r['saved']=='Am7' and r['labels'][0]=='G' and r['labels'][3]=='C' and r['old']==['G','D','Am7','C']
  print('errors',errs);print('ALL OK' if ok and not errs else 'FAIL');b.close()
