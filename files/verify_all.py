"""Launch all proof components. A failed child fails the whole check."""
from pathlib import Path
import concurrent.futures as cf
import os, subprocess, tempfile, time

if not __debug__: raise RuntimeError("Enable Python assertions")
os.chdir(Path(__file__).resolve().parent)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ.pop('PYTHONOPTIMIZE',None)
cxx=os.environ.get("CXX","g++")
jobs=int(os.environ.get('JOBS','4'))
if not 1<=jobs<=64: raise ValueError("Use JOBS between 1 and 64")
start=time.monotonic()
def execute(cmd,data=None,capture=True):
    return subprocess.run(cmd,input=data,stdout=subprocess.PIPE if capture else None,
                         check=True).stdout
def build(cpp,path):
    execute([cxx,'-std=c++17','-O3',cpp,'-o',str(path)])
def runscript(name):
    path=Path(name)
    return execute(['bash',str(path)])
def special(path):
    exe=path/'event'
    build('insert/event.cpp',exe)
    data=execute(['python3','early/check.py'])
    assert len(data.splitlines())==275
    return execute([exe],data)
def totals(a):
    rows=[]
    for l in a:
        ident,*ns=l.split()
        assert ident==b'Verified' and len(ns)==4
        rows.append(list(map(int,ns)))
    return [sum(c) if i<3 else max(c) for i,c in enumerate(zip(*rows))]
def verify():
    assert Path('opening/live5.txt').read_bytes()==Path('five/live5.txt').read_bytes()
    # The four fifth-code-three handoffs are fixed explicitly in both checkers.
    r={tuple(map(int,t.split())) for t in Path('twelve/roots.txt').read_text().splitlines()}
    assert {d for d in r if d[4]==3}=={(0,0,1,1,3,7,15,31,i) for i in (39,47,55,63)}
    print('Checking the final tree and all score specifications.',flush=True)
    data=execute(['python3','seven/check.py']).splitlines(True)
    assert len(data)==3641
    # Each row is independent. Keep eleven-label work near the front.
    data.sort(key=lambda l:-int(l.split()[0]))
    with tempfile.TemporaryDirectory() as td,cf.ThreadPoolExecutor(jobs) as pool:
        path=Path(td)
        todo={pool.submit(runscript,s):s for s in (
            'inputs.sh','opening/replay.sh','bzero/run.sh',
            'five/verify.sh','twelve/verify.sh')}
        todo[pool.submit(special,path)]='early/check.py + insert/event.cpp'
        exe=path/'pivot'
        build('seven/pivot.cpp',exe)
        bins=min(len(data),max(1,jobs*8))
        for j in range(bins):
            todo[pool.submit(execute,[exe],b''.join(data[j::bins]))]=None
        outs=[]
        for job in cf.as_completed(todo):
            name=todo[job]
            result=job.result()
            if name is None:
                outs.append(result)
                if len(outs)%8==0 or len(outs)==bins:
                    print('Seven tree batches checked',len(outs),'of',bins,flush=True)
            else:
                print('\n----',name,'----\n'+result.decode(),flush=True)
        assert len(outs)==bins
        print('Final tree rows',len(data),'verified totals',*totals(outs),flush=True)
    print('All finite verification stages passed.',round(time.monotonic()-start,1),'seconds',flush=True)
if __name__=='__main__':verify()
