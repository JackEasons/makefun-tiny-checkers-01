import json as J,os,sys,urllib.request as U
E=os.environ.get("MAKEFUN_ENV_URL")or sys.exit("no env")
F="abcdefgh"
DR=[1,1,-1,-1];DF=[-1,1,-1,1]
ST=[];JU=[]
for s in range(32):
 r=s>>2;f=(s&3)*2+(r&1)
 for d in range(4):
  a=r+DR[d];b=f+DF[d]
  ST.append(a*4+(b>>1)if 0<=a<8 and 0<=b<8 else -1)
  c=a+DR[d];e=b+DF[d]
  JU.append(c*4+(e>>1)if 0<=c<8 and 0<=e<8 else -1)
def nm(s):
 r=s>>2;f=(s&3)*2+(r&1);return F[f]+str(r+1)
def tx(p):return "".join(nm(s)for s in p)
def caps(b,side,path,taken,out):
 s=path[-1];p=b[s]
 ds=range(4)if p in(2,4)else(0,1)if p==1 else(2,3)
 for d in ds:
  m=ST[s*4+d];l=JU[s*4+d]
  if m<0 or l<0 or b[l]:continue
  q=b[m]
  if side==0 and q not in(3,4):continue
  if side==1 and q not in(1,2):continue
  cr=(p==1 and l>=28)or(p==3 and l<4)
  b[s]=0;b[m]=0;b[l]=2 if p==1 and cr else 4 if p==3 and cr else p
  path.append(l);taken.append(m)
  if cr:out.append((list(path),list(taken)))
  else:
   n=len(out);caps(b,side,path,taken,out)
   if len(out)==n:out.append((list(path),list(taken)))
  path.pop();taken.pop();b[s]=p;b[m]=q;b[l]=0
def gen(b,side):
 out=[]
 for s in range(32):
  p=b[s]
  if(side==0 and p in(1,2))or(side==1 and p in(3,4)):caps(b,side,[s],[],out)
 if out:return out,1
 q=[]
 for s in range(32):
  p=b[s]
  if(side==0 and p in(1,2))or(side==1 and p in(3,4)):
   ds=range(4)if p in(2,4)else(0,1)if p==1 else(2,3)
   for d in ds:
    t=ST[s*4+d]
    if t>=0 and not b[t]:q.append(([s,t],[]))
 return q,0
def apply(b,path,taken):
 n=b[:];p=n[path[0]];n[path[0]]=0
 for t in taken:n[t]=0
 l=path[-1]
 if p==1 and l>=28:p=2
 elif p==3 and l<4:p=4
 n[l]=p;return n
KV=300
def ev(b,side):
 s=0;mat=0;n=sum(1 for x in b if x)
 for i in range(32):
  p=b[i]
  if not p:continue
  r=i>>2;f=(i&3)*2+(r&1)
  if p==1:v=100+r*7+(3 if 2<=f<=5 else 0)
  elif p==3:v=100+(7-r)*7+(3 if 2<=f<=5 else 0)
  else:v=KV+8-abs(f-3)-abs(r-3)
  m=100 if p in(1,3)else KV
  mat+=m if p in(1,2)else-m
  s+=v if p in(1,2)else-v
 s+=mat*(24-n)//32
 return s if side==0 else-s
MATE=100000;TT={};N=0;CAP=13000
class C(Exception):pass
def srch(b,side,dep,a,be,ncp,ply):
 global N
 N+=1
 if N>=CAP:raise C
 if ncp>=40:return 0
 ao=a;k=(bytes(b),side,ncp);e=TT.get(k)
 if e and e[0]>=dep:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=a:return e[1]
 ms,isc=gen(b,side)
 if not ms:return-MATE+ply
 if dep<=0 and not isc:return ev(b,side)
 om=None
 if e:om=e[3]
 def key(m):
  p,t=m;cr=(b[p[0]]==1 and p[-1]>=28)or(b[p[0]]==3 and p[-1]<4)
  return(0 if om and p==om[0]else 1,-len(t),0 if cr else 1)
 ms.sort(key=key)
 best=-MATE;bm=ms[0];nd=dep-1 if dep>0 else 0
 for p,t in ms:
  v=-srch(apply(b,p,t),1-side,nd,-be,-a,0 if t else ncp+1,ply+1)
  if v>best:best=v;bm=(p,t)
  if v>a:a=v
  if a>=be:break
 fl=1 if best>=be else 2 if best<=ao else 0
 TT[k]=(dep,best,fl,bm)
 return best
def choose(b,side,legal,ncp):
 if len(legal)==1:return legal[0]
 ms,isc=gen(b,side)
 d={tx(p):(p,t)for p,t in ms}
 c=[d[m]for m in legal if m in d]
 if not c:return legal[0]
 best=c[0]
 global N
 N=0;TT.clear()
 for dep in range(1,40):
  try:
   a=-MATE;bs=-MATE;bm=best;sc=[]
   for p,t in c:
    v=-srch(apply(b,p,t),1-side,dep-1,-MATE,-a,0 if t else ncp+1,1)
    sc.append((v,(p,t)))
    if v>bs:bs=v;bm=(p,t)
    if v>a:a=v
   best=bm;sc.sort(key=lambda x:-x[0]);c=[m for _,m in sc]
  except C:break
 return tx(best[0])
def post(p,body):
 req=U.Request(E+p,data=J.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with U.urlopen(req)as r:return J.load(r)
 except Exception as e:sys.exit(f"{p}: {e}")
M={"b":1,"B":2,"w":3,"W":4}
def parse(pos):
 f=pos.split();b=[0]*32
 for i,ch in enumerate(f[0]):b[i]=M.get(ch,0)
 return b,0 if f[1]=="b" else 1,int(f[2])
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  b,side,ncp=parse(g["position"])
  g=post("/move",{"game":g["game"],"move":choose(b,side,g["legal_moves"],ncp)})
 print(g['game'],g['outcome'],g['reason'],file=sys.stderr)
print("done",g.get('wins'),g.get('draws'),g.get('losses'),file=sys.stderr)
