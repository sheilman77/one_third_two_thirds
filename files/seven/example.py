"""Reproduce the one-parameter example in the manuscript from its score."""
from spot import check, direct, here
d,k,u,q,b=next(r for r in check.readrows(here/'rows.txt') if r[1]=='d')
assert d==(0,0,1,1,7,3,31,23,95,127)
assert check.caps(d,1688)==[1500,2800,4094,5094,6688,7444,8688,9688,10688,11688]
pairs=[(j+1,i+1) for j in range(10) for i in range(j) if not d[j]>>i&1]
assert b[:10]==10*[162] and b[10+len(pairs):]==[0,0,12750]
assert [(r,t) for r,t in zip(pairs,b[10:]) if t]==[
    ((j,j-1),t) for j,t in enumerate((112705,429996,335782,24479,10267,72399),5)]
score=check.score(d,k,u,q,b)[-57:]
data=[direct(d,2,score,[i,0]+[i]*8) for i in range(11)]
assert data[:2]==[(520,4886964160),(4574,201314062892)]
c=[v for _,v in data]
for j in range(len(c)):
    assert c[0]>0
    print(j,c[0])
    c=[v-u for u,v in zip(c,c[1:])]
