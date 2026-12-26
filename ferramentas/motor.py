"""Motor de vídeo do Ponto Cego do Mapa, para reaproveitar de um vídeo para o outro.

Cada vídeo escreve só o próprio filme.py (cenas e câmera) e usa daqui:
  Cam, interp_cam   câmera (lon, lat, zoom em pixels por grau de latitude) e voo entre câmeras
  Quadro            camada vetorial (Cairo): terra, áreas, linhas, pontos, anéis
  luzes()           milhares de pontos de luz com brilho (OpenCV), como as cidades no mapa
  spr(), put(), L() textos (PIL) em sprites com transparência
  conta()           a assinatura do canal: uma conta escrita passo a passo, com a fonte embaixo
  barras(), relogio(), escurecer(), coluna(), grao()
  Tempos            lê cache/tempos.json e dá início e fim de cada fala: I(bloco, n), Z(bloco, n)
  rodar()           linha de comando: q (quadros de teste), r (render de um trecho), dur
Projeção equirretangular com um cosseno fixo, escolhido por vídeo (configurar(lat0)).
"""
import os, sys, math, json, shutil, subprocess
import numpy as np, cv2, cairo
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import box
from shapely.affinity import affine_transform
from shapely.ops import substring

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FONTES = os.path.join(RAIZ, 'fontes')
W, H, FPS = 1920, 1080, 30
COS = math.cos(math.radians(-15))
def configurar(lat0):
    global COS; COS = math.cos(math.radians(lat0))

# ---------- cores (identidade do canal; RGB 0..1 para o Cairo, 0..255 para PIL e OpenCV) ----------
def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
FUNDO, TERRA, LUZ, FOCO, AGUA, TEXTO = map(hexrgb, ['070E1A', '16283F', 'FFCE7A', '70DCCD', '6EBEFF', 'F0F4FA'])
MUTED, DIVISA, ALERTA, QUENTE = map(hexrgb, ['8DA2BE', '3A5A82', 'FF7A6B', 'FF9A4D'])
def rgb(c): return tuple(int(round(x * 255)) for x in c)
BRANCO, OURO, TURQ, AZUL, CINZA, VERM, LARANJA = map(rgb, [TEXTO, LUZ, FOCO, AGUA, MUTED, ALERTA, QUENTE])
VERDE = (120, 214, 140)

# ---------- tempo ----------
def e(t, a, b):
    """Rampa suave de 0 (antes de a) a 1 (depois de b)."""
    u = min(1, max(0, (t - a) / (b - a))) if b > a else float(t >= a); return u * u * (3 - 2 * u)
def win(t, a, b, i=0.6, o=0.5):
    """Janela: entra em a (com i s de fade) e sai em b (com o s de fade)."""
    return e(t, a, a + i) * (1 - e(t, b - o, b))

class Tempos:
    def __init__(s, pasta, final=20.0):
        tp = json.load(open(os.path.join(pasta, 'cache', 'tempos.json'), encoding='utf8'))
        s.falas = {(f['bloco'], f['n']): f for f in tp['falas']}
        s.lista = tp['falas']; s.final = final
        s.dur = tp['duracao'] + final - 4.0        # narrar.py já deixa 4 s depois da última fala
    def I(s, b, n=0): return s.falas[(b, n)]['inicio']
    def Z(s, b, n=-1):
        if n < 0: n = max(k for (bb, k) in s.falas if bb == b)
        return s.falas[(b, n)]['fim']
    def bloco(s, b): return s.I(b, 0)
    def blocos(s):
        vistos = []
        for f in s.lista:
            if f['bloco'] not in vistos: vistos.append(f['bloco'])
        return vistos

# ---------- câmera ----------
class Cam:
    def __init__(s, lon, lat, zoom): s.lon, s.lat, s.zoom = lon, lat, zoom
    def xy(s, lon, lat): return W / 2 + (lon - s.lon) * COS * s.zoom, H / 2 - (lat - s.lat) * s.zoom
    def lonlat(s, x, y): return s.lon + (x - W / 2) / (COS * s.zoom), s.lat - (y - H / 2) / s.zoom
    def matriz(s): return [COS * s.zoom, 0, 0, -s.zoom, W / 2 - s.lon * COS * s.zoom, H / 2 + s.lat * s.zoom]
    def caixa(s, margem=0.15):
        dl = (W / 2) / (COS * s.zoom) * (1 + margem); dt = (H / 2) / s.zoom * (1 + margem)
        return box(s.lon - dl, s.lat - dt, s.lon + dl, s.lat + dt)

def foco(lon, lat, zoom, dx=0, dy=0):
    """Câmera que põe (lon, lat) em (960 + dx, 540 + dy) na tela."""
    return Cam(lon - dx / (COS * zoom), lat + dy / zoom, zoom)

