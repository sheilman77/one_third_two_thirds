"""Integral check for all continuations of the 57 surviving fifth-code 5 words."""
from collections import Counter
from pathlib import Path
import subprocess

if not __debug__: raise RuntimeError("This verification needs assertions.")

def legal(d):
    a=[0]
    for i,m in enumerate(d):
        a+=[s+(1<<i) for s in a if not m&~s]
    assert a[:2]==[0,1]
    return a[2:]

def upper(d):
    c=[1500,2950,4147,5794]+[1000*i+1794 for i in range(5,len(d)+1)]
    for j in reversed(range(1,len(d))):
        c[j-1]=min(c[j-1],c[j]-666)
        for i,m in enumerate(d[:j]):
            if d[j]>>i&1:
                c[i]=min(c[i],c[j]-1000)
                if m==0:
                    c[i]=min(c[i],(c[j]+1)//2)
                elif m&(m-1)==0:
                    c[i]=min(c[i],(c[j]+c[m.bit_length()-1]+1)//2)
                elif m==3:
                    c[i]=min(c[i],(c[j]+3361)//2)
    return c

def check(d,kind,coeff):
    n=len(d)
    assert 8<=n<=9 and d[:5]==(0,0,1,1,5) and d.count(1)==2
    assert all(0<=v for v in coeff) and 0<sum(coeff)<=2000000
    it=iter(coeff)
    a=[next(it) for _ in d]
    b=[next(it) if not (d[j]>>i)&1 else 0 for j in range(n) for i in range(j)]
    z=-3*sum(c*w for c,w in zip(upper(d),a))-1000*sum(b)
    gates=(2,5,9)
    weights=[3000*v for v in a+b]
    event=0
    if kind:
        assert n==9 and 2 not in d
        if kind==1:
            gates=(3,5,9) if 3 in d else (5,9)
        else:
            assert kind==2
            for j in (8,9):
                w=next(it)
                weights[j-1]+=3000*w
                z-=3*(700*j+3732)*w
                event-=25500*w
            if d[-1]&2==0:
                weights[n+(n-1)*(n-2)//2+1]+=event
    assert not list(it)
    return (n,len(gates),*gates,*d,*weights,event,z)

def read(name):
    return [tuple(map(int,l.split())) for l in Path(name).read_text().splitlines()]

def inspect():
    rows={}
    for n,*data in read('cert.txt'):
        d=tuple(data[:n])
        key=(d,data[n])
        assert key not in rows
        rows[key]=data[n+1:]
    seen=set()
    stack=read('live5.txt')
    assert len(stack)==len(set(stack))==57
    hist=Counter()
    while stack:
        d=stack.pop()
        if (d,0) in rows:
            kinds=[0]
        elif len(d)==8:
            stack.extend(d+(m,) for m in legal(d))
            continue
        else:
            assert len(d)==9
            kinds=[1,2]
        for kind in kinds:
            key=(d,kind)
            seen.add(key)
            hist[len(d),kind]+=1
            yield check(d,kind,rows[key])
    assert seen==set(rows)
    print("Certificates by (length, type)",sorted(hist.items()),flush=True)

def verify():
    records=[' '.join(map(str,row))+'\n' for row in inspect()]
    subprocess.run(['./check'],input=''.join(records),text=True,check=True)

if __name__=="__main__":verify()
