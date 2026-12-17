"""Replay locked offline teaching cases only. No user data."""
from pathlib import Path
import sys, hashlib, shutil, os, subprocess, tempfile, re, json, zipfile
base=Path(__file__).resolve().parent
out=base/'runs'
out.mkdir(exist_ok=True)
dst=Path(tempfile.mkdtemp(prefix='replay-',dir=out))
print(dst,flush=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(cmd,log):
 r=subprocess.run(cmd,cwd=root,input='\n',capture_output=True,text=True,encoding='utf8',env={**os.environ,'HOME':str(tmp),'USERPROFILE':str(tmp),'PYTHONUTF8':'1','OPENBLAS_NUM_THREADS':'1'})
 s=r.stdout+r.stderr
 (dst/(log+'.log')).write_text(s,encoding='utf8')
 if r.returncode:raise RuntimeError(s[-1300:])
 return s
def put(p,name):
 q=dst/name
 shutil.copyfile(p,q)
 return q
with tempfile.TemporaryDirectory() as td:
 tmp=Path(td)
 py=sys.executable
 for n,line in enumerate((base/'SHA256SUMS').read_text().splitlines(),1):
  h,path=line.split();p=base/path;k=f'{n:02}'
  if sha(p)!=h or 'Skill'+k+'-' not in path:raise ValueError(path)
  sub=tmp/k
  zipfile.ZipFile(p).extractall(sub)
  root=next(sub.iterdir())
  if n<5:
   log=run([py,'-m','unittest','-v'],k+'-tests')
   print(k,re.search('Ran [0-9]+ tests',log)[0],flush=True)
   if n==1:
    run([py,'cohort-scope/scripts/scope.py','examples/fiber.json'],'01-demo')
    r=next(tmp.glob('CohortFDE-Scope-RC2/*/R001'))
    scope=put(r/'input.json','01.json');put(r/'draft.md','01-draft.md')
    if json.loads(scope.read_bytes())!=json.loads((root/'examples/fiber.json').read_bytes()):raise ValueError('scope')
   else:
    shutil.copyfile(scope,root/'examples/scope.json')
    if n==3:shutil.copyfile(dst/'dictionary.csv',root/'examples/fiber.csv')
    report=run([py,'demo.py'],k+'-demo').splitlines()[0].split()[1]
    subdir=(root/report).parent
    put(root/report,k+'-report.md')
    if n==2:
     for f,t in [('manifest.json','02.json'),('issues.csv','02Q.csv'),('dictionary.csv','dictionary.csv')]:put(subdir/f,t)
    if n==3:
     put(subdir/'results.json','03.json');run([py,'verify_rr.py'],'03-simulation')
    if n==4:put(subdir/'audit.json','04.json')
  else:
   fresh={5:['Fiber.txt'],6:['Rounds.json','Rounds.txt'],9:['simulated.csv','cox.json','logit.json']} .get(n,[])
   for f in fresh:(root/'examples'/f).unlink()
   log=run(['node','verify.cjs'],k+'-tests')
   print(k,len(log.splitlines()),'lines',flush=True)
   if n==5:put(root/'examples/Fiber.txt','05.txt')
   if n==6:put(root/'examples/Rounds.json','06.json');put(root/'examples/Rounds.txt','06.txt')
   if n>=7:shutil.copy(next(root.glob('Skill*.html')),tmp/(k+'.html'))
   if n==9:
    for f in ['crosscheck','independent']:run([py,f+'.py'],'09-'+f)
    for f in fresh:put(root/'examples'/f,'sim-'+f)
 if n!=10:raise ValueError('incomplete')
 run(['node',str(base/'bridge.cjs'),str(tmp),str(dst)],'handoff')
 (dst/'hashes.txt').write_text(''.join(sha(f)+'  '+f.name+'\n' for f in sorted(dst.iterdir())),encoding='utf8')
 print('PASS - draft only')
