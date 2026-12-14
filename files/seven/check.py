"""Verify every transition in the two-child, positive-b, fifth-code-seven case.
Run in the seven directory or by path.  Standard output feeds pivot.cpp."""
from collections import Counter
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit("Python assertions are needed")
here=Path(__file__).resolve().parent
root=here.parent

def choices(d):
    a=[0]
    for j,m in enumerate(d):
        a += [x+(1<<j) for x in a if not (m&~x)]
    assert a[:2]==[0,1]
    return a[2:]  # no more minima and no more code 1

def gates(d,U):
    # Minimal eligible ideals, having ruled out all later codes contained in U
    gs=[]
    for m in choices(d):
        if m&~U and not any(k&~m==0 for k in gs):
            gs.append(m)
    return gs

def caps(d,D):
    n=len(d)
    c=[1500,2750 if d[5]==7 else 2800]+[1000*j+D for j in range(3,n+1)]
    for j in range(n-1,0,-1):
        c[j-1]=min(c[j-1],c[j]-666)
        for i,m in enumerate(d[:j]):
            if not (d[j]>>i&1):continue
            c[i]=min(c[i],c[j]-1000)
            if m==0:R=0
            elif (m&(m-1))==0:R=c[m.bit_length()-1]
            elif m==3:R=3200
            else:continue
            c[i]=min(c[i],(c[j]+R+1)//2)
    return c

def score(d,kind,U,q,w):
    n=len(d)
    assert kind in ('a','b','d','p','s')
    assert 8<=n<=11 and d[:5]==(0,0,1,1,7) and d.count(1)==2
    assert all(d[i] in choices(d[:i]) for i in range(5,n))
    if kind not in ('p','s'):assert U==q==0
    assert min(w)>=0 and 0<sum(w)<=2000000
    c=caps(d,1794 if kind=='a' else 1688)
    coeff=[0]*(n*(n+1)//2+2)
    it=iter(w)
    for i,C in enumerate(c):
        t=next(it)
        coeff[i]+=3000*t
        coeff[-1]-=3*C*t
    for j in range(n):
        for i in range(j):
            if d[j]>>i&1:continue
            t=next(it)
            coeff[n+j*(j-1)//2+i]+=3000*t
            coeff[-1]-=1000*t
    if kind=='a' and n==9 and not ({2,3}&set(d)):
        for i in range(7,n):
            t=next(it)
            C,S=(9270+700*(i-7),8500) if d[5]==7 else (3685+700*(i+1),11200)
            coeff[i]+=3000*t
            coeff[-1]-=3*C*t
            coeff[-2]-=3*S*t
            if not d[-1]&2:
                coeff[n+(n-1)*(n-2)//2+1]-=3*S*t
    if kind=='d':
        # Only available on the outgoing edges indicated in walk()
        assert n==10 and d[6]==31 and d[9]&31==31 and d[9]&64
        for i in range(7,n):
            t=next(it)
            coeff[i]+=3000*t
            coeff[6]-=807*t
            coeff[-1]-=3*(8991-666*(9-i))*t
    if kind=='s':
        if n==10 and (U,q)==(0,7):
            assert (U,q)==(0,7) and not q&~d[-1]
            for i in range(7,n):
                t=next(it)
                coeff[i]+=3000*t
                coeff[-1]-=3*(2325+700*(i+1))*t
                coeff[-2]-=33000*t
                coeff[4]-=900*t
        else:
            assert n in (10,11) and (U,q)==(7,0) and (n==10 or d[-1]&~7)
    if kind=='p':
        assert n==11 and (U,q) in [(0,3),(3,7),(0,7),(7,23),(23,0)]
        assert not q&~d[-1]
        if q:
            C,S={3:(3685,12000),7:(2325,17000),23:(2625,15000)}[q]
            for i in range(7,n):
                t=next(it)
                coeff[i]+=3000*t
                coeff[-1]-=3*(C+700*(i+1))*t
                coeff[-2]-=3*S*t
                if q!=3:coeff[4]-=900*t
    assert not list(it)
    gs=gates(d,U)
    assert gs
    return n,len(gs),q or 2,*gs,*d,*coeff

def readrows(path):
    for line in Path(path).read_text().splitlines():
        kind,*a=line.split()
        n,U,q,*r=map(int,a)
        yield tuple(r[:n]),kind,U,q,r[n:]

def ordinary(f):
    result=set()
    for line in (root/'insert'/f).read_text().splitlines():
        n,*a=map(int,line.split())
        d=tuple(a[:n])
        assert d not in result and n=={'out7':7,'out8':8,'rough9':9}[f]
        result.add(d)
    return result

def check():
    unmarked=ordinary('out7')|ordinary('out8')|ordinary('rough9')
    listed={}
    for d,kind,U,q,w in readrows(here/'rows.txt'):
        key=(d,kind,U,q)
        assert key not in listed
        listed[key]=score(d,kind,U,q,w)
    eight={tuple(map(int,x.split(','))) for x in (root/'insert'/'left8').read_text().splitlines()}
    assert len(eight)==205
    late={tuple(map(int,x.split())) for x in (root/'early'/'parents').read_text().splitlines()}
    tail={tuple(map(int,x.split())) for x in (root/'twelve'/'roots.txt').read_text().splitlines() if x.split()[4]=='7'}
    assert len(late)==35 and len(tail)==8
    h=Counter()
    def take(d,k,U=0,q=0):
        row=listed.pop((d,k,U,q))
        print(*row)
        h[len(d),k]+=1
    def walk(d):
        n=len(d)
        if n==8 and d not in unmarked:eight.remove(d)
        if d in unmarked:
            h[n,'initial']+=1
            return
        if n==9:
            if d in late:
                late.remove(d);h[n,'early']+=1;return
            if d in tail:
                tail.remove(d);h[n,'twelve']+=1;return
        for k in ['a','b']:
            if (d,k,0,0) in listed:
                take(d,k);return
        if n==10 and (d,'s',0,7) in listed:
            take(d,'s',0,7)
            if (d,'s',7,0) in listed:
                take(d,'s',7,0)
                return
            for m in choices(d):
                if m&~7:take(d+(m,),'s',7,0)
            return
        if n==11:
            if (d,'p',0,3) in listed:
                take(d,'p',0,3);take(d,'p',3,7)
            else:take(d,'p',0,7)
            take(d,'p',7,23);take(d,'p',23,0)
            h[n,'split']+=1
            return
        dyn=(d,'d',0,0) in listed
        if dyn:take(d,'d')
        h[n,'extended']+=1
        for m in choices(d):
            if dyn and not m&~31:
                h[n+1,'shortened']+=1
            else:walk(d+(m,))
    walk((0,0,1,1,7))
    assert not (eight or late or tail or listed)
    for a,b in sorted(h.items()):print(a,b,file=sys.stderr)
    print("All fifth-code-seven branches covered.",file=sys.stderr)

if __name__=='__main__':
    check()

