"""v1.152: My Songs ⤓ export (tab .txt, chords .cho, MIDI .mid, copy). Run: /tmp/withsrv.sh python3 test_export.py  (from tools/lab-tests or anywhere; needs the repo server on 8769)
Checks: the button is on each row, the dialog fits a 390x844 phone, every file button hands a File to the share sheet with sane content,
a song with versions gets one set per version, a song with nothing to export says so, nothing throws."""
import json,sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);errs=[]
  pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8769/index.html');pg.wait_for_timeout(900)
  r=pg.evaluate("""async()=>{const out={};document.querySelector('#intro')&&document.querySelector('#intro').classList.remove('show');
    window.__shared=[];navigator.canShare=()=>true;navigator.share=async o=>{const f=o.files[0];window.__shared.push({name:f.name,type:f.type,size:f.size,text:/text|midi/.test(f.type)?await f.text().catch(()=>''):'',head:[...new Uint8Array(await f.arrayBuffer()).slice(0,4)]});};
    const tab='e|-0---3---|-0---3---|\\nB|-1---0---|-1---0---|\\nG|-0---0---|-0---0---|\\nD|-2---0---|-2---0---|\\nA|-3---2---|-3---2---|\\nE|---------|---------|';
    mySongs.push({id:'m-t',cat:'mine',kind:'tab',title:'Tab Song',bpm:90,bpb:4,src:tab,capo:0});
    mySongs.push({id:'m-c',cat:'mine',kind:'chords',title:'Chord/Song: Test',bpm:100,bpb:4,cb:4,src:'G C D G Em Am D G',capo:0});
    const ev=[{t:0,d:1,notes:[{s:1,f:0,midi:45}]},{t:1,d:1,notes:[{s:2,f:2,midi:52}]},{t:2,d:2,notes:[{s:3,f:2,midi:57}]}];
    mySongs.push({id:'m-v',cat:'mine',kind:'rec',title:'Two Versions',bpm:90,bpb:4,parts:[{label:'Tab only',events:ev},{label:'Lead only',events:ev.slice(0,2)}]});
    mySongs.push({id:'m-e',cat:'mine',kind:'tab',title:'Empty',bpm:90,bpb:4,src:'nothing here',capo:0});
    curCat='mine';renderTabs&&renderTabs();renderList();show('home');await new Promise(r=>setTimeout(r,200));
    out.buttons=[...document.querySelectorAll('[data-exp1]')].map(b=>b.dataset.exp1);
    const fits=()=>{const m=document.querySelector('#msg .box')||document.querySelector('#msg>*');const r=m.getBoundingClientRect();return {l:Math.round(r.left),r:Math.round(r.right),t:Math.round(r.top),b:Math.round(r.bottom),W:innerWidth,H:innerHeight};};
    out.fit={};const bodies={};
    for(const id of ['m-t','m-c','m-v','m-e']){document.querySelector('[data-exp1="'+id+'"]').click();await new Promise(r=>setTimeout(r,100));
      out.fit[id]={box:fits(),btns:[...document.querySelectorAll('#msgBody [data-exp]')].map(x=>x.textContent),title:$('#msgTitle').textContent};
      const mb=$('#msgBody');out.fit[id].scrollOK=mb.scrollHeight>0;
      if(id!=='m-e'){const bs=[...document.querySelectorAll('#msgBody [data-exp]')];for(const x of bs){if(x.textContent.startsWith('Copy'))continue;x.click();await new Promise(r=>setTimeout(r,150));}
        out.fit[id].msg=$('#expMsg').textContent;}
      $('#msgOk').click();}
    out.shared=window.__shared;return out;}""")
  print(json.dumps(r,indent=1,ensure_ascii=False)[:6000]);print('errors',errs)
  pg.evaluate("document.querySelector('[data-exp1=\"m-v\"]').click()");pg.wait_for_timeout(200);pg.screenshot(path='/tmp/export_dialog.png');b.close()
