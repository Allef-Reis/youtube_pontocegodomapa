"""Filme do vídeo das Sete Quedas, quadro a quadro, sincronizado pelos tempos da narração.

  python filme.py q 12.5 80 300     -> quadros de teste (em segundos) em cache/quadros/
  python filme.py r 0 900 parte.mp4 -> renderiza do quadro 0 ao 900

Os tempos vêm de cache/tempos.json (gerado por ferramentas/narrar.py): cada cena se prende
ao início ou ao fim de uma fala, então mudar o texto não desmonta o filme.
Mapas marcados como "esquema" são ilustrativos e não pretendem precisão geográfica.
"""
import os, sys, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import mapa as M
from mapa import Cam, Quadro, interp_cam, trecho, QUEDAS, BARRAGEM

CACHE = os.path.join(AQUI, 'cache'); FONTES = os.path.join(AQUI, '..', '..', 'fontes')
FPS = 30
TP = json.load(open(os.path.join(CACHE, 'tempos.json'), encoding='utf8'))
FALAS = {}
for f in TP['falas']: FALAS[(f['bloco'], f['n'])] = f
FINAL = 20.0                       # segundos de tela final (para os elementos do YouTube)
DUR = TP['duracao'] + FINAL - 4.0  # narrar.py já deixa 4 s depois da última fala

def I(b, n): return FALAS[(b, n)]['inicio']
def Z(b, n): return FALAS[(b, n)]['fim']
def e(t, a, b):
    u = min(1, max(0, (t - a) / (b - a))) if b > a else float(t >= a); return u * u * (3 - 2 * u)
def win(t, a, b, i=0.6, o=0.5): return e(t, a, a + i) * (1 - e(t, b - o, b))

# ---------- cores (BGR para o OpenCV, RGB para o PIL) ----------
def rgb(c): return tuple(int(x * 255) for x in c)
BRANCO, OURO, TURQ, AZUL, CINZA, VERM = map(rgb, [M.TEXTO, M.LUZ, M.FOCO, M.AGUA, M.MUTED, M.ALERTA])
VERDE = (120, 214, 140)

# ---------- texto (PIL -> sprite com alfa) ----------
AB = os.path.join(FONTES, 'ArchivoBlack-Regular.ttf'); IN = os.path.join(FONTES, 'Inter-%s.otf')
_f = {}
def fnt(n, s):
    k = (n, s)
    if k not in _f: _f[k] = ImageFont.truetype(AB if n == 'B' else IN % n, s)
    return _f[k]
_sp = {}
def spr(linhas):
    """linhas: [(texto | [(trecho, cor), ...], fonte, tamanho, cor, espaço_depois)]"""
    k = repr(linhas)
    if k in _sp: return _sp[k]
    im = Image.new('RGBA', (1800, 1000), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 10
    for txt, f, s, cor, gap in linhas:
        x = 6
        for seg in (txt if isinstance(txt, list) else [(txt, cor)]):
            d.text((x, y), seg[0], font=fnt(f, s), fill=seg[1] + (255,)); x += d.textlength(seg[0], font=fnt(f, s))
        y += int(s * 1.18) + gap
    b = im.getbbox() or (0, 0, 1, 1); a = np.array(im)[b[1]:b[3], :max(b[2], 1)]
    _sp[k] = (a[:, :, 2::-1].copy(), a[:, :, 3].copy()); return _sp[k]

def put(fr, sp, x, y, al=1.0, centro=False):
    if al <= 0.003: return
    c, a = sp; h, w = a.shape
    if centro: x -= w / 2
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(fr.shape[1], x + w), min(fr.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    r = fr[y0:y1, x0:x1]; aa = a[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)[..., None] * (al / 255)
    r[:] = (r * (1 - aa) + c[y0 - y:y1 - y, x0 - x:x1 - x] * aa).astype(np.uint8)

def L(t, f='B', s=56, c=BRANCO, g=0): return (t, f, s, c, g)
def num(v, casas=0):
    s = f'{v:,.{casas}f}'.replace(',', 'X').replace('.', ',').replace('X', '.'); return s

# ---------- desenhos sobre o quadro (numpy BGR) ----------
def ret(fr, x0, y0, x1, y1, cor, al=1.0):
    if al <= 0: return
    o = fr.copy(); cv2.rectangle(o, (int(x0), int(y0)), (int(x1), int(y1)), cor[::-1], -1, cv2.LINE_AA)
    cv2.addWeighted(o, al, fr, 1 - al, 0, fr)
def escurecer(fr, k):
    if k > 0: fr[:] = (fr * (1 - k)).astype(np.uint8)
def coluna(fr, k):
    """Escurece a coluna esquerda, onde fica o texto."""
    if k > 0: fr[:] = (fr * (1 - k * SOMBRA[None, :, None])).astype(np.uint8)
u = (np.arange(1920) - 380) / 640
SOMBRA = (0.78 * (1 - np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1)))).astype(np.float32)
RUIDO = np.random.default_rng(1).normal(0, 2.2, (1080, 1920, 1)).astype(np.float32)

def barras(fr, itens, x, y, larg, prog, al, maxv=None, h=46, gap=74):
    """itens: [(rótulo, valor, cor, texto_valor)]"""
    maxv = maxv or max(v for _, v, _, _ in itens)
    for i, (rot, v, cor, tv) in enumerate(itens):
        a = al * e(prog, i * 0.18, i * 0.18 + 0.3); yy = y + i * gap
        if a <= 0: continue
        put(fr, spr([L(rot, 'SemiBold', 30, BRANCO)]), x, yy - 4, a)
        ret(fr, x + 300, yy, x + 300 + larg, yy + h - 8, (34, 48, 70), a * 0.9)
        w = larg * v / maxv * e(prog, i * 0.18 + 0.05, i * 0.18 + 0.7)
        ret(fr, x + 300, yy, x + 300 + w, yy + h - 8, cor, a)
        put(fr, spr([L(tv, 'B', 30, cor)]), x + 312 + w, yy - 4, a)

def linha_do_tempo(fr, t, al, eventos):
    """Faixa de datas no rodapé. eventos: [(t_aparece, fração_na_faixa, rótulo, cor)]"""
    if al <= 0: return
    x0, x1, y = 120, 1800, 990
    o = fr.copy(); cv2.line(o, (x0, y), (x1, y), (90, 70, 50), 2, cv2.LINE_AA); cv2.addWeighted(o, al, fr, 1 - al, 0, fr)
    for ta, fx, rot, cor in eventos:
        a = al * e(t, ta - 0.2, ta + 0.4)
        if a <= 0: continue
        x = x0 + (x1 - x0) * fx
        o = fr.copy(); cv2.circle(o, (int(x), y), 8, cor[::-1], -1, cv2.LINE_AA); cv2.addWeighted(o, a, fr, 1 - a, 0, fr)
        put(fr, spr([L(rot, 'SemiBold', 22, cor)]), x, y - 46, a, centro=True)

# ---------- geometrias auxiliares ----------
V, _, _ = M.dados()
def binar(linha_ou_multi, lat_a, lat_b, passo=0.02, lon_min=-58, lon_max=-44):
    """Converte um rio trançado numa linha simples entre duas latitudes (média da longitude por faixa)."""
    pts = []
    for g in getattr(linha_ou_multi, 'geoms', [linha_ou_multi]):
        pts += [p for p in g.coords if lon_min < p[0] < lon_max]
    pts = np.array(pts); lo, hi = sorted((lat_a, lat_b)); out = []
    for la in np.arange(hi, lo - 1e-9, -passo):
        m = (pts[:, 1] <= la + passo / 2) & (pts[:, 1] > la - passo / 2)
        if m.any(): out.append((pts[m, 0].mean(), la))
    if lat_a < lat_b: out = out[::-1]
    return LineString(out)
