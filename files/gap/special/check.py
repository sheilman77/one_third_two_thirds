"""Check the two nine-label bounds. Write insertion tests to standard output."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

D = Q(1688, 1000)
alpha, beta = Q(44,100), Q(938,10000)
gamma, eta = Q(387,1000), Q(735,10000)

def span(k):
    assert k >= 0
    return max(Q(6666,10000)*k, Q(7,10)*k-Q(72,1000))

def ruled_out(labels, M, H):
    # Suppose h_9 >= H. Lower bounds are propagated from left to right.
    i, h = 9, H
    for y in labels:
        x = y-1
        u = max(x-D, h+span(x-i))                 # lower bound for h_x
        if i > 9 and i < x:
            u = max(u, h+alpha+beta*(h-M)+span(x-i-1))
        h = max(y-D, (u+alpha-beta*M)/(1-beta))  # lower bound for h_y
        if i == 9:
            h = max(h, u+(u-M)/4+Q(1,3))
        elif x == i:
            h = max(h, ((1+eta)*u+gamma-2*eta*M)/(1-eta))
        if h > y+D or h+alpha+beta*(h-M) > y+1+D:
            return True
        i = y
    return False

def check_caps():
    assert (1+D-alpha)/beta < 24
    assert 24+Q(10,3)+D < 30
    assert Q(2,3)/(2*(24+Q(10,3))-1) > Q(12,1000)
    e = Q(18,1000)
    assert Q(8,3)+2*e/(1-3*e) < Q(2706,1000)
    for M,H in [(Q(2706,1000),Q(8915,1000)), (Q(10,3),Q(9276,1000))]:
        for labels in combinations(range(10,30),3):
            assert ruled_out(labels,M,H), (M,H,labels)

def vector(d, H, lower, a):
    # Coordinates are the 9 ranks, the 36 inversions, the exterior event and 1.
    assert len(d) == 9 and d[:4] == [0,0,1,7]
    assert all(mask & 7 == 7 for mask in d[3:])
    assert all(0 <= w <= 10**7 for w in a)
    v = [0]*47
    for i in range(9):
        v[i] = 3000*a[i]
        v[-1] -= 3*a[i]*(H-666*(8-i))
    k = 9
    for j in range(9):
        for i in range(j):
            if not (d[j] >> i & 1):
                v[9+j*(j-1)//2+i] = 3000*a[k]
                v[-1] -= 1000*a[k]
                k += 1
    assert k+1 == len(a)
    v[-2] = -3000*a[k]
    v[-1] += 3*lower*a[k]
    assert max(map(abs,v)) < 2**63
    return v

def numbers(name):
    return [list(map(int,s.split())) for s in Path(name).read_text().splitlines()]

def main():
    check_caps()
    roots, weights = numbers('roots.txt'), numbers('weights.txt')
    assert len(roots) == len(set(map(tuple,roots))) == 51
    assert len(weights) == 2*len(roots)
    for b,(H,lower) in enumerate([(8915,12),(9276,18)]):
        for j,d in enumerate(roots):
            a = weights[b*len(roots)+j]
            print(9,2,2,3,5,*d,*vector(d,H,lower,a))

if __name__ == '__main__':
    main()
