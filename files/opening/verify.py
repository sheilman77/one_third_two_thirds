"""Check initial-label alternatives under the stated rank and late-child bounds."""
from collections import Counter
from pathlib import Path
import subprocess, sys

if not __debug__:raise RuntimeError("Run with assertions enabled.")

def choices(d):
    a=[0]
    for j,m in enumerate(d):
        a+=[z+(1<<j) for z in a if m&~z==0]
    return a[1:]

special={(7,7,15,63,63,127),(7,15,15,31,31,127),
         (7,15,31,31,63,63),(7,15,31,63,63,127)}
def check(d,z,coeff):
    n=len(d)
    assert 5<=n<=9 or n==4
    caps=[1500]+[1000*i+1800 for i in range(2,n+1)]
    eta=s=0
    if z==1:
        assert n==8 and d[3]==5 and 1 not in d[4:] and 2 not in d
        caps[7]=8650
    elif z==7:
        assert n==7 and d[3] in (3,7) and 1 not in d[4:]
        caps[6]=7910 if 2 not in d else 8650
        eta=21
    elif z in (2,3,4,5,6):
        assert n in (8,9) and d[3] in (3,7) and 1 not in d[4:8]
        caps[7]=8560 if 2 not in d[:8] else 9300
        if z in (2,6):
            assert n==8
            eta=18 if z==2 else 21
            if z==6:caps[6]=7910 if 2 not in d else 8634
        elif z==3:
            assert n==9 and d[8]==1
        else:
            assert n==9 and d[8]!=1
            eta=21
            if 2 not in d:caps[8]=9260
            if z==5:
                assert d[3:] in special
                caps[8]=8630
                s=14
    else:assert z==0
    assert all(0<=x<=2000000 for x in coeff) and sum(coeff)<=2000000
    it=iter(coeff)
    a=[next(it) for _ in d]
    b=[next(it) if not (d[j]>>i)&1 else 0 for j in range(n) for i in range(j)]
    e=next(it) if eta else 0
    assert list(it)==[]
    const=-3*sum(c*x for c,x in zip(caps,a))-1000*sum(b)+3*eta*e
    return (n,*d,*(3000*v for v in a+b),-3000*(s*a[-1]+e),const)

def inspect(k,rows):
    stack=[(0,0,1,k)] if k!=1 else [(0,0,1,1,m) for m in (1,9,11,13,15)]
    hist=Counter()
    seen=set()
    while stack:
        d=stack.pop()
        if d in rows:
            z,c=rows[d]
            seen.add(d)
            hist[len(d),z]+=1
            yield check(d,z,c)
            if z==7:stack.append(d+(1,))
        else:
            assert len(d)<9,("unmatched",d)
            stack.extend(d+(m,) for m in choices(d))
    assert seen==set(rows)
    print("D4 =",k,"counts (length, type)",sorted(hist.items()),flush=True)

if __name__=="__main__":
    cases=[1,2,3,5,7] if len(sys.argv)<2 else list(map(int,sys.argv[1:]))
    for k in cases:
        records={}
        for line in Path('new%d.txt'%k).read_text().splitlines():
            n,*data=map(int,line.split())
            d=tuple(data[:n])
            assert d not in records
            records[d]=(data[n],data[n+1:])
        rows=[' '.join(map(str,row))+'\n' for row in inspect(k,records)]
        subprocess.run(['./check'],input=''.join(rows),text=True,check=True)