PARANA_NE = V['bacia']['Paraná']
EIXO_LAGO = binar(PARANA_NE, -25.41, -24.07, 0.02, -55.2, -53.8)                 # barragem -> Guaíra
FRONT_LINHA = binar(PARANA_NE, -25.59, -24.075, 0.02, -55.2, -53.8)             # foz do Iguaçu -> quedas
ILHA = V['ilha_grande'].centroid
piq = V['rios']['Rio Piquiri']; piq_pts = [p for g in getattr(piq, 'geoms', [piq]) for p in g.coords]
FOZ_PIQUIRI = min(piq_pts, key=lambda p: p[0])                                   # ponta mais a oeste
# rota do êxodo de 1631-32 (esquema): Paranapanema -> Paraná -> desvio por terra -> Misiones
pp = V['bacia']['Paranapanema']; pp_pts = sorted([p for g in getattr(pp, 'geoms', [pp]) for p in g.coords if p[0] < -51.9],
                                                  key=lambda p: -p[0])
FOZ_PP = pp_pts[-1]
ROTA1 = LineString(pp_pts + list(binar(PARANA_NE, FOZ_PP[1], -24.0, 0.04, -55.2, -52.5).coords))
DESVIO = LineString([(QUEDAS[0], -24.0), (-54.17, -24.06), (-54.16, -24.2), (-54.26, -24.33), (-54.33, -24.36)])
ROTA2 = binar(PARANA_NE, -24.36, -27.3, 0.04, -56.6, -53.8)
DESTINO = ROTA2.coords[-1]
PROVINCIA = Polygon(list(binar(PARANA_NE, -20.8, -25.6, 0.1, -56, -51).coords) +
                    [(-53.9, -25.75), (-52.0, -25.95), (-50.0, -25.85), (-48.7, -25.8), (-48.7, -23.2), (-50.2, -22.2), (-51.6, -20.8)])
SP = (-46.63, -23.55)
LAGO_CONTORNO = V['lago'].boundary
CIDADES = {k: v[:2] for k, v in V['cidades'].items()}
CIDADES.update({'São Paulo': SP, 'Curitiba': (-49.27, -25.43), 'Campo Grande': (-54.62, -20.47),
                'Londrina': (-51.16, -23.31), 'Assunção': (-57.58, -25.28)})

def foco(lon, lat, zoom, dx=290, dy=0):
    """Câmera que põe (lon, lat) em x = 960 + dx (deixa a coluna esquerda para o texto)."""
    return Cam(lon - dx / (M.COS * zoom), lat + dy / zoom, zoom)
V_AM = Cam(-56.5, -21.5, 26)
V_BACIA = foco(-51.8, -21.6, 110, 230)
V_REG = foco(-54.33, -24.72, 430, 260)
V_REG_L = foco(-54.33, -24.72, 360, 300)
V_GUA = foco(-54.24, -24.07, 1500, 300)
V_QUE = foco(-54.275, -24.07, 5200, 300)
V_ILHA = foco(ILHA.x, ILHA.y, 520, 300)
V_HIST = foco(-51.6, -23.4, 120, 220)
V_ROTA = foco(-54.0, -24.9, 112, 250)
V_FRONT = foco(-54.35, -24.55, 360, 260)
V_DAM = foco(BARRAGEM[0], BARRAGEM[1], 1900, 300)
V_TUR = foco(-51.0, -23.3, 85, 220)

# ---------- câmera ----------
def b0(b): return min(f['inicio'] for f in TP['falas'] if f['bloco'] == b)
KEYS = sorted([
    (0, V_AM), (I('abertura', 1) - 0.2, V_AM), (I('abertura', 1) + 3.2, V_GUA),
    (I('abertura', 2) - 0.3, V_GUA), (I('abertura', 2) + 1.6, V_REG), (Z('abertura', 4), V_REG_L),
    (b0('quedas') - 0.8, V_BACIA), (Z('quedas', 0) + 0.2, V_BACIA), (I('quedas', 1) + 2.6, V_ILHA),
    (Z('quedas', 1) + 0.2, V_ILHA), (I('quedas', 2) + 2.6, V_QUE), (Z('quedas', 7), foco(-54.275, -24.07, 4600, 300)),
    (b0('barreira') - 0.6, V_HIST), (Z('barreira', 5) + 0.2, V_HIST), (I('barreira', 6) + 2.2, V_ROTA),
    (Z('barreira', 8), foco(-54.0, -24.9, 105, 250)),
    (b0('fronteira') - 0.6, V_FRONT), (Z('fronteira', 7) + 0.2, foco(-54.3, -24.4, 420, 260)),
    (I('fronteira', 8) + 2.0, V_REG_L), (Z('fronteira', 9), V_REG_L),
    (b0('ultimos_dias') - 0.6, V_TUR), (Z('ultimos_dias', 0) + 0.3, V_TUR), (I('ultimos_dias', 1) + 2.4, V_GUA),
    (Z('ultimos_dias', 8) + 0.2, V_GUA), (I('ultimos_dias', 9) + 2.2, V_DAM), (Z('ultimos_dias', 9) + 0.2, V_DAM),
    (I('ultimos_dias', 10) + 2.2, V_REG), (I('ultimos_dias', 12) - 0.2, V_REG), (I('ultimos_dias', 12) + 1.8, V_GUA),
    (Z('ultimos_dias', 12) + 0.2, V_GUA), (I('ultimos_dias', 13) + 1.5, V_REG),
    (b0('o_que_ficou') - 0.4, V_REG), (Z('o_que_ficou', 1) + 0.2, V_REG), (I('o_que_ficou', 2) + 2.0, V_DAM),
    (Z('o_que_ficou', 2) + 0.2, V_DAM), (I('o_que_ficou', 3) + 1.6, V_REG_L), (Z('o_que_ficou', 5) + 0.2, V_REG_L),
    (I('o_que_ficou', 6) + 2.0, V_GUA), (Z('o_que_ficou', 7), foco(-54.24, -24.07, 1700, 300)),
    (b0('ava_guarani') - 0.4, V_REG_L), (Z('ava_guarani', 3), V_REG_L),
    (b0('fecho') - 0.4, V_REG_L), (Z('fecho', 0), foco(-54.33, -24.72, 300, 0)), (I('fecho', 1) + 2.5, V_GUA),
    (Z('fecho', 1) + 0.5, foco(-54.24, -24.07, 1300, 0)), (DUR, foco(-54.24, -24.07, 1100, 0)),
], key=lambda k: k[0])
def camera(t):
    for (ta, ca), (tb, cb) in zip(KEYS, KEYS[1:]):
        if t <= tb: return interp_cam(ca, cb, e(t, ta, tb))
    return KEYS[-1][1]

# ---------- estado do lago ----------
T_ENCHE_A = (I('abertura', 2) + 0.4, Z('abertura', 2) + 0.3)
T_ENCHE_U = (I('ultimos_dias', 10) + 1.0, I('ultimos_dias', 12) + 2.2)
def lago_frac(t):
    if t < T_ENCHE_A[0]: return 0
    if t < b0('quedas') - 0.8: return e(t, *T_ENCHE_A) if t < T_ENCHE_A[1] else 1
    if t < b0('quedas'): return 1 - e(t, b0('quedas') - 0.8, b0('quedas'))   # volta ao "antes"
    if t < T_ENCHE_U[0]: return 0
    if t < T_ENCHE_U[1]: return ((t - T_ENCHE_U[0]) / (T_ENCHE_U[1] - T_ENCHE_U[0])) ** 0.9
    return 1
