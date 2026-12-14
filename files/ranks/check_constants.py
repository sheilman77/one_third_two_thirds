"""Exact checks of the short numerical inequalities in width-32-gap.tex.

Run with Python 3.10 or later, without -O. Only the standard library is used.
The main state enumeration is implemented separately in Width32Gap.cs.
"""
from fractions import Fraction as R
from math import comb
from pathlib import Path
import re

if not __debug__:
    raise RuntimeError("Assertions must be enabled")


def exp_bounds(x):
    """Bound exp(x) by its degree-36 Taylor sum and a geometric tail."""
    assert 0 <= x <= 6
    term = total = R(1)
    for k in range(1, 37):
        term *= x / k
        total += term
    return total, total + (term*x/37) / (1-x/38)


def upper_log(x):
    """Bound log(x) from above for x >= 1 using the atanh series."""
    assert x >= 1
    z = (x-1) / (x+1)
    return 2*(sum(z**j/j for j in range(1, 32, 2)) + z**33/33/(1-z*z))


q = R('0.333334')
t = R('0.6191')
cut = q
s = 1-cut
assert cut-R(1,3) == R(1,1500000)
assert cut*exp_bounds(t)[1] < t
assert (1-t)**2/2 > R('0.07254') and t/12+R(3,16) < R(1,4)
assert s**2*32/2+s/2-13*cut == R('3.111087888896')
assert 32*R('0.07254')+R(1,2)-R(1,52) > R('2.802')
print("Pair estimate and width cutoff passed.")


def L(k, ell):
    if k == 0:
        return R('2.5')-q*(ell+R('2.5')+2/ell)
    return k-q*ell*(1+1/ell)**k


# The linear bound, including the left endpoint and the first switch.
gamma = R('1.0986')
assert q*exp_bounds(gamma)[1] < 1 and L(2,R(1)) == R("0.666664")
assert L(2,R(1)) >= R('0.49') + gamma-1
assert q*(2-R('0.49')+gamma)**2 < (2-R('0.49'))**2
for k, lo, hi in [(2,'1','1.005'),(0,'1.005','1.62'),(3,'1.62','2')]:
    for ell in (R(lo),R(hi)):
        assert L(k,ell) > R('0.6666')
assert R('0.49')+R('0.0986')*2 > R('0.6666')

# ell_min, ell_max, h, theta, c, k, two reported lower bounds.
GAPS = """
1 1.56 1.95 0.68 0.149333 0 0.38745 0.440466
1.56 1.88 2.375 0.765 0.127594 3 0.387079 0.447378
1.88 1.935 2.675 0.81 0.111917 3 0.387187 0.458391
1.935 2.195 3 0.87 0.085808 3 0.387158 0.440754
2.195 2.31 3.175 0.905 0.067393 4 0.387026 0.440196
2.31 2.53 3.3 0.89 0.075603 4 0.387178 0.442825
2.53 2.845 3.575 0.87 0.085808 4 0.387054 0.448729
2.845 3.345 4.025 0.905 0.067393 5 0.387044 0.440048
3.345 3.915 4.6 0.905 0.067393 5 0.387138 0.442499
3.915 4 5 0.9062 0.066715 3 0.404945 0.457672
"""
left = R(1)
for row in GAPS.strip().splitlines():
    lo,hi,h,theta,c,k,g2,g1 = map(R,row.split())
    s = 1-theta
    j = int(h)
    u = h-j
    assert lo == left and lo < hi and k >= 0 and int(k) == k and h >= R("1.95")
    left = hi
    assert R(1,2) <= theta < 1
    assert 1 <= j <= 5 and 0 < c < s and (s-c)**2 >= R(8,9)*s**3
    assert g2 > R('0.387') and g1 > R('0.44')
    rho, rho1 = R('0.0735')*theta/c, R('0.0938')/s
    assert 0 < rho <= 1 and 0 < rho1 <= 1
    # Coefficients in G_* - s(h-1)/ell - c/ell, apart from the
    # linear term and the constant. Nonnegativity gives concavity of I.
    choose = lambda n,k: comb(n,k) if 0 <= k <= n else 0
    for i in range(1,j+2):
        v = choose(j,i+1)+u*choose(j,i)
        v += ((1-u)**3*choose(j-1,i-1)+u**3*choose(j,i-1))/6
        v -= (s*(h-1)+c) if i==1 else c*choose(j,i)
        assert v >= 0
    for ell in (lo,hi):
        r = 1+1/ell
        G = r**j*(ell+u) + r**(j-1)*((1-u)**3+r*u**3)/(6*ell)
        star = G-c*(r**j-1-j/ell)
        I = h-(q*star-s*q*(2+(h-1)/ell)+c*(2+2*q-q/ell))/theta
        I1 = h-s/2-q*(G-s)/theta
        assert rho*I+(1-rho)*L(int(k),ell) >= g2
        assert rho1*I1+(1-rho1)*L(int(k),ell) >= g1

