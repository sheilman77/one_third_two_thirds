"""Verify coverage and convert nonnegative weights into event.cpp input."""
if __package__:
    from .rows import ROOT, PARENTS, form, ideals
    from .nine import check as nine_check
else:
    from rows import ROOT, PARENTS, form, ideals
    from nine import check as nine_check
from collections import Counter
import sys

def scores():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled.')
    assert len(PARENTS)==len(set(PARENTS))==35
    for d in PARENTS:
        assert len(d)==9 and d[:6]==(0,0,1,1,7,7)
        assert all(d[i] in ideals(d[:i]) for i in range(6,9))
        assert not set(d)&{2,3}
    table={}
    for line in (ROOT/'weights').read_text().splitlines():
        n,*v=map(int,line.split())
        assert n in (9,10)
        d=tuple(v[:n])
        kind,*w=v[n:]
        assert d[:9] in PARENTS and d not in table
        assert all(t>=0 for t in w) and 0<sum(w)<=2000000
        rows=form(d,kind)
        assert len(rows)==len(w)
        score=[sum(t*c for t,c in zip(w,col)) for col in zip(*rows)]
        assert len(score)==2+n*(n+1)//2
        assert all(abs(c)<2**63 for c in score)
        table[d]=(kind,(n,3,2,5,9,*d,*score))
    required=set()
    for d in PARENTS:
        if d in table:
            required.add(d)
        else:
            required.update(d+(t,) for t in ideals(d))
    assert set(table)==required
    return table

if __name__=='__main__':
    print('Exact comparisons for the nine-label estimate',nine_check(),file=sys.stderr)
    table=scores()
    print('Counts by (length,type)',Counter((len(d),k) for d,(k,_) in table.items()),file=sys.stderr)
    for k,row in table.values():
        print(*row)