def dia(t, a, b): return 1 + int(13.999 * min(1, max(0, (t - a) / (b - a))))

CAP = [('quedas', '1', 'Um rio que virava cachoeira'), ('barreira', '2', 'O lugar por onde não se passava'),
       ('fronteira', '3', 'Uma fronteira escrita até a cachoeira'), ('ultimos_dias', '4', 'Os últimos dias'),
       ('o_que_ficou', '5', 'O que ficou'), ('ava_guarani', '6', 'Quem perdeu mais')]

FONTES_TELA = [
    (0, I('abertura', 4), 'Vazão: estimativa da World Waterfall Database. Lago: OpenStreetMap. Relevo: Copernicus DEM.'),
    (b0('quedas'), b0('barreira'), 'Vazões médias: World Waterfall Database (Sete Quedas, Boyoma); Niágara e Iguaçu: médias anuais.'),
    (b0('barreira'), b0('fronteira'), 'Área da província e rota do êxodo: esquema aproximado. Números do êxodo: estimativas (Páez, ISPARM).'),
    (b0('fronteira'), b0('ultimos_dias'), 'Tratado de 1872 (Decreto 4.911); Ata do Iguaçu (1966); Tratado de Itaipu (1973). Linhas: esquema.'),
    (b0('ultimos_dias'), b0('o_que_ficou'), 'Itaipu Binacional; Prefeitura de Guaíra; Folha de Londrina; Jornal do Brasil. Enchimento: esquema.'),
    (b0('o_que_ficou'), b0('ava_guarani'), 'Itaipu (Informe Anual 2025); IBGE, Censo 2022; Prefeitura de Guaíra (2026); Folha de Londrina (1996).'),
    (b0('ava_guarani'), b0('fecho'), 'Pedido de desculpas do Estado brasileiro ao povo Avá-Guarani (2025); ACO 3.555, STF.'),
]

