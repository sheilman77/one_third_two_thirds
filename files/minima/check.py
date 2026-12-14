"""Verify the integer multipliers and case coverage, and send the scores to polynomial.cpp."""
import json
from collections import Counter
import subprocess
from pathlib import Path
from scope import starts, split, scores, options
here = Path(__file__).resolve().parent

def check():
    rows = {}
    for line in (here/'certs.jsonl').read_text().splitlines():
        t,m,D,weights = json.loads(line)
        key=(t,m,tuple(D))
        assert key not in rows
        rows[key]=weights
    B = max(sum(w for _, w in row) for row in rows.values())
    assert B == 10000004 and 43*B*6000*140**7 < 10**30
    print('Largest total multiplier',B,flush=True)
    payload = []
    counts = Counter()
    def visit(t,m,D):
        key=(t,m,D)
        if key not in rows:
            next_cases=list(split(t,m,D))
            assert next_cases,('uncovered', key)
            for T in next_cases:visit(t,m,T)
            return
        mode,E,R=options(t,m,D)
        A=scores(t,m,D)
        w=[0]*len(A[0])
        for i,u in rows.pop(key):
            assert type(i)==type(u)==int and 0<=i<len(A) and u>0
            w=[x+u*y for x,y in zip(w,A[i])]
        counts[t,m]+=1
        payload.append(' '.join(map(str,[len(E),*E,*w])))
    for task in starts():visit(*task)
    assert not rows
    for t in [2,3]:
        print(t, 'minima; rows by final minimal label from',t,'to 8', [counts[t,m] for m in range(t,9)])
    print(len(payload),'integer scores',flush=True)
    subprocess.run([str(here/'polynomial')],input='\n'.join(payload)+'\n',text=True,check=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions are required')
    check()
