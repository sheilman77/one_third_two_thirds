"""Late-child bounds for the opening lemma. Run with assertions enabled."""
from fractions import Fraction as Q
from math import isqrt

t = Q(1,3)
c = 1-t
X = Q('1.5')
Y = Q('2.9')
N = 0
smallest = 1


def span(i):
    assert i >= 0
    return Q('.6666')*i


def lower_sqrt(z):
    assert z >= 0
    return Q(isqrt(int(z*10**16)), 10**8)


def compare(m, L, positive, k=0):
    """Show h_(m-1) < L. Positive means x is a predecessor of m-1."""
    global N, smallest
    G = L-Y
    assert G > 0
    b = Q(0) if positive else t/(1+c*G)
    assert 0 <= b <= t*t

    def sigma(u):
        a = c-1/u
        assert a > 0
        return Q(0) if positive else min((1-a)**2, (1-a)/(1+a*G/2))

    u0 = L-X+Q('.6666')
    u1 = max(u0, (L-X)*(1-sigma(u0))/Q('.5'))
    s = sigma(u1)

    def d(z):
        return (c-z)**2/2-t*t

    lam = d(0)/(t*t) if positive else Q('.40')
    assert Q('1.3758') <= 1+lam and lam <= d(b)/(t*t)
    hcap = m+Q('2.8')-X
    U = (hcap-Q('.44'))/Q('1.0938')
    V = Q('1.3758')*hcap
    l = Q('.3295')
    M = (m+Q('1.967'))/c
    cross = (V-U)/l
    assert cross > 0
    assert positive or k == 0
    mu_lower = (L-X)/Q('.5')
    saving = max(k*t/2, k*(t-(k+1)/(2*mu_lower)))
    for z in (0, b):
        g = (z+lower_sqrt(2*d(z)-2*lam*t*t))**2/2 - lam*t*(1-z)/(1-s)
        for mu in (0, M, min(M, cross)):
            bound = X+(min(U,V-l*mu)-t-mu*g-saving)/(1+lam)-z
            assert bound<L,(m,L,positive,k,bound)
            smallest = min(smallest, L-bound)
    N += 1


def gap(h, R):
    return Q('.44')+Q('.0938')*(h-R)


def advance(h, R):
    return (h+Q('.44')-Q('.0938')*R)/Q('.9062')


def incoming(m, j, h, R):
    """After j take both its outgoing gap and the incoming gap at w."""
    u = h if j == m-2 else h+gap(h, R)+span(m-j-3)
    return advance(u, Y)



def later():
    # Bound log(1.602) by the atanh series with a geometric tail.
    v=Q('1.602')
    z=(v-1)/(v+1)
    l0=sum(2*z**(2*i+1)/(2*i+1) for i in range(8))
    l1=l0+2*z**17/(17*(1-z*z))
    for i in range(1000):
        r0,r1=(Q(8,9)+Q(j,9000) for j in (i,i+1))
        p0,p1=1-c/r0,1-c/r1
        a=((1+p1)/2+p1/l0)*(1+(1-r0)/(c*Q('6.5')))/r0
        b=min(p0*(1-p0*v),p1*(1-p1*v))/l1
        assert (1+(1-r0)/(c*Q('6.5')))/c<Q('1.54')
        assert Q('1.3758')-a+min(0,(b-Q('.3295'))*Q('1.54'))>0

def ordinary(n,A,above):
    for m in range(max(n+1,9),19):
        L=A+span(m-1-n)
        if m==n+1:
            compare(m,L,True)
        else:
            compare(m,L,True,1)
            compare(m,advance(A+span(m-2-n),Q('3.4')),True)
        if not above:
            compare(m,L,True)
            compare(m,L,False)
        else:
            for j in range(n+1,m):
                H=advance(A+span(j-1-n),Y)
                if j<m-1:H+=gap(H,Y)+span(m-j-2)
                if j<m-1:compare(m,H,True)
                compare(m,H,False)

def special(m):
    p=c/(m+Q('1.967'))
    A=Q('8.63')+14*p*(c-p)
    L=max(m-Q('2.8'),A+span(m-10))
    if m>=17:compare(m,m-Q('2.8'),True)
    else:
     compare(m,L,True,3)
     if m>=11:
      compare(m,advance(A+span(m-11),Q('6.8')),True,1)
      compare(m,advance(A+span(m-11),Q('3.4')),True)
      for j in range(10,m-1):
       hj=advance(A+span(j-10),Q('5.1'))
       compare(m,hj+gap(hj,Q('5.1'))+span(m-j-2),True)
    if m>=11:
     for j in range(10,m-1):
      hj=advance(A+span(j-10),Y)
      h=hj+gap(hj,Y)+span(m-j-2)
      compare(m,h,True)
      compare(m,max(h,min(incoming(m,j,hj,Y),2*hj-Y)),False)
      hj=advance(A+span(j-10),Q('3.65'))
      h=incoming(m,j,hj,Q('3.65'))
      compare(m,h,False)
     B=(Y-1)*(2*Y-1)/(L-X)
     V=(m+Q('2.8')-Q('.44')+Q('.0938')*X)/Q('1.0938')
     hw1=2*(A+span(m-11)-(Y+V+B)/4+Q(1,6))
     compare(m,hw1,False)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run with assertions enabled.')
    later()
    for m in range(19,30):
        for positive in (False,True):
            compare(m,m-Q('2.8'),positive)
    for n,A in [(7,'8.65'),(8,'9.30')]:ordinary(n,Q(A),False)
    for n,A in [(7,'7.91'),(8,'8.56'),(9,'9.26')]:ordinary(n,Q(A),True)
    p=c/Q('19.967')
    assert p*(c-p)>Q('.021')
    for m in range(10,19):special(m)
    print('Verified',N,'comparisons. Minimum slack exceeds',Q(int(10**6*smallest),10**6))
