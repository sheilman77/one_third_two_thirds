"""Exact twenty-row check for the projected-rank lemma. Python 3.8+."""
from fractions import Fraction as F
from math import comb
from collections import defaultdict

D = 10**6
t = F(167, 500)
s = 1 - t
T = 334000
# m,d, a,c,U,M,Y and dictionary of weights. All but m,d are in millionths.
certificates = [
    [8, 3, 4865672, -7680512, 7083000, 16289000, 9541000, {'C1': 2412780, 'C2': 1147713, 'C3': 24301625, 'C4': 131392, 'Cx': 2596886, 'P14': 92171, 'P22': 24760, 'Y': 4868476, 'p': 145003647, 'q': 51740601, 'r': 1532414, 'xj': 5118801, 'k': -56190839}],
    [8, 4, 4865672, -7680512, 7020000, 16289000, 9541000, {'C1': 2378769, 'C2': 1374565, 'C3': 720014, 'C4': 235820, 'C5': 37029969, 'Cx': 2524644, 'P14': 43452, 'P22': 257078, 'Y': 4651429, 'p': 143233525, 'q': 55812714, 'k': -53182624}],
    [9, 1, 5595851, -10444766, 7889000, 17790000, 10457000, {'C1': 770471, 'C2': 156978, 'C4': 24676988, 'C6': 31656123, 'Cx': 2023559, 'H': 1828907, 'P14': 67778, 'P8': 11569, 'Y': 4047118, 'p': 134341342, 'q': 28000000, 'r': 2235128, 'xj': 19427617, 'k': -53695247}],
    [9, 2, 5865672, -11746169, 7826000, 17790000, 10457000, {'C1': 4168485, 'C2': 1445057, 'C3': 738989, 'C4': 234411, 'C6': 44348912, 'Cx': 2884005, 'P14': 51710, 'P8': 53981, 'Y': 5484392, 'p': 183088709, 'q': 60589462, 'r': 1982778, 'xj': 14435492, 'k': -68149015}],
    [9, 3, 5865672, -11746169, 7763000, 17790000, 10457000, {'P14': 80564, 'P8': 218996, 'Y': 5097447, 'p': 163057664, 'k': -60754404}],
    [9, 4, 5865672, -11746169, 7700000, 17790000, 10457000, {'P14': 286117, 'P8': 196196, 'Y': 5144580, 'p': 152263986, 'k': -58264224}],
    [10, 1, 6549851, -14698736, 8568000, 19292000, 11372000, {'C1': 3019375, 'C2': 651439, 'C3': 16887105, 'Cx': 1411128, 'H': 3323757, 'P9': 58951, 'Y': 2770313, 'p': 100350637, 'q': 42954283, 'k': -32162249}],
    [10, 2, 6865672, -16480467, 8505000, 19292000, 11372000, {'C1': 3579174, 'C2': 903005, 'C3': 247898, 'Cx': 1878260, 'H': 2654490, 'P9': 73802, 'Y': 3660694, 'p': 125961373, 'q': 48505226, 'k': -43017255}],
    [10, 3, 6865672, -16480467, 8442000, 19292000, 11372000, {'H': 1564149, 'P14': 18038, 'P9': 181435, 'Y': 4669204, 'p': 166071348, 'k': -61762083}],
    [10, 4, 6865672, -16480467, 8379000, 19292000, 11372000, {'P14': 125365, 'P9': 232510, 'Y': 6043439, 'p': 201560359, 'k': -77895459}],
    [11, 1, 7503851, -19862706, 9247000, 20793000, 12288000, {'H': 4499794, 'P10': 96882, 'Y': 2758355, 'p': 112276099, 'q': 1208225, 'k': -39417325}],
    [11, 2, 7865672, -21914437, 9184000, 20793000, 12288000, {'H': 4110288, 'P10': 121524, 'Y': 3452166, 'p': 135172641, 'k': -49529999}],
    [11, 3, 7865672, -21914437, 9121000, 20793000, 12288000, {'H': 3050140, 'P10': 153544, 'Y': 4285280, 'p': 167670369, 'k': -62137495}],
    [11, 4, 7865672, -21914437, 9058000, 20793000, 12288000, {'H': 1508764, 'P10': 211491, 'P14': 6241, 'Y': 5565574, 'p': 210442024, 'k': -79924767}],
    [11, 5, 7865672, -21914437, 8995000, 20793000, 12288000, {'P10': 197398, 'P14': 326039, 'Y': 7069867, 'p': 248614616, 'q': 4821644, 'k': -99272670}],
    [12, 1, 8457851, -25726676, 9927000, 22295000, 13204000, {'H': 5583151, 'P11': 89276, 'Y': 2700488, 'p': 116852594, 'q': 1647315, 'k': -41597225}],
    [12, 2, 8865672, -28048407, 9864000, 22295000, 13204000, {'H': 5350123, 'P11': 108002, 'Y': 3313584, 'p': 137928006, 'k': -51230243}],
    [12, 3, 8865672, -28048407, 9801000, 22295000, 13204000, {'H': 4435364, 'P11': 133534, 'Y': 4028937, 'p': 168715631, 'k': -63048761}],
    [12, 4, 8865672, -28048407, 9738000, 22295000, 13204000, {'H': 3231854, 'P11': 168523, 'P14': 11955, 'Y': 5027995, 'p': 205809590, 'k': -78418298}],
    [12, 5, 8865672, -28048407, 9675000, 22295000, 13204000, {'P11': 282548, 'P22': 23766, 'Y': 7413069, 'p': 307434012, 'k': -114983492}],
]

