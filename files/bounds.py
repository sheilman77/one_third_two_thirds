"""Exact verification of initial mean rank bounds under the d=2 hypotheses."""
from fractions import Fraction as F

def verify(g,H,M):
    q=F(1,3)
    stack=[((2*q, F(3,4)),(F(1,4),F(1,2)),(F(0),q))]
    total=0
    while stack:
      (r,R),(u,U),(w,W)=box=stack.pop()
      total+=1
      if r*u>1-r or U<1-R:continue
      v,V=1-U-W,1-u-w
      e=max(0,1-R*U/(1-R))
      if r*v*(1+w)>q:continue
      wp=min((q-r*w)/(1-R+r*u*(1+2*e)),1-e-v,W*(1-v)/u)
      if wp<w:continue
      if r*v*(1+w*(1+u+w)-U*wp)>q:continue
      S=min(1,(1-u)*W/v,q/(r*v)-1)
      if S<w: continue
      vp=max(v,v*(1+g-S)/(1-w))
      wp=min(wp,1-e-vp)
      if wp<w:continue
      if r*v*(1+w*(1+u+w)-U*wp)>q:continue
      k9=max(0,1-(U*wp+V*S)/w) if w>0 else 0
      S=min(S,(q/(r*v)-1)/(1+k9))
      if S<w:continue
      vp=max(vp,v*(1+g-S)/(1-w))
      if vp>1-e-w:continue
      h2=1+R*(1+(min(V,V**2/vp)+W)/u)
      h1=1+(1-r)**2/(r*u)
      if h2<H and h2+h1-1<M:continue
      i=max(range(3),key=lambda i:box[i][1]-box[i][0])
      a,b=box[i];z=(a+b)/2
      if b-a<F(1,100000):
         raise ArithmeticError(box,float(h2),float(h2+h1-1))
      stack.extend([box[:i]+(coord,)+box[i+1:] for coord in [(a,z),(z,b)]])
    print('g >=',g,'=> h2 <',H,'; M <',M,'with',total,'boxes',flush=True)
if __name__=="__main__":
  verify(F(0),F('2.95'),F('3.36'))
  verify(F('.116'),F('2.80'),F('3.20'))
  verify(F('.210'),F('2.75'),F('3.15'))
