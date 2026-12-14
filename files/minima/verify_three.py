"""Exact arithmetic certificate for at most three minimal elements.

Run 'python3 verify_three.py' beside 'three.json'. Python 3.10 or later
suffices. All displayed decimal constants denote the corresponding
rationals. Known elements are indexed from zero in order of mean rank.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm
from pathlib import Path
import json

MAX_LABEL = 14
MAX_BOUND = 20
MAX_STOP = 6


def fraction(x):
    return x if type(x) is F else F(str(x))


def members(mask):
    """Indices of the one-bits."""
    while mask:
        b = mask & -mask
        yield b.bit_length()-1
        mask ^= b


def cases():
    """Return pairs (D,k), with D the known predecessor masks.
    The first k known elements have labels 1 to k. The other known
    elements are minimal and have larger labels.
    """
    # At least five minima. Record the length, capped at three,
    # of the initial run of minimal labels.
    for k in (1, 2, 3):
        yield (0,)*5, k

    # Exactly four minima. Read labels up to the stopping rule.
    def visit(D):
        k = len(D)
        minima = D.count(0)
        if (k == 5 or k-minima == 2 or
            (k >= 2 and D[-1] and
                (not D[-1] & 1 or D[-1] & (1 << (k-2))))):
            yield D + (0,)*(4-minima), k
            return
        for mask in range(1 << k):
            if not mask and minima == 4:
                continue
            if all(not D[x] & ~mask for x in members(mask)):
                yield from visit(D + (mask,))
    yield from visit(())

    # Exactly three minima. Try each possible violation of the
    # first-three-label conclusion, branching as needed.
    def descend(D):
        if D not in {(0,0,3), (0,1), (0,1,0), (0,1,1), (0,1,3),
                     (0,1,0,0), (0,1,0,3), (0,1,1,3)}:
            yield D + (0,)*(3-D.count(0)), len(D)
            return
        for mask in range(1 << len(D)):
            if not mask and D.count(0) == 3:
                continue
            if all(not D[x] & ~mask for x in members(mask)):
                yield from descend(D + (mask,))
    for root in [(0,0,2), (0,0,3), (0,1)]:
        yield from descend(root)


class Form(dict):
    """Linear combination of scalar variables and event probabilities."""
    def __add__(self, other):
        if not other:
            return self
        result = Form(self)
        for key, v in other.items():
            result[key] = result.get(key, 0) + v
        return result
    __radd__ = __add__

    def __mul__(self, a):
        factor = fraction(a)
        return Form((key, factor*v) for key, v in self.items())
    __rmul__ = __mul__

    def __neg__(self):
        return self*(-1)

    def __sub__(self, other):
        return self + (-other)


def unit(*key):
    return Form({key:F(1)})


def inequalities(D, k, q):
    """All rows are upper bounds. All event probabilities are read
    from the stopped word. Only h, r, L and U are scalar variables.
    """
    n = len(D)
    X = range(n)
    minima = [i for i in X if not D[i]]
    five = len(minima) == 5
    gap = five and k < 3
    rows = []

    def le(form, rhs=0):
        rows.append((form, fraction(rhs)))

    def eq(form, rhs=0):
        le(form, rhs)
        le(-form, -fraction(rhs))

    h, r, L, U = [[unit(key, i) for i in X] for key in ('h','r','L','U')]
    p = [unit('rank', i, 1) for i in X]
    for i in X:
        # Displacement, label order and the neighbors of a minimum.
        if i < k:
            eq(r[i], i+1)
        if i:
            le(r[i-1]-r[i], -2 if gap and i == k else -1)
        le(r[i]-h[i], 1.848)
        le(h[i]-r[i], 1.848)
        if not D[i]:
            le(r[i], MAX_LABEL)
            le(U[i]-r[i], 2.848)
            le(r[i]-L[i], 2.848)
            le(1.092*h[i]-U[i], -.43)
            le(h[i]-U[i], -.663)
            for z in range(2, 41):
                v = F(z, 2)
                le(-v*v*p[i]-F(500,333)*U[i], -2*v)
            if i:
                nonminimal = bool(D[i-1]) or (gap and i == k)
                le(L[i]-.67933*U[i], -.16 if nonminimal else -.0974)
                le(1.247*L[i]-h[i], -.5 if nonminimal else -.333)
            else:
                eq(L[i])

        # A lower bound for the probability of choosing i next once
        # it is available. For a minimum this also bounds p[i].
        if D[i]:
            a = 1/(2*(F(i+1)+fraction(1.848))-1)
        else:
            m = i+1 if i < k else MAX_LABEL
            a = fraction(.666)/(m+fraction(2.848))
            b = fraction(.334) if i else F(1)
            le(-p[i], -a)
            le(p[i], b)

        # The word stops just before outside element q, whose rank is T.
        # An unseen i has T in the range q,...,q+n-1.
        seen = sum(j*unit('rank', i, j) for j in range(1, q+n))
        unseen = sum((t+1)*unit('miss', i, t) for t in range(q, q+n))
        le(seen+unseen-h[i])
        if not D[i]:
            upper = sum((t+1/a)*unit('miss', i, t) for t in range(q, q+n))
            le(h[i]-seen-upper)
        for I in range(1 << n):
            if I >> i & 1 or D[i] & ~I:
                continue
            for s in range(q):
                state = unit('state', I, s)
                nxt = unit('next', I, s, i)
                le(a*state-nxt)
                if not D[i] and not s and I.bit_count() <= 2:
                    le(p[i]+b*state-nxt, b)

    if not five:
        eq(sum(p[i] for i in minima), 1)
    else:
        le(sum(p[i] for i in minima), 1)

    # The expected waiting time of i is at least base[i]+offset[i].
    top = [[x for x in members(D[i]) if
            not any(D[y] >> x & 1 for y in members(D[i]))] for i in X]
    base = [h[i]-sum((h[x] for x in top[i]), Form()) for i in X]
    offset = [max(0, len(a)-1) for a in top]

    for i, j in combinations(X, 2):
        le(unit('inv', i, j), .334)
        if D[j] >> i & 1:
            le(h[i]+base[i]-h[j], -offset[i])
        le(h[i]-h[j]+.072*(base[i]+base[j]),
           -fraction(.39)-fraction(.072)*(offset[i]+offset[j]))
        for x in (i,j):
            le(h[i]-h[j]+.092*base[x], -fraction(.43)-fraction(.092)*offset[x])

        # Apply both linear rank spacing bounds to ordered positions
        # among r_i, r_i+1 and r_j-1, r_j.
        left = [(h[i],0)] if D[i] else [(h[i],0),(U[i],1)]
        right = [(h[j],0)] if D[j] else [(h[j],0),(L[j],1)]
        for (x, s), (y, t) in product(left, right):
            if s+t <= j-i or (gap and i < k <= j):
                for slope, error in [(fraction(.663),0),(fraction(.7),fraction(.072))]:
                    le(x-y+slope*(r[j]-r[i]), slope*(s+t)+error)
        if j < k and j == i+1:
            if not D[i]:
                eq(U[i]-h[j])
            if not D[j]:
                eq(L[j]-h[i])
    return rows


def worst_word(D, q, c):
    """Maximize the conditional mean score over all deadline vectors.

    Each state (I,s) records a set of known elements and s outside
    elements. Its path count and the sum of its path scores are propagated
    in topological order. No random samples or floating point calculations
    are involved.
    """
    n = len(D)
    X = range(n)
    complete = D.count(0) != 5
    # The score for appending an available known symbol i is independent
    # of the deadline vector. A mark only earns the current state score.
    rewards = {}
    for I in range(1 << n):
        for s in range(q):
            j = I.bit_count()+s+1
            for i in X:
                rewards[I,s,i] = (c['next', I, s, i]+c['rank', i, j]+
                    sum(c['inv', x, i] for x in range(i) if not I >> x & 1))

    best = None
    for d in product(range(q+1), repeat=n):
        if complete and 0 not in d:
            continue
        if any(d[i] > d[j] for j in X for i in members(D[j])):
            continue
        seen = sum(1 << i for i in X if d[i] < q)
        need = [sum(1 << i for i in X if d[i] <= s) for s in range(q-1)]
        end = seen*q+q-1
        count = [0]*(end+1)
        total = [0]*(end+1)
        count[0] = 1
        for state in range(end):
            paths = count[state]
            if not paths:
                continue
            I,s = divmod(state, q)
            value = total[state]+paths*c['state', I, s]
            for i in members(seen ^ I):
                if not D[i] & ~I:
                    t = state + q*(1 << i)
                    count[t] += paths
                    total[t] += value + paths*rewards[I,s,i]
            if s < q-1 and not need[s] & ~I:
                count[state+1] += paths
                total[state+1] += value
        assert count[end] > 0
        T = seen.bit_count()+q
        score = (F(total[end],count[end])+c['state', seen, q-1]+
                 sum(c['miss', i, T] for i in X if d[i] == q))
        if best is None or score > best:
            best = score
    return best


def upper_bound(D, k, q, weights):
    """A nonnegative sum of the rows bounds zero after adding back
    the residual coefficients. The scalar variables lie in [0,20].
    """
    rows = inequalities(D, k, q)
    residual = defaultdict(F)
    value = F(0)
    for number, weight in weights:
        assert type(number) is int and 0 <= number < len(rows)
        assert type(weight) is int and weight > 0
        row, rhs = rows[number]
        value += weight*rhs
        for key, a in row.items():
            residual[key] -= weight*a
    den = lcm(*(x.denominator for x in residual.values()))
    c = defaultdict(int)
    for key, x in residual.items():
        if key[0] in ('h','L','U','r'):
            value += MAX_BOUND*max(0,x)
        else:
            assert key[0] in ('rank','inv','miss','state','next')
            c[key] = x.numerator*(den//x.denominator)
    return value + worst_word(D,q,c)/den


def verify():
    if not __debug__:
        raise RuntimeError('Run without optimization to enable all checks.')
    cert = json.loads(Path(__file__).with_name('three.json').read_text())
    systems = list(cases())
    assert len(cert) == len(systems) == 109
    for (D,k),(masks,known,q,weights) in zip(systems,cert):
        assert list(D) == masks and k == known
        assert type(q) is int and 2 <= q <= MAX_STOP
        assert upper_bound(D,k,q,weights) < 0, (D,k,q)
    print('All 109 rational contradictions verified.')


if __name__ == '__main__':
    verify()
