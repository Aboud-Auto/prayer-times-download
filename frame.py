# إطار رقم الآية: رسم أصلي (وحدة = 1/1000 من حجم الخط، المركز 432,264)
CX,CY=432,264
def mir(segs): return [[(-x,y) for x,y in s] for s in segs]
def flip(seg): return seg[::-1]
R=[[(0,652),(26,590),(82,548),(136,496)],[(172,462),(196,430),(206,384)],[(322,316),(392,180),(392,0)],[(392,-180),(322,-316),(214,-394)],[(204,-444),(168,-486),(122,-512)],[(84,-540),(38,-556),(0,-590)]]
def silhouette():
  ops=[('moveTo',[(0,652)])]
  first=R[0];ops.append(('curveTo',first[1:]))
  for s in R[1:]:ops.append(('curveTo',s))
  left=[(0,652)]+first[1:]+[p for s in R[1:] for p in s]
  pts=[(-x,y) for x,y in left][::-1]
  for i in range(1,len(pts),3):ops.append(('curveTo',pts[i:i+3]))
  return ops+[('closePath',())]
def ell(rx,ry,cx=0,cy=0):
  k=.5523
  return [('moveTo',[(cx+rx,cy)]),('curveTo',[(cx+rx,cy+ry*k),(cx+rx*k,cy+ry),(cx,cy+ry)]),('curveTo',[(cx-rx*k,cy+ry),(cx-rx,cy+ry*k),(cx-rx,cy)]),('curveTo',[(cx-rx,cy-ry*k),(cx-rx*k,cy-ry),(cx,cy-ry)]),('curveTo',[(cx+rx*k,cy-ry),(cx+rx,cy-ry*k),(cx+rx,cy)]),('closePath',())]
def curl(cx,cy,r,a0,turn,sg):
  import math
  n=7;ops=[];pt=lambda t:(sg*(cx+r*(1-.72*t)*math.cos(a0+turn*t)),cy+r*(1-.72*t)*math.sin(a0+turn*t))
  ops.append(('moveTo',[pt(0)]));h=1/n
  for i in range(n):
    t=i*h;e=1e-4;d=lambda t:((pt(t+e)[0]-pt(t-e)[0])/(2*e),(pt(t+e)[1]-pt(t-e)[1])/(2*e))
    p,q=pt(t),pt(t+h);u,v=d(t),d(t+h)
    ops.append(('curveTo',[(p[0]+u[0]*h/3,p[1]+u[1]*h/3),(q[0]-v[0]*h/3,q[1]-v[1]*h/3),q]))
  return ops
def lines():
  L=[]
  for sg in(1,-1):
    for s in(1,-1):
      k=1 if s==1 else .93
      f=lambda ops:[(o,[(x,s*y*k) for x,y in a]) if a else (o,a) for o,a in ops]
      L+=f(curl(62,342,52,-1.9,6.6,sg));L+=f(curl(158,312,48,2.6,-6.4,sg));L+=f(curl(246,246,38,2.3,-5.6,sg))
      L+=f([('moveTo',[(0,300)]),('curveTo',[(sg*20,350),(sg*14,390),(0,420)])])
      L+=f([('moveTo',[(sg*200,378)]),('curveTo',[(sg*130,410),(sg*60,404),(0,430)])])
    L+=[('moveTo',[(0,560)]),('curveTo',[(sg*26,520),(sg*74,500),(sg*92,462)]),('curveTo',[(sg*70,452),(sg*30,462),(0,430)])]
    L+=[('moveTo',[(0,470)]),('curveTo',[(sg*22,484),(sg*24,510),(0,530)])]
    L+=[('moveTo',[(sg*110,-452)]),('curveTo',[(sg*70,-436),(sg*34,-450),(0,-500)])]
  return L
def shift(ops):return [(o,[(x+CX,y+CY) for x,y in a]) for o,a in ops]
FRAME=[shift(silhouette()),shift(ell(366,250)),shift(lines())]
