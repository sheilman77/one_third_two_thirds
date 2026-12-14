"""Verify a complete union of twelve subtrees of the opening."""
from collections import Counter
from pathlib import Path
import subprocess

if not __debug__:raise RuntimeError("Assertions are required.")

def ideals(d):
 a=[0]
 for i,m in enumerate(d):a.extend([s+(1<<i) for s in a if not m&~s])
 return a[2:]
def caps(d):
 c=[1500,2800 if d[4]==7 else 2950]+[1000*i+1688 for i in range(3,len(d)+1)]
 for j in reversed(range(1,len(d))):
  c[j-1]=min(c[j-1],c[j]-666)
  for i,m in enumerate(d[:j]):
   if d[j]>>i&1:
    c[i]=min(c[i],c[j]-1000)
    if m==0:c[i]=min(c[i],(c[j]+1)//2)
    elif m&(m-1)==0:c[i]=min(c[i],(c[j]+c[m.bit_length()-1]+1)//2)
    elif m==3:c[i]=min(c[i],(c[j]+(3201 if d[4]==7 else 3361))//2)
 return c

def score(d,z,w):
    n=len(d)
    assert n in (9,10) and d[:4]==(0,0,1,1)
    assert d[4] in (3,7) and d.count(1)==2
    assert all(x>=0 for x in w) and 0<sum(w)<=2000000
    g=(2,5,9)
    mark=2
    c=caps(d)
    M=None
    special=None
    if z==0:
        if d[4]==7 and 2 not in d and 3 not in d:
            M=3200
    elif z in (1,2):
        assert d[4]==7 and 2 not in d and 3 not in d and n==9
        if z==1:
            M=2800
        else:
            M=3200
            g=(3,5,9)
    elif z in (6,7,8):
        if z==6:
            assert d==(0,0,1,1,7,23,15,63,63,255)
            special=10300
        else:
            assert d==(0,0,1,1,7,31,23,63,63,255)
            if z==7:
                special=10175
            else:
                special=10280
                g=(3,5,9)
    else:
        assert d[4]==3 and 5 not in d
        if z==4:
            g=(2,9)
        else:
            assert z==5
            mark=3
            M=c[2]
    it=iter(w)
    a=[next(it) for i in d]
    b=[next(it) if not d[j]>>i&1 else 0 for j in range(n) for i in range(j)]
    constant=-3*sum(h*x for h,x in zip(c,a))-1000*sum(b)
    row=[3000*x for x in a+b]
    event=0
    if M is not None:
        assert M>=2800 and (M>=3200 or n==9)
        for j in range(8,n+1):
            v=next(it)
            row[j-1]+=3000*v
            constant-=3*(700*j+2625+(3*M+9)//10)*v
            event-=3*(8400 if j<=9 else 10200)*v
        if not d[-1]>>(mark-1)&1:
            row[n+(n-1)*(n-2)//2+mark-1]+=event
    if special is not None:
        for j in range(8,11):
            v=next(it)
            row[j-1]+=3000*v
            constant-=3*(special-666*(10-j))*v
            event-=30000*v
    assert not list(it)
    return mark,(n,len(g),*g,*d,*row,event,constant)

def read(name):
    return [tuple(map(int,l.split())) for l in Path(name).read_text().splitlines()]

def check():
    roots=read('roots.txt')
    assert len(roots)==len(set(roots))==12
    assert {d for d in roots if d[4]==3}=={(0,0,1,1,3,7,15,31,r) for r in (39,47,55,63)}
    assert all(len(d)==9 and (d[4]==3 or d[4]==7 and d[5] in (23,31)) for d in roots)
    records={}
    for n,*a in read('cert.txt'):
        key=(tuple(a[:n]),a[n])
        assert key not in records
        records[key]=a[n+1:]
    seen=set()
    hist=Counter()
    while roots:
        d=roots.pop()
        if (d,0) in records: types=(0,)
        elif (d,6) in records: types=(6,)
        elif (d,7) in records: types=(7,8)
        elif len(d)==9 and (d,1) in records: types=(1,2)
        elif (d,4) in records: types=(4,5)
        else:
            assert len(d)==9,("uncovered",d)
            roots.extend(d+(v,) for v in ideals(d))
            continue
        for z in types:
            seen.add((d,z))
            hist[d[4],len(d),z]+=1
            yield score(d,z,records[d,z])
    assert set(records)==seen
    print('Rows by (fifth code, length, type)',sorted(hist.items()),flush=True)

if __name__=="__main__":
    rows=list(check())
    for m in (2,3):
        data=''.join(' '.join(map(str,row))+'\n' for mark,row in rows if mark==m)
        subprocess.run(['./check'+str(m)],input=data,text=True,check=True)