def enquadrar(g, margem=0.12, dx=0, largura=W, altura=H):
    """Câmera que mostra a geometria inteira, com margem, centrada em 960 + dx."""
    x0, y0, x1, y1 = g.bounds
    z = min((largura * (1 - 2 * margem)) / ((x1 - x0) * COS), (altura * (1 - 2 * margem)) / (y1 - y0))
    return foco((x0 + x1) / 2, (y0 + y1) / 2, z, dx)

def interp_cam(a, b, u):
    """Zoom em escala logarítmica, e o centro acompanha o zoom (parece um voo, não um deslize)."""
    za, zb = math.log(a.zoom), math.log(b.zoom)
    z = math.exp(za + (zb - za) * u)
    v = (1 / a.zoom - 1 / z) / (1 / a.zoom - 1 / b.zoom) if abs(zb - za) > 1e-6 else u
    return Cam(a.lon + (b.lon - a.lon) * v, a.lat + (b.lat - a.lat) * v, z)

def trilho(chaves):
    """chaves: [(t, Cam)], em ordem. Devolve camera(t), que voa de uma chave à próxima."""
    chaves = sorted(chaves, key=lambda k: k[0])
    def camera(t):
        if t <= chaves[0][0]: return chaves[0][1]
        for (ta, ca), (tb, cb) in zip(chaves, chaves[1:]):
            if t <= tb: return interp_cam(ca, cb, e(t, ta, tb))
        return chaves[-1][1]
    return camera

# ---------- geometria ----------
_simp = {}
def simplificada(g, zoom):
    faixa = round(math.log2(max(zoom, 1)) * 3); k = (id(g), faixa)
    if k not in _simp: _simp[k] = (g, g.simplify(0.5 / (2 ** (faixa / 3)), preserve_topology=False))
    return _simp[k][1]

def projetar(g, cam):
    if g is None or g.is_empty: return None
    g = simplificada(g, cam.zoom); cx = cam.caixa()
    if not g.intersects(cx): return None
    return affine_transform(g.intersection(cx), cam.matriz())

def caminho(ctx, g):
    if g is None or g.is_empty: return
    t = g.geom_type
    if t == 'Polygon':
        for anel in [g.exterior, *g.interiors]:
            c = list(anel.coords)
            if not c: continue
            ctx.move_to(*c[0])
            for p in c[1:]: ctx.line_to(*p)
            ctx.close_path()
    elif t in ('LineString', 'LinearRing'):
        c = list(g.coords)
        if not c: return
        ctx.move_to(*c[0])
        for p in c[1:]: ctx.line_to(*p)
    elif hasattr(g, 'geoms'):
        for a in g.geoms: caminho(ctx, a)

def trecho(linha, u0, u1):
    if linha is None or u1 <= u0 + 1e-6: return None
    return substring(linha, u0, min(1, u1), normalized=True)

def mover(g, dlon, dlat):
    from shapely.affinity import translate
    return translate(g, dlon, dlat)

# ---------- quadro vetorial ----------
class Quadro:
    def __init__(s, cam, fundo=FUNDO):
        s.cam = cam
        s.sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); s.ctx = cairo.Context(s.sup)
        s.ctx.set_line_join(cairo.LINE_JOIN_ROUND); s.ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        s.ctx.set_source_rgb(*fundo); s.ctx.paint()
    def area(s, g, cor, alpha=1.0, borda=None, largura=2.0, tracejado=None):
        if g is None or alpha <= 0: return
        p = projetar(g, s.cam)
        if p is None: return
        ctx = s.ctx; ctx.set_source_rgba(*cor, alpha); caminho(ctx, p)
        if borda:
            ctx.fill_preserve(); ctx.set_source_rgba(*borda); ctx.set_line_width(largura)
            if tracejado: ctx.set_dash(tracejado)
            ctx.stroke(); ctx.set_dash([])
        else: ctx.fill()
    def contorno(s, g, cor, largura=2.0, alpha=1.0, tracejado=None):
        if g is None or alpha <= 0: return
        s.linha(g.boundary if 'Polygon' in g.geom_type else g, cor, largura, alpha, tracejado)
    def linha(s, g, cor, largura=2.0, alpha=1.0, tracejado=None):
        if g is None or alpha <= 0: return
        p = projetar(g, s.cam)
        if p is None: return
        ctx = s.ctx; ctx.set_line_width(largura); ctx.set_source_rgba(*cor, alpha)
        if tracejado: ctx.set_dash(tracejado)
        caminho(ctx, p); ctx.stroke(); ctx.set_dash([])
    def ponto(s, lon, lat, cor=FOCO, r=7, anel=0, alpha=1.0, pulso=0.0, largura=3.5):
        x, y = s.cam.xy(lon, lat); ctx = s.ctx
        if alpha <= 0: return x, y
        if r: ctx.set_source_rgba(*cor, alpha); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
        if anel:
            ctx.set_line_width(largura); ctx.set_source_rgba(*cor, alpha * 0.95)
            ctx.arc(x, y, anel * (1 + 0.06 * math.sin(pulso * 4)), 0, 2 * math.pi); ctx.stroke()
        return x, y
    def numpy(s):
        s.sup.flush(); return np.ndarray((H, W, 4), np.uint8, s.sup.get_data())[:, :, :3].copy()

