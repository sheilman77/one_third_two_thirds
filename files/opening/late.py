"""Late-child bounds for the third child for d5 in {2,3,5}. Run with assertions enabled."""
from fractions import Fraction as Q
from math import isqrt

t = Q(1,3)
c = 1-t
X = Q('1.5')
Y = Q('3.4')
N = 0
smallest = 1


def span(i):
    assert i >= 0
    return max(Q('.6666')*i,Q('.7')*i-Q('.072'))


def lower_sqrt(z):
    assert z >= 0
    return Q(isqrt(int(z*10**16)), 10**8)


def compare(m, L, k):
    """Show h_(m-1) < L. k=0 means x≺m-1, k=2 means D_{m-1}={y}, k=3 otherwise."""
    global N, smallest
    G = L-Y
    assert G > 0
    b = Q(0) if not k else min(t**k,t/(1+c*G))
    assert 0 <= b <= t*t

    def sigma(u):
        a = c-1/u
        assert a > 0
        return Q(0) if not k else min((1-a)**k, (1-a)/(1+a*G/2))

    u0 = L-X+Q('.6666')
    u1 = max(u0, (L-X)*(1-sigma(u0))/Q('.5'))
    s = sigma(u1)

    def d(z):
        return (c-z)**2/2-t*t

    lam = d(b)/(t*t)
    assert Q('1.3758') <= 1+lam and lam <= d(b)/(t*t)
    hcap = m+Q('2.8')-X
    U = (hcap-Q('.44'))/Q('1.0938')
    V = Q('1.3758')*hcap
    l = Q('.3295')
    M = (m+Q('1.967'))/c
    cross = (V-U)/l
    assert cross > 0
    for z in (0, b):
        g = (z+lower_sqrt(2*d(z)-2*lam*t*t))**2/2 - lam*t*(1-z)/(1-s)
        for mu in (u1, M, min(M, max(u1, cross))):
            if u1 > M: continue
            bound = X+(min(U,V-l*mu)-t-mu*g)/(1+lam)-z
            assert bound<L,(m,L,k,bound)
            smallest = min(smallest, L-bound)
    N += 1


def gap(h, R):
    return Q('.44')+Q('.0938')*(h-R)


def advance(h, R):
    return (h+Q('.44')-Q('.0938')*R)/Q('.9062')


def test(n,A,above):
    for m in range(max(9,n+1),30):
        L=max(m-Q('2.8'),A+span(m-1-n))
        compare(m,L,0)
        if not above:
            compare(m,L,3)
            if m>n+1: L=max(L,advance(A+span(m-2-n),Y))
            compare(m,L,2)
        else:
            for j in range(n+1,m):
                h=advance(A+span(j-1-n),Y)
                if j==m-1: compare(m,max(h,L),2)
                else:
                    h+=gap(h,Y)+span(m-j-2)
                    compare(m,max(h,L),2)
                    compare(m,max(h,L),3)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run with assertions enabled.')
    for n,A,B in [(7,'8.026','8.190'),(8,'8.662','8.990')]:
        test(n,Q(A),True)
        test(n,Q(B),False)
    for m in range(19,30):
        for k in (0,2,3): compare(m,m-Q('2.8'),k)
    assert (Q('.9265')*Q('4.15')+Q('.0735')*X-Q('.387'))/Q('1.0735') < Q('3.325')
    p=c/(18+Q('1.967'))
    assert p*(c-p)>Q('.021')
    print('Verified',N,'comparisons. Minimum slack exceeds',Q(int(10**6*smallest),10**6))