# ---------- quadro ----------
def frame(t):
    cam = camera(t)
    q = Quadro(cam)
    colonial = win(t, b0('barreira') - 0.4, b0('fronteira') - 0.2, 1.0, 1.0)
    perto = min(1, max(0, (cam.zoom - 900) / 900))   # contornos de país são grosseiros demais de perto
    q.terra(relevo=0.6, vizinhos=0.74 + 0.2 * colonial + (0.26 - 0.2 * colonial) * perto)
    q.divisas(alpha=0.75 * (1 - colonial * 0.85) * (1 - perto), estados=cam.zoom < 200)
    # rios: na abertura, o Paraná se desenha de norte a sul
    t_rio = (0.8, Z('abertura', 0))
    if t < t_rio[1] + 0.5:
        q.rios(alpha=0, bacia=0.25 * e(t, 0.5, 2))
        lat_f = -15.5 - 18.5 * e(t, *t_rio)
        q.linha(PARANA_NE.intersection(box(-70, lat_f, -40, 0)), M.AGUA, 3.2, 1.0)
        if cam.zoom > 200: q.rios(alpha=e(t, t_rio[1] - 1, t_rio[1] + 1))
    else:
        bac = max(win(t, b0('quedas') - 0.8, Z('quedas', 0) + 1.5, 1, 1.5), 0.6 * win(t, b0('barreira'), I('barreira', 6) + 1, 1, 1))
        q.rios(alpha=1.0, bacia=bac * (1 - perto))
    # lago
    fr_lago = lago_frac(t)
    q.lago(fr_lago)
    # futuro lago tracejado (fronteira)
    a = win(t, I('fronteira', 9), b0('ultimos_dias') - 0.2, 0.8, 0.8)
    if a > 0: q.linha(LAGO_CONTORNO, M.AGUA, 1.6, a * 0.9, tracejado=[6, 6])

    # ----- marcadores no mapa (Cairo) -----
    tq = t
    # anel das quedas
    anel = max(win(t, I('abertura', 1) + 1.5, I('abertura', 3) + 1.2, 0.8, 1.0),
               win(t, I('quedas', 2) + 1.5, Z('quedas', 7), 0.6, 0.6),
               win(t, I('barreira', 2), Z('barreira', 2) + 0.3, 0.6, 0.6),
               win(t, I('fronteira', 2), Z('fronteira', 7), 0.6, 0.6),
               win(t, I('ultimos_dias', 1) + 2, I('ultimos_dias', 12) + 4.6, 0.6, 1.2),
               win(t, I('o_que_ficou', 6) + 2, Z('o_que_ficou', 6), 0.6, 0.6),
               win(t, I('fecho', 1) + 2.5, DUR - 0.5, 1.5, 0.5))
    cor_anel = M.ALERTA if I('ultimos_dias', 8) < t < I('ultimos_dias', 12) + 5 else M.FOCO
    r_anel = 24 if cam.zoom < 3000 else 60
    q.ponto(*QUEDAS, cor_anel, 5 if cam.zoom < 3000 else 9, anel=r_anel, alpha=anel, pulso=t)
    # Ilha Grande, cânion
    a = win(t, I('quedas', 1) + 1.8, Z('quedas', 1) + 0.6)
    if a > 0: q.area(V['ilha_grande'], M.FOCO, 0.18 * a, borda=(*M.FOCO, 0.7 * a), largura=1.5)
    # Ciudad Real, província, reduções, bandeirantes, rota
    a = win(t, I('barreira', 3) + 1.5, Z('barreira', 3) + 0.4)
    q.area(PROVINCIA, M.LUZ, 0.10 * a, borda=(*M.LUZ, 0.55 * a), largura=1.6, tracejado=[8, 6])
    a2 = win(t, I('barreira', 3), Z('barreira', 4) + 0.3)
    q.ponto(*FOZ_PIQUIRI, M.LUZ, 7, alpha=a2)
    red = win(t, I('barreira', 4), I('barreira', 5) + 3.5) * (1 - 0.7 * e(t, I('barreira', 5) + 2, I('barreira', 5) + 4))
    if red > 0:
        for nome in ('Paranapanema', 'Ivaí'): q.linha(V['bacia'][nome], M.LUZ, 3.5, red)
        q.linha(V['rios']['Rio Piquiri'], M.LUZ, 3.5, red)
    a = win(t, I('barreira', 5) + 0.6, Z('barreira', 5) + 0.6)
    if a > 0:
        for k, alvo in enumerate([(-51.6, -22.9), (-51.4, -24.0), (-52.4, -24.6)]):
            u = e(t, I('barreira', 5) + 0.6 + 0.4 * k, I('barreira', 5) + 3.0 + 0.4 * k)
            ln = LineString([SP, ((SP[0] + alvo[0]) / 2, (SP[1] + alvo[1]) / 2 + 0.7), alvo])
            q.linha(trecho(ln, 0, u), M.ALERTA, 3, a)
        q.ponto(*SP, M.ALERTA, 7, alpha=a)
    a = win(t, I('barreira', 6), Z('barreira', 8) + 0.8, 0.5, 0.8)
    if a > 0:
        u1 = e(t, I('barreira', 6) + 0.6, I('barreira', 7) + 0.4)
        q.linha(trecho(ROTA1, 0, u1), M.LUZ, 4, a)
        u2 = e(t, I('barreira', 8), I('barreira', 8) + 2.4)
        q.linha(trecho(DESVIO, 0, u2), M.LUZ, 3, a, tracejado=[5, 6])
        u3 = e(t, I('barreira', 8) + 2.2, Z('barreira', 8) - 0.5)
        q.linha(trecho(ROTA2, 0, u3), M.LUZ, 4, a)
        q.ponto(*DESTINO, M.LUZ, 7, alpha=a * e(t, Z('barreira', 8) - 1, Z('barreira', 8) - 0.4))
    # fronteira
    a = win(t, I('fronteira', 1), Z('fronteira', 7) + 0.5, 0.4, 0.8)
    if a > 0:
        q.linha(trecho(FRONT_LINHA, 0, e(t, I('fronteira', 1) + 0.5, I('fronteira', 1) + 4)), M.TEXTO, 4, a)
    a = win(t, I('fronteira', 3), Z('fronteira', 3) + 0.4)
    if a > 0:
        x, y = cam.xy(*QUEDAS)
        q.linha(LineString([cam.lonlat(x - 90, y - 150), QUEDAS, cam.lonlat(x - 30, y + 60)]), VERDE_F, 4, a)
        q.linha(LineString([cam.lonlat(x - 60, y - 150), cam.lonlat(x + 60, y - 10), cam.lonlat(x + 20, y + 60)]), M.ALERTA, 4, a, tracejado=[9, 7])
    a = win(t, I('fronteira', 6), Z('fronteira', 7) + 0.4)
    if a > 0:
        x, y = cam.xy(*QUEDAS); ctx = q.ctx
        ctx.save(); ctx.translate(x, y); ctx.rotate(-0.9)
        ctx.rectangle(-70, -26, 70, 52); ctx.set_source_rgba(*VERDE_F, 0.55 * a); ctx.fill()
        ctx.rectangle(0, -26, 70, 52); ctx.set_source_rgba(*M.ALERTA, 0.55 * a); ctx.fill()
        ctx.restore()
    a = win(t, I('fronteira', 5), Z('fronteira', 5) + 0.3)
    if a > 0: q.ponto(QUEDAS[0] - 0.05, QUEDAS[1] + 0.05, M.ALERTA, 9, anel=18, alpha=a)
    a = win(t, I('fronteira', 8), Z('fronteira', 9) + 0.5)
    if a > 0:
        q.linha(trecho(EIXO_LAGO, 0, e(t, I('fronteira', 8) + 2.4, I('fronteira', 8) + 5.5)), M.LUZ, 3, a, tracejado=[3, 7])
    # barragem
    a = max(win(t, I('fronteira', 8), Z('fronteira', 9) + 0.5), win(t, I('ultimos_dias', 9), Z('ultimos_dias', 11)),
            win(t, I('o_que_ficou', 2), Z('o_que_ficou', 3)))
    if a > 0:
        x, y = cam.xy(*BARRAGEM); ctx = q.ctx; ctx.set_line_width(max(4, cam.zoom / 220)); ctx.set_source_rgba(*M.LUZ, a)
        ctx.move_to(x - max(14, cam.zoom / 90), y - max(6, cam.zoom / 300)); ctx.line_to(x + max(14, cam.zoom / 90), y + max(6, cam.zoom / 300)); ctx.stroke()
    # turistas
    a = win(t, I('ultimos_dias', 0), Z('ultimos_dias', 0) + 0.8)
    if a > 0:
        gua = CIDADES['Guaíra']
        for k, c in enumerate(['São Paulo', 'Curitiba', 'Londrina', 'Campo Grande', 'Assunção', 'Foz do Iguaçu']):
            o = CIDADES[c]; ln = LineString([o, ((o[0] + gua[0]) / 2, (o[1] + gua[1]) / 2 + 0.5), gua])
            q.linha(trecho(ln, 0, e(t, I('ultimos_dias', 0) + 0.2 * k, I('ultimos_dias', 0) + 2.5 + 0.2 * k)), M.LUZ, 2.5, a * 0.9)
            q.ponto(*o, M.LUZ, 5, alpha=a)
    a = win(t, I('ultimos_dias', 6), Z('ultimos_dias', 6) + 0.4)
    if a > 0:
        q.linha(trecho(LineString([CIDADES['Guaíra'], QUEDAS]), 0, e(t, I('ultimos_dias', 6) + 1, Z('ultimos_dias', 6))), M.TEXTO, 3, a, tracejado=[2, 8])
    # linhas de transmissão
    a = win(t, I('o_que_ficou', 2) + 1.5, Z('o_que_ficou', 3) + 0.3)
    if a > 0:
        for alvo in [(-47.0, -23.6), (-57.58, -25.28), (-49.27, -25.43)]:
            q.linha(trecho(LineString([BARRAGEM, alvo]), 0, e(t, I('o_que_ficou', 2) + 2, I('o_que_ficou', 2) + 5)), M.LUZ, 2.5, a, tracejado=[4, 6])
    # margens do lago (atingidos / Avá-Guarani)
    a = max(win(t, I('o_que_ficou', 1), Z('o_que_ficou', 1) + 0.4), win(t, b0('ava_guarani'), Z('ava_guarani', 1) + 0.4))
    if a > 0: q.linha(LAGO_CONTORNO, M.LUZ, 2.2, a * 0.85)
    # Guaíra e Foz
    a = win(t, I('o_que_ficou', 4), Z('o_que_ficou', 5) + 0.3)
    if a > 0:
        q.ponto(*CIDADES['Guaíra'], M.MUTED, 8, alpha=a)
        q.ponto(*CIDADES['Foz do Iguaçu'], M.LUZ, 8 + 10 * e(t, I('o_que_ficou', 5), I('o_que_ficou', 5) + 1.5), alpha=a)

    fr = q.numpy()
    if colonial > 0:   # tom de mapa antigo
        s = fr.astype(np.float32); cinza = s.mean(2, keepdims=True)
        sep = np.concatenate([cinza * 0.78, cinza * 0.95, cinza * 1.18], 2)
        fr = np.clip(s * (1 - 0.55 * colonial) + sep * 0.55 * colonial, 0, 255).astype(np.uint8)

    # ----- textos e gráficos -----
    sobre(fr, t, cam)
    # grão e fades
    fr = np.clip(fr.astype(np.float32) + RUIDO, 0, 255).astype(np.uint8)
    f = min(e(t, 0, 1.2), 1 - e(t, DUR - 1.0, DUR))
    return cv2.convertScaleAbs(fr, alpha=f) if f < 1 else fr
VERDE_F = tuple(c / 255 for c in VERDE)
CRED = spr([L('Mapa: © colaboradores do OpenStreetMap · Divisas: IBGE · Relevo: Copernicus DEM', 'Regular', 20, (150, 166, 188))])

def rotulo(fr, cam, nome, lonlat, t, a, dx=14, dy=-30, cor=BRANCO, tam=28):
    if a <= 0: return
    x, y = cam.xy(*lonlat); put(fr, spr([L(nome, 'SemiBold', tam, cor)]), x + dx, y + dy, a)

