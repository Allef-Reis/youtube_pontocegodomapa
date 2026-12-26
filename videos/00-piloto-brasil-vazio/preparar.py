"""Gera as camadas do mapa (luzes, rios, litoral). Rode dados/baixar_dados.py antes."""
import os,sys,json,numpy as np,csv,cairocffi as cairo,cv2,pickle
from shapely.geometry import shape,Point,LineString,MultiLineString
from shapely.ops import unary_union,transform
from pyproj import Transformer
T=Transformer.from_crs(4326,5880,always_xy=True).transform
AQUI=os.path.dirname(os.path.abspath(__file__));RAIZ=os.path.join(AQUI,'..','..')
D=os.path.join(RAIZ,'dados','baixados');CACHE=os.path.join(AQUI,'cache');os.makedirs(CACHE,exist_ok=True)
pop={};sede={}
for r in csv.DictReader(open(os.path.join(RAIZ,'dados','municipios_2022.csv'),encoding='utf8')):
    pop[r['codigo_ibge']]=int(r['populacao_2022']);sede[r['codigo_ibge']]=(float(r['longitude']),float(r['latitude']))
assert sum(pop.values())==203080756, 'total diferente do Censo 2022'
st=json.load(open(os.path.join(D,'brazil-states.geojson'),encoding='utf8'))
states={}
for f in st['features']: states[f['properties']['sigla']]=transform(T,shape(f['geometry']).buffer(0)).simplify(1500)
NS=['AC','AM','RR','PA','AP','RO','TO']
br=unary_union([g.buffer(1500) for g in states.values()]).buffer(-1500)
norte=unary_union([states[k].buffer(1500) for k in NS]).buffer(-1500)
w=json.load(open(os.path.join(D,'ne_50m_admin_0_countries.geojson'),encoding='utf8'))
from shapely.geometry import box
nb=[]
for f in w['features']:
    if f['properties']['CONTINENT']=='South America' and f['properties']['ADM0_A3']!='BRA' or f['properties']['ADM0_A3']=='FRA':
        g=shape(f['geometry']).buffer(0).intersection(box(-85,-40,-30,14))
        if not g.is_empty: nb.append(transform(T,g))
nbu=unary_union(nb)
big=max(br.geoms,key=lambda g:g.area) if br.geom_type!='Polygon' else br
coast=LineString(big.exterior.coords).difference(nbu.buffer(45000))
if coast.geom_type!='LineString': coast=MultiLineString([c for c in coast.geoms if c.length>150000])
# populacao ate 150km
near=0;tot=0
P={}
for k,v in pop.items():
    if k not in sede: continue
    x,y=T(*sede[k]);P[k]=(x,y);tot+=v
    if coast.distance(Point(x,y))<150000: near+=v
print('pop ate 150km',near/tot,near)
riv=json.load(open(os.path.join(D,'ne_50m_rivers_lake_centerlines.geojson'),encoding='utf8'));R=[]
for f in riv['features']:
    g=shape(f['geometry'])
    if g.is_empty: continue
    g=g.intersection(box(-80,-16,-46,6))
    if g.is_empty: continue
    g=transform(T,g).intersection(norte.buffer(20000))
    if not g.is_empty: R.append((g,f['properties'].get('name'),f['properties']['scalerank']))
print(len(R),[r[1] for r in R])
# buffer raster
S=1.75; # px buffer por px de tela em zoom 1
minx,miny,maxx,maxy=big.bounds; cx=(minx+maxx)/2;cy=(miny+maxy)/2
k=930/(maxy-miny)*S; W,H=int(1920*S*1.15),int(1080*S*1.15)
def X(x,y): return (x-cx)*k+W/2, -(y-cy)*k+H/2
def path(c,g):
    gs=getattr(g,'geoms',[g])
    for a in gs:
        if a.geom_type=='Polygon':
            for r in [a.exterior,*a.interiors]:
                for i,q in enumerate(r.coords): (c.move_to if i==0 else c.line_to)(*X(*q[:2]))
                c.close_path()
        elif a.geom_type=='LineString':
            for i,q in enumerate(a.coords): (c.move_to if i==0 else c.line_to)(*X(*q[:2]))
        elif hasattr(a,'geoms'): path(c,a)
def surf(fn,bg=(0,0,0)):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);c=cairo.Context(s);c.set_source_rgb(*bg);c.paint();c.set_line_join(cairo.LINE_JOIN_ROUND);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD);fn(c);s.flush()
    return np.frombuffer(s.get_data(),np.uint8).reshape(H,s.get_stride()//4,4)[:,:W,:3].copy()
h=lambda x:tuple(int(x[i:i+2],16)/255 for i in(1,3,5))
def base(c):
    path(c,nbu);c.set_source_rgb(*h('#0c1829'));c.fill()
    path(c,br);c.set_source_rgb(*h('#16283f'));c.fill()
    for g in states.values(): path(c,g)
    c.set_source_rgb(*h('#2c4462'));c.set_line_width(2);c.stroke()
B=surf(base,h('#070e1a'))
def fN(c): path(c,norte);c.set_source_rgb(1,1,1);c.fill()
def lN(c): path(c,norte);c.set_source_rgb(1,1,1);c.set_line_width(5);c.stroke()
NF=surf(fN)[:,:,0];NL=surf(lN)[:,:,0]
def fc(c): path(c,coast);c.set_source_rgb(1,1,1);c.set_line_width(9);c.stroke()
C=surf(fc)[:,:,0]
def fr(c):
    for g,n,sr in R: path(c,g);c.set_source_rgb(1,1,1);c.set_line_width(9 if n and 'Amazon' in n else 5);c.stroke()
RV=surf(fr)[:,:,0]
rng=np.random.default_rng(7);dots=[]
# distribuicao proporcional: total de 20.308 pontos, resto maior dentro da UF
import collections
uf=collections.defaultdict(list)
for kk in P: uf[kk[:2]].append(kk)
for u,l in uf.items():
    q=np.array([pop[i]/1e4 for i in l]);n=np.floor(q).astype(int);r=int(round(q.sum()))-n.sum()
    n[np.argsort(-(q-n))[:r]]+=1
    for i,m in zip(l,n):
        sd=2500+1900*np.sqrt(m)
        for a,b in rng.normal(0,sd,(m,2)): dots.append((*X(P[i][0]+a,P[i][1]+b),u[0]=='1'))
print('pontos',len(dots),sum(d[2] for d in dots))
def fd(only):
    def f(c):
        c.set_operator(cairo.OPERATOR_ADD)
        for x,y,nn in dots:
            if only and not nn: continue
            c.arc(x,y,2.1,0,6.3);c.set_source_rgba(1,1,1,.62);c.fill()
    return f
def glow(m):
    s=cv2.resize(m,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(s,(0,0),4);g2=cv2.GaussianBlur(s,(0,0),14)
    g=cv2.addWeighted(g,1.3,g2,1.0,0);return cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
D=surf(fd(False))[:,:,0];DN=surf(fd(True))[:,:,0]
np.savez(os.path.join(CACHE,'camadas.npz'),B=B,NF=NF,NL=cv2.max(NL,glow(NL)//2),C=cv2.add(C,glow(C)),R=cv2.add(RV,glow(RV)//2),D=cv2.add(D,glow(D)),DN=cv2.add(DN,glow(DN)))
mx,my=X(*P['1302603']);json.dump(dict(W=W,H=H,S=S,manaus=[mx,my],nc=X(norte.centroid.x,norte.centroid.y)),open(os.path.join(CACHE,'meta.json'),'w'));print(mx,my)
