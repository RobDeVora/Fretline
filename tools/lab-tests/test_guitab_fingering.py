"""v1.160: Guitab's string/fret survive quantise -> eventsFromNotes (before: dropped, assignStrings re-chose). Uses /tmp/gt/gt_<tag>.json (guitab_run.py)."""
import json,sys
from playwright.sync_api import sync_playwright
OPEN={1:64,2:59,3:55,4:50,5:45,6:40}
ok=True
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(service_workers='block');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto('http://localhost:8769/lab/stems.html');pg.wait_for_timeout(1200)
  for tag in sys.argv[1:] or ['hc','oos']:
    g=[n for n in json.load(open('/tmp/gt/gt_%s.json'%tag))['noteList'] if n['onset']<60]
    notes=[{'midi':n['pitch'],'t':n['onset'],'d':max(.05,n['offset']-n['onset']),'a':.7,'s':6-n['string'],'f':n['fret']} for n in g]
    r=pg.evaluate("""async(notes)=>{const core=await loadCore();const res={};
      for(const keep of [true,false]){const ns=notes.map(n=>keep?n:{midi:n.midi,t:n.t,d:n.d,a:n.a});const q=quantise(ns,100,0);
        const ev=core.eventsFromNotes(q.recNotes,{bpb:4,shift:0});let tot=0,same=0;
        const want=new Map(notes.map(n=>[n.midi+'@'+n.s+'/'+n.f,1]));
        for(const e of ev)for(const n of e.notes){tot++;if(want.has(n.midi+'@'+n.s+'/'+n.f))same++;}
        res[keep?'kept':'dropped']={tot,same};}
      return res}""",notes)
    k,d=r['kept'],r['dropped'];print(tag,'Guitab fingering used: with s/f %d/%d (%.0f%%), without %d/%d (%.0f%%)'%(k['same'],k['tot'],100*k['same']/k['tot'],d['same'],d['tot'],100*d['same']/d['tot']))
    ok&=k['same']/k['tot']>d['same']/d['tot']
  print('errors',errs);print('ALL OK' if ok and not errs else 'FAIL');b.close()
