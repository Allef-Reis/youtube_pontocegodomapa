"""Motor de mapa do vídeo das Sete Quedas: desenha um quadro 1920x1080 a partir de uma câmera.

Câmera = (lon, lat, zoom), em que zoom é quantos pixels vale 1 grau de latitude.
Camadas: fundo, terra com relevo sombreado, água (rios, lago, enchimento), divisas e marcadores.
O vetorial é desenhado com Cairo; o relevo e o enchimento são rasters reprojetados com OpenCV.
"""
import os, pickle, math
import numpy as np, cv2, cairo
from shapely.geometry import box, LineString, Point
from shapely.affinity import affine_transform
from shapely.ops import substring

AQUI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(AQUI, 'cache')
W, H = 1920, 1080
COS = math.cos(math.radians(-24.5))   # projeção equirretangular centrada na região

def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
FUNDO, TERRA, LUZ, FOCO, AGUA, TEXTO = map(hexrgb, ['070E1A', '16283F', 'FFCE7A', '70DCCD', '6EBEFF', 'F0F4FA'])
LAGO = hexrgb('1D5585'); MUTED = hexrgb('8DA2BE'); DIVISA = hexrgb('3A5A82'); ALERTA = hexrgb('FF7A6B')
QUEDAS = (-54.2833, -24.0675); BARRAGEM = (-54.588, -25.408)

_V = _R = _E = None
def dados():
    global _V, _R, _E
    if _V is None:
        _V = pickle.load(open(os.path.join(CACHE, 'vetores.pkl'), 'rb'))
        z = np.load(os.path.join(CACHE, 'relevo.npz')); _R = {'sombra': z['sombra'], 'lim': z['limites']}
        e = np.load(os.path.join(CACHE, 'enchimento.npz')); _E = {'ordem': e['ordem'], 'lim': e['limites']}
    return _V, _R, _E

class Cam:
    def __init__(s, lon, lat, zoom):
        s.lon, s.lat, s.zoom = lon, lat, zoom
    def xy(s, lon, lat):
        return W / 2 + (lon - s.lon) * COS * s.zoom, H / 2 - (lat - s.lat) * s.zoom
    def lonlat(s, x, y):
        return s.lon + (x - W / 2) / (COS * s.zoom), s.lat - (y - H / 2) / s.zoom
    def matriz(s):
        return [COS * s.zoom, 0, 0, -s.zoom, W / 2 - s.lon * COS * s.zoom, H / 2 + s.lat * s.zoom]
    def caixa(s, margem=0.15):
        dl = (W / 2) / (COS * s.zoom) * (1 + margem); dt = (H / 2) / s.zoom * (1 + margem)
        return box(s.lon - dl, s.lat - dt, s.lon + dl, s.lat + dt)

def interp_cam(a, b, u):
    """Interpola duas câmeras; o zoom anda em escala logarítmica, e o centro acompanha o zoom
    (assim a viagem parece um voo, e não um deslize)."""
    za, zb = math.log(a.zoom), math.log(b.zoom)
    z = math.exp(za + (zb - za) * u)
    v = (1 / a.zoom - 1 / z) / (1 / a.zoom - 1 / b.zoom) if abs(zb - za) > 1e-6 else u
    return Cam(a.lon + (b.lon - a.lon) * v, a.lat + (b.lat - a.lat) * v, z)

# ---------- geometria ----------
_simp = {}
def simplificada(g, zoom):
    """Simplifica a geometria para ~0,5 px no zoom atual (cache por faixa de zoom)."""
    faixa = round(math.log2(zoom) * 3)
    k = (id(g), faixa)
    if k not in _simp:
        _simp[k] = g.simplify(0.5 / (2 ** (faixa / 3)), preserve_topology=False)
    return _simp[k]