def sobre(fr, t, cam):
    x = 110
    def T(ls, a, b, y=360, xx=None, i=0.6, o=0.5):
        al = win(t, a, b, i, o)
        if al > 0: put(fr, spr(ls), xx if xx is not None else x, y + (1 - e(t, a, a + i)) * 16, al)
        return al
    # escurecimento da coluna de texto (quase sempre há texto)
    coluna(fr, 0.85 * win(t, 0.5, DUR - FINAL, 1, 1))

    # rótulos de lugar
    rotulo(fr, cam, 'Guaíra', CIDADES['Guaíra'], t, win(t, I('abertura', 1) + 2, I('abertura', 2) + 0.5) * (cam.zoom > 300), 16, 6)
    rotulo(fr, cam, 'rio Paraná', (-53.2, -22.0), t, win(t, 2.0, Z('abertura', 0)), cor=AZUL)
    rotulo(fr, cam, 'BRASIL', (-50.5, -12.0), t, win(t, 1.5, Z('abertura', 0)), cor=CINZA, tam=26)
    rotulo(fr, cam, 'PARAGUAI', (-58.6, -23.2), t, win(t, 1.5, Z('abertura', 0)), cor=CINZA, tam=22)
    rotulo(fr, cam, 'Ilha Grande', (ILHA.x, ILHA.y), t, win(t, I('quedas', 1) + 2.2, Z('quedas', 1) + 0.4), 30, -10, TURQ)
    rotulo(fr, cam, 'Ciudad Real del Guairá', FOZ_PIQUIRI, t, win(t, I('barreira', 3) + 0.4, Z('barreira', 3) + 0.4), 14, -36, OURO)
    rotulo(fr, cam, 'província do Guairá (área aproximada)', (-51.6, -25.3), t, win(t, I('barreira', 3) + 2, Z('barreira', 3) + 0.4), 0, 0, OURO, 24)
    rotulo(fr, cam, 'São Paulo', SP, t, win(t, I('barreira', 5) + 0.6, Z('barreira', 5) + 0.6), 12, 6, VERM)
    rotulo(fr, cam, 'Misiones (Argentina)', DESTINO, t, win(t, Z('barreira', 8) - 1, Z('barreira', 8) + 0.6), 14, -6, OURO)
    rotulo(fr, cam, 'Itaipu', BARRAGEM, t, max(win(t, I('fronteira', 8) + 1.5, Z('fronteira', 9) + 0.4),
                                                win(t, I('ultimos_dias', 9) + 1.5, Z('ultimos_dias', 9) + 0.4),
                                                win(t, I('o_que_ficou', 2) + 1.5, Z('o_que_ficou', 2) + 0.4)), 22, -16, OURO, 30)
    rotulo(fr, cam, 'Foz do Iguaçu', CIDADES['Foz do Iguaçu'], t, win(t, I('o_que_ficou', 5), Z('o_que_ficou', 5) + 0.3), 22, 0, OURO)
    rotulo(fr, cam, 'Guaíra', CIDADES['Guaíra'], t, max(win(t, I('o_que_ficou', 4), Z('o_que_ficou', 5) + 0.3),
                                                         win(t, I('ultimos_dias', 1) + 2, Z('ultimos_dias', 2))), 16, 6)
    rotulo(fr, cam, 'Porto Coronel Renato', (QUEDAS[0] - 0.05, QUEDAS[1] + 0.05), t, win(t, I('fronteira', 5) + 0.5, Z('fronteira', 5) + 0.3), -300, -60, VERM)

    # ---------- abertura ----------
    T([L('Como some', s=58), L('uma cachoeira', s=58, g=18),
       L([('com mais água que o ', BRANCO)], 'Medium', 36, g=0), L([('Niágara', AZUL), (' e o ', BRANCO), ('Iguaçu', AZUL), (' juntos?', BRANCO)], 'Medium', 36)],
      I('abertura', 0) + 0.3, Z('abertura', 0) + 0.5, 380)
    T([L('Sete Quedas', s=72, c=TURQ), L('Guaíra (PR)', 'Medium', 34, CINZA)], I('abertura', 1) + 1.5, Z('abertura', 1) + 0.4, 420)
    a = win(t, I('abertura', 2), I('abertura', 3) + 1.0, 0.4, 0.6)
    if a > 0:
        d = dia(t, *T_ENCHE_A); data = f'{13 + d:02d}/10/1982'
        put(fr, spr([L('OUTUBRO DE 1982', 'SemiBold', 30, CINZA, 6), L(data, 'B', 92, BRANCO, 4), L(f'dia {d} de 14', 'Medium', 34, AZUL)]), x, 380, a)
    T([L('De propósito.', s=72, c=OURO)], I('abertura', 3) + 2.2, Z('abertura', 3) + 0.6, 460)
    a = win(t, I('abertura', 4) + 0.3, b0('quedas') - 0.3, 0.8, 0.8)
    if a > 0:
        escurecer(fr, 0.55 * a)
        put(fr, spr([L('MAIS ÁGUA QUE O NIÁGARA', s=96), L([('E O BRASIL ', BRANCO), ('AFOGOU', OURO)], s=96)]), 960, 400, a, centro=True)

    # ---------- capítulos ----------
    for bid, n, tit in CAP:
        ta = b0(bid) - 1.2
        a = win(t, ta, ta + 3.4, 0.5, 0.7)
        if a > 0: put(fr, spr([L(n, 'B', 44, AZUL, 4), L(tit, 'B', 44, BRANCO)]), x, 150, a)
        prox = [b0(b) for b, _, _ in CAP if b0(b) > b0(bid)] + [b0('fecho')]
        a = win(t, ta + 3.2, min(prox) - 1.3, 0.6, 0.6)
        if a > 0: put(fr, spr([L(f'{n}  ·  {tit}', 'SemiBold', 24, CINZA)]), x, 60, a * 0.9)

    # ---------- 1. quedas ----------
    T([L('A bacia do Paraná', s=54), L('junta a água de boa parte', 'Medium', 33, CINZA), L('do centro-sul do Brasil.', 'Medium', 33, CINZA)],
      I('quedas', 0) + 0.3, Z('quedas', 0) + 0.6, 380)
    T([L('Largo, espalhado', s=56), L([('entre ', BRANCO), ('dezenas de ilhas.', TURQ)], s=56)], I('quedas', 1) + 0.4, Z('quedas', 1) + 0.4, 400)
    T([L('De 5 km de largura', s=54), L([('para um ', BRANCO), ('cânion estreito.', TURQ)], s=54), L('Medidas aproximadas, somando fontes diferentes.', 'Regular', 24, CINZA)],
      I('quedas', 2) + 0.5, Z('quedas', 2) + 0.4, 400)
    # esquema dos 19 saltos em 7 grupos
    a = win(t, I('quedas', 3), Z('quedas', 3) + 0.4)
    if a > 0:
        escurecer(fr, 0.45 * a)
        put(fr, spr([L('19 saltos', s=64, c=TURQ), L('em 7 grupos', s=64), L('esquema ilustrativo', 'Regular', 24, CINZA)]), x, 330, a)
        grupos = [3, 2, 3, 4, 2, 3, 2]; k = 0
        o = fr.copy()
        for gi, n in enumerate(grupos):
            cx = 1040 + gi * 115
            for j in range(n):
                v = e(t, I('quedas', 3) + 0.3 + 0.12 * k, I('quedas', 3) + 0.6 + 0.12 * k); k += 1
                if v > 0: cv2.circle(o, (cx + (j - (n - 1) / 2) * 30 // 1 if False else int(cx + (j - (n - 1) / 2) * 30), int(560 + (j % 2) * 26)), int(11 * v), TURQ[::-1], -1, cv2.LINE_AA)
            cv2.putText(o, '', (0, 0), 0, 1, (0, 0, 0))
        cv2.addWeighted(o, a, fr, 1 - a, 0, fr)
        for gi in range(7):
            put(fr, spr([L(str(gi + 1), 'B', 30, CINZA)]), 1040 + gi * 115, 620, a * e(t, I('quedas', 3) + 1.5, I('quedas', 3) + 2.2), centro=True)
    # 40 m e um prédio de 13 andares
    a = win(t, I('quedas', 4), Z('quedas', 4) + 0.3)
    if a > 0:
        escurecer(fr, 0.5 * a)
        put(fr, spr([L('~40 m', s=80, c=TURQ), L('a maior queda', 'Medium', 34, CINZA, 30),
                     L('Mas o que impressionava', 'SemiBold', 34), L('era a quantidade de água.', 'SemiBold', 34, OURO)]), x, 360, a)
        base = 860; hq = 400 * e(t, I('quedas', 4) + 0.3, I('quedas', 4) + 1.8)
        ret(fr, 1150, base - hq, 1290, base, (70, 150, 200), a)                # coluna d'água
        ret(fr, 1420, base - 400, 1540, base, (70, 82, 104), a)                # prédio
        for k in range(13): ret(fr, 1432, base - 400 + 8 + k * 30.5, 1528, base - 400 + 24 + k * 30.5, (110, 124, 150), a * 0.6)
        put(fr, spr([L('queda', 'SemiBold', 26, AZUL)]), 1220, base + 14, a, centro=True)
        put(fr, spr([L('prédio de 13 andares', 'SemiBold', 26, CINZA)]), 1480, base + 14, a, centro=True)
    # 13 mil m³/s
    a = win(t, I('quedas', 5), Z('quedas', 5) + 0.4)
    if a > 0:
        escurecer(fr, 0.55 * a); v = 13300 * e(t, I('quedas', 5) + 0.4, I('quedas', 5) + 3.2)
        put(fr, spr([L('VAZÃO MÉDIA (ESTIMATIVA)', 'SemiBold', 30, CINZA, 8), L(f'~{num(round(v, -2))}', 'B', 150, AZUL, 0),
                     L('metros cúbicos por segundo', 'Medium', 40, BRANCO)]), x, 330, a)
    # barras de comparação
    a = win(t, I('quedas', 6), Z('quedas', 7) + 0.4)
    if a > 0:
        escurecer(fr, 0.6 * a)
        itens = [('Sete Quedas', 13300, AZUL, '13.300'), ('Niágara', 2400, CINZA, '2.400'), ('Iguaçu', 1750, CINZA, '1.750')]
        boy = e(t, I('quedas', 7) + 3.0, I('quedas', 7) + 4.0)
        if boy > 0: itens.append(('Boyoma (Congo)', 16990, VERM, '16.990'))
        put(fr, spr([L('Vazão média, em m³/s', 'SemiBold', 34, BRANCO)]), x, 300, a)
        barras(fr, itens, x, 400, 1100, e(t, I('quedas', 6), I('quedas', 6) + 3), a, maxv=16990)
        if boy > 0:
            put(fr, spr([L('"A maior do mundo em volume" é um título discutido.', 'SemiBold', 30, VERM)]), x, 720, a * boy)

    # ---------- 2. barreira ----------
    T([L('Antes de cartão-postal,', s=56), L([('uma ', BRANCO), ('barreira.', OURO)], s=56)], I('barreira', 0) + 0.3, Z('barreira', 0) + 0.4, 400)
    T([L('GUAIRÁ', s=110, c=OURO, g=10), L('Nome guarani, de significado discutido.', 'Medium', 32, BRANCO, 18),
       L('Hipóteses:', 'SemiBold', 28, CINZA, 4), L('· o nome de um cacique', 'Regular', 28, CINZA),
       L([('· ', CINZA), ('"o lugar por onde não se passa"', OURO)], 'Regular', 28), L('· "rio que vai além"', 'Regular', 28, CINZA)],
      I('barreira', 1) + 0.2, Z('barreira', 1) + 0.4, 300)
    T([L('Território guarani', s=56), L([('e lugar ', BRANCO), ('sagrado.', TURQ)], s=56)], I('barreira', 2) + 0.3, Z('barreira', 2) + 0.4, 400)
    T([L('Meados do século 16', 'SemiBold', 32, CINZA, 6), L('Ciudad Real', s=58, c=OURO), L('del Guairá', s=58, c=OURO)], I('barreira', 3) + 0.3, Z('barreira', 3) + 0.4, 380)
    T([L('1610 a 1628', 'SemiBold', 32, CINZA, 6), L('Mais de uma dezena', s=54), L([('de ', BRANCO), ('reduções jesuíticas.', OURO)], s=54)], I('barreira', 4) + 0.3, Z('barreira', 4) + 0.4, 380)
    T([L('1628 a 1631', 'SemiBold', 32, CINZA, 6), L('Bandeirantes', s=58, c=VERM), L('destroem as reduções.', s=50)], I('barreira', 5) + 0.3, Z('barreira', 5) + 0.4, 380)
    T([L('Dezembro de 1631', 'SemiBold', 32, CINZA, 6), L('A fuga', s=60, c=OURO), L('rio abaixo.', s=60)], I('barreira', 6) + 0.3, Z('barreira', 6) + 0.4, 380)
    T([L('~300', s=110, c=OURO), L('canoas vazias,', s=50), L('despedaçadas nas quedas.', 'Medium', 34, CINZA)], I('barreira', 7) + 0.3, Z('barreira', 7) + 0.4, 360)
    a = win(t, I('barreira', 8) + 0.2, Z('barreira', 8) + 0.6)
    if a > 0:
        u = e(t, I('barreira', 8) + 3.5, Z('barreira', 8) - 1.0); v = 12000 - 8000 * u
        put(fr, spr([L('PARTIRAM ~12 MIL', 'SemiBold', 30, CINZA, 4), L(f'~{num(round(v, -2))}', 'B', 110, OURO),
                     L('chegaram (estimativa)', 'Medium', 34, BRANCO)]), x, 360, a)

    # ---------- 3. fronteira ----------
    T([L('Século 19', 'SemiBold', 32, CINZA, 6), L('Um problema', s=60), L([('de ', BRANCO), ('fronteira.', OURO)], s=60)], I('fronteira', 0) + 0.3, Z('fronteira', 0) + 0.4, 400)
    T([L('Tratado de 1872', s=54, g=14), L('"...pelo álveo do Paraná', 'Medium', 32, CINZA), L('desde a foz do Iguaçu', 'Medium', 32, CINZA),
       L([('até o ', CINZA), ('Salto Grande das Sete Quedas', BRANCO), ('"', CINZA)], 'Medium', 32)], I('fronteira', 1) + 0.3, Z('fronteira', 1) + 0.4, 360)
    T([L('Sete Quedas', s=56), L([('não era ', BRANCO), ('um salto só.', OURO)], s=56), L('E nunca teve marco.', 'Medium', 34, CINZA)], I('fronteira', 2) + 0.3, Z('fronteira', 2) + 0.4, 390)
    T([L([('━ ', VERDE), ('Brasil: pelo maior salto', BRANCO)], 'SemiBold', 36, g=10), L([('┅ ', VERM), ('Paraguai: as quedas eram paraguaias', BRANCO)], 'SemiBold', 36, g=14),
       L('esquema ilustrativo', 'Regular', 24, CINZA)], I('fronteira', 3) + 0.3, Z('fronteira', 3) + 0.4, 420)
    T([L('A água', s=60), L([('valia ', BRANCO), ('energia.', OURO)], s=60)], I('fronteira', 4) + 1.5, Z('fronteira', 4) + 0.4, 420)
    T([L('1965', s=80, c=VERM), L('Porto Coronel Renato', s=44), L('Tropa brasileira perto das quedas.', 'Medium', 32, CINZA), L('O Paraguai protesta.', 'Medium', 32, CINZA)],
      I('fronteira', 5) + 0.3, Z('fronteira', 5) + 0.4, 360)
    T([L('22/06/1966 · Ata do Iguaçu', 'SemiBold', 32, CINZA, 8), L([('em ', BRANCO), ('condomínio', OURO)], s=60), L([('energia em ', BRANCO), ('partes iguais', OURO)], s=50)],
      I('fronteira', 6) + 0.3, Z('fronteira', 6) + 0.4, 380)
    T([L('Demarcação:', s=56), L('sem data.', s=56, c=OURO)], I('fronteira', 7) + 0.2, Z('fronteira', 7) + 0.4, 420)
    T([L('26/04/1973', 'SemiBold', 32, CINZA, 6), L('Tratado', s=60), L('de Itaipu', s=60, c=OURO), L('a ~170 km rio abaixo', 'Medium', 34, CINZA)], I('fronteira', 8) + 0.3, Z('fronteira', 8) + 0.4, 360)
    T([L('Nunca julgada.', s=58), L('Coberta pela água.', s=58, c=AZUL)], I('fronteira', 9) + 0.2, Z('fronteira', 9) + 0.4, 420)
    T([L('Você já tinha ouvido', s=54), L('falar dessa disputa?', s=54, c=OURO, g=16), L('Conta nos comentários.', 'Medium', 34, CINZA)],
      I('fronteira', 10) + 0.2, Z('fronteira', 10) + 0.8, 400)

    # ---------- 4. últimos dias ----------
    ev = [(I('ultimos_dias', 2), 0.02, '04/06/1981', CINZA), (I('ultimos_dias', 3), 0.40, '17/01/1982', VERM),
          (I('ultimos_dias', 5), 0.62, '23/07', BRANCO), (I('ultimos_dias', 7), 0.74, '09/09', BRANCO),
          (I('ultimos_dias', 8), 0.80, '29/09', VERM), (I('ultimos_dias', 9), 0.86, '13/10', AZUL),
          (I('ultimos_dias', 12), 0.92, '27/10', AZUL), (I('ultimos_dias', 13), 0.98, '05/11', OURO)]
    linha_do_tempo(fr, t, win(t, I('ultimos_dias', 2), Z('ultimos_dias', 13) + 0.5, 0.6, 0.8), ev)
    T([L('A corrida', s=60), L([('para ', BRANCO), ('ver as quedas.', OURO)], s=60)], I('ultimos_dias', 0) + 0.3, Z('ultimos_dias', 0) + 0.4, 400)
    T([L('População de Guaíra', 'SemiBold', 34, CINZA, 6), L('×2', 'B', 130, OURO), L('nos fins de semana e feriados', 'Medium', 32, BRANCO), L('segundo a Secretaria de Turismo', 'Regular', 24, CINZA)],
      I('ultimos_dias', 1) + 0.3, Z('ultimos_dias', 1) + 0.4, 340)
    T([L('Junho de 1981', 'SemiBold', 32, CINZA, 6), L('Fim do Parque', s=56), L('Nacional.', s=56)], I('ultimos_dias', 2) + 0.3, Z('ultimos_dias', 2) + 0.4, 400)
    a = win(t, I('ultimos_dias', 3) + 0.2, Z('ultimos_dias', 4) + 0.3)
    if a > 0:
        escurecer(fr, 0.55 * a * e(t, Z('ultimos_dias', 3) - 3, Z('ultimos_dias', 3)))
        put(fr, spr([L('17 de janeiro de 1982', 'SemiBold', 32, CINZA, 6), L('Uma ponte pênsil', s=50), L('se rompe, lotada.', s=50, g=16)]), x, 330, a)
        put(fr, spr([L('32', 'B', 170, VERM), L('mortos', 'SemiBold', 40, BRANCO)]), x, 560, a * e(t, Z('ultimos_dias', 3) - 2.6, Z('ultimos_dias', 3) - 1.6))
    T([L('Julho de 1982', 'SemiBold', 32, CINZA, 6), L('Quarup', s=72, c=OURO), L('milhares de pessoas', 'Medium', 34, BRANCO), L('o ritual indígena de despedida dos mortos', 'Regular', 28, CINZA)],
      I('ultimos_dias', 5) + 0.3, Z('ultimos_dias', 5) + 0.4, 360)
    T([L('Passeata barrada', s=54), L('pelo Exército.', s=54, c=VERM), L('Marcha em silêncio até os saltos.', 'Medium', 34, CINZA)], I('ultimos_dias', 6) + 0.3, Z('ultimos_dias', 6) + 0.4, 390)
    T([L('9 de setembro de 1982', 'SemiBold', 32, CINZA, 6), L('"Adeus a', s=60), L('Sete Quedas"', s=60, c=OURO), L('Carlos Drummond de Andrade, no Jornal do Brasil', 'Medium', 28, CINZA)],
      I('ultimos_dias', 7) + 0.3, Z('ultimos_dias', 7) + 0.4, 360)
    T([L('Visitas', s=60), L('proibidas.', s=60, c=VERM)], I('ultimos_dias', 8) + 0.2, Z('ultimos_dias', 8) + 0.4, 420)
    T([L('13 de outubro de 1982', 'SemiBold', 32, CINZA, 6), L('Comportas', s=60), L('fechadas.', s=60, c=AZUL)], I('ultimos_dias', 9) + 0.3, Z('ultimos_dias', 9) + 0.4, 390)
    T([L('Previsto: meses.', s=54), L([('Mas o rio estava ', BRANCO), ('em cheia.', AZUL)], 'SemiBold', 40)], I('ultimos_dias', 10) + 0.3, Z('ultimos_dias', 10) + 0.2, 400)
    a = win(t, Z('ultimos_dias', 10), I('ultimos_dias', 13) - 0.2, 0.4, 0.6)
    if a > 0:
        d = dia(t, *T_ENCHE_U); data = f'{13 + d:02d}/10/1982'
        put(fr, spr([L(f'DIA {d}', 'B', 120, AZUL if d < 14 else BRANCO, 4), L(data, 'SemiBold', 40, BRANCO)]), x, 340, a)
        ani = e(t, I('ultimos_dias', 11) + 2.5, I('ultimos_dias', 11) + 4)
        if ani > 0 and t < Z('ultimos_dias', 11) + 0.5:
            put(fr, spr([L('Operação Mymba Kuera', 'SemiBold', 30, TURQ), L('dezenas de milhares de animais resgatados', 'Medium', 28, CINZA)]), x, 600, a * ani)
        fim = e(t, I('ultimos_dias', 12) + 3.0, I('ultimos_dias', 12) + 4.0)
        if fim > 0: put(fr, spr([L('As Sete Quedas', s=50), L('desapareceram.', s=50, c=OURO)]), x, 600, a * fim)
    T([L('5 de novembro de 1982', 'SemiBold', 32, CINZA, 6), L('Inauguração.', s=58), L('Figueiredo e Stroessner, dois generais.', 'Medium', 30, CINZA)], I('ultimos_dias', 13) + 0.3, Z('ultimos_dias', 13) + 0.8, 400)

    # ---------- 5. o que ficou ----------
    T([L('1.350 km²', s=96, c=AZUL), L('de lago, por uns 170 km', 'Medium', 36, BRANCO)], I('o_que_ficou', 0) + 0.3, Z('o_que_ficou', 0) + 0.4, 400)
    T([L('16', s=96, c=OURO), L('municípios brasileiros atingidos', 'Medium', 34, BRANCO, 20), L('~40 mil', s=80, c=OURO), L('pessoas desapropriadas no lado brasileiro', 'Medium', 32, BRANCO)],
      I('o_que_ficou', 1) + 0.3, Z('o_que_ficou', 1) + 0.4, 300)
    T([L('Itaipu', s=72, c=OURO), L('14.000 MW', s=60), L('20 unidades geradoras', 'Medium', 34, CINZA)], I('o_que_ficou', 2) + 0.3, Z('o_que_ficou', 2) + 0.4, 380)
    a = win(t, I('o_que_ficou', 3) + 0.2, Z('o_que_ficou', 3) + 0.4)
    if a > 0:
        escurecer(fr, 0.55 * a)
        put(fr, spr([L('Consumo de eletricidade atendido por Itaipu em 2025', 'SemiBold', 34, BRANCO)]), x, 330, a)
        barras(fr, [('Paraguai', 87.6, OURO, '87,6%'), ('Brasil', 6.7, AZUL, '6,7%')], x, 430, 1100, e(t, I('o_que_ficou', 3) + 0.3, I('o_que_ficou', 3) + 3.5), a, maxv=100, gap=90)
    a = win(t, I('o_que_ficou', 4) + 0.2, Z('o_que_ficou', 5) + 0.4)
    if a > 0:
        put(fr, spr([L('Guaíra', s=64, g=10)]), x, 300, a)
        barras(fr, [('1980', 30000, CINZA, '~30 mil'), ('2022', 32097, BRANCO, '32.097')], x, 420, 520, e(t, I('o_que_ficou', 4) + 0.5, I('o_que_ficou', 4) + 4), a, maxv=40000, gap=84)
        put(fr, spr([L('Foz do Iguaçu ficou com a usina', 'SemiBold', 34, OURO), L('e cresceu muito.', 'SemiBold', 34, OURO)]), x, 640, a * e(t, I('o_que_ficou', 5), I('o_que_ficou', 5) + 0.6))
    T([L('Fevereiro de 2026', 'SemiBold', 32, CINZA, 6), L('O lago baixa,', s=56), L('as pedras aparecem.', s=56, c=TURQ), L('cota de cerca de 217 m, por manutenção da usina', 'Regular', 26, CINZA)],
      I('o_que_ficou', 6) + 0.3, Z('o_que_ficou', 6) + 0.4, 370)
    T([L('A cachoeira', s=58), L('não volta.', s=58, c=OURO, g=18), L('1996: rochas removidas com explosivos', 'SemiBold', 30, BRANCO), L('numa faixa de 1,4 km × 80 m, para navegação', 'Medium', 28, CINZA)],
      I('o_que_ficou', 7) + 0.3, Z('o_que_ficou', 7) + 0.8, 370)

    # ---------- 6. Avá-Guarani ----------
    escurecer(fr, 0.35 * win(t, b0('ava_guarani') - 0.5, b0('fecho') - 0.2, 1, 1))
    T([L('Uma paisagem perdida.', s=54), L([('Mas houve quem', BRANCO)], s=54), L('perdesse mais.', s=54, c=OURO)], I('ava_guarani', 0) + 0.3, Z('ava_guarani', 0) + 0.4, 390)
    T([L('Avá-Guarani', s=72, c=TURQ), L('retirados sem indenização,', 'Medium', 36, BRANCO), L('por não terem título das terras', 'Medium', 36, CINZA)], I('ava_guarani', 1) + 0.3, Z('ava_guarani', 1) + 0.4, 390)
    a = win(t, I('ava_guarani', 2) + 0.2, Z('ava_guarani', 2) + 0.4)
    if a > 0:
        put(fr, spr([L('2025 · Pedido de desculpas do Estado brasileiro', 'SemiBold', 32, CINZA, 18),
                     L('Sete Quedas, local sagrado', s=52, c=TURQ), L('"onde os pajés se conectavam', 'Medium', 38, BRANCO), L('com as divindades"', 'Medium', 38, BRANCO, 14),
                     L('Documento oficial, Itaipu Binacional', 'Regular', 24, CINZA)]), x, 340, a)
    a = win(t, I('ava_guarani', 3) + 0.2, Z('ava_guarani', 3) + 0.8)
    if a > 0:
        escurecer(fr, 0.4 * a)
        put(fr, spr([L('Acordo no STF (2025)', 'SemiBold', 32, CINZA, 8)]), x, 300, a)
        s1 = int(470 * math.sqrt(3 / 55)); s2 = 470; y0 = 380
        u1 = e(t, I('ava_guarani', 3) + 0.5, I('ava_guarani', 3) + 1.5); u2 = e(t, I('ava_guarani', 3) + 3.5, I('ava_guarani', 3) + 5)
        ret(fr, 1150, y0, 1150 + s2, y0 + s2 * u2, (60, 120, 110), a * u2 * 0.7)
        ret(fr, 1150, y0, 1150 + s1, y0 + s1 * u1, TURQ, a * u1)
        put(fr, spr([L('3 mil ha', 'B', 54, TURQ), L('compra prevista', 'Medium', 30, BRANCO, 24)]), x, 400, a * u1)
        put(fr, spr([L('55 mil ha', 'B', 54, BRANCO), L('o que os Avá-Guarani reivindicam', 'Medium', 30, CINZA)]), x, 560, a * u2)

    # ---------- fecho ----------
    a = win(t, I('fecho', 0) + 0.2, Z('fecho', 0) + 0.4)
    if a > 0: put(fr, spr([L('Itaipu valeu', s=60), L('Sete Quedas?', s=60, c=OURO)]), x, 420, a)
    T([L('Debaixo de um', s=56), L('lago tranquilo.', s=56, c=AZUL)], I('fecho', 1) + 0.3, Z('fecho', 1) + 0.6, 420)
    a = win(t, I('fecho', 2), DUR, 0.8, 0.01)
    if a > 0:
        escurecer(fr, 0.35 * a)
        put(fr, spr([L('Você ou alguém da sua família', 'SemiBold', 40, BRANCO), L('chegou a ver as Sete Quedas?', 'B', 52, OURO)]), 960, 150, a, centro=True)
        put(fr, spr([L('PONTO CEGO DO MAPA', 'B', 40, BRANCO)]), 960, 930, a * e(t, Z('fecho', 2), Z('fecho', 2) + 1), centro=True)

    # ---------- crédito fixo do mapa (exigência da licença do OpenStreetMap) ----------
    put(fr, CRED, 1880 - CRED[1].shape[1], 1036, 0.9 * (1 - win(t, DUR - FINAL, DUR + 1, 1, 0.01)))
    # ---------- fontes no rodapé ----------
    for a0, b0_, txt in FONTES_TELA:
        al = win(t, a0 + 0.5, b0_ - 0.5, 1, 1) * 0.9 * (1 - win(t, I('ultimos_dias', 2), Z('ultimos_dias', 13) + 0.5))
        if al > 0: put(fr, spr([L(txt, 'Regular', 21, (120, 138, 160))]), x, 996, al)

# ---------- execução ----------
def ffmpeg():
    import shutil
    f = shutil.which('ffmpeg')
    if f: return f
    base = os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\WinGet\Packages')
    for r, _, fs in os.walk(base):
        if 'ffmpeg.exe' in fs: return os.path.join(r, 'ffmpeg.exe')
    raise SystemExit('ffmpeg não encontrado')

if __name__ == '__main__':
    if sys.argv[1] == 'q':
        os.makedirs(os.path.join(CACHE, 'quadros'), exist_ok=True)
        for s in map(float, sys.argv[2:]):
            cv2.imwrite(os.path.join(CACHE, 'quadros', f'q_{s:06.1f}.jpg'), frame(s), [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif sys.argv[1] == 'r':
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen([ffmpeg(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
                              '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(out + '.tmp.mp4', out)
    elif sys.argv[1] == 'dur':
        print(int(DUR * FPS))