assert left == 4
theta = R('0.9062')
s = 1-theta
c = R('0.0735')*theta
assert c<s and (s-c)**2 >= R(8,9)*s**3
assert q*exp_bounds(R(1))[1] < theta and s == R(".0938") and R(".0735")*q < R(1,8)
assert R(5,4)**4-2 > R('0.44')
assert exp_bounds(R(1,8))[1] < R('1.1332')
base = 1-4*R('0.1332')
assert base+3*s*q/theta-R('.0735')*(2+2*q-q/4-R('.44')*q) > R('.391')
assert base+s*q/theta-s/2 > R('.454')
print("Pair spacing, both waiting-time estimates and all table endpoints passed.")

c, a = R('.62'), R('.236')
assert q*(1+c+a)<c and q*(1+c+(c+a)**2/(4*(1-a)))<c
assert upper_log(1+c/(2-a)) < R('.31')
assert a-c/2+(c/12+R(1,8))*R('.31') < 0
assert q*exp_bounds(c)[1]<c

# a0, b0, c0 and the three rounded constants in the recurrence.
OFFSETS = """
0.15 0.011 0.38728 0.11369 0.707 0.349
0.20 0.021 0.40714 0.13131 0.678 0.338
0.25 0.034 0.42801 0.15257 0.644 0.327
0.30 0.049 0.44996 0.17850 0.604 0.315
0.35 0.069 0.47303 0.21045 0.556 0.302
0.40 0.091 0.49728 0.25032 0.497 0.289
0.45 0.118 0.52278 0.30078 0.425 0.275
0.50 0.148 0.54958 0.36570 0.335 0.262
0.55 0.183 0.57776 0.45084 0.220 0.250
"""
last = 0
for row in OFFSETS.strip().splitlines():
    a,b,c,A,B,C = map(R,row.split())
    assert 0 < a < c and 0 <= b < 1 and last < A
    last = A
    lo,hi = exp_bounds(a)
    assert 1+a+b <= lo and q*hi <= c
    assert b-a/2+(a/12+R(1,8))*upper_log(1+a/(1-b)) < 0
    z = (c-a)/R('.0986')
    assert z>0 and A >= c/(1+z) and B >= z/(1+z)
    assert C <= (b+R('.49')*z)/(1+z)
    assert B-C+R('.236')>0 and A < R('.62')

# W=200 makes the linear lower bound too large for the logarithmic one.
assert exp_bounds(R(6))[0] > 200/R('.66')
assert R('.0938')*200-R('.56') > 1+6/R('.3752')
assert R('.0938') > 1/(R('.3752')*200)
print("All integer-offset bounds and the initial waiting-time bound passed.")

# Compare the two displayed data tables with the exact input fractions.
directory = Path(__file__).resolve().parent
tex = (directory / "width-32-gap.tex").read_text(encoding="utf-8")
wait_rows = []
offset_rows = []
for line in tex.splitlines():
    line = line.strip()
    if line.startswith("{[") and line.count("&") == 6:
        entry = line.split(r"\\")[0].replace("{[","").replace("]}","").replace(",","&")
        wait_rows.append([R(x) for x in entry.split("&")])
    elif line.startswith("0.") and line.count("&") == 5:
        offset_rows.append([R(x) for x in line.split(r"\\")[0].split("&")])
assert wait_rows == [[R(x) for x in row.split()] for row in GAPS.strip().splitlines()]
assert offset_rows == [[R(x) for x in row.split()] for row in OFFSETS.strip().splitlines()]

# Compare the rounded constants with the two C# implementations.
expected = [(r[3]*100000, r[4]*1000, r[5]*1000) for r in offset_rows]
source = (directory / "Width32Gap.cs").read_text(encoding="utf-8")
columns = []
for i in range(3):
    data = re.search(r"C%d = \{([0-9,]+)\}" % i, source).group(1)
    columns.append([int(x) for x in data.split(",")])
assert list(zip(*columns)) == expected and all(len(col)==9 for col in columns)
replay = (directory / "Replay.cs").read_text(encoding="utf-8")
triples = re.findall(r"new Line\((\d+),(\d+),(\d+)\)", replay)
assert [tuple(map(int,row)) for row in triples] == expected
print("Both printed tables and the two implementations' offset constants agree.")

# The C++ verifier evaluates all the offsets with direct upward rounding.
cpp = (directory / "displacement.cpp").read_text(encoding="utf-8")
triples = re.findall(r"\{(\d+),(\d+),(\d+)\}", cpp.split("I up(")[0])
assert [tuple(map(int,row)) for row in triples] == expected
print("The C++ offset constants agree as well.")
