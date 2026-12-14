"""Rational rank inequalities for the two exceptional ten-label prefixes."""
from fractions import Fraction as F

if not __debug__:
    raise RuntimeError('Run with assertions enabled.')

D=F('1.688')
ncheck=0
slack=F(100)

def span(j):
    assert j>=0
    return max(F('.6666')*j,F('.70')*j-F('.072'))

def after(h,R):
    return h+F('.44')+F('.0938')*(h-R)

def incoming(h,R):
    return (h+F('.44')-F('.0938')*R)/F('.9062')

def upper(y,b=F(0),B=F(0),m=0):
    # b <= actual B <= B. The m improvement is used only at B=0.
    assert 0<=b<=B<=F('.16') and (m==0 or B==0)
    c=(1-3*B)/(4-3*B)
    return M+((y+1+D-M-F('.44'))/F('1.0938')-F(1,3)-c*b)/(1+c)-F(m,6)

def step(A,j,R):
    h=incoming(A+span(j-11),R)
    if j==11:
        h=max(h,A+F(7,6),A+(A-R)/4+F(1,3)+F(5,24))
    return h

def test(y,H,U):
    global ncheck,slack
    L=max(y-1-D,H)
    assert L>U,(y,float(L),float(U))
    slack=min(slack,L-U)
    ncheck+=1

def check(params):
    global M,r,s,t,a,ncheck,slack
    M,r,s,t,a,h3,h4=map(F,params)
    ncheck,slack=0,F(100)
    assert M+(1+D-F('.44'))/F('.0938')+D<30
    assert h4+h3/3<=r
    assert F('6.688')+h4/3<=t
    assert 10+D<=a+10*F('.16')
    for y in range(11,31):
        x=y-1
        L=a+span(x-10)
        test(y,L,upper(y,m=2))
        if x==10: continue
        # All labels 5 through x lie above 2. Test m=0,
        # m=1 with a predecessor 5 or 7, and m=1 with a later one.
        test(y,max(L,step(a,x,s)),upper(y))
        test(y,max(L,incoming(a+span(x-11),t)),upper(y,m=1))
        for j in range(11,x):
            H=after(step(a,j,s),s)+span(x-1-j)
            test(y,max(L,H),upper(y,m=1))
        # A first j after 10 not above 2, including j=x.
        for i in range(32):
            b=F(i,200)
            B=F(i+1,200)
            A=a+10*b
            U=upper(y,b,B)
            for j in range(11,x+1):
                H=step(A,j,r)
                if j<x: H=after(H,r)+span(x-1-j)
                test(y,max(A+span(x-10),H),U)
    print("Exact comparisons",ncheck,"slack exceeds",F(int(10**6*slack),10**6))


def basic():
    A=F('1.0938')
    R=(F('2.625')+F('.228')+D)/F('.30')
    for b in (F(0),F('.11')):
        c=(1-3*b)/(4-3*b)
        z=R+28*b
        assert (A*(1+c)-1)*z >= (A*(1+c)+1)*(1+D)-F('.44')-A/3-A*c*b
    assert F('.70')*9+F('2.625')+F('.30')*F('2.80')+F('8.4')*F('.11')>=9+D
    assert F('.70')*10+F('2.625')+F('.30')*F('3.20')+F('10.2')*F('.11')>=10+D

if __name__=='__main__':
    basic()
    check(('2.80','5.904','6.688','8.220','10.175','3.928','4.594'))
    check(('3.20','5.904','6.688','8.220','10.280','3.928','4.594'))
    check(('3.20','6.463','7.694','9.694','10.300','4.097','5.097'))
