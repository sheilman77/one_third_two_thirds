"""Rows for the delayed-element branch d5=d6=7."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PARENTS=tuple(tuple(map(int,line.split())) for line in (ROOT/'parents').read_text().splitlines())
SPECIAL=((31,23,127,127),(31,31,95,127),(31,31,127,95),
         (31,31,127,127),(31,127,95,255),(31,127,127,255))

def ideals(d):
    a=[0]
    for j,t in enumerate(d):
        a.extend([s+(1<<j) for s in a if not t&~s])
    return a[2:]

def caps(d):
    c=[1500,2750]+[i*1000+1694 for i in range(3,len(d)+1)]
    for j in range(len(d)-1,0,-1):
        c[j-1]=min(c[j-1],c[j]-666)
        for i,m in enumerate(d[:j]):
            if d[j]>>i&1:
                c[i]=min(c[i],c[j]-1000)
                if m in (0,1,2,3):
                    M=(0,c[0],c[1],3150)[m]
                    c[i]=min(c[i],(c[j]+M+1)//2)
    return c

def form(d,kind):
    n=len(d)
    size=n*(n+1)//2+2
    rows=[]
    for i,m in enumerate(caps(d)):
        a=[0]*size
        a[i]=3000
        a[-1]=-3*m
        rows.append(a)
    for j,s in enumerate(d):
        for i in range(j):
            if not (s>>i&1):
                a=[0]*size
                a[n+j*(j-1)//2+i]=3000
                a[-1]=-1000
                rows.append(a)
    if kind==0:
        return rows
    assert 2 not in d and 3 not in d and kind in [1,2,3]
    if kind==2:assert d[6:] in SPECIAL
    if kind==3:
        assert n==9 and (d[6]&8 or d[7]&8) and all(s&2 for s in d[4:])
    for i in range(7,n):
        a=rows[i].copy()
        a[-1]=-3*(9270+700*(i-7))
        a[-2]=-25500 if i<9 else -28500
        if kind==3:
            a[-1]=-3*(9680-666*(8-i))
            a[-2]=-18000
        if kind==2:
            a[-1]=-3*(10300-666*(9-i))
            a[-2]=-30000
        if not (d[-1]&2):
            a[n+(n-1)*(n-2)//2+1]=a[-2]
        rows.append(a)
    return rows
