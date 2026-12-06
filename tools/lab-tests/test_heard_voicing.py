"""v1.163: how often the fingering Guitab heard can stand in for the textbook chord shape, and what it looks like."""
import json,sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(service_workers='block');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto('http://localhost:8769/lab/stems.html');pg.wait_for_timeout(1200)
  for tag in sys.argv[1:] or ['oos','scom','hc','stair','tyskfull60','lty']:
    g=json.load(open('/tmp/gt/gt_%s.json'%tag));notes=[{'midi':n['pitch'],'t':n['onset'],'d':n['offset']-n['onset'],'a':n['score'],'s':6-n['string'],'f':n['fret']} for n in g['noteList']]
    r=pg.evaluate("""async([notes,chords])=>{const core=await loadCore();let ok=0,tot=0,ex=[];
      for(const [a,b,nm] of chords){let e;try{e=core.strumEvent(nm,0,1,'D')}catch(x){continue}if(!e)continue;tot++;const std=JSON.stringify(e.shape);
        if(heardVoicing(core,e,nm,notes,a,b)){ok++;if(ex.length<5)ex.push(nm+' std '+std+' heard '+JSON.stringify(e.shape));}}
      return {ok,tot,ex}}""",[notes,g['chordList']])
    print(tag,'heard voicing used for %d of %d chords'%(r['ok'],r['tot']));[print('   ',x) for x in r['ex'][:3]]
  print('errors',errs,'ALL OK' if not errs else 'FAIL');b.close()
