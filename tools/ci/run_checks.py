#!/usr/bin/env python3
"""Fretline regression gate (v1.159). Runs the fast checks that guard detection and releases; exit 1 if any fail.
Local: python3 tools/ci/run_checks.py   (needs playwright, Chrome at /usr/bin/google-chrome, SAMPLES=<tonejs acoustic guitar mp3 dir>)
CI: .github/workflows/checks.yml runs this on every push to main."""
import json,os,re,subprocess,sys,time
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'));D=R+'/tools/detection-tests'
res=[]
def rec(name,ok,info=''):
    res.append((name,ok,info));print(('PASS ' if ok else 'FAIL ')+name+(' — '+info if info else ''),flush=True)
def run(cmd,**k):return subprocess.run(cmd,capture_output=True,text=True,timeout=300,**k)
def lastjson(out):
    for l in reversed(out.strip().split('\n')):
        if l.startswith('{'):
            try:return json.loads(l[:l.rindex('}')+1])
            except Exception:pass
# 1. syntax of every script
for f in ('index.html','lab/stems.html','sw.js'):
    s=open(R+'/'+f).read();code=max(re.findall(r'<script[^>]*>(.*?)</script>',s,re.S),key=len) if f.endswith('.html') else s
    tmp='/tmp/_chk.js';open(tmp,'w').write(code);r=run(['node','--check',tmp]);rec('syntax '+f,r.returncode==0,r.stderr.strip()[:200])
# 2. release numbers: handoff header = APP_VERSION; sw cache = minor-10 (the long-standing offset)
idx=open(R+'/index.html').read();ver=re.search(r"APP_VERSION\s*=\s*'([\d.]+)'",idx).group(1);minor=int(ver.split('.')[1])
cache=int(re.search(r"fretline-v(\d+)",open(R+'/sw.js').read()).group(1));ho=open(R+'/HANDOFF.md').read(2000)
rec('handoff header names v'+ver,('v'+ver) in ho)
rec('sw cache v%d = APP_VERSION %s minor-10'%(cache,ver),cache==minor-10,'bump both together')
# 3. fretboard sweep (right notes must hit, flat notes must not), strings A D G B e
env={**os.environ,'SAMPLES':os.environ.get('SAMPLES','/tmp/samp/package/')}
for st in range(1,6):
    d=lastjson(run(['python3',D+'/sweep_fretboard.py',R,str(st),'0.5'],env=env).stdout)
    rec('fretboard sweep string %d'%st,bool(d) and d['hits']=='18/18' and not d['early'] and not d['wrongOnTargets'],(d or {}).get('hits','no output'))
    d=lastjson(run(['python3',D+'/sweep_wrong_notes.py',R,str(st),'0.5'],env=env).stdout)
    rec('wrong-note sweep string %d (0 hits)'%st,bool(d) and d['hits']=='0/18',(d or {}).get('hits','no output'))
# 4. strummed chords with dead strings
o=run(['python3',D+'/chords_dead_strings.py',R],env=env).stdout;L=[l for l in o.split('\n') if l.rstrip().endswith('[hit]') or l.rstrip().endswith('[not hit]')]
ok=len(L)>=10 and all(l.rstrip().endswith('[not hit]')==('(dead G)' in l) for l in L)
rec('chords: every chord hits except the one with a dead G string',ok,'%d lines'%len(L))
# 5. export dialog + files (needs the repo served on 8769)
srv=subprocess.Popen(['python3','-m','http.server','8769'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1.5)
try:
    o=run(['python3',D+'/test_export.py']);rec('export dialog',o.returncode==0 and 'errors []' in o.stdout,o.stdout.strip().split('\n')[-1][:120])
    o=run(['python3',D+'/test_lab_worker_sw.py']);rec('Lab worker starts under the service worker (COEP)',o.returncode==0 and 'ALL OK' in o.stdout,o.stdout.strip().split('\n')[-2][:120])
    o=run(['python3',D+'/test_chord_edit.py']);rec('chord editor (change, remove, saved, heard voicing kept)',o.returncode==0 and 'ALL OK' in o.stdout,o.stdout.strip().split('\n')[-1][:120])
    rec('Guitab chords song saves recChordP',open(R+'/lab/stems.html').read().count("recEvT:evs.kept")==1,'wired into the chords song')
    o=run(['python3',D+'/test_chord_resettle.py']);rec('chord editor re-reads neighbours (fix held, saved)',o.returncode==0 and 'ALL OK' in o.stdout,o.stdout.strip().split('\n')[-1][:120])
    o=run(['python3',D+'/test_note_edit.py']);rec('note editor (move, delete, saved, kept through tempo change)',o.returncode==0 and 'ALL OK' in o.stdout,o.stdout.strip().split('\n')[-1][:120])
finally:srv.kill()
bad=[n for n,ok,_ in res if not ok];print('\n%d checks, %d failed'%(len(res),len(bad)));sys.exit(1 if bad else 0)
