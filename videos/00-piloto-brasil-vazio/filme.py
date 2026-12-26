"""Desenha o filme quadro a quadro.
  python filme.py s 4.5 22 48        -> quadros de teste em cache/
  python filme.py r 0 1920 parte.mp4 -> renderiza do quadro 0 ao 1920
"""
import numpy as np,cv2,json,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
AQUI=os.path.dirname(os.path.abspath(__file__));CACHE=os.path.join(AQUI,'cache');FONTES=os.path.join(AQUI,'..','..','fontes')
Z=np.load(os.path.join(CACHE,'camadas.npz'));M=json.load(open(os.path.join(CACHE,'meta.json')));S=M['S'];WW,HH=M['W'],M['H'];L={k:Z[k] for k in Z.files}
FPS=30;DUR=64
AB=os.path.join(FONTES,'ArchivoBlack-Regular.ttf');IN=os.path.join(FONTES,'Inter-%s.otf')
WHITE=(240,244,250);GOLD=(255,206,122);TEAL=(112,220,205);MUT=(150,168,190);BLUE=(110,190,255)
def F(n,s): return ImageFont.truetype(AB if n=='B' else IN%n,s)
_c={}
def spr(lines,key=None):
    k=repr(lines)
    if k in _c:return _c[k]
    im=Image.new('RGBA',(1100,760),(0,0,0,0));d=ImageDraw.Draw(im);y=10
    for txt,f,s,col,gap in lines:
        x=4
        for seg in (txt if isinstance(txt,list) else [(txt,col)]):
            d.text((x,y),seg[0],font=F(f,s),fill=seg[1]+(255,));x+=d.textlength(seg[0],font=F(f,s))
        y+=int(s*1.16)+gap
    a=np.array(im);b=im.getbbox();a=a[b[1]:b[3],b[0]:b[2]];_c[k]=(a[:,:,2::-1].copy(),a[:,:,3].copy());return _c[k]
