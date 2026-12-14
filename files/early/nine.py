"""Exact numerical comparisons proving the improved marked nine-label cap."""
from fractions import Fraction as F

D=F('1.694')
M=F('3.15')
A0=F('9.68')
H3=F('4.097')
H4=F('5.597')
R0=F('7.90')

def span(k):
    assert k>=0
    return max(F('.6666')*k,F('.70')*k-F('.072'))

def enter(h,R):
    return (h+F('.44')-F('.0938')*R)/F('.9062')

def leave(h,R):
    return h+F('.44')+F('.0938')*(h-R)

def upper(y,b):
    assert 0<=b<F(1,3)
    c=(1-3*b)/(4-3*b)
    return M+((y+1+D-M-F('.44'))/F('1.0938')-F(1,3))/(1+c)

def check():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled.')
    assert D+M+(1+D-F('.44'))/F('.0938')<30
    assert (5+D+F('1.5'))/2<=H3
    assert (8+D+F('1.5'))/2<=H4
    assert H4+(H3+F('2.75'))/3<=R0
    assert A0+6*F(85,500)>=9+D
    slacks=[]
    for y in range(10,31):
        x=y-1
        # Every label from 5 through x is above 2.
        L=max(x-D,A0+span(x-9))
        U=upper(y,F(0))
        slacks.append(L-U+F(1,6))
        if x==9:
            slacks.append(L-U)
            continue
        slacks.append(max(L,enter(A0+span(x-10),R0))-U)
        # Some label through x is missing predecessor 2.
        for i in range(85):
            e=F(i+1,500)
            A=A0+6*F(i,500)
            R=min(H4,(A-F('.6666')+F('1.5'))/2)+H3/3
            L=max(x-D,A+span(x-9))
            U=upper(y,e)
            slacks.append(max(L,enter(A+span(x-10),R))-U)
            U=upper(y,F(3,4)*e)
            for j in range(10,x):
                h=enter(A+span(j-10),R)
                slacks.append(max(L,leave(h,R)+span(x-j-1))-U)
    assert min(slacks)>F(1,100),min(slacks)
    return len(slacks)

if __name__=='__main__':
    print('Checked',check(),'strict comparisons with slack over 0.01')
