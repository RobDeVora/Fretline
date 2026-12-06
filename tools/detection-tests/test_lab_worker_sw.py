"""v1.164: with the service worker in charge the Lab page is cross-origin isolated (COEP require-corp); a module worker started from it
must still START (phone report 6 Dec: "Guitab could not run (worker: could not start)"). Needs the repo served on :8769."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');ctx=b.new_context(service_workers='allow');pg=ctx.new_page()
  pg.goto('http://localhost:8769/index.html');pg.wait_for_timeout(2500)
  pg.goto('http://localhost:8769/lab/stems.html');pg.wait_for_timeout(2500)
  iso=pg.evaluate("self.crossOriginIsolated");ctl=pg.evaluate("!!navigator.serviceWorker.controller")
  r=pg.evaluate("""async()=>new Promise(res=>{const w=new Worker('guitab/worker.js',{type:'module'});w.onerror=e=>res('NOSTART');w.onmessage=e=>res('started: '+e.data.type);
    setTimeout(()=>w.postMessage({audio:new Float32Array(22050),ortBase:'http://localhost:1/',model:new Uint8Array(4),threads:1}),300);setTimeout(()=>res('started (silent)'),5000)})""")
  print('isolated',iso,'sw in charge',ctl,'worker',r);ok=ctl and r!='NOSTART';print('ALL OK' if ok else 'FAIL');b.close()
