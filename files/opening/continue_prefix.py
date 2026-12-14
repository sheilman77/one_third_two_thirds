"""Exact coverage after the three frontiers. Requires Python assertions."""
from verify import choices
from pathlib import Path
from collections import Counter
from subprocess import run

if not __debug__:
    raise RuntimeError('Run with assertions enabled.')

gates=(2,5,9)
deep=(0,0,1,1,3,7,13,31,63)
remaining={(0,0,1,1,3,7,15,31,z) for z in (39,47,55,63)}

def minimal_masks(d,excluded):
    out=[]
    for m in choices(d):
        if m not in excluded and all(g&~m for g in out):out.append(m)
    return tuple(out)

def bounds(d,third):
    """Caps in thousandths. Replacing an upper bound by a larger one is safe."""
    n=len(d)
    c=[1500,3794 if third else 2956]+[1000*j+1794 for j in range(3,n+1)]
    for j in range(n-1,0,-1):
        c[j-1]=min(c[j-1],c[j]-666)
        for i in range(j):
            if d[j]>>i&1:
                c[i]=min(c[i],c[j]-1000)
                if d[i]==0:c[i]=min(c[i],(c[j]+1)//2)
                elif d[i]==1:c[i]=min(c[i],(c[j]+1501)//2)
                elif d[i]==2:c[i]=min(c[i],(c[j]+c[1]+1)//2)
    if third:
        assert n==8
        c[1]=min(c[1],3400)
        c[6]=min(c[6],8026 if 2 not in d[:7] else 8190)
        c[7]=min(c[7],8662 if 2 not in d else 8990)
    else:c[1]=min(c[1],2950)
    return c

def row(d,w,kind):
    n=len(d)
    assert d.count(1)==2 and d[:4]==(0,0,1,1)
    assert 0<sum(w)<=2000000 and all(z>=0 for z in w)
    assert kind in ('third','ordinary','absent','present','late2','late7','other')
    c=bounds(d,kind=='third')
    it=iter(w)
    a=[next(it) for _ in d]
    b=[0 if d[j]>>i&1 else next(it) for j in range(n) for i in range(j)]
    const=-3*sum(p*q for p,q in zip(a,c))-1000*sum(b)
    rank=[3000*x for x in a]
    inv=[3000*x for x in b]
    event=mark=0
    if kind=='third':
        h=next(it)
        const+=63*h
        event=-3000*h
        g=(1,2)
        assert minimal_masks(d,set())==g
    else:
        excluded={1}
        if kind in ('absent','late2','late7','other'):excluded.add(5)
        if kind in ('late7','other'):excluded.update((2,3))
        if kind=='other':excluded.add(7)
        g=minimal_masks(d,excluded)
        if kind=='ordinary':assert g==gates
        if kind in ('present','late2','late7'):
            assert n==9 and d[8]&6==6
            if kind=='late2':
                assert d==deep and 2 not in d
                mark=2
                for j in (8,9):
                    const+=3*(c[j-1]-700*j-3732)*a[j-1]
                    event-=25500*a[j-1]
            else:
                mark=4 if kind=='present' else 6
                if kind=='late7':assert d==deep and 2 not in d
                for j in (8,9):
                    h=next(it)
                    rank[j-1]+=3000*h
                    rank[2]-=900*h
                    u=700*j+2724
                    if kind=='late7':
                        rank[1]-=900*h
                        u-=500
                    const-=3*u*h
                    event-=28500*h
    assert not list(it)
    return (n,mark,len(g),*g,*d,*rank,*inv,event,const)

def feed(program,rows):
    msg=''.join(' '.join(map(str,r))+'\n' for r in rows)
    run(['./'+program],input=msg,text=True,check=True)

def records(name,n):
    data={}
    for line in Path(name+'.txt').read_text().splitlines():
        v=list(map(int,line.split()))
        d=tuple(v[:n])
        assert d not in data
        data[d]=v[n:]
    return data

def main():
    live=set()
    for k,count in ((2,19),(3,62),(5,57)):
        words=records('live'+str(k),8)
        assert len(words)==count
        for d,w in words.items():
            assert not w and len(d)==8 and d[:5]==(0,0,1,1,k)
            assert d.count(1)==2 and 2 in choices(d)
        live.update(words)
    third=records('third',8)
    assert set(third)==live
    print('Third child at d5 in {2,3,5}',len(live),flush=True)
    feed('insert',[row(d,w,'third') for d,w in third.items()])

    cert8=records('eight',8)
    cert9=records('nine',9)
    special={k:records(k,9) for k in ('present','absent','late2','late7','other')}
    pending=set(remaining)
    rows=[]
    for d in sorted(live):
        if d[4]==5: continue
        if d in cert8:
            rows.append(row(d,cert8.pop(d),'ordinary'))
            continue
        for m in choices(d):
            if m==1:continue
            child=d+(m,)
            if child in pending:
                pending.remove(child)
            elif child in cert9:
                rows.append(row(child,cert9.pop(child),'ordinary'))
            else:
                for kind in (('present','late2','late7','other') if child==deep
                             else ('present','absent')):
                    rows.append(row(child,special[kind].pop(child),kind))
    assert not cert8 and not cert9 and not any(special.values()) and not pending
    print('Transferred to separate twelve-prefix calculation',sorted(remaining),flush=True)
    print('Two children at d5 in {2,3}',sorted(Counter(r[0] for r in rows).items()),flush=True)
    feed('insert',rows)

if __name__=='__main__':main()