def put(fr,sp,x,y,al=1):
    if al<=0.003:return
    c,a=sp;x=int(round(x));y=int(round(y));h,w=a.shape;r=fr[y:y+h,x:x+w];w=r.shape[1];h=r.shape[0]
    m=(a[:h,:w].astype(np.uint16)*int(al*256)>>8).astype(np.uint16)[:,:,None]
    r[:]=((r.astype(np.uint16)*(255-m)+c[:h,:w].astype(np.uint16)*m)//255).astype(np.uint8)
def e(t,a,b):
    u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def win(t,a,b,i=.6,o=.5): return e(t,a,a+i)*(1-e(t,b-o,b))
def tint(m,col,al): # cinza->bgr
    if al<=0:return None
    lut=(np.arange(256)[:,None]*np.array(col[::-1])/255*al).clip(0,255).astype(np.uint8)[None];return cv2.LUT(cv2.merge([m]*3),lut)
cxm,cym=WW/2,HH/2; nc=M['nc'];mn=M['manaus']
# camera: t, foco x,y (buffer), tela x,y, zoom
cam=[(0,cxm,cym,1300,540,.98),(14.5,cxm,cym,1300,540,1.0),(16.5,cxm,cym,1330,540,1.0),(33,cxm,cym,1330,540,1.0),(34.5,cxm,cym,1330,540,1.02),(41,cxm,cym,1330,540,1.05),(43.5,nc[0],nc[1],1300,520,1.55),(50.5,nc[0],nc[1],1300,520,1.62),(57,nc[0],nc[1],1300,520,1.66),(60,cxm,cym,1300,540,1.0),(66,cxm,cym,1300,540,1.02)]
def camera(t):
    for a,b in zip(cam,cam[1:]):
        if t<=b[0]:
            u=e(t,a[0],b[0]);return [p+(q-p)*u for p,q in zip(a[1:],b[1:])]
    return cam[-1][1:]
gx=np.arange(1920,dtype=np.float32)
def sweep(m,edge,soft,left):
    # left=True: revela da direita p/ esquerda
    r=((gx-edge)/soft if left else (edge-gx)/soft).clip(0,1);return (m*r[None]).astype(np.uint8) if r.min()<1 else m
rng=np.random.default_rng(3)
def pts(n,s):
    P=[]
    while len(P)<n:
        q=rng.uniform(16,s-16,2)
        if all(np.hypot(*(q-p))>(s/np.sqrt(n)*.62 if n>10 else 90) for p in P):P.append(q)
    return P
PN=pts(5,330);PS=pts(92,330)
def frame(t):
    fx,fy,sx,sy,z=camera(t);sc=z/S;A=np.float32([[sc,0,sx-fx*sc],[0,sc,sy-fy*sc]])
    W=lambda k:cv2.warpAffine(L[k],A,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(26,14,7) if k=='B' else 0)
    fr=W('B')
    def add(m,col,al):
        nonlocal fr
        q=tint(m,col,al)
        if q is not None: fr=cv2.add(fr,q)
    n=max(win(t,9,34,1.2,1),win(t,42,60.5,2,2)*.34)
    if n>0: add(W('NF'),(26,92,96),n);add(W('NL'),TEAL,min(1,n*1.8)*.9)
    c=win(t,34.6,43,.1,1)
    if c>0:
        add(W('C'),BLUE,c*e(t,34.6,36.5))
    r=win(t,44,59,.1,1)
    if r>0: add(sweep(W('R'),1980-e(t,44,48)*2100,140,True),BLUE,r*.85)
    dl=1-.45*win(t,44,58,1,1)
    edge=1950-e(t,1,7.6)*1500
    if t>1: add(sweep(W('D'),edge,160,True) if t<8 else W('D'),GOLD,dl)
    nn=max(win(t,51.2,58.5,1,1)*1.0,e(t,59,61)*.35)
    if nn>0:add(W('DN'),GOLD,nn)
    # escurece coluna de texto
    dim=win(t,25,33.8,.7,.7)
    if dim>0: fr=cv2.convertScaleAbs(fr,alpha=1-.8*dim)
    fr=(fr*(SH[None,:,None]*(1-dim)+dim)+NZ).astype(np.uint8)
    def T(ls,x,y,a,b,i=.6,o=.5):
        al=win(t,a,b,i,o)
        if al>0: put(fr,spr(ls),x,y+(1-e(t,a,a+i))*18,al)
    x=110
    T([('Cada ponto de luz','B',58,WHITE,0),([('são ',WHITE),('10 mil',GOLD)],'B',58,WHITE,0),('brasileiros.','B',58,WHITE,0)],x,400,1.6,8.4)
    T([('Por que','B',70,WHITE,0),([('quase metade',TEAL)],'B',70,WHITE,0),('do Brasil é','B',70,WHITE,0),('tão vazia?','B',70,WHITE,0)],x,370,9,16)
    if 16.2<t<25.2:
        al=win(t,16.4,24.8)
        put(fr,spr([('REGIÃO NORTE','SemiBold',32,TEAL,0)]),x,240,al)
        for (yy,v,t0,lab,col) in [(320,45.2,17,'do território brasileiro',TEAL),(600,8.5,19.8,'da população',GOLD)]:
            u=e(t,t0,t0+1.5);a2=al*e(t,t0-.2,t0+.3)
            put(fr,spr([(('%.1f%%'%(v*u)).replace('.',','),'B',104,WHITE,0)]),x,yy,a2)
            put(fr,spr([(lab,'Medium',34,MUT,0)]),x,yy+112,a2)
            if a2>0:
                o=fr.copy();cv2.rectangle(o,(x,yy+176),(x+560,yy+194),(66,48,34),-1);cv2.rectangle(o,(x,yy+176),(x+int(560*v/100*u),yy+194),col[::-1],-1);fr=cv2.addWeighted(o,a2,fr,1-a2,0)
    if dim>0:
        put(fr,spr([('Quantos moram em 1 km²?','B',62,WHITE,0)]),500,120,dim)
        for (x0,P,t0,num,lab,col) in [(440,PN,26,'4,5','no Norte',TEAL),(1150,PS,28,'91,8','no Sudeste',GOLD)]:
            a2=dim*e(t,t0-.3,t0+.2)
            if a2<=0:continue
            o=fr.copy();cv2.rectangle(o,(x0,260),(x0+330,590),(50,34,20),-1);cv2.rectangle(o,(x0,260),(x0+330,590),col[::-1],3,cv2.LINE_AA)
            for i,p in enumerate(P):
                q=e(t,t0+.2+1.6*i/len(P),t0+.5+1.6*i/len(P))
                if q>0:
                    ce=(int((x0+p[0])*16),int((260+p[1])*16))
                    if P is PN and i==4: cv2.ellipse(o,(int(x0+p[0]),int(260+p[1])),(8,8),90,0,180,col[::-1],-1,cv2.LINE_AA)
                    else: cv2.circle(o,ce,int(8*16*q),col[::-1],-1,cv2.LINE_AA,4)
            fr=cv2.addWeighted(o,a2,fr,1-a2,0)
            put(fr,spr([(num,'B',96,WHITE,0),('pessoas por km²','Medium',32,MUT,0),(lab,'SemiBold',36,col,0)]),x0,625,a2)
    T([('1','B',50,BLUE,8),('O Brasil foi','B',56,WHITE,0),('ocupado a partir','B',56,WHITE,0),([('do litoral.',BLUE)],'B',56,WHITE,26),('Mais da metade da população','Medium',33,MUT,2),('vive a até 150 km do mar.','Medium',33,MUT,0)],x,330,35,42.6)
    T([('2','B',50,BLUE,8),('Na floresta,','B',56,WHITE,0),([('o rio',BLUE),(' faz papel',WHITE)],'B',56,WHITE,0),('de estrada.','B',56,WHITE,26),('Manaus sozinha reúne 52%','Medium',33,MUT,2),('da população do Amazonas.','Medium',33,MUT,0)],x,330,44.4,51)
    a=win(t,45.8,51)
    if a>0:
        px,py=mn[0]*sc+A[0,2],mn[1]*sc+A[1,2];o=fr.copy();cv2.circle(o,(int(px*16),int(py*16)),int((20+3*np.sin(t*4))*16),(255,255,255),3,cv2.LINE_AA,4);fr=cv2.addWeighted(o,a,fr,1-a,0);put(fr,spr([('Manaus','SemiBold',34,WHITE,0)]),px+26,py-84,a)
    T([('Mas vazio no mapa','B',56,WHITE,0),([('não é vazio de gente.',GOLD)],'B',56,WHITE,30),('17,4 milhões de pessoas','SemiBold',37,WHITE,4),('vivem no Norte. Entre elas,','Medium',33,MUT,2),('753 mil indígenas.','SemiBold',37,WHITE,0)],x-10,350,51.6,58.6)
    T([('Você moraria','B',76,WHITE,0),([('na parte escura?',GOLD)],'B',62,WHITE,0)],x-10,430,59.4,64.6,.7,.1)
    T([('Fonte: IBGE, Censo 2022. Pontos distribuídos em torno da sede de cada município.','Regular',22,(120,138,160),0)],110,1018,1.6,58.6)
    f=min(e(t,0,1),1-e(t,63.2,63.95))
    return cv2.convertScaleAbs(fr,alpha=f) if f<1 else fr
NZ=np.random.default_rng(1).random((1080,1920,1),dtype=np.float32)
u=(np.arange(1920)-250)/600;SH=(.42+.58*(np.clip(u,0,1)**2*(3-2*np.clip(u,0,1)))).astype(np.float32)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for t in map(float,sys.argv[2:]): cv2.imwrite(os.path.join(CACHE,'quadro_%05.1f.jpg'%t),frame(t),[1,88])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);out=sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-threads','1','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename(out+'.tmp.mp4',out)
