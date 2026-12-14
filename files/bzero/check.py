"""Replay the no-code-2-or-3 argument with exact integer scores."""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise RuntimeError('Run with assertions enabled')

root = Path(__file__).resolve().parent
seed = (0, 0, 1, 1, 7, 7, 23)

def bits(mask):
    return [k for k in range(mask.bit_length()) if mask >> k & 1]

def ideals(d):
    S = [0]
    for i, x in enumerate(d):
        S += [s + (1 << i) for s in S if not x & ~s]
    return S

def children(d):
    return [i for i, x in enumerate(d) if x == 1]

class Score:
    def __init__(self, d):
        self.d = d
        self.n = n = len(d)
        assert all(0 <= x < (1 << i) and all(not d[k] & ~x for k in bits(x))
                   for i,x in enumerate(d))
        self.m = n * (n+1) // 2
        self.mask = {s: self.m+1+t for t,s in enumerate(ideals(d))}
        self.a = [0] * (self.m+1+len(self.mask))

    def rank(self, j, cap, c):
        assert 1 <= j <= self.n
        self.a[j-1] += c
        self.a[self.m] -= c*cap

    def inv(self, j, i, c):
        assert 1 <= i < j <= self.n and not self.d[j-1] >> (i-1) & 1
        self.a[self.n + (j-1)*(j-2)//2 + i-1] += c
        self.a[self.m] -= F(c,3)

    def W(self, s, c):
        self.a[self.mask[s]] += c

    def exterior(self, s, c):
        self.W(s, c)
        for i, x in enumerate(self.d):
            if not s >> i & 1 and not x & ~s:
                self.W(s + (1 << i), -c)

    def line(self, gates):
        assert all(int(x) == x and abs(x) < (1 << 63) for x in self.a)
        assert gates and all(x in self.mask for x in gates)
        return ' '.join(map(str,[self.n, len(gates), *gates, *self.d, *map(int,self.a)]))

def initial(d, mode, weights):
    """Original three tests on the total number of children."""
    n = len(d)
    assert 5 <= n <= 9 and mode in (0,1,2)
    assert all(z >= 0 for z in weights)
    score = Score(d)
    C = [1334] + [1000*i+1794 for i in range(2,n+1)]
    if mode == 2:
        for i in range(3,n+1):
            C[i-1] = min(C[i-1], 3250 + 667*i)
    for j in range(n-1,1,-1):
        if j >= 3 and d[j] == 1:
            C[j-1] = min(C[j-1], 691*(j+1) + 2180)
        C[j-1] = min(C[j-1], C[j] - 666)
        for i in bits(d[j]):
            if i == 1:
                C[i] = min(C[i], (C[j]+1)//2)
            if d[i] == 1:
                C[i] = min(C[i], (C[j]+1335)//2)
    z = iter(weights)
    for j,c in enumerate(C):
        score.rank(j+1, F(c,1000), 3000 * next(z))
    for j in range(1,n):
        for i in range(j):
            if not d[j] >> i & 1:
                score.inv(j+1, i+1, 3000 * next(z))
    if mode == 2:
        k = next(z)
        score.exterior(1, -3000*k)
        score.a[score.m] += 69*k
    if mode == 1 and n == 9 and d[:8] == (0,0,1,1,7,7,11,23) and d[8] in (23,75):
        p,q,t = list(z)
        score.W(7, -3000*p)
        score.W(11, -9000*q)
        score.W(13, 9000*p + 12000*q)
        if t:
            assert d[8] == 23
            score.a[7] += 15000*t
            score.a[8] -= 12000*t
            score.a[4] -= 3000*t
            score.a[score.m] += 4000*t
    assert next(z, None) is None
    gates = [1 + (1 << i) for i in children(d)] if mode == 1 else [1]
    return score.line(gates)

def continuation(d, rows):
    """Scores after the two-child exception."""
    n = len(d)
    assert 8 <= n <= 11 and d[:7] == seed
    score = Score(d)
    C = [F(1334,1000)] + [i+F(1794,1000) for i in range(2,n+1)]
    if d == seed + (11,119,119):
        for j in (8,9,10):
            C[j-1] = j+F(1688,1000)
    for j in range(n-1,1,-1):
        C[j-1] = min(C[j-1], C[j]-F(6666,10000))
        for i in bits(d[j]):
            C[i] = min(C[i], C[j]-1)
            if d[i] == 1:
                C[i] = min(C[i],(C[j]+C[0])/2)
            if d[i] == 0:
                C[i] = min(C[i], C[j]/2)
    for name,*args,z in rows:
        assert type(z) is int and z > 0 and all(type(i) is int for i in args)
        k = 30000*z
        if name == 'rank':
            j, = args
            score.rank(j,C[j-1],k)
        elif name == 'inv':
            j,i = args
            score.inv(j,i,k)
        elif name == 'u':
            # (3/2 + 3v/2 + l - u) W(15)
            score.W(11,3*k//2)
            score.W(13,k)
            score.W(7,-k)
        elif name == 'v':
            # (1 + 4l - 3v) W(15)
            score.W(13,4*k)
            score.W(11,-3*k)
        elif name == 'l':
            score.W(13,12*k)
            score.W(15,-13*k)
        elif name in ('V','11'):
            s, = args
            assert s & 15 == 15
            group = (9,11) if name == 'V' else (11,)
            score.W(s, (250 if name == 'V' else 223)*k//1000)
            score.exterior(s,-k)
            for i,x in enumerate(d):
                if x in group:
                    assert not s >> i & 1
                    score.W(s + (1 << i),-k)
        else:
            raise ValueError(name)
    return score.line([5,9])

def first():
    cases = {}
    for line in (root/'initial.txt').read_text().splitlines():
        n,mode,*a = map(int,line.split())
        d = tuple(a[:n])
        assert (d,mode) not in cases
        cases[d,mode] = initial(d,mode,a[n:])
    # 10 represents every count at least 10.
    live = {(0,0,1,1): set(range(2,11))}
    terminal = set()
    rows = []
    for i in range(5,10):
        nxt = {}
        tested = 0
        for d,S in live.items():
            for x in ideals(d):
                if x in (0,2,3) or (i == 5 and x == 1):
                    continue
                r = d+(x,)
                j = r.count(1)
                T = {k for k in S if k >= j}
                if r == seed and 2 in T:
                    terminal.add((r,2))
                    T.remove(2)
                if not T:
                    continue
                tested += 1
                for mode in range(3):
                    if (r,mode) in cases:
                        rows.append(cases.pop((r,mode)))
                        if mode == 0: T.clear()
                        if mode == 1: T.discard(j)
                        if mode == 2: T.intersection_update({j})
                if T:
                    nxt[r] = T
        print('Initial depth',i,'tested',tested,'survive',len(nxt),flush=True)
        live = nxt
    assert terminal == {(seed,2)} and not live and not cases
    return rows

def second():
    cases = {}
    for line in (root/'post.txt').read_text().splitlines():
        codes,weights = json.loads(line)
        d = tuple(codes)
        assert d not in cases
        cases[d] = continuation(d,weights)
    live = [seed]
    rows = []
    for i in range(8,12):
        nxt = []
        tested = 0
        for d in live:
            for x in ideals(d):
                if x <= 3:
                    continue
                r = d+(x,)
                tested += 1
                if r in cases:
                    rows.append(cases.pop(r))
                else:
                    nxt.append(r)
        print('Continuation depth',i,'tested',tested,'survive',len(nxt),flush=True)
        live = nxt
    assert not live and not cases
    return rows

def replay(program, rows):
    print('Replaying',len(rows),'polynomial families',flush=True)
    subprocess.run([program],input='\n'.join(rows)+'\n',text=True,check=True)

if __name__ == '__main__':
    program, = sys.argv[1:]
    replay(program, first())
    replay(program, second())
    print('No code 2 or 3 branch complete.')