# ---------- luzes (pontos com brilho) ----------
def luzes(fr, xy, peso, cor=OURO, raio=1.6, brilho=1.0, halo=9, alpha=1.0):
    """Desenha pontos de luz somando energia (onde há muitos, a luz estoura em branco).
    xy: array (n, 2) em pixels; peso: (n,) de 0 a 1."""
    if alpha <= 0 or len(xy) == 0: return fr
    acc = np.zeros((H, W), np.float32)
    x = np.round(xy[:, 0]).astype(int); y = np.round(xy[:, 1]).astype(int)
    m = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    np.add.at(acc, (y[m], x[m]), peso[m])
    nucleo = cv2.GaussianBlur(acc, (0, 0), raio) * (raio * raio * 6.0)
    brilhos = cv2.GaussianBlur(acc, (0, 0), halo) * (halo * halo * 1.2)
    v = (nucleo + brilhos * 0.35) * brilho * alpha
    v = 1 - np.exp(-v)                                     # satura suave
    c = np.array(cor[::-1], np.float32)
    quente = v ** 2.2                                       # o centro da luz vai para o branco
    out = fr.astype(np.float32)
    out += (v[..., None] * c * 0.95 + quente[..., None] * (255 - c) * 0.8)
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------- texto ----------
_f = {}
def fnt(n, s):
    k = (n, s)
    if k not in _f:
        _f[k] = ImageFont.truetype(os.path.join(FONTES, 'ArchivoBlack-Regular.ttf') if n == 'B'
                                   else os.path.join(FONTES, f'Inter-{n}.otf'), s)
    return _f[k]
