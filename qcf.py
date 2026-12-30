import json,struct,re,sys,io,collections
from multiprocessing import Pool
import numpy as np
from shapely.geometry import LineString
from fontTools.ttLib import TTFont
R='/tmp/q/v_quran-qcf4/package/'
PG=[json.load(open(R+f'pages/{p:03d}.json')) for p in range(1,605)]
OUT='/home/claude/prayer-times-app/app/src/main/assets/m/'
TOL=.0055
def flat(gs,name):
  """contours as dense polylines (em units)"""
  g=gs[name];co,ends,fl=g.getCoordinates(gs);res=[];s=0
  for e in ends:
    pts=[(co[i][0],co[i][1],fl[i]&1) for i in range(s,e+1)];s=e+1
    if len(pts)<3:continue
    q=[]
    for i,(x,y,on) in enumerate(pts):
      px,py,po=pts[i-1]
      if not on and not po:q.append(((x+px)/2,(y+py)/2,1))
      q.append((x,y,on))
    k=next((i for i,a in enumerate(q) if a[2]),0);q=q[k:]+q[:k]+[q[k]];o=[q[0][:2]];i=1
    while i<len(q):
      if q[i][2]:o.append(q[i][:2]);i+=1
      else:
        a,b,c=o[-1],q[i],q[i+1]
        for t in(.2,.4,.6,.8,1):o.append(((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]))
        i+=2
    res.append(o)
  return res
def zz(v):
  v=(v<<1)^(v>>31);b=b''
  while v>127:b+=bytes([v&127|128]);v>>=7
  return b+bytes([v])
def enc(cs,em):
  out=[];n=0;x0=y0=0
  for c in cs:
    a=np.array(c)/em
    if np.ptp(a[:,0])<.004 and np.ptp(a[:,1])<.004:continue
    m=len(a)//2
    s=list(LineString(a[:m+1]).simplify(TOL).coords)[:-1]+list(LineString(a[m:]).simplify(TOL).coords)[:-1]
    r=[(round(x*1000),round(y*1000)) for x,y in s]
    if len(r)<3:continue
    b=zz(len(r))
    for x,y in r:b+=zz(x-x0)+zz(y-y0);x0,y0=x,y
    out.append(b);n+=len(r)
  return zz(len(out))+b''.join(out),n
def page(args):
  fn,ps=args;res=[]
  F={}
  def font(n):
    if n not in F:f=TTFont(R+f'fonts-woff2/{n}_W.woff2') if n!='QCF4_QBSML' else TTFont(R+'fonts-woff2/QCF4_QBSML.woff2');F[n]=(f,f['glyf'],f.getBestCmap(),f['hmtx'],f['head'].unitsPerEm)
    return F[n]
  for p in ps:
    b=b'';np_=0;L=PG[p-1]['lines'];b+=bytes([len(L)])
    for l in L:
      T={'surah_header':2,'bismillah':1};k=max(T.get(w['type'],0) for w in l['words']);b+=bytes([k,len(l['words'])])
      for w in l['words']:
        f,g,cm,hm,em=font(w['font']);nm=cm[w['code']];adv=hm[nm][0]
        d,n=enc(flat(g,nm),em);np_+=n
        b+=bytes([{'end':1,'quarter':2}.get(w['type'],0)])+zz(round(adv/em*1000))+d
    open(OUT+f'{p}.bin','wb').write(b);res.append((p,len(b),np_))
  return res
if __name__=='__main__':
  import os,zlib;os.makedirs(OUT,exist_ok=True)
  by=collections.defaultdict(list)
  for i,p in enumerate(PG,1):by[p['font']].append(i)
  if len(sys.argv)>1:by={k:v for k,v in by.items() if 52 in v}
  with Pool() as P:r=sum(P.map(page,by.items(),chunksize=1),[])
  z=sum(len(zlib.compress(open(OUT+f'{p}.bin','rb').read(),9)) for p,_,_ in r)
  print(len(r),'bytes',sum(x[1] for x in r),'z',z,'pts/page',sum(x[2] for x in r)//len(r))
