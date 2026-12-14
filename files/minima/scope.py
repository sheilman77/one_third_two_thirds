"""Generate the finite alternatives and the allowed integer scores.
The mask at each position lists all strict predecessors in the selected ideal.
"""
from fractions import Fraction as F
from math import ceil

def children(D):
    """Adjoin any point having a nonempty predecessor ideal."""
    for d in range(1,1<<len(D)):
        if all(not ((d>>i)&1) or not (D[i]&~d) for i in range(len(D))):
            yield D+(d,)

def starts():
    for b in [2,3]:yield 2,2,(0,0,b)
    for t in [2,3]:
        for m in range(3,9):
            D=(0,1) if t==2 else (0,0,0 if m==3 else 1)
            yield t,m,D

def options(t,m,D):
    """Return (mode, local masks, absolute labels) or None at a stage with no test."""
    k=len(D)
    if m<=6:
        if k>=m:return ('full',D,tuple(range(1,k+1)))
    elif m==7:
        # A dummy bottom, followed by the first k actual labels.
        return ('dummy',(0,)+tuple(1+2*d for d in D),tuple(range(0,k+1)))
    else:
        # D contains labels 1,...,5 and optionally 7, omitting 6.
        return ('skip',D+(0,),tuple(range(1,min(k,5)+1))+((7,) if k==6 else ())+(8,))
    return None

def split(t,m,D):
    k=len(D)
    if m<=6 and k==m-1:yield D+(0,); return
    if m>=7 and k>=6:return
    if k>=7:return
    for T in children(D):
        if m==7 and len(T)==6 and T[-1].bit_count()>=4:continue
        if m==8 and len(T)==6 and T[-1].bit_count()>=3:continue
        yield T

def gap(a):
    return max(F(666*a,1000),F(700*a-72,1000))
def caps(t,m,D,R):
    """ceil(1000 times each rank cap). For the dummy use its actual rank one."""
    U=F(5*m+14,5)
    Y=(U-F(43,100))/F(1092,1000)
    d=D[R.index(m-1)].bit_count() if m-1 in R else 1
    H=min(F(68,100)*U-F(97+63*d,1000),(Y-F(2+d,6))*F(4,5))
    result=[]
    for r in R:
        if r==0: result.append(1000); continue
        u=r+F(9,5)
        if r==m:u=min(u,Y)
        if r<m:u=min(u,H-gap(m-1-r))
        if r==1 and t==2:u=min(u,F(1226 if m>2 else 1500,1000))
        if r==1 and t==3 and m>=5:
            v=F(1,2)/(m-F(14,5))
            u=min(u,1/(1-v-F(1,3)/(1+v)))
        result.append(ceil(1000*u)+(1000 if R[0]==0 else 0))
    return result

def scores(t,m,D):
    """Coordinates are ranks, inversions in order of j then i, event, constant."""
    mode,E,R=options(t,m,D)
    dummy=mode=='dummy'
    n=len(E)
    B=2+n*(n+1)//2
    A=[]
    def add(coef,c):
        row=[0]*B
        for j,a in coef.items():row[j]=a
        row[-1]=c
        A.append(row)
    adj=int(dummy)
    for i,u in enumerate(caps(t,m,((0,)+D if dummy else D),R)):
        add({i:3000},-3*u)
    for j in range(adj+1,n):
        for i in range(adj,j):
            if not E[j]>>i&1:add({n+j*(j-1)//2+i:3000},-1000)
    if dummy:
        add({-2:-3000},204) # 2/3 divided by 9.8 exceeds .068
    for i in range(adj,n-1):
        j=i+1
        add({i:3000,j:-3000},1998*(R[j]-R[i]))
        if E[j]==0:
            add({i:3750,j:-3000},1000+500*E[i].bit_count())
    if t==3 and m in R:
        add({R.index(m):-3000},10500)
    if m+1 in R:
        i=R.index(m-1);j=R.index(m+1)
        add({i:2040,j:-3000},291+189*E[i].bit_count())
        add({j-1:3276,j:-3000},1290)
    return A
