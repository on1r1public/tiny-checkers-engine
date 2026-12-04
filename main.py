# Checkers engine (English draughts,3-move ballots).
import json,os,urllib.request as uq
U = os.environ["MAKEFUN_ENV_URL"]
def post(p,b):
  return json.load(uq.urlopen(uq.Request(U+p,data=json.dumps(b).encode(),
                                         headers={"content-type": "application/json"})))
def S(f,r):
  return r*4+f//2 if 0<=f<8 and 0<=r<8 else -1
R = [i//4 for i in range(32)]
F = [(i%4)*2+(i//4)%2 for i in range(32)]
JP = [tuple((S(F[i]+a,R[i]+d),S(F[i]+2*a,R[i]+2*d))
            for a,d in ((-1,1),(1,1),(-1,-1),(1,-1))) for i in range(32)]
DIRS = {'b': (0,1),'w': (2,3),'B': range(4),'W': range(4)}
MP,KP = [],[]
for i in range(32):
  m = R[i]*R[i]*3//4+(4 if F[i] in (3,4) else 2 if F[i] in (2,5) else 0)
  if R[i]==0:
    m+= 7+(5 if i in (1,3) else 0)
  MP.append(100+m)
  KP.append(225+max(0,6 - (abs(F[i] - 3.5)+abs(R[i] - 3.5))))
VAL = {'b': MP,'B': KP,
       'w': [-MP[31 - i] for i in range(32)],'W': [-KP[31 - i] for i in range(32)]}
NM = ["abcdefgh"[F[i]]+str(R[i]+1) for i in range(32)]
def jumps(b,i,p,path,out):
  grew = False
  for d in DIRS[p]:
    m,l = JP[i][d]
    if m>=0 and l>=0 and b[m]!='.' and b[m].lower()!=p.lower() and b[l]=='.':
      grew = True
      cap,b[m],b[l],b[i] = b[m],'.',p,'.'
      if p in 'bw' and R[l]==7*(p=='b'):
        out.append(tuple(path+[l]))
      else:
        jumps(b,l,p,path+[l],out)
      b[i],b[l],b[m] = p,'.',cap
  if not grew and len(path)>1:
    out.append(tuple(path))
def gen(b,side):
  caps = []
  for i,p in enumerate(b):
    if p!='.' and p.lower()==side:
      jumps(b,i,p,[i],caps)
  if caps:
    return caps
  return [(i,t) for i,p in enumerate(b)
          if p!='.' and p.lower()==side
          for d in DIRS[p] if (t := JP[i][d][0])>=0 and b[t]=='.']
def apply(b,mv):
  b = b[:]
  p,caps = b[mv[0]],0
  b[mv[0]] = '.'
  for a,c in zip(mv,mv[1:]):
    if abs(R[a] - R[c])==2:
      b[((R[a]+R[c])//2)*4+(F[a]+F[c])//4] = '.'
      caps+= 1
  if p=='b' and R[mv[-1]]==7:
    p = 'B'
  elif p=='w' and R[mv[-1]]==0:
    p = 'W'
  b[mv[-1]] = p
  return b,caps
def ev(b):
  s=sum(VAL[p][i] for i,p in enumerate(b) if p!='.')
  return s+s*(24-sum(p!='.' for p in b))//64
INF = 10**7
TT,ND,BG = {},[0],[10000]
class Abort(Exception):
  pass
def ab(b,side,depth,al,be,ply,ncp,plies):
  if ncp>=40 or plies>=400:
    return 0
  sg = 1 if side=='b' else -1
  ms = gen(b,side)
  if not ms:
    return -INF+ply
  if depth<=0 and abs(R[ms[0][0]] - R[ms[0][1]])!=2:
    return sg*ev(b)
  ND[0]+= 1
  if ND[0]>BG[0]:
    raise Abort
  ky = (''.join(b),side)
  e = TT.get(ky)
  if depth>0 and e and e[0]>=depth:
    val,fl = e[1],e[2]
    if fl==0 or (fl==1 and val>=be) or (fl==2 and val<=al):
      return val
    if fl==1:
      al = val
    else:
      be = val
  ttm = e[3] if e else None
  ms.sort(key=lambda mv: -((1<<24) if mv==ttm else (len(mv) - 1)*64 if abs(R[mv[0]] - R[mv[1]])==2 else 0))
  nxt = 'w' if side=='b' else 'b'
  best,bestv,fl = None,-INF,2
  for mv in ms:
    nb,caps = apply(b,mv)
    v = -ab(nb,nxt,depth - 1,-be,-al,ply+1,0 if caps else ncp+1,plies+1)
    if v>bestv:
      bestv,best = v,mv
    if v>al:
      al,fl = v,0
    if al>=be:
      fl = 1
      break
  if depth>0 and len(TT)<300000:
    TT[ky] = (depth,bestv,fl,best)
  return bestv
def choose(b,side,ncp,plies):
  ms = gen(b,side)
  if len(ms)==1:
    return ms[0]
  BG[0] = 10000>>(plies>=200)
  ND[0] = 0
  best,depth,bv = ms[0],2,0
  nxt = 'w' if side=='b' else 'b'
  while depth<=40 and bv<=INF//2:
    try:
      al,bv,bm = -INF,-INF,None
      for mv in ms:
        nb,caps = apply(b,mv)
        v = -ab(nb,nxt,depth - 1,-INF,-al,1,0 if caps else ncp+1,plies+1)
        if v>bv:
          bv,bm = v,mv
        if v>al:
          al = v
    except Abort:
      break
    best = bm
    ms = [bm]+[m for m in ms if m!=bm]
    depth+= 1
  return best
while (g := post("/game",{}))["status"]!="done":
  while g["status"]=="your_move":
    f = g["position"].split()
    mv = choose(list(f[0]),f[1],int(f[2]),g["plies"])
    g = post("/move",{"game": g["game"],"move": "".join(NM[s] for s in mv)})