def verify(m,d,a,c,U,M,Y,wt):
    n=m-1
    b=n-d-1
    w=defaultdict(int,wt)
    assert set(w) <= set(['H','Y','k','p','q','xj','r','Cx']+
                         ['C'+str(i) for i in range(1,7)]+
                         ['P'+str(i) for i in (n,14,22)])
    assert all(x>=0 for key,x in w.items() if key!='k')
    L=m-F('2.85')
    assert F(U,D)>=F('.67933')*(m+F('2.848'))-F('.0974')-F('.063')*d
    assert F(M,D)>=(m+F('2.848'))/s
    assert F(Y,D)>=(m+F('2.418'))/F('1.092')
    h1=F('1.68' if m==8 else '1.65')
    q=t/(s*L)
    assert h1*(1-q-t/(1+q))>=1
    u=F('.928')/F('1.072')
    def gap(i):
        return max(F('.66399')*i,F('.7')*i-F('.072'))
    extra=0
    if m==9 and d==1:
        u2=u*(F('.954')*F(U,D)-F('.43')-gap(n-4))+(F('.072')*h1-F('.39'))/F('1.072')
        assert u2<=F(U,2*D)-F('.40')
        extra=F('.092')*F('.4')
    def offset(i):
        return F('.43')+extra+gap(n-1-i) if d==1 else gap(n-i)
    assert F(a,D)>=(n-3+u)*(F('.954') if d==1 else 1)
    assert F(c,D)>=h1+(F('.072')*h1-F('.39'))/F('1.072')-sum(
        offset(i) for i in range(3,n))-u*offset(3)
    upper=(F(c+w['k'],D)-F(n*(n+1),2)+F(w['p'],D)*t-F(w['q'],M)
           +F(w['Y']*Y+w['H']*U,D*D))
    assert upper<0

    # Multiply each score and slack by D^2.
    alpha=(a-w['H'])*D
    beta=w['Y']*D
    assert alpha>=0 and beta>0
    J=(n,14,22)
    beta0=2*U-(2*d+1)*D
    assert beta0>0
    def penalty(z):
        return sum(w['P'+str(j)]*max(z-j,0)*(max(z-j,0)*D-beta0)
                   for j in J)
    zmax=200
    assert zmax>max(J)+beta0//D+1
    assert penalty(zmax+1)-penalty(zmax)>=alpha
    top=max(alpha*(z+1)-min(penalty(z),penalty(z+1)) for z in range(1,zmax+1))
    cutoff=7
    while (beta*(cutoff+1)//2+w['k']*D <
           n*D*D+top+w['Cx']*U+w['q']*D+T*(w['xj']+(b-1)*w['r'])):
        cutoff+=1
    assert cutoff<=400
    for k in range(1,cutoff):
        cost=k*max(0,n-k)+sum(min(i,k) for i in range(1,n))
        base=w['k']*D*k-w['q']*D+beta*(k*(k+1)//2)+D*D*cost
        def score(z):
            v=min(k,z)
            ans=(base+w['p']*D*v-alpha*(k*z+v)
                 -D*D*k*min(n,z)+(k-v)*penalty(z)+v*penalty(z+1))
            if z>k:
                ans+=(w['Cx']*k+w['C'+str(k)])*((z-k)*D-U)
            return ans
        # R>K. No need to use the position in the complement here.
        for z in range(max(k+1,d+2),max(k+1,d+2,zmax)+1):
            diff=(score(z)+D*D*k*int(z<=n)-k*T*(w['xj']+(b-1)*w['r']))
            assert diff>=0,('minus',m,d,k,z,diff)
        # R<K, conditioning also on complement position r.
        scores=[0]*(d+1)+[score(z) for z in range(d+1,k)]
        for r in (range(1,b+1) if w['xj'] or w['r'] else [b]):
            rpart=k*((b-r)*D*w['r']-T*(w['xj']+(b-1)*w['r']))
            for ell in range(d,n):
                total=count=0
                for z in range(d+1,k):
                    h=comb(z-1 if ell==n-1 else min(z-1,ell),d)
                    count+=h
                    total+=h*(scores[z]+rpart+k*D*w['xj']*int(z<=d+r))
                    if z>ell:
                        correction=max(0,n-z-max(0,n-k))
                        diff=total+count*D*D*k*correction
                        assert diff>=0,('plus',m,d,k,r,ell,z,diff)
    print(m,d,cutoff,'upper millionths',-((-upper*D)//1))

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Run without -O so that assertions are checked")
    assert sorted((m,d) for m,d,*_ in certificates)==[(8,3),(8,4)]+[(m,d) for m in range(9,13) for d in range(1,5+(m>=11))]
    for item in certificates:
        verify(*item)
