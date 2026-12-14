"""Reconstruct the one-child tree and verify every resulting polynomial."""
import concurrent.futures as cf
import subprocess,os,sys,tempfile,time
from pathlib import Path
if not __debug__: raise RuntimeError('Enable Python assertions')
os.environ.pop('PYTHONOPTIMIZE',None)
os.chdir(Path(__file__).resolve().parent)
jobs=int(os.environ.get('JOBS',4))
assert 1<=jobs<=64
def tests(folder):
    return subprocess.check_output([sys.executable,'-B','check.py'],cwd=folder).splitlines(True)
def main():
    t0=time.monotonic()
    rows=tests('.')
    extra=tests('special')
    assert len(rows)==4453 and len(extra)==102
    with tempfile.TemporaryDirectory() as t,cf.ThreadPoolExecutor(jobs) as pool:
        exe=str(Path(t)/'verify')
        subprocess.run([os.environ.get('CXX','g++'),'-std=c++17','-O3',
            '-fsanitize=signed-integer-overflow','-fno-sanitize-recover=all',
            '../seven/pivot.cpp','-o',exe],check=True)
        def check(xs):
            s=subprocess.check_output([exe],input=b''.join(xs)).split()
            assert len(s)==5 and s[0]==b'Verified'
            return list(map(int,s[1:]))
        totals=[]
        for label,rr in [('Main tree',rows),('Final 51 prefixes',extra)]:
            count=min(8*jobs,len(rr))
            out=list(pool.map(check,[rr[i::count] for i in range(count)]))
            v=[sum(a) if i<3 else max(a) for i,a in enumerate(zip(*out))]
            print(label,len(rr),'rows, totals',*v,flush=True)
            totals.append(v)
        print('One-child verification passed.',round(time.monotonic()-t0,1),'seconds')
if __name__=='__main__':main()
