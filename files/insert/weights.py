from pathlib import Path

def caps(d,case):
    n=len(d)
    if case==0:
        c=[1500]+[j*1000+1794 for j in range(2,n+1)]
    else:
        c=[1500,2956 if case==1 else 3694]+[j*1000+1694 for j in range(3,n+1)]
    for j in range(n-1,1 if case==0 else 0,-1):
        c[j-1]=min(c[j-1],c[j]-666)
        for i in range(j):
            if d[j]>>i&1:
                c[i]=min(c[i],c[j]-1000)
                if d[i]==0:c[i]=min(c[i],(c[j]+1)//2)
                elif d[i]==1:c[i]=min(c[i],(c[j]+1501)//2)
                elif d[i]==2:c[i]=min(c[i],(c[j]+c[1]+1)//2)
    return c

def score(d,c,w):
    it=iter(w)
    n=len(d)
    assert all(v>=0 for v in w) and 0<sum(w)<=2000000
    rank=[next(it) for _ in d]
    inv=[0 if d[j]>>i&1 else next(it) for j in range(n) for i in range(j)]
    assert not list(it)
    z=-3*sum(v*r for v,r in zip(c,rank))-1000*sum(inv)
    return (*[3000*a for a in rank+inv],0,z)

def raw(path):
    for line in Path(path).read_text().splitlines():
        n,*data=map(int,line.split())
        yield tuple(data[:n]),data[n:]

if __name__=='__main__':
    import sys
    for path in sys.argv[1:]:
        for d,w in raw(path):
            assert d[:5]==(0,0,1,1,7) and d.count(1)==2
            print(len(d),1,*d,*score(d,caps(d,0),w))
