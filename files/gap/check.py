"""Check all code words and reconstruct the rows for the one-child case.
Run in this directory. Standard output feeds the seven/pivot.cpp checker.
"""
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import sys

if not __debug__:
    raise RuntimeError('Use Python with assertions enabled.')

def race():
    # The common expected run s belongs to [0.015,1]. Enclose it in
    # [d/10000, (d+1)/10000]. All bounds here use exact rational arithmetic.
    low=F(1)
    for d in range(150,10001):
        B=F(d,10000+d)
        A=min(1-B,F(d+1,10000))
        k0=1//A
        def bound(k):
            return (1-A/B)*(1-(1-B)**k)+A*k*(1-B)**(k-1)
        low=min(low,max(bound(k) for k in (k0-1,k0,k0+1) if k>=1))
    assert low>F(35,100)
    print('Singleton comparison passed on 9851 intervals.',file=sys.stderr)

def choices(d):
    # List all eligible predecessor ideals directly.
    for x in range(3,1<<len(d)):
        if all(not ((x>>j)&1) or x&m==m for j,m in enumerate(d)):
            yield x

def caps(d):
    c=[1334,2334,3334]+[j*1000+1688 for j in range(4,len(d)+1)]
    M={0:0,1:1334,3:2667,5:3334,7:4000}
    for j in reversed(range(1,len(d))):
        c[j-1]=min(c[j-1],c[j]-666)
        for i in range(j):
            if d[j]>>i&1:
                c[i]=min(c[i],c[j]-1000)
                if d[i] in M:
                    c[i]=min(c[i],(c[j]+M[d[i]]+1)//2)
    return c

def score(d,q,a):
    n=len(d)
    assert n in range(6,11) and q in (0,3,5)
    assert min(a)>=0 and 0<sum(a)<=2000000
    it=iter(a)
    z=[0]*(n*(n+1)//2+2)
    for i,C in enumerate(caps(d)):
        w=next(it)
        z[i]+=3000*w
        z[-1]-=3*C*w
    def inv(j,i):
        return n+j*(j-1)//2+i
    for j in range(n):
        for i in range(j):
            if not d[j]>>i&1:
                w=next(it)
                z[inv(j,i)]+=3000*w
                z[-1]-=1000*w
    # Reverse signs on the two comparisons attaining equality in the limit.
    for j,i in ((1,0),(2,1)):
        w=next(it)
        z[inv(j,i)]-=3000*w
        z[-1]+=1000*w
    if q:
        assert n in (9,10)
        # If q has already occurred, its sole named representative
        # follows an opposite representative. There must be another q.
        assert q not in d or (d.count(q)==1 and 8-q in d and d.index(8-q)<d.index(q))
        C=3426 if q==3 else 3626
        S=10500 if n==9 else 11000
        for i in range(7,n+1):
            w=next(it)
            z[i-1]+=3000*w
            z[-1]-=3*(700*i+C)*w
            z[-2]-=3*S*w
            for j in range(n-1):
                if q>>j&1 and not d[-1]>>j&1:
                    z[inv(n-1,j)]-=3*S*w
    assert not list(it) and max(map(abs,z))<2**63
    return n,2,q or 2,3,5,*d,*z

def main():
    race()
    records={}
    for line in Path('certificates.txt').read_text().splitlines():
        n,q,*r=map(int,line.split())
        d=tuple(r[:n])
        assert d not in records
        records[d]=(q,r[n:])
    assert len(records)==4453
    tail={tuple(map(int,x.split())) for x in Path('special/roots.txt').read_text().splitlines()}
    assert len(tail)==51
    stack=[(0,0,1)]
    stats=Counter()
    while stack:
        d=stack.pop()
        n=len(d)
        if d in tail:
            tail.remove(d)
            stats[n,'special']+=1
        elif d in records:
            q,w=records.pop(d)
            print(*score(d,q,w))
            stats[n,'type '+str(q)]+=1
        else:
            assert n<10,('Uncovered',d)
            stats[n,'extend']+=1
            stack.extend(d+(m,) for m in choices(d))
    assert not records and not tail
    for k in sorted(stats):print(k,stats[k],file=sys.stderr)
if __name__=='__main__':main()
