"""Build the two monotone gap tables by rational inequalities."""
from fractions import Fraction as F
from math import isqrt

if not __debug__:
    raise RuntimeError('Run with assertions enabled')
q=F(1,3)
M=1000000
div=20
max_z=25
tcount=div*max_z+1
bases=(F('.0735'),F('.0938'))

def endpoint(e,k,h,t,c,single):
    assert k>=0
    j=int(h)
    u=h-j
    r=1+1/e
    s=1-t
    L=(k-q*e*r**k) if k else F('2.5')-q*(e+F('2.5')+2/e)
    G=(e+u)*r**j+r**(j-1)*((1-u)**3+r*u**3)/(6*e)
    if single:
        I=h-s/2-q*(G-s)/t
    else:
        H=G-c*(r**j-1-j/e)
        I=h-(q*H-s*q*(2+(h-1)/e)+c*(2+2*q-q/e))/t
    return I,L

def lower(trials,ell,k,single):
    base=bases[single]
    scaled=lambda x:(M*x).__floor__()
    lines=[]
    a=-10*M
    assert len(trials)>0
    for p,z in trials:
        t=F(p,10000);h=F(z,20);s=1-t
        assert F(1,2)<=t<1 and h>=F('1.95')
        cap=isqrt((2*s*10**18).__floor__())+1
        assert F(cap,10**9)**2>=2*s
        c=s*(1-F(2*cap,3*10**9))
        assert 0<c<=F(1,6)
        kappa=s if single else c/t
        rho=base/kappa
        assert 0<rho<=1 and scaled(kappa)>=M*base
        data=[endpoint(e,k,h,t,c,single) for e in ell]
        a=max(a,scaled(min(rho*I+(1-rho)*L for I,L in data)))
        # `a` is a lower bound on M*(d-base*z) for arbitrary z.
        # `b` is a lower bound on M*(d-kappa*z), and ell0 on M*d.
        b=scaled(min(I for I,L in data))
        ell0=scaled(min(L for I,L in data))
        lines.append((b,scaled(kappa)))
    return a,ell0,sorted(set(lines))

def main():
    bound=F('.49')+40*F('.0986')
    # At ell >= 40 use d >= 0.49 + 0.0986 ell. Restrict 0 <= z <= 25.
    # Store a constant correction valid up to z=25, for every threshold.
    mix=[[int((bound-max_z*b)*M)]*tcount for b in bases]
    flat=[[int(bound*M)]*tcount for _ in bases]
    last=1000
    count=0
    with open('gates.dat') as f:
        for line in f:
            it=iter(map(int,line.split()))
            x,y,k=next(it),next(it),next(it)
            assert x==last and x<y<=40000
            last=y
            for i,base in enumerate(bases):
                cnt=next(it);count+=cnt
                trials=[(next(it),next(it)) for _ in range(cnt)]
                a,l,lines=lower(trials,[F(x,1000),F(y,1000)],k,i)
                step=int(base*M)//div
                assert step*div==base*M
                for u in range(tcount):
                    # Every line has slope >= base. For z>=u/div this
                    # gives bounds on d and d-base*z at the threshold.
                    b=max(w+v*u//div for w,v in lines)
                    mix[i][u]=min(mix[i][u],max(a,b-u*step))
                    flat[i][u]=min(flat[i][u],max(l,b))
            assert next(it,None) is None
    assert last==40000
    with open('slopes.dat','w') as f:
        for row in mix+flat:
            assert all(a<=b for a,b in zip(row,row[1:]))
            print(*row,file=f)
    print('Verified',count,'rational offsets on the ell intervals.')
if __name__=='__main__':main()
