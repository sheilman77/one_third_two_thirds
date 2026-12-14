"""Optional independent enumeration of the final tree and deadline orders."""
from functools import lru_cache
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Enable Python assertions")
def lines(name):
    for line in (root/name).read_text().splitlines():
        yield line.split()
def ideals(d):
    for s in range(2,1<<len(d)):
        if all((s & (1<<j))==0 or (m&s)==m for j,m in enumerate(d)):
            yield s
def count(d,U):
    # Enumerate all ideals by containment, count extensions after the first tie.
    a=list(ideals(d))
    first=[b for b in a if b&~U and all(s==b or s&~b or not s&~U for s in a)]
    @lru_cache(None)
    def extensions(used):
        if used+1==1<<len(d):return 1
        return sum(extensions(used|1<<i) for i,p in enumerate(d)
                   if not (used>>i)&1 and p&used==p)
    return sum(extensions(g) for g in first)
previous=set()
for name in ['out7','out8','rough9']:
    for n,*a in lines('insert/'+name):previous.add(tuple(map(int,a[:int(n)])))
transfer={tuple(map(int,r)) for r in lines('early/parents')}
transfer|={tuple(map(int,r)) for r in lines('twelve/roots.txt') if r[4]=='7'}
ordinary=set()
special=defaultdict(set)
total=0
for k,n,u,q,*vals in lines('seven/rows.txt'):
    d=tuple(map(int,vals[:int(n)]))
    if k in ('a','b'):
        assert d not in ordinary
        ordinary.add(d)
    else:special[d].add((k,int(u),int(q)))
    total+=count(d,int(u))
assert total==2119967,total
print('Dynamic count of deadline orders',total)
live={(0,0,1,1,7)}
for n in range(6,12):
    new=set()
    for d in live:
        for s in ideals(d):
            if n==11 and d in special:
                if ('d',0,0) in special[d]:
                    if s&31==s:continue
                else:
                    assert special[d]=={('s',0,7)}
                    if s&7==s:continue
            new.add(d+(s,))
    live=set()
    for d in new-previous-transfer-ordinary:
        if d not in special:
            live.add(d)
            continue
        group=special[d]
        if n==10:
            if group=={('d',0,0)}:
                assert d[6]==31 and d[9]&95==95
                live.add(d)
            else:
                assert ('s',0,7) in group and d[-1]&7==7
                if ('s',7,0) not in group:live.add(d)
        else:
            assert n==11
            if group=={('s',7,0)}:
                assert special[d[:-1]]=={('s',0,7)} and d[-1]&~7
            else:
                assert d[-1]&23==23 and {('p',7,23),('p',23,0)}<=group
                assert ('p',0,7) in group or {('p',0,3),('p',3,7)}<=group
    print('Length',n,'unresolved prefixes',len(live))
assert not live
