import json,struct,re,io,sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
B='/tmp/q/v_quran-madina-html/package/assets/db/v2/'
F=TTFont(B+'madina-qmh.woff2');F.flavor=None;b=io.BytesIO();F.save(b);face=hb.Face(b.getvalue());font=hb.Font(face)
J=json.load(open(B+'Madina-1441H.json'))
def feats(s):
  d={}
  for kv in filter(None,s.split(',')):
    p=kv.split('=');d[p[0]]=int(p[1]) if len(p)>1 else 1
  return d
def shape(t,fs):
  u=hb.Buffer();u.add_str(t);u.direction='rtl';u.script='Arab';u.language='ar';hb.shape(font,u,feats(fs))
  x=0;g=[]
  for i,p in zip(u.glyph_infos,u.glyph_positions):
    g.append((i.codepoint,x+p.x_offset,p.y_offset));x+=p.x_advance
  return g,x
pages=[{} for _ in range(604)];texts=[]
for si,s in enumerate(J['suras']):
  for ai,a in enumerate(s['ayas']):
    for pr in a['p'] if isinstance(a.get('p'),list) else [a]:
      for r in pr['r']:
        pages[pr['p']-1].setdefault(r['l'],[]).append((si,ai,r))
        if ai>=1:texts.append((si+1,ai,r['t']))

# رقم الآية: بناخد الأرقام بس من رسم الخط (أول 15 مسار هم الإطار القديم)، والإطار الجديد من frame.py
sys.path.insert(0,'/tmp')
from frame import FRAME
MARKS={F.getGlyphOrder()[shape('\u06dd'+''.join(chr(0x660+int(c)) for c in str(n)),'')[0][0][0]] for n in range(1,287)}
def digits(ops):
  cs=[];cur=[]
  for o in ops:
    if o[0]=='moveTo' and cur:cs.append(cur);cur=[]
    cur.append(o)
  cs.append(cur);assert len(cs)>15
  return [o for c in cs[15:] if len({q for _,a in c for q in a})>1 for o in c]
def build(out):
  gs=F.getGlyphSet();order=F.getGlyphOrder();idx={};paths=[];rowsall=[];missing=0;ext=[];err=[]
  def gi(g):
    if g not in idx:
      pen=DecomposingRecordingPen(gs);gs[order[g]].draw(pen);idx[g]=len(paths);paths.append(digits(pen.value) if order[g] in MARKS else pen.value)
    return idx[g]
  for p in range(604):
    rows=[]
    for li,row in enumerate(J['lines'][p],1):
      k=row['k'];z=row.get('z',1);c=row.get('c',1);words=[]
      for _,_,r in pages[p].get(li,[]):
        j=0;fs=r.get('f') or [];gg=r.get('g') or []
        for t in r['t'].split(' '):
          f=fs[j] if j<len(fs) and fs[j] else ''
          if k!='text':
            f=gg[j] if j<len(gg) and gg[j] is not None else ','.join(x for x in f.split(',') if x[:1]=='z')
          j+=1
          if t:words.append((t,f))
      G=[];n=len(words);sh=[shape(t,f) for t,f in words]
      if any(g[0]==0 for s,_ in sh for g in s):missing+=1
      s=row.get('s') if k=='text' else None
      if s is None: s=[font.get_nominal_glyph(32) and shape(' ','')[1]/1000]*(n-1)
      assert len(s)==n-1,(p+1,li,len(s),n)
      adv=[a/1000 for _,a in sh];tot=(sum(adv)+sum(s))*z
      if k=='text':err.append((abs(tot-row['w']),p+1,li))
      right=15.6282/2+tot/2;x=right;X=row.get('x',1)
      for i,((t,_),(g,_a)) in enumerate(zip(words,sh)):
        mk='\u06dd' in t;cc=1 if mk or k!='text' else c;w=adv[i]*z
        left=x-w
        o=left+w if i==0 else left if i==n-1 else left+w/2
        for a,gx,gy in g:
          xx=left+gx/1000*z;xx=o+(xx-o)*cc;xx=7.8141+(xx-7.8141)*X
          G.append((gi(a)|(0x8000 if mk else 0),round(xx*1000),round(gy*z)))
        x=left-(s[i]*z if i<n-1 else 0)
      rows.append(({'text':0,'bism':1,'sura':2}[k],round(z*10000),round(c*X*10000),G))
    rowsall.append(rows)
  # صفحات «خط كبير»: نفس الكلمات بعرضها الطبيعي، والبرنامج بيوزعها على السطور
  flow=io.BytesIO();foff=[]
  for p in range(604):
    foff.append(flow.tell());ws=[]
    for li,row in enumerate(J['lines'][p],1):
      k={'text':0,'bism':1,'sura':2}[row['k']]
      for _,_,r in pages[p].get(li,[]):
        fs=r.get('f') or [];gg=r.get('g') or []
        for j,t in enumerate(r['t'].split(' ')):
          if not t:continue
          f=gg[j] if j<len(gg) and gg[j] is not None else ','.join(x for x in ((fs[j] if j<len(fs) else '') or '').split(',') if x[:1]=='z')
          s,a=shape(t,f);ws.append((k,'\u06dd' in t,a,[(gi(q),x,y) for q,x,y in s]))
    flow.write(struct.pack('>h',len(ws)))
    for k,mk,a,s in ws:
      flow.write(struct.pack('>bhh',k+(4 if mk else 0),round(a),len(s)))
      for q in s:flow.write(struct.pack('>hhh',q[0],round(q[1]),round(q[2])))
  assert len(MARKS)==286;paths.extend(FRAME)
  b=io.BytesIO();W=lambda f,*a:b.write(struct.pack('>'+f,*a))
  W('i',len(paths))
  for ops in paths:
    W('h',len(ops))
    for op,a in ops:
      code={'moveTo':0,'lineTo':1,'curveTo':2,'qCurveTo':3,'closePath':4,'endPath':4}[op]
      assert code!=3 and (code!=2 or len(a)==3)
      W('b',code)
      for pt in a:W('hh',round(pt[0]),round(pt[1]))
  offs=[]
  body=io.BytesIO()
  for rows in rowsall:
    offs.append(body.tell());body.write(struct.pack('>b',len(rows)))
    for k,z,c,G in rows:
      body.write(struct.pack('>bhhh',k,z,c,len(G)))
      for g in G:body.write(struct.pack('>Hhh',*g))
  for o in offs:W('i',o)
  b.write(body.getvalue())
  fl=b.tell()
  for o in foff:W('i',o)
  b.write(flow.getvalue());W('i',fl)
  open(out,'wb').write(b.getvalue())
  import zlib
  print('glyphs',len(paths),'bytes',b.tell(),'z',len(zlib.compress(b.getvalue(),9)),'missing',missing,'worst width err',sorted(err)[-3:],'maxglyph idx ok',len(paths)<32768)
