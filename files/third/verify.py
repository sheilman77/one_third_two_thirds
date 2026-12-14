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

def check(d,eta,coeff):
    n=len(d)
    assert 6<=n<=9 and d[:5]==(0,0,1,1,7) and eta in (0,21)

    caps=[1500,3325,4150,5800]+[1000*i+1800 for i in range(5,n+1)]
    if eta:
        assert n>=7 and 1 not in d[4:]
        caps[6] = 8050 if 2 not in d[:7] else 8440
        if n>=8: caps[7] = 8690 if 2 not in d[:8] else 9140
        if n>=9: caps[8]=9330 if 2 not in d[:9] else 10000
    for j in reversed(range(1,n)):
      caps[j-1]=min(caps[j-1],caps[j]-666)
      for i in range(j):
        if d[j]>>i&1:
          caps[i]=min(caps[i],caps[j]-1000)
          if d[i]==0:caps[i]=min(caps[i],(caps[j]+1)//2)
          elif d[i]==1:caps[i]=min(caps[i],(caps[j]+caps[0]+1)//2)
          elif d[i]==2:caps[i]=min(caps[i],(caps[j]+caps[1]+1)//2)
    assert all(0<=x<=2000000 for x in coeff) and sum(coeff)<=2000000
    it=iter(coeff)
    a=[next(it) for _ in d]
    b=[next(it) if not (d[j]>>i)&1 else 0 for j in range(n) for i in range(j)]
    e=next(it) if eta else 0
    assert list(it)==[]
    const=-3*sum(c*x for c,x in zip(caps,a))-1000*sum(b)+3*eta*e
    return (n,0,*d,*(3000*v for v in a+b),-3000*e,const)

def inspect(rows):
    stack=[(0,0,1,1,7)]
    hist=Counter()
    seen=set()
    while stack:
        d=stack.pop()
        if d in rows:
            eta,c=rows[d]
            seen.add(d)
            hist[len(d),eta]+=1
            yield check(d,eta,c)
            if eta and len(d)==7:stack.append(d+(1,))
        else:
            assert len(d)<9,("unmatched",d)
            stack.extend(d+(m,) for m in choices(d))
    assert seen==set(rows)
    print("D_5=7, counts (length, eta)",sorted(hist.items()),flush=True)

if __name__=="__main__":
    records={}
    for line in Path('cert.txt').read_text().splitlines():
        n,*data=map(int,line.split())
        d=tuple(data[:n])
        assert d not in records
        records[d]=(data[n],data[n+1:])
    rows=[' '.join(map(str,row))+'\n' for row in inspect(records)]
    subprocess.run(['./check'],input=''.join(rows),text=True,check=True)