def projetar(g, cam):
    if g is None or g.is_empty: return None
    g = simplificada(g, cam.zoom)
    cx = cam.caixa()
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
    """Parte de uma LineString, de u0 a u1 (frações do comprimento)."""
    if u1 <= u0 + 1e-6: return None
    return substring(linha, u0, min(1, u1), normalized=True)

# ---------- quadro ----------
class Quadro:
    def __init__(s, cam):
        s.cam = cam
        s.sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        s.ctx = cairo.Context(s.sup)
        s.ctx.set_line_join(cairo.LINE_JOIN_ROUND); s.ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        s.ctx.set_source_rgb(*FUNDO); s.ctx.paint()

    def terra(s, relevo=0.55, destaque='BRA', vizinhos=0.74):
        V, R, _ = dados(); ctx = s.ctx
        for k, g in V['paises'].items():
            alvo = 1.0 if k == destaque else vizinhos
            ctx.set_source_rgb(*[c * alvo for c in TERRA]); caminho(ctx, projetar(g, s.cam)); ctx.fill()
        if relevo > 0 and s.cam.zoom > 60: s._relevo(relevo * min(1, (s.cam.zoom - 60) / 120))

    def _relevo(s, forca):
        V, R, _ = dados(); lat0, lat1, lon0, lon1, n = R['lim']
        x0, y0 = s.cam.xy(lon0, lat1)
        sx = COS * s.cam.zoom / n; sy = s.cam.zoom / n
        A = np.float32([[sx, 0, x0], [0, sy, y0]])
        hs = cv2.warpAffine(R['sombra'], A, (W, H), flags=cv2.INTER_AREA if sx < 1 else cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=158)
        if '_borda' not in R:
            m = np.zeros(R['sombra'].shape, np.float32); k = 240
            m[k:-k, k:-k] = 1; R['_borda'] = cv2.GaussianBlur(m, (0, 0), k / 2.5)
        msk = cv2.warpAffine(R['_borda'], A, (W, H), borderValue=0)
        img = s.numpy().astype(np.float32)
        terra = np.abs(img - np.array(FUNDO[::-1]) * 255).sum(2) > 6
        luz = (hs.astype(np.float32) / 255 - 0.62) * forca * msk
        out = np.where(terra[..., None], np.clip(img * (1 + luz[..., None] * 1.6), 0, 255), img)
        s.carregar(out.astype(np.uint8))

    def rios(s, alpha=1.0, bacia=0.0, cor=AGUA, largura=1.0, agua_rio=True, so=None):
        V, _, _ = dados(); ctx = s.ctx
        if alpha > 0:
            if agua_rio and s.cam.zoom > 250:
                ctx.set_source_rgba(*cor, 0.5 * alpha); caminho(ctx, projetar(V['agua_rio'], s.cam)); ctx.fill()
            base = max(1.0, min(4.5, s.cam.zoom / 110)) * largura
            for nome, g in V['rios'].items():
                if so and nome not in so: continue
                principal = 'Paraná' in nome
                ctx.set_line_width(base * (1.5 if principal else 0.9))
                ctx.set_source_rgba(*cor, (0.95 if principal else 0.6) * alpha)
                caminho(ctx, projetar(g, s.cam)); ctx.stroke()
        if bacia > 0:
            base = max(1.2, min(4.5, s.cam.zoom / 40)) * largura
            for nome, g in V['bacia'].items():
                if so and nome not in so: continue
                ctx.set_line_width(base * (1.6 if nome == 'Paraná' else 1.0))
                ctx.set_source_rgba(*cor, bacia * (0.95 if nome == 'Paraná' else 0.7))
                caminho(ctx, projetar(g, s.cam)); ctx.stroke()

    def linha(s, g, cor, largura, alpha=1.0, tracejado=None):
        if g is None or alpha <= 0: return
        ctx = s.ctx; ctx.set_line_width(largura); ctx.set_source_rgba(*cor, alpha)
        if tracejado: ctx.set_dash(tracejado)
        caminho(ctx, projetar(g, s.cam)); ctx.stroke(); ctx.set_dash([])

    def area(s, g, cor, alpha, borda=None, largura=2, tracejado=None):
        if g is None or alpha <= 0: return
        ctx = s.ctx; ctx.set_source_rgba(*cor, alpha); caminho(ctx, projetar(g, s.cam))
        if borda:
            ctx.fill_preserve(); ctx.set_source_rgba(*borda); ctx.set_line_width(largura)
            if tracejado: ctx.set_dash(tracejado)
            ctx.stroke(); ctx.set_dash([])
        else: ctx.fill()

    def lago(s, frac=1.0, alpha=1.0, cor=LAGO, borda=True):
        """Lago de Itaipu. frac < 1 mostra o enchimento (esquema): da barragem para Guaíra."""
        V, _, E = dados()
        if frac <= 0 or alpha <= 0: return
        if frac >= 1:
            ctx = s.ctx; ctx.set_source_rgba(*cor, alpha); caminho(ctx, projetar(V['lago'], s.cam))
            if borda:
                ctx.fill_preserve(); ctx.set_source_rgba(*AGUA, 0.65 * alpha); ctx.set_line_width(1.2); ctx.stroke()
            else: ctx.fill()
            return
        x0, y1, n = E['lim']; X0, Y0 = s.cam.xy(x0, y1)
        sx = COS * s.cam.zoom / n; sy = s.cam.zoom / n
        A = np.float32([[sx, 0, X0], [0, sy, Y0]])
        o = cv2.warpAffine(E['ordem'], A, (W, H), flags=cv2.INTER_LINEAR, borderValue=2000).astype(np.float32) / 1000
        dentro = o <= 1.0
        a = np.clip((frac - o) / 0.025, 0, 1) * dentro
        frente = np.clip(1 - np.abs(frac - o) / 0.02, 0, 1) * dentro
        img = s.numpy().astype(np.float32)
        c = np.array(cor[::-1]) * 255; f = np.array(AGUA[::-1]) * 255
        img = img * (1 - a[..., None] * alpha) + c * (a[..., None] * alpha)
        img = img * (1 - frente[..., None] * 0.7 * alpha) + f * (frente[..., None] * 0.7 * alpha)
        s.carregar(img.astype(np.uint8))

    def divisas(s, alpha=0.8, estados=False, cor=DIVISA):
        V, _, _ = dados(); ctx = s.ctx
        if alpha <= 0: return
        if estados:
            ctx.set_line_width(1.0); ctx.set_source_rgba(*cor, alpha * 0.55)
            for g in V['estados'].values(): caminho(ctx, projetar(g.boundary, s.cam))
            ctx.stroke()
        ctx.set_line_width(1.6); ctx.set_source_rgba(*cor, alpha)
        for g in V['paises'].values(): caminho(ctx, projetar(g.boundary, s.cam))
        ctx.stroke()

    def ponto(s, lon, lat, cor=FOCO, r=7, anel=0, alpha=1.0, pulso=0.0, largura=3.5):
        x, y = s.cam.xy(lon, lat); ctx = s.ctx
        if alpha <= 0: return x, y
        if r: ctx.set_source_rgba(*cor, alpha); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
        if anel:
            ctx.set_line_width(largura); ctx.set_source_rgba(*cor, alpha * 0.95)
            ctx.arc(x, y, anel * (1 + 0.06 * math.sin(pulso * 4)), 0, 2 * math.pi); ctx.stroke()
        return x, y

    def numpy(s):
        s.sup.flush()
        return np.ndarray((H, W, 4), np.uint8, s.sup.get_data())[:, :, :3].copy()
    def carregar(s, bgr):
        a = np.ndarray((H, W, 4), np.uint8, s.sup.get_data())
        a[:, :, :3] = bgr; a[:, :, 3] = 255; s.sup.mark_dirty()
