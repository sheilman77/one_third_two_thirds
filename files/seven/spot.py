"""Optional independent path-count check at selected individual deadlines.
The exhaustive positivity and coverage checks are separate. Run in seven/."""
from pathlib import Path
import tempfile, subprocess, os, random
import check
from collections import defaultdict
here=Path(__file__).resolve().parent

def direct(d,a,w,t):
    # t[i] is the number of exterior entries permitted before named point i.
    n=len(d); last=(1<<n)-1; mark=max(t)
    forced=[sum(1<<i for i,x in enumerate(t) if x<=k) for k in range(mark+1)]
    by_size=[[0]]+[[]for _ in d]
    for k in range(n):
        by_size[k+1]=sorted({s|(1<<i) for s in by_size[k] for i in range(n)
                              if not (s>>i&1) and not d[i]&~s})
    # Each state counts prefixes with the given number of exterior entries
    # and named set; it also carries the sum of scores evaluated so far.
    A={0:(1,w[-1])}
    for z in range(mark+1):
        nxt={}
        for k,ideals in enumerate(by_size):
            for m in ideals:
                if m not in A:continue
                c,h=A[m]
                for j,s in enumerate(d):
                    b=1<<j
                    if b&m or s&~m:continue
                    r=w[j]*(1+k+z)
                    r+=sum(w[n+j*(j-1)//2+i] for i in range(j) if not (m>>i&1))
                    u,v=A.get(m|b,(0,0));A[m|b]=(u+c,v+h+c*r)
                if not forced[z]&~m:
                    nxt[m]=(c,h+(c*w[-2] if z==0 and a&~m else 0))
        A=nxt
    return A[last]

def build(path):
    # Expose the same production coefficients immediately before subdivision.
    source=(here/'pivot.cpp').read_text()
    target='return verify_shift(c,t-((1<<first)-1),0);'
    assert source.count(target)==1
    repl=r"""
    big value=0;
    for(int i=0;i<l;i++){
      big q=c[i];
      for(int j=first;j<n;j++) q*=choose(del[j],P->all[i][j]);
      value+=q;
    }
    string out;
    bool neg=value<0;
    if(neg)value=-value;
    do{out+=char('0'+value%10);value/=10;}while(value);
    if(neg)out+='-';
    reverse(out.begin(),out.end());cout<<out<<'\n';
    return 1;
    """
    source='int del[12]{};\n'+source.split('int main(){')[0].replace(target,repl)
    source+=r"""
    int main(){
      int n,f;
      while(cin>>n>>f>>pivot){
        Vec d{};Ext p{};ll w[80]{};
        for(int i=0;i<n;i++)cin>>d[i];
        for(int i=0;i<n;i++)cin>>p.seq[i];
        for(int i=0;i<n;i++)cin>>del[i];
        for(int i=0;i<n*(n+1)/2+2;i++)cin>>w[i];
        if(!cin)return 1;
        Ins a(n,d.data());a.prep(w);a.verify_one(p,f);
      }
    }
    """
    (path/'point.cpp').write_text(source)
    subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17',
        '-fsanitize=signed-integer-overflow','-fno-sanitize-recover=all',
        'point.cpp','-o','point'],cwd=path,check=True)

def sample():
    rng=random.Random(123456)
    for d,k,u,q,b in check.readrows(here/'rows.txt'):
        row=check.score(d,k,u,q,b)
        n,count,a=row[:3]
        w=row[3+count+n:]
        for r in range(3):
            gate=rng.choice(row[3:3+count])
            order=[i for i in range(n) if gate>>i&1];f=len(order)
            mask=gate
            while len(order)<n:
                avail=[i for i in range(n) if not mask>>i&1 and not d[i]&~mask]
                j=rng.choice(avail);order.append(j);mask|=1<<j
            gaps=[0 if j<f or not r else rng.randrange(2*r) for j in range(n)]
            t=[0]*n
            for i,x in enumerate(order):t[x]=sum(gaps[:i+1])
            num,val=direct(d,a,w,t)
            assert num>0 and val>0
            yield ' '.join(map(str,[n,f,a,*d,*order,*gaps,*w]))+'\n',val

def main():
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        build(path)
        entries=list(sample())
        run=subprocess.run(['./point'],cwd=path,input=''.join(x for x,y in entries),
                            capture_output=True,text=True,check=True)
        by_polynomial=list(map(int,run.stdout.split()))
        assert len(entries)==len(by_polynomial)
        for (x,y),v in zip(entries,by_polynomial):
            if y!=v:raise ValueError((y,v,x))
        print('Independent exact path counts agree at',len(entries),'deadline assignments.')
if __name__=='__main__':main()