_sp = {}
def L(t, f='B', s=56, c=BRANCO, g=0): return (t, f, s, c, g)
def spr(linhas, alinhar='esq'):
    """linhas: [(texto | [(trecho, cor), ...], fonte, tamanho, cor, espaço_depois)]"""
    k = (repr(linhas), alinhar)
    if k in _sp: return _sp[k]
    larg = 1900; im = Image.new('RGBA', (larg, 1060), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 10
    for txt, f, s, cor, gap in linhas:
        segs = txt if isinstance(txt, list) else [(txt, cor)]
        w = sum(d.textlength(sg[0], font=fnt(f, s)) for sg in segs)
        x = 6 if alinhar == 'esq' else (larg - w) / 2 if alinhar == 'centro' else larg - 6 - w
        for sg in segs:
            d.text((x, y), sg[0], font=fnt(f, s), fill=sg[1] + (255,)); x += d.textlength(sg[0], font=fnt(f, s))
        y += int(s * 1.18) + gap
    b = im.getbbox() or (0, 0, 1, 1); a = np.array(im)[b[1]:b[3], b[0]:b[2]]
    _sp[k] = (a[:, :, 2::-1].copy(), a[:, :, 3].copy()); return _sp[k]

def put(fr, sp, x, y, al=1.0, centro=False, direita=False):
    if al <= 0.003: return
    c, a = sp; h, w = a.shape
    if centro: x -= w / 2
    if direita: x -= w
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(fr.shape[1], x + w), min(fr.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    r = fr[y0:y1, x0:x1]; aa = a[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)[..., None] * (al / 255)
    r[:] = (r * (1 - aa) + c[y0 - y:y1 - y, x0 - x:x1 - x] * aa).astype(np.uint8)

def num(v, casas=0):
    return f'{v:,.{casas}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

# ---------- peças de tela ----------
def ret(fr, x0, y0, x1, y1, cor, al=1.0, raio=0):
    if al <= 0: return
    o = fr.copy()
    if raio:
        x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
        cv2.rectangle(o, (x0 + raio, y0), (x1 - raio, y1), cor[::-1], -1, cv2.LINE_AA)
        cv2.rectangle(o, (x0, y0 + raio), (x1, y1 - raio), cor[::-1], -1, cv2.LINE_AA)
        for cx, cy in ((x0 + raio, y0 + raio), (x1 - raio, y0 + raio), (x0 + raio, y1 - raio), (x1 - raio, y1 - raio)):
            cv2.circle(o, (cx, cy), raio, cor[::-1], -1, cv2.LINE_AA)
    else:
        cv2.rectangle(o, (int(x0), int(y0)), (int(x1), int(y1)), cor[::-1], -1, cv2.LINE_AA)
    cv2.addWeighted(o, al, fr, 1 - al, 0, fr)

def escurecer(fr, k):
    if k > 0: fr[:] = (fr * (1 - k)).astype(np.uint8)
_u = (np.arange(W) - 380) / 640
SOMBRA = (0.78 * (1 - np.clip(_u, 0, 1) ** 2 * (3 - 2 * np.clip(_u, 0, 1)))).astype(np.float32)
def coluna(fr, k):
    """Escurece a coluna esquerda, onde fica o texto."""
    if k > 0: fr[:] = (fr * (1 - k * SOMBRA[None, :, None])).astype(np.uint8)
_RUIDO = np.random.default_rng(1).normal(0, 2.2, (H, W, 1)).astype(np.float32)
def grao(fr): return np.clip(fr.astype(np.float32) + _RUIDO, 0, 255).astype(np.uint8)

def barras(fr, itens, x, y, larg, prog, al, maxv=None, h=46, gap=74, rot_w=300, tam=30):
    """itens: [(rótulo, valor, cor, texto_valor)]; prog de 0 a 1 faz as barras crescerem em sequência."""
    maxv = maxv or max(v for _, v, _, _ in itens)
    for i, (rot, v, cor, tv) in enumerate(itens):
        a = al * e(prog, i * 0.15, i * 0.15 + 0.3); yy = y + i * gap
        if a <= 0: continue
        put(fr, spr([L(rot, 'SemiBold', tam, BRANCO)]), x, yy - 4, a)
        ret(fr, x + rot_w, yy, x + rot_w + larg, yy + h - 8, (34, 48, 70), a * 0.9)
        w = larg * v / maxv * e(prog, i * 0.15 + 0.05, i * 0.15 + 0.7)
        ret(fr, x + rot_w, yy, x + rot_w + max(w, 2), yy + h - 8, cor, a)
        put(fr, spr([L(tv, 'B', tam, cor)]), x + rot_w + 12 + w, yy - 4, a)

def relogio(fr, hora, al=1.0, x=1800, y=56):
    """Selo de horário no canto superior direito (o vídeo 2 conta um dia, hora por hora)."""
    if al <= 0: return
    sp = spr([L(hora, 'B', 44, BRANCO)])
    w = sp[1].shape[1]
    ret(fr, x - w - 34, y - 10, x + 14, y + 66, (16, 28, 46), 0.85 * al, raio=14)
    put(fr, sp, x - w - 10, y + 2, al)

def conta(fr, t, t0, linhas, x=110, y=300, fonte_txt=None, al=1.0, ritmo=0.9, cor_res=OURO):
    """A CONTA NA TELA, assinatura do canal. Cada linha aparece no seu tempo, como se fosse escrita.
    linhas: [texto, ...]; a última é o resultado, destacada. ritmo = segundos por linha."""
    if al <= 0: return
    ret(fr, x - 30, y - 34, x + 900, y + 92 * len(linhas) + (60 if fonte_txt else 20), (10, 20, 36), 0.82 * al, raio=22)
    put(fr, spr([L('A CONTA', 'B', 26, LARANJA)]), x, y - 20, al)
    for i, tx in enumerate(linhas):
        ti = t0 + i * ritmo
        if t < ti: break
        u = e(t, ti, ti + ritmo * 0.8)
        n = max(1, int(len(tx) * u))                       # efeito de escrita: letras aparecem
        ult = i == len(linhas) - 1
        put(fr, spr([L(tx[:n], 'B' if ult else 'SemiBold', 64 if ult else 46, cor_res if ult else BRANCO)]),
            x, y + 26 + i * 92, al)
    if fonte_txt:
        put(fr, spr([L(fonte_txt, 'Regular', 22, CINZA)]), x, y + 40 + 92 * len(linhas), al * e(t, t0, t0 + 1))

# ---------- execução ----------
def ffmpeg(prog='ffmpeg'):
    f = shutil.which(prog)
    if f: return f
    for r, _, fs in os.walk(os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\WinGet\Packages')):
        if prog + '.exe' in fs: return os.path.join(r, prog + '.exe')
    raise SystemExit(prog + ' não encontrado')

def rodar(frame, dur, pasta):
    """Linha de comando comum: q t1 t2... | r ini fim saida.mp4 | dur"""
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'dur'
    if cmd == 'q':
        d = os.path.join(pasta, 'cache', 'quadros'); os.makedirs(d, exist_ok=True)
        for s in map(float, sys.argv[2:]):
            cv2.imwrite(os.path.join(d, f'q_{s:06.1f}.jpg'), frame(s), [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif cmd == 'r':
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen([ffmpeg(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
                              '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(out + '.tmp.mp4', out)
    elif cmd == 'dur':
        print(int(dur * FPS))
