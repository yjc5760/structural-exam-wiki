import os,sys,re,glob,shutil,subprocess,hashlib
ROOT=os.path.abspath('.'); SK=os.path.join(ROOT,'skills/struct-diagram/scripts')
BAK=os.path.join(ROOT,'.work/cand1/c2pa_bak'); LOG=os.path.join(ROOT,'.work/cand1/c2pa_rerun.log')
strip=lambda s: re.sub(r'<metadata><c2pa:manifest>.*?</c2pa:manifest></metadata>','',re.sub(r'\s*xmlns:c2pa="[^"]*"','',s),flags=re.S)
out=open(LOG,'a',encoding='utf-8')
def p(*a):
    s=' '.join(str(x) for x in a); print(s); out.write(s+'\n')
for d in sys.argv[1:]:
    pid=os.path.basename(d); fd=os.path.join(d,'figs')
    gen=[g for g in (os.path.join(d,f'gen_{pid}.py'),os.path.join(fd,f'gen_{pid}.py')) if os.path.exists(g)]
    if not gen: p(pid,'NO GEN'); continue
    bk=os.path.join(BAK,pid); os.makedirs(bk,exist_ok=True)
    before={f:open(f,'rb').read() for f in glob.glob(fd+'/*.svg')+glob.glob(fd+'/*.png')}
    for f,b in before.items():
        if not os.path.exists(os.path.join(bk,os.path.basename(f))): open(os.path.join(bk,os.path.basename(f)),'wb').write(b)
    env=dict(os.environ,STRUCTDRAW_DIR=SK)
    r=subprocess.run([sys.executable,os.path.relpath(gen[0],d)],cwd=d,env=env,capture_output=True,text=True)
    if r.returncode: p(pid,'GEN FAIL',r.stderr.strip().splitlines()[-1:] ); continue
    r2=subprocess.run([sys.executable,os.path.join(SK,'render.py'),'figs'],cwd=d,capture_output=True,text=True)
    rend=[l for l in r2.stdout.splitlines() if '需要修正' in l]
    after=glob.glob(fd+'/*.svg')+glob.glob(fd+'/*.png')
    new=[os.path.basename(f) for f in after if f not in before]
    res=[]
    for f in sorted(glob.glob(fd+'/*.svg')):
        o=before.get(f); n=open(f,encoding='utf-8').read()
        if o is None: res.append(os.path.basename(f)+':NEW'); continue
        o=o.decode('utf-8'); had='c2pa' in o
        same=strip(o)==n
        res.append(f"{os.path.basename(f).replace(pid+'-','')}:{'c2pa→' if had else ''}{'same' if same else 'DIFF'}")
    c2=[os.path.basename(f) for f in after if b'c2pa' in open(f,'rb').read()]
    nested=os.path.isdir(os.path.join(fd,'figs'))
    p(pid,'gen',os.path.relpath(gen[0],d),'|',' '.join(res),'| render:',rend[-1] if rend else r2.stdout[-80:].strip(),'| still c2pa:',c2,'| new:',new,'| nested:',nested)
