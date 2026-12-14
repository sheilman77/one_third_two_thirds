"""Verify scored exclusions, coverage, and precise survivors in three openings."""
from verify import *
def check_frontier(k):
    records={}
    for line in Path('front%d.txt'%k).read_text().splitlines():
        n,*data=map(int,line.split())
        d=tuple(data[:n])
        assert d not in records and data[n]==0
        records[d]=data[n+1:]
    remain={tuple(map(int,line.split())) for line in Path('live%d.txt'%k).read_text().splitlines()}
    seen=set();rows=[];hist=Counter();leaves=Counter()
    def go(d):
        if d in records:
            seen.add(d)
            hist[len(d)]+=1
            rows.append(' '.join(map(str,check(d,0,records[d])))+'\n')
        elif d in remain:
            leaves[len(d)]+=1
            remain.remove(d)
        else:
            assert len(d)<9,('uncovered',d)
            for m in choices(d):go(d+(m,))
    go((0,0,1,1,k))
    assert not remain and seen==set(records)
    print('D5 =',k,'certificates',sorted(hist.items()),'survivors',sorted(leaves.items()),flush=True)
    subprocess.run(['./check'],input=''.join(rows),text=True,check=True)
if __name__=="__main__":
    for k in (list(map(int,sys.argv[1:])) or [2,3,5]):check_frontier(k)
