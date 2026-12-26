"""Filme do vídeo 02: "Coloquei 203 milhões de brasileiros no menor estado do país".

  python filme.py q 12.5 80      -> quadros de teste em cache/quadros/
  python filme.py r 0 900 x.mp4  -> renderiza do quadro 0 ao 900
  python filme.py dur            -> total de quadros

Usa ferramentas/motor.py. Os tempos vêm de cache/tempos.json (ferramentas/narrar.py).
Cenas marcadas como "esquema" são ilustrativas (por exemplo, onde ficam as 100 Sergipes de lavoura).
"""
import os, sys, json, csv, math, pickle
import numpy as np, cv2
from shapely.geometry import shape, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union, linemerge
from shapely.affinity import translate, scale
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
sys.path.insert(0, os.path.join(RAIZ, 'ferramentas'))
import motor as M
from motor import (Cam, Quadro, foco, enquadrar, trilho, e, win, L, spr, put, ret, escurecer, coluna, grao,
                   barras, relogio, conta, luzes, num, W, H, BRANCO, OURO, TURQ, AZUL, CINZA, VERM, LARANJA, VERDE)
M.configurar(-15)
T = M.Tempos(AQUI, final=20.0); I, Z, B0 = T.I, T.Z, T.bloco; DUR = T.dur
BAIX = os.path.join(RAIZ, 'dados', 'baixados'); CACHE = os.path.join(AQUI, 'cache')

# ---------- dados ----------
def geo(p):
    d = json.load(open(p, encoding='utf8'))
    fs = d['features'] if 'features' in d else [d]
    return unary_union([shape(f['geometry']) for f in fs]).buffer(0)
def preparar():
    # malha oficial do IBGE (API de malhas v3), um polígono por estado; codarea é o código da UF
    import ibge
    estados = ibge.estados()          # malha oficial do IBGE (API de malhas v3)
    mun = {int(os.path.basename(p).split('.')[0]): geo(p) for p in
           [os.path.join(BAIX, 'municipios', f) for f in os.listdir(os.path.join(BAIX, 'municipios')) if f[0].isdigit()]}
    uf = {u: geo(os.path.join(BAIX, 'municipios', f'uf_{u}.geojson')) for u in ('SE', 'AM', 'RR')}
    paises = json.load(open(os.path.join(BAIX, 'ne_50m_admin_0_countries.geojson'), encoding='utf8'))
    viz = unary_union([shape(f['geometry']) for f in paises['features']
                       if f['properties'].get('CONTINENT') == 'South America' and f['properties'].get('ADM0_A3') != 'BRA']).buffer(0)
    rios = json.load(open(os.path.join(BAIX, 'ne_10m_rivers_lake_centerlines.geojson'), encoding='utf8'))
    sf = linemerge(unary_union([shape(f['geometry']) for f in rios['features'] if 'Francisco' in str(f['properties'].get('name'))]))
    if sf.geom_type == 'MultiLineString': sf = max(sf.geoms, key=lambda g: g.length)
    if Point(sf.coords[0]).distance(Point(-36.4, -10.5)) < Point(sf.coords[-1]).distance(Point(-36.4, -10.5)):
        sf = LineString(list(sf.coords)[::-1])            # da nascente para a foz
    pts = [(float(r['longitude']), float(r['latitude']), int(r['populacao_2022']), r['codigo_ibge'])
           for r in csv.DictReader(open(os.path.join(RAIZ, 'dados', 'municipios_2022.csv'), encoding='utf8'))]
    d = dict(estados=estados, mun=mun, uf=uf, viz=viz, sf=sf, pts=pts)
    pickle.dump(d, open(os.path.join(CACHE, 'dados.pkl'), 'wb')); return d
D = pickle.load(open(os.path.join(CACHE, 'dados.pkl'), 'rb')) if os.path.exists(os.path.join(CACHE, 'dados.pkl')) else preparar()
EST = D['estados']; SE = D['uf']['SE']; AM = D['uf']['AM']; RR = D['uf']['RR']; VIZ = D['viz']; SF = D['sf']
BRASIL = unary_union(list(EST.values())).buffer(0)
MUN = D['mun']
ARACAJU, SAOPAULO, TABOAO, RIO, FORTALEZA = MUN[2800308], MUN[3550308], MUN[3552809], MUN[3304557], MUN[2304400]
DENSAS = [(3552809, 'Taboão da Serra', 13417), (3513801, 'Diadema', 12796), (3305109, 'São João de Meriti', 12522),
          (3534401, 'Osasco', 11217), (3510609, 'Carapicuíba', 11202), (3548807, 'São Caetano do Sul', 10805)]
PTS = np.array([(p[0], p[1]) for p in D['pts']]); POP = np.array([p[2] for p in D['pts']], np.float64)
PESO = np.clip(np.sqrt(POP / POP.max()) * 1.6, 0.05, 1.0).astype(np.float32)
EM_SE = np.array([p[3].startswith('28') for p in D['pts']])

# destino de cada luz dentro de Sergipe (sorteio fixo; um pouco mais denso perto de Aracaju)
rng = np.random.default_rng(203)
def sortear(poly, n, centro=None):
    x0, y0, x1, y1 = poly.bounds; out = []
    from shapely.prepared import prep
    pp = prep(poly)
    while len(out) < n:
        c = np.c_[rng.uniform(x0, x1, 4000), rng.uniform(y0, y1, 4000)]
        if centro is not None:
            dd = np.hypot(c[:, 0] - centro[0], c[:, 1] - centro[1])
            c = c[rng.random(len(c)) < 0.35 + 0.65 * np.exp(-dd / 0.6)]
        out += [p for p in c if pp.contains(Point(p))]
    return np.array(out[:n])
CA = ARACAJU.centroid
ALVO = sortear(SE, len(PTS), (CA.x, CA.y))
ATRASO = (np.hypot(PTS[:, 0] - CA.x, PTS[:, 1] - CA.y) / 40.0).clip(0, 1) * 0.55 + rng.random(len(PTS)) * 0.25

# grade de "Sergipes" carimbadas sobre o Brasil (cerca de 388; a contagem na tela usa o número exato)
A_SE = SE.area; bq = math.sqrt(A_SE * M.COS); aq = bq / M.COS
SEc = SE.centroid
CEL = []
for lon in np.arange(-74, -34, aq):
    for lat in np.arange(-34, 6, bq):
        if BRASIL.contains(Point(lon, lat)): CEL.append((lon, lat))
CEL.sort(key=lambda c: math.hypot(c[0] - SEc.x, c[1] - SEc.y))
SE_P = SE.simplify(0.02)
def carimbo(lon, lat, fator=0.92): return scale(translate(SE_P, lon - SEc.x, lat - SEc.y), fator, fator)
# 100 Sergipes de lavoura e pasto (esquema): células no Centro-Oeste, Sul, Sudeste e Matopiba
AGRO_UF = ('MT', 'MS', 'GO', 'PR', 'RS', 'SP', 'MG', 'TO', 'SC', 'BA', 'MA', 'PI', 'RO', 'PA')
AGRO = [c for c in CEL if any(EST[u].contains(Point(c)) for u in AGRO_UF)]
AGRO.sort(key=lambda c: (c[1] < -12) * -1 + rng.random() * 0.8)
AGRO = AGRO[:100]

def transplantar(g, destino):
    """Leva a geometria para outro lugar mantendo a área real (corrige a largura pela latitude)."""
    destino = (float(destino[0]), float(destino[1])); c = g.centroid; f = math.cos(math.radians(c.y)) / math.cos(math.radians(destino[1]))
    return scale(translate(g, destino[0] - c.x, destino[1] - c.y), f, 1.0, origin=destino)

def fatia_sul(poly, frac):
    """Parte de baixo do polígono com a fração de área pedida (para '42% de Sergipe')."""
    x0, y0, x1, y1 = poly.bounds; a, b = y0, y1
    for _ in range(30):
        m = (a + b) / 2
        if poly.intersection(box(x0, y0, x1, m)).area / poly.area < frac: a = m
        else: b = m
    return poly.intersection(box(x0, y0, x1, b))
SE42 = fatia_sul(SE, 0.42)
# 9 posições de Taboão dentro de Aracaju (escolha gulosa, espaçadas)
_cand = [(x, y) for x in np.arange(ARACAJU.bounds[0], ARACAJU.bounds[2], 0.006) for y in np.arange(ARACAJU.bounds[1], ARACAJU.bounds[3], 0.006)
         if ARACAJU.buffer(-0.018).contains(Point(x, y))]
TAB9 = []
for c in sorted(_cand, key=lambda c: -c[1]):
    if all(math.hypot(c[0] - d[0], c[1] - d[1]) > 0.034 for d in TAB9): TAB9.append(c)
    if len(TAB9) == 9: break
# 14 posições para carimbar a cidade de São Paulo dentro de Sergipe (grade, sem amontoar)
_sp_bx = SAOPAULO.bounds; _dx = (_sp_bx[2] - _sp_bx[0]) * 0.95; _dy = (_sp_bx[3] - _sp_bx[1]) * 0.80
SP14 = sorted([(x, y) for x in np.arange(SE.bounds[0], SE.bounds[2], _dx) for y in np.arange(SE.bounds[1], SE.bounds[3], _dy)
               if SE.contains(Point(x, y))], key=lambda c: math.hypot(c[0] - ARACAJU.centroid.x, c[1] - ARACAJU.centroid.y))[:14]

# grade em xadrez de Aracaju, espalhando pelo estado
def grade(passo=0.018):
    x0, y0, x1, y1 = SE.bounds; ls = []
    for x in np.arange(x0, x1, passo): ls.append(LineString([(x, y0), (x, y1)]))
    for y in np.arange(y0, y1, passo): ls.append(LineString([(x0, y), (x1, y)]))
    return unary_union(ls).intersection(SE)
GRADE = grade()
GRADE_AJU = unary_union([LineString([(x, -11.2), (x, -10.8)]) for x in np.arange(-37.2, -37.0, 0.006)] +
                         [LineString([(-37.2, y), (-37.0, y)]) for y in np.arange(-11.2, -10.8, 0.006)]).intersection(ARACAJU)

# ---------- câmeras ----------
V_BR = enquadrar(BRASIL, 0.06, 230)
V_BRc = enquadrar(BRASIL, 0.05, 0)
V_SE = enquadrar(SE, 0.12, 300)
V_AJUc = enquadrar(ARACAJU, 0.08, 300)
V_SEc = enquadrar(SE, 0.10, 0)
V_AJU = foco(-37.07, -10.95, 3600, 260)
V_RUA = foco(-37.06, -10.93, 7000, 120)
V_SP = enquadrar(SAOPAULO, 0.08, 300)
V_GSP = foco(-46.70, -23.60, 2600, 320)
V_SUD = foco(-45.0, -23.15, 520, 260)
V_GSPZ = foco(-46.72, -23.60, 2300, 330)
V_RJZ = foco(-43.33, -22.82, 2300, 330)
V_NE = foco(-38.0, -10.5, 260, 260)
V_SF = enquadrar(SF.buffer(0.5), 0.08, 280)
V_AM = enquadrar(AM, 0.10, 300)
V_RR = enquadrar(RR, 0.12, 300)

KEYS = [
    (0, V_RUA), (I('abertura', 0) + 2.5, V_RUA), (I('abertura', 1) + 0.2, V_AJU), (I('abertura', 1) + 3.2, V_BR),
    (I('abertura', 3) - 0.3, V_BR), (Z('abertura', 4), V_BR),
    (B0('conta') + 0.3, V_BR), (Z('conta', 0) + 0.2, V_BR), (I('conta', 1) + 2.2, V_SE), (Z('conta', 3), V_SE),
    (I('conta', 4) + 1.4, V_AJU), (Z('conta', 4) - 0.4, V_AJU), (Z('conta', 4) + 1.4, V_SE), (Z('conta', 5), V_SE),
    (B0('casa') + 0.4, V_SE), (I('casa', 1), V_SE), (I('casa', 1) + 2.2, V_SP), (Z('casa', 1), V_SP),
    (I('casa', 2) + 1.8, V_SE), (Z('casa', 2), V_SE), (I('casa', 3) + 2, V_AJU), (I('casa', 3) + 7, foco(-37.2, -10.9, 1500, 300)),
    (Z('casa', 3), V_SE),
    (B0('banho') + 0.5, V_SE), (Z('banho', 2), V_SE), (I('banho', 3) + 2.0, V_SF), (Z('banho', 5), V_SF),
    (B0('transito') + 0.5, V_SE), (Z('transito', 4), V_SE),
    (B0('almoco') + 0.5, V_SE), (I('almoco', 1) + 2.0, V_BR), (Z('almoco', 3), V_BR),
    (B0('volta') + 0.5, V_BR), (I('volta', 3) + 0.2, V_BR), (I('volta', 3) + 2.6, V_GSP), (Z('volta', 4), V_GSP),
    (I('volta', 5) + 1.5, V_BR), (Z('volta', 5), V_BR),
    (B0('vizinhas') + 0.3, V_BR), (I('vizinhas', 0) + 2.5, V_GSPZ), (I('vizinhas', 1) + 0.6, V_GSPZ), (I('vizinhas', 1) + 3.2, V_RJZ), (Z('vizinhas', 1), V_RJZ),
    (I('vizinhas', 2) + 2.0, V_AJUc), (Z('vizinhas', 2), V_AJUc), (I('vizinhas', 3) + 1.5, V_BR), (Z('vizinhas', 5), V_BR),
    (B0('noite') + 0.3, V_BRc), (Z('noite', 2), V_BRc), (I('noite', 3) + 2, V_AM), (Z('noite', 3), V_AM),
    (I('noite', 4) + 1.6, V_RR), (Z('noite', 4), V_RR),
    (B0('fecho') + 0.3, V_BRc), (DUR, enquadrar(BRASIL, 0.02, 0)),
]
camera = trilho(KEYS)

# ---------- luzes ----------
T_VOO = (I('abertura', 1) + 1.2, I('abertura', 2) + 1.0)
T_VOLTA = (I('noite', 1) + 1.0, I('noite', 1) + 6.0)
def posicoes(t):
    """Lon/lat de cada luz: no lugar real, voando para Sergipe, em Sergipe ou voltando."""
    if t < T_VOO[0] or t > T_VOLTA[1]: return PTS, 0.0
    if t < T_VOO[1] + 1.2:
        u = np.clip(((t - T_VOO[0]) / (T_VOO[1] - T_VOO[0]) - ATRASO) / 0.45, 0, 1)
    elif t < T_VOLTA[0]: u = np.ones(len(PTS))
    else:
        u = 1 - np.clip(((t - T_VOLTA[0]) / (T_VOLTA[1] - T_VOLTA[0]) - (0.8 - ATRASO)) / 0.45, 0, 1)
    u = u * u * (3 - 2 * u)
    p = PTS + (ALVO - PTS) * u[:, None]
    d = ALVO - PTS; arco = np.sin(np.pi * u)[:, None] * 0.18
    p = p + np.c_[-d[:, 1], d[:, 0]] * arco                # voo em arco
    return p, float(u.mean())

def desenhar_luzes(fr, cam, t, alpha=1.0):
    p, cheio = posicoes(t)
    xy = np.c_[[cam.xy(*q) for q in p]] if False else np.c_[
        960 + (p[:, 0] - cam.lon) * M.COS * cam.zoom, 540 - (p[:, 1] - cam.lat) * cam.zoom]
    # de perto, cada luz se abre num grupinho (senão Sergipe vira um borrão só)
    zoom_f = np.clip(cam.zoom / 160, 1, 8)
    cor = tuple(int(a + (b - a) * cheio) for a, b in zip(OURO, LARANJA))
    brilho = 0.9 + 0.8 * cheio / zoom_f
    return luzes(fr, xy, PESO, cor, raio=1.3 + 0.25 * zoom_f, brilho=brilho, halo=6 + 3 * zoom_f, alpha=alpha)

# ---------- textos por fala ----------
X = 110
def T_(fr, t, linhas, a, b, y=380, i=0.6, o=0.5):
    al = win(t, a, b, i, o)
    if al > 0: put(fr, spr(linhas), X, y + (1 - e(t, a, a + i)) * 16, al)
    return al
def fala(bl, n, ini=0.2, fim=0.4): return I(bl, n) + ini, Z(bl, n) + fim

HORAS = [('abertura', '07:00', 3), ('conta', '07:00', 0), ('casa', '07:15', 0), ('banho', '07:30', 0), ('transito', '08:00', 0),
         ('almoco', '12:00', 0), ('volta', '18:00', 0), ('vizinhas', '19:00', 0), ('noite', '22:00', 0)]
def hora(t):
    h = None
    for bl, hh, n in HORAS:
        if t >= I(bl, n): h = hh
    return h

CAP = [(b, T.lista[[f['bloco'] for f in T.lista].index(b)]) for b in T.blocos()]
TITULOS = {b['id']: b['titulo'] for b in json.load(open(os.path.join(AQUI, 'narracao.json'), encoding='utf8'))['blocos']}

def frame(t):
    cam = camera(t)
    q = Quadro(cam)
    noite = win(t, B0('noite') - 0.5, B0('fecho') + 1.5, 1.2, 1.2)
    # terra
    q.area(VIZ, M.TERRA, 0.55 * (1 - 0.6 * noite))
    q.area(BRASIL, M.TERRA, 1.0 - 0.45 * noite)
    if cam.zoom < 900:
        for s, g in EST.items(): q.contorno(g, M.DIVISA, 1.0 if cam.zoom < 200 else 1.6, 0.75)
    q.contorno(SE, M.FOCO, 2.2 + min(3, cam.zoom / 400), 0.55 + 0.45 * win(t, B0('conta'), B0('noite') + 99, 1, 1))
    # São Francisco (desenhado de Minas até a foz no banho; depois fica)
    u_sf = e(t, I('banho', 3) + 0.5, I('banho', 3) + 5.0)
    q.linha(SF, M.AGUA, 1.2 + cam.zoom / 300, 0.35 + 0.0 * u_sf)
    if u_sf > 0: q.linha(M.trecho(SF, 0, u_sf), M.AGUA, 2.5 + cam.zoom / 250, 1.0 * win(t, I('banho', 3), Z('banho', 5) + 0.5, 0.3, 0.6))
    # municípios em destaque
    if cam.zoom > 300:
        q.area(ARACAJU, M.LUZ, 0.10 * win(t, I('conta', 4), Z('casa', 3) + 0.5), borda=(*M.LUZ, 0.8 * win(t, I('conta', 4), Z('casa', 3) + 0.5)), largura=2)
        a = win(t, I('casa', 1), Z('casa', 1) + 0.4); q.area(SAOPAULO, M.LUZ, 0.10 * a, borda=(*M.LUZ, 0.8 * a), largura=2)
    # abertura: ruas em xadrez de Aracaju (esquema)
    a = win(t, 0.2, I('abertura', 1) + 1.0, 1.2, 1.0)
    if a > 0:
        q.area(ARACAJU, M.TERRA, 0.0, borda=(*M.LUZ, 0.5 * a), largura=2)
        q.linha(GRADE_AJU, M.MUTED, 1.2, 0.45 * a)
    # 388 Sergipes carimbadas
    a = win(t, I('conta', 0) + 0.8, Z('conta', 0) + 0.8, 0.4, 0.8)
    if a > 0:
        n = int(len(CEL) * e(t, I('conta', 0) + 1.2, Z('conta', 0) - 0.5))
        for c in CEL[:n]: q.contorno(carimbo(*c), M.FOCO, 1.0, 0.55 * a)
    # 42% de Sergipe em "Bela Vista"
    a = win(t, I('casa', 2) + 2.0, Z('casa', 2) + 0.5)
    if a > 0:
        q.area(SE, VERDE_F, 0.25 * a); q.area(SE42, M.QUENTE, 0.55 * a * e(t, I('casa', 2) + 2.2, I('casa', 2) + 4.0))
    # grade em xadrez de Aracaju
    a = win(t, I('casa', 3) + 1.0, Z('casa', 3) + 0.6)
    if a > 0:
        r = 0.02 + 2.0 * e(t, I('casa', 3) + 3, Z('casa', 3) - 0.5) ** 1.6
        q.linha(GRADE.intersection(Point(CA.x, CA.y).buffer(r)), M.LUZ, 1.0, 0.55 * a)
    # São Paulo carimbada 14 vezes dentro de Sergipe
    a = win(t, I('transito', 1) + 1.0, Z('transito', 2) + 0.5)
    if a > 0:
        cs = SP14
        k = int(14 * e(t, I('transito', 1) + 1.2, I('transito', 1) + 5.0) + 0.999)
        for c in cs[:k]: q.area(transplantar(SAOPAULO, c), M.LUZ, 0.18 * a, borda=(*M.LUZ, 0.85 * a), largura=1.5)
        q.area(SE, M.QUENTE, 0.22 * a * e(t, I('transito', 2), I('transito', 2) + 2))
    # 100 Sergipes de lavoura e pasto (esquema) e as rotas de caminhão
    a = win(t, I('almoco', 1) + 1.5, Z('almoco', 2) + 0.6)
    if a > 0:
        n = int(100 * e(t, I('almoco', 1) + 2.0, Z('almoco', 1)))
        for c in AGRO[:n]: q.area(carimbo(*c, 0.9), VERDE_F, 0.42 * a, borda=(*VERDE_F, 0.8 * a), largura=1.0)
        ua = e(t, I('almoco', 2), Z('almoco', 2))
        for c in AGRO[::6]:
            ln = LineString([c, ((c[0] + CA.x) / 2, (c[1] + CA.y) / 2 + 1.5), (CA.x, CA.y)])
            q.linha(M.trecho(ln, 0, ua), M.LUZ, 1.6, 0.7 * a, tracejado=[4, 6])
    # o anel misterioso (abertura) que vira Taboão da Serra (volta)
    tb = TABOAO.centroid
    a = max(win(t, I('abertura', 3) + 1.5, Z('abertura', 4) + 0.4), win(t, I('volta', 3), Z('volta', 4) + 0.4))
    q.ponto(tb.x, tb.y, M.ALERTA, 4 if cam.zoom < 1000 else 0, anel=18 if cam.zoom < 1000 else 0, alpha=a, pulso=t)
    if cam.zoom > 1000:
        a2 = win(t, I('volta', 3) + 2, Z('volta', 4) + 0.4)
        q.area(TABOAO, M.ALERTA, 0.35 * a2, borda=(*M.ALERTA, a2), largura=3)
        q.area(SAOPAULO, M.LUZ, 0.06 * a2, borda=(*M.LUZ, 0.6 * a2), largura=2)
    # as seis cidades mais densas
    a = win(t, I('vizinhas', 0) + 0.5, Z('vizinhas', 1) + 0.5)
    if a > 0:
        q.area(SAOPAULO, M.LUZ, 0.06 * a, borda=(*M.LUZ, 0.5 * a), largura=1.5)
        q.area(RIO, M.LUZ, 0.06 * a, borda=(*M.LUZ, 0.5 * a), largura=1.5)
        for k, (cod, nome, d) in enumerate(DENSAS):
            ak = a * e(t, I('vizinhas', 0) + 0.8 + 0.7 * k, I('vizinhas', 0) + 1.3 + 0.7 * k)
            g = MUN[cod]; q.area(g, M.ALERTA, 0.5 * ak, borda=(*M.ALERTA, ak), largura=2)
            c = g.centroid; q.ponto(c.x, c.y, M.ALERTA, 0, anel=16, alpha=ak, pulso=t + k)
        ua = e(t, I('vizinhas', 1) + 0.3, I('vizinhas', 1) + 2.5)
        for cod, _, _ in DENSAS:
            c = MUN[cod].centroid; alvo = (SAOPAULO.centroid if c.y < -23.2 else RIO.centroid)
            q.linha(M.trecho(LineString([(c.x, c.y), (alvo.x, alvo.y)]), 0, ua), M.TEXTO, 2, 0.7 * a, tracejado=[3, 6])
    # Taboão cabe 9 vezes em Aracaju
    a = win(t, I('vizinhas', 2) + 1.5, Z('vizinhas', 2) + 0.5)
    if a > 0:
        q.area(ARACAJU, M.LUZ, 0.12 * a, borda=(*M.LUZ, 0.9 * a), largura=2.5)
        n = int(9 * e(t, I('vizinhas', 2) + 2.5, Z('vizinhas', 2) - 0.5) + 0.999)
        for c in TAB9[:n]: q.area(transplantar(TABOAO, c), M.ALERTA, 0.35 * a, borda=(*M.ALERTA, a), largura=1.5)
    # Fortaleza e as dez cidades mais densas
    a = win(t, I('vizinhas', 3), Z('vizinhas', 5) + 0.5)
    if a > 0:
        c = FORTALEZA.centroid; q.ponto(c.x, c.y, M.LUZ, 5, anel=20, alpha=a, pulso=t)
        if t > I('vizinhas', 4):
            for cod, _, _ in DENSAS: cc = MUN[cod].centroid; q.ponto(cc.x, cc.y, M.ALERTA, 0, anel=14, alpha=a * 0.9, pulso=t)
            for cod in (2609600, 2304400, 3303203, 3550308): cc = MUN[cod].centroid; q.ponto(cc.x, cc.y, M.LUZ, 0, anel=14, alpha=a * 0.9, pulso=t)
    # as duas Sergipes de área urbana, no Atlântico
    a = win(t, I('noite', 1) + 3, Z('noite', 2) + 0.4)
    if a > 0:
        for k, c in enumerate([(-30.5, -9.5), (-30.5, -12.0)]):
            ak = a * e(t, I('noite', 1) + 3 + 0.6 * k, I('noite', 1) + 4 + 0.6 * k)
            q.area(carimbo(*c, 1.0), M.LUZ, 0.45 * ak, borda=(*M.LUZ, ak), largura=2)
    # Amazonas e Roraima
    a = win(t, I('noite', 3) + 1.5, Z('noite', 3) + 0.4); q.area(AM, M.LUZ, 0.22 * a, borda=(*M.LUZ, 0.8 * a), largura=2)
    a = win(t, I('noite', 4) + 1.2, Z('noite', 4) + 0.4); q.area(RR, M.LUZ, 0.30 * a, borda=(*M.LUZ, 0.8 * a), largura=2)

    fr = q.numpy()
    # luzes das cidades (somem só nos momentos de zoom em São Paulo e Aracaju de perto)
    perto = min(1, max(0, (cam.zoom - 1600) / 1600))
    fr = desenhar_luzes(fr, cam, t, alpha=(1 - 0.85 * perto) * (0.25 + 0.75 * e(t, I('abertura', 1) - 0.5, I('abertura', 1) + 1.2)))
    # abertura: as ruas em xadrez de Aracaju (esquema) e "você", um ponto só
    a = win(t, 0.3, I('abertura', 1) + 0.8, 1.0, 1.0)
    if a > 0:
        x, y = cam.xy(-37.055, -10.915)
        o = fr.copy(); cv2.circle(o, (int(x), int(y)), 9, OURO[::-1], -1, cv2.LINE_AA); cv2.addWeighted(o, a, fr, 1 - a, 0, fr)
        put(fr, spr([L('você', 'SemiBold', 30, OURO)]), x + 18, y - 18, a)
    sobre(fr, t, cam)
    fr = grao(fr)
    f = min(e(t, 0, 1.0), 1 - e(t, DUR - 1.0, DUR))
    return cv2.convertScaleAbs(fr, alpha=f) if f < 1 else fr
VERDE_F = tuple(c / 255 for c in VERDE)

def rotulo(fr, cam, txt, lonlat, a, dx=16, dy=-14, cor=BRANCO, tam=28):
    if a <= 0: return
    x, y = cam.xy(*lonlat); put(fr, spr([L(txt, 'SemiBold', tam, cor)]), x + dx, y + dy, a)

def sobre(fr, t, cam):
    coluna(fr, 0.85 * win(t, I('abertura', 0) + 1, DUR - T.final, 1, 1))
    # selo da hora e capítulo
    h = hora(t)
    if h: relogio(fr, h, win(t, I('abertura', 4), DUR - T.final, 0.6, 0.6))
    for b in T.blocos():
        tit = TITULOS.get(b) or ''
        if not tit: continue
        a = win(t, B0(b) - 0.6, B0(b) + 3.0, 0.5, 0.7)
        if a > 0: put(fr, spr([L(tit.split(' · ')[1], 'B', 44, BRANCO)]), X, 150, a)
    # o número que fica no canto
    a = win(t, Z('conta', 4) + 0.5, I('volta', 1), 0.8, 0.6)
    if a > 0: put(fr, spr([L('9.257', 'B', 40, LARANJA), L('pessoas por km²', 'Medium', 20, CINZA)]), 1810, 900, a, direita=True)

    # ---------- abertura ----------
    T_(fr, t, [L('Segunda-feira,', s=58), L('7h, Aracaju.', s=58, c=OURO)], *fala('abertura', 0), y=400)
    T_(fr, t, [L('Esta noite, o Brasil', s=52), L('inteiro se mudou', s=52), L('para Sergipe.', s=52, c=LARANJA)], I('abertura', 1) + 1.8, Z('abertura', 1) + 0.4, 380)
    a = win(t, I('abertura', 2), Z('abertura', 2) + 0.6)
    if a > 0:
        put(fr, spr([L('203 milhões', 'B', 72, OURO), L('no menor estado do país', 'Medium', 34, BRANCO, 20)]), X, 330, a)
        put(fr, spr([L('CABE?', 'B', 150, LARANJA)]), X, 520, a * e(t, I('abertura', 2) + 2.2, I('abertura', 2) + 2.8))
    T_(fr, t, [L('Existe uma cidade', s=50), L('mais apertada', s=50, c=VERM), L('do que isso.', s=50)], I('abertura', 3) + 2.6, Z('abertura', 3) + 0.4, 390)
    a = win(t, I('abertura', 4) + 0.6, B0('conta') - 0.3, 0.8, 0.8)
    if a > 0:
        escurecer(fr, 0.5 * a)
        put(fr, spr([L('COLOQUEI 203 MILHÕES', 'B', 84), L([('NO MENOR ESTADO ', BRANCO), ('DO PAÍS', LARANJA)], 'B', 84)], alinhar='centro'), 960, 400, a, centro=True)
    rotulo(fr, cam, 'Aracaju', (CA.x, CA.y), win(t, I('abertura', 1), I('abertura', 1) + 3) * (cam.zoom > 300), 20, 10, OURO)
    rotulo(fr, cam, '?', (TABOAO.centroid.x, TABOAO.centroid.y), win(t, I('abertura', 3) + 1.5, Z('abertura', 4) + 0.4), 24, -30, VERM, 40)

    # ---------- 7h · a conta ----------
    a = win(t, *fala('conta', 0))
    if a > 0:
        put(fr, spr([L('Sergipe', s=60, c=TURQ), L('21.938 km²', 'B', 48), L('o menor estado', 'Medium', 32, CINZA, 24)]), X, 300, a)
        n = round(388 * e(t, I('conta', 0) + 1.2, Z('conta', 0) - 0.8))
        put(fr, spr([L(f'{n}', 'B', 110, TURQ), L('Sergipes cabem no Brasil', 'Medium', 30, BRANCO)]), X, 560, a * e(t, I('conta', 0) + 1, I('conta', 0) + 1.6))
    a = win(t, *fala('conta', 1))
    if a > 0:
        put(fr, spr([L('Hoje', 'SemiBold', 34, CINZA, 4), L('2,2 milhões', 'B', 64), L('de pessoas', 'Medium', 32, BRANCO, 30)]), X, 300, a)
        barras(fr, [('Sergipe', 100.7, TURQ, '101 por km²'), ('Brasil', 23.9, CINZA, '24 por km²')], X, 560, 420,
               e(t, I('conta', 1) + 1.5, I('conta', 1) + 4), a, maxv=110, rot_w=170)
    a = win(t, I('conta', 2), Z('conta', 3) + 0.6, 0.5, 0.6)
    if a > 0: conta(fr, t, I('conta', 2) + 1.2, ['203.080.756 pessoas', '÷ 21.938 km²', '= 9.257 por km²'], fonte_txt='IBGE, Censo 2022', al=a, ritmo=2.0)
    a = win(t, I('conta', 3) + 1.5, Z('conta', 3) + 0.6)
    if a > 0: put(fr, spr([L('92 vezes', 'B', 60, LARANJA), L('mais gente que hoje', 'Medium', 32, BRANCO)]), X, 760, a)
    a = win(t, I('conta', 4), Z('conta', 4) + 0.5)
    if a > 0:
        conta(fr, t, I('conta', 4) + 2.0, ['203 milhões', '÷ 182 km² de Aracaju', '= 1,1 milhão por km²'], fonte_txt='IBGE, Censo 2022 (cálculo do canal)', al=a, ritmo=1.6, cor_res=VERM)
    T_(fr, t, [L('Guarda esse número:', 'SemiBold', 40), L('9.257', 'B', 120, LARANJA)], *fala('conta', 5), y=380)

    # ---------- 7h15 · onde todo mundo dorme ----------
    T_(fr, t, [L('Precisaria encher', s=52), L('Sergipe de', s=52), L('arranha-céus?', s=52, c=OURO)], *fala('casa', 0), y=380)
    a = win(t, *fala('casa', 1))
    if a > 0:
        put(fr, spr([L('República e Bela Vista', 'SemiBold', 34, CINZA, 6), L('+22 mil', 'B', 96, OURO), L('pessoas por km²', 'Medium', 32, BRANCO),
                     L('os bairros mais densos de São Paulo', 'Regular', 24, CINZA)]), X, 330, a)
        rotulo(fr, cam, 'República · Bela Vista', (-46.645, -23.552), a * (cam.zoom > 800), 14, -10, OURO, 26)
        x, y = cam.xy(-46.645, -23.552)
        if cam.zoom > 800:
            o = fr.copy(); cv2.circle(o, (int(x), int(y)), 10, OURO[::-1], -1, cv2.LINE_AA); cv2.addWeighted(o, a, fr, 1 - a, 0, fr)
    a = win(t, I('casa', 2), Z('casa', 2) + 0.5)
    if a > 0:
        conta(fr, t, I('casa', 2) + 0.6, ['203 milhões ÷ 22.086 por km²', '= 9.195 km²', '= 42% de Sergipe'], fonte_txt='IBGE, Censo 2022; Prefeitura de São Paulo', al=a, ritmo=1.8)
    T_(fr, t, [L('1855', s=80, c=OURO), L('Aracaju nasce', s=50), L('em xadrez', s=50, c=OURO), L('o Quadrado de Pirro', 'Regular', 26, CINZA)], *fala('casa', 3), y=360)

    # ---------- 7h30 · o banho ----------
    T_(fr, t, [L('Vai ter', s=60), L('água?', s=60, c=AZUL)], *fala('banho', 0), y=420)
    a = win(t, *fala('banho', 1))
    if a > 0:
        put(fr, spr([L('184 litros', 'B', 84, AZUL), L('por pessoa, por dia', 'Medium', 32, BRANCO), L('Ministério das Cidades (SINISA)', 'Regular', 24, CINZA)]), X, 300, a)
        k = int(184 * e(t, I('banho', 1) + 0.8, Z('banho', 1) - 0.5))
        for i in range(184):
            cx, cy = X + (i % 23) * 30, 560 + (i // 23) * 44
            ret(fr, cx, cy, cx + 18, cy + 34, AZUL if i < k else (34, 48, 70), a * (0.95 if i < k else 0.6), raio=5)
    a = win(t, *fala('banho', 2))
    if a > 0: conta(fr, t, I('banho', 2) + 0.6, ['203 milhões × 184 litros', '÷ 86.400 segundos', '= 432 mil litros por segundo'], fonte_txt='IBGE; Ministério das Cidades (cálculo do canal)', al=a, ritmo=1.6, cor_res=AZUL)
    T_(fr, t, [L('Rio São Francisco', s=54, c=AZUL), L('~2.850 m³/s', 'B', 70), L('vazão média · ANA', 'Regular', 26, CINZA)], *fala('banho', 3), y=360)
    a = win(t, *fala('banho', 4))
    if a > 0:
        put(fr, spr([L('A água', s=60), L('existe.', s=60, c=AZUL, g=20)]), X, 330, a)
        barras(fr, [('São Francisco', 2850, AZUL, '100%'), ('o Brasil em Sergipe', 432, LARANJA, '15%')], X, 560, 520, e(t, I('banho', 4), I('banho', 4) + 2.5), a, maxv=2850, rot_w=300)
    a = win(t, *fala('banho', 5))
    if a > 0: conta(fr, t, I('banho', 5) + 1.0, ['hoje: 31 m³/s para as cidades', 'Sergipe lotada: 432 m³/s', '= 14 vezes mais cano'], fonte_txt='ANA, Conjuntura dos Recursos Hídricos (cálculo do canal)', al=a, ritmo=2.2)
    rotulo(fr, cam, 'rio São Francisco', SF.interpolate(0.55, normalized=True).coords[0], win(t, I('banho', 3) + 3, Z('banho', 5)), 14, -10, AZUL)

    # ---------- 8h · o trânsito ----------
    T_(fr, t, [L('Todo mundo sai', s=56), L('ao mesmo tempo.', s=56, c=OURO)], *fala('transito', 0), y=420)
    a = win(t, *fala('transito', 1))
    if a > 0:
        put(fr, spr([L('Cidade de São Paulo', 'SemiBold', 32, CINZA, 4), L('11,5 milhões', 'B', 60, BRANCO, 26),
                     L('Essa Sergipe:', 'SemiBold', 32, CINZA, 4), L('~18 São Paulos', 'B', 70, LARANJA), L('num território 14 vezes maior', 'Medium', 30, BRANCO)]), X, 300, a)
    T_(fr, t, [L('Uma São Paulo', s=56), L('esticada pelo', s=56), L('estado inteiro.', s=56, c=LARANJA)], *fala('transito', 2), y=380)
    a = win(t, *fala('transito', 3))
    if a > 0:
        conta(fr, t, I('transito', 3) + 0.6, ['892,7 milhões ÷ 365 dias', '= 2,45 milhões por dia', '= 83 metrôs'], fonte_txt='Metrô de São Paulo, 2025 (cálculo do canal)', al=a, ritmo=2.4)
        k = int(83 * e(t, I('transito', 3) + 6.5, Z('transito', 3)))
        for i in range(83):
            cx, cy = 1180 + (i % 14) * 46, 300 + (i // 14) * 56
            ret(fr, cx, cy, cx + 36, cy + 36, VERM if i < k else (34, 48, 70), a * (0.95 if i < k else 0.5), raio=8)
            if i < k: put(fr, spr([L('M', 'B', 22, BRANCO)]), cx + 18, cy + 3, a, centro=True)
    T_(fr, t, [L('O problema', s=56), L('não seria espaço.', s=56, c=OURO)], *fala('transito', 4), y=420)

    # ---------- 12h · o almoço ----------
    T_(fr, t, [L('203 milhões', s=60, c=OURO), L('de pratos.', s=60)], *fala('almoco', 0), y=420)
    a = win(t, *fala('almoco', 1))
    if a > 0:
        put(fr, spr([L('Lavouras e pastagens', 'SemiBold', 32, CINZA, 4), L('2,2 milhões de km²', 'B', 56, BRANCO, 10), L('~100 Sergipes', 'B', 76, (120, 214, 140)),
                     L('IBGE, Censo Agropecuário 2017 · posição no mapa: esquema', 'Regular', 22, CINZA)]), X, 330, a)
    T_(fr, t, [L('O resto do país', s=54), L('viraria fazenda,', s=54, c=(120, 214, 140)), L('estrada e caminhão.', s=54)], *fala('almoco', 2), y=380)
    a = win(t, I('almoco', 3), Z('almoco', 3) + 0.8)
    if a > 0:
        escurecer(fr, 0.45 * a)
        put(fr, spr([L('Você toparia morar', 'B', 60), L('nessa Sergipe lotada?', 'B', 60, LARANJA), L('Responde nos comentários: sim ou não, e por quê.', 'Medium', 34, BRANCO)], alinhar='centro'), 960, 380, a, centro=True)

    # ---------- 18h · a volta ----------
    T_(fr, t, [L('Hora de responder', s=56), L('à pergunta.', s=56, c=OURO)], *fala('volta', 0), y=420)
    T_(fr, t, [L('Lembra?', 'SemiBold', 40, CINZA), L('9.257', 'B', 150, LARANJA), L('pessoas por km²', 'Medium', 34, BRANCO)], *fala('volta', 1), y=340)
    a = win(t, I('volta', 2), Z('volta', 4) + 0.5)
    if a > 0:
        itens = [('São Paulo (cidade)', 7528, CINZA, '7.528'), ('Sergipe lotada', 9257, LARANJA, '9.257')]
        if t > I('volta', 3) + 1.0: itens.append(('Taboão da Serra', 13417, VERM, '13.417'))
        put(fr, spr([L('Pessoas por km²', 'SemiBold', 34, BRANCO)]), X, 300, a)
        barras(fr, itens, X, 400, 380, e(t, I('volta', 2), I('volta', 2) + 2.5), a, maxv=13417, rot_w=330)
        if t > I('volta', 4): put(fr, spr([L('Tem brasileiro que já vive', 'B', 42), L('mais apertado que isso.', 'B', 42, VERM)]), X, 650, a * e(t, I('volta', 4), I('volta', 4) + 0.6))
    rotulo(fr, cam, 'Taboão da Serra', (TABOAO.centroid.x, TABOAO.centroid.y), win(t, I('volta', 3) + 1.5, Z('volta', 4) + 0.4) * (cam.zoom > 1000), 40, 70, VERM, 32)
    rotulo(fr, cam, 'São Paulo', (SAOPAULO.centroid.x, SAOPAULO.centroid.y), win(t, I('volta', 3) + 2, Z('volta', 4) + 0.4) * (cam.zoom > 1000), 0, 0, OURO, 30)
    a = win(t, *fala('volta', 5))
    if a > 0:
        mundo = [('Hong Kong', 6870, CINZA, '6.870'), ('Singapura', 8300, CINZA, '8.300'), ('Sergipe lotada', 9257, LARANJA, '9.257'),
                 ('Macau', 20600, CINZA, '20.600'), ('Manhattan', 28873, CINZA, '28.873')]
        put(fr, spr([L('Pessoas por km² no mundo', 'SemiBold', 34, BRANCO)]), X, 300, a)
        barras(fr, mundo, X, 400, 560, e(t, I('volta', 5) + 4.5, I('volta', 5) + 8), a, maxv=28873, rot_w=300)
        put(fr, spr([L('7ª', 'B', 70, LARANJA), L('cidade mais densa do Brasil, se fosse uma', 'Medium', 28, BRANCO)]), X, 800, a * (1 - e(t, I('volta', 5) + 4, I('volta', 5) + 4.6)))
        put(fr, spr([L('Fontes: SingStat, gov.hk, Macao Yearbook, US Census', 'Regular', 22, CINZA)]), X, 1000, a * e(t, I('volta', 5) + 4.5, I('volta', 5) + 5))
    # fala do autor
    a = win(t, I('vizinhas', 5), Z('vizinhas', 5) + 0.5, 0.8, 0.6)
    if a > 0:
        ret(fr, X - 20, 880, X + 430, 950, (16, 28, 46), 0.85 * a, raio=16)
        o = fr.copy(); cv2.circle(o, (X + 22, 915), 12, LARANJA[::-1], -1, cv2.LINE_AA); cv2.addWeighted(o, a, fr, 1 - a, 0, fr)
        put(fr, spr([L('na voz do autor', 'SemiBold', 30, BRANCO)]), X + 48, 896, a)

    # ---------- 19h · as cidades que já vivem assim ----------
    a = win(t, I('vizinhas', 0), Z('vizinhas', 1) + 0.5)
    if a > 0:
        linhas = [L('As 6 mais densas', 'B', 44, BRANCO, 14)]
        for k, (cod, nome, d) in enumerate(DENSAS):
            ak = e(t, I('vizinhas', 0) + 0.8 + 0.7 * k, I('vizinhas', 0) + 1.3 + 0.7 * k)
            if ak > 0: linhas.append(L([(f'{k + 1}. {nome}  ', BRANCO), (num(d), VERM)], 'SemiBold', 32, g=6))
        put(fr, spr(linhas), X, 300, a)
        put(fr, spr([L('Nenhuma é capital.', 'B', 40, OURO)]), X, 760, a * e(t, I('vizinhas', 1), I('vizinhas', 1) + 0.6))
        for cod, nome, _ in DENSAS:
            c = MUN[cod].centroid; ak = a * e(t, I('vizinhas', 0) + 2, I('vizinhas', 0) + 3)
            if cam.zoom > 400: rotulo(fr, cam, nome, (c.x, c.y), ak, 18, -8, VERM, 22)
    a = win(t, *fala('vizinhas', 2))
    if a > 0: conta(fr, t, I('vizinhas', 2) + 0.6, ['273.542 pessoas', '÷ 20,4 km²', '= 13.417 por km²'], fonte_txt='IBGE, Censo 2022 · Taboão cabe 9 vezes em Aracaju', al=a, ritmo=1.6, cor_res=VERM)
    rotulo(fr, cam, 'Aracaju', (CA.x, CA.y + 0.12), win(t, I('vizinhas', 2) + 1.5, Z('vizinhas', 2) + 0.5) * (cam.zoom > 1000), 80, 0, OURO, 32)
    a = win(t, *fala('vizinhas', 3))
    if a > 0:
        put(fr, spr([L('Fortaleza', s=64, c=OURO), L('mais apertada que São Paulo', 'Medium', 32, BRANCO, 20)]), X, 300, a)
        barras(fr, [('Fortaleza', 7776, OURO, '7.776'), ('São Paulo', 7528, CINZA, '7.528')], X, 470, 520, e(t, I('vizinhas', 3) + 2, I('vizinhas', 3) + 4), a, maxv=8000, rot_w=230)
    rotulo(fr, cam, 'Fortaleza', (FORTALEZA.centroid.x, FORTALEZA.centroid.y), win(t, I('vizinhas', 3), Z('vizinhas', 4) + 0.5), 24, -10, OURO)
    T_(fr, t, [L('O aperto fica', s=54), L('nas bordas', s=54, c=VERM), L('das metrópoles.', s=54)], *fala('vizinhas', 4), y=380)

    # ---------- 22h · o país lá fora ----------
    T_(fr, t, [L('387 Sergipes', s=60, c=CINZA), L('apagadas.', s=60), L('Uma acesa.', s=60, c=LARANJA)], *fala('noite', 0), y=360)
    a = win(t, *fala('noite', 1))
    if a > 0:
        put(fr, spr([L('O ponto cego', 'SemiBold', 34, TURQ, 6), L('Todas as cidades', s=52), L('do Brasil juntas:', s=52), L('~2 Sergipes', 'B', 76, OURO),
                     L('MapBiomas, área urbanizada 2024 (estimativa)', 'Regular', 22, CINZA)]), X, 300, a)
    T_(fr, t, [L('A gente já vive', s=54), L('espremido.', s=54, c=OURO), L('Só que espalhado.', 'Medium', 40, BRANCO)], *fala('noite', 2), y=380)
    a = win(t, *fala('noite', 3))
    if a > 0: conta(fr, t, I('noite', 3) + 1.0, ['203 milhões', '÷ 1.559.256 km² do Amazonas', '= 130 por km²'], fonte_txt='IBGE, Censo 2022 · Sergipe hoje: 101 por km²', al=a, ritmo=1.8)
    a = win(t, *fala('noite', 4))
    if a > 0:
        conta(fr, t, I('noite', 4) + 0.6, ['203 milhões', '÷ 223.645 km² de Roraima', '= 908 por km²'], fonte_txt='IBGE, Censo 2022 · Bangladesh: cerca de 1.100 a 1.350 por km²', al=a, ritmo=1.6)

    # ---------- fecho ----------
    a = win(t, I('fecho', 0), Z('fecho', 0) + 0.6)
    if a > 0:
        escurecer(fr, 0.35 * a)
        put(fr, spr([L('O Brasil não tem pouco espaço.', 'B', 58), L('Tem muita gente querendo', 'B', 58, OURO), L('o mesmo pedaço.', 'B', 58, OURO)], alinhar='centro'), 960, 380, a, centro=True)
    T_(fr, t, [L('Qual foi o lugar', s=54), L('mais apertado', s=54, c=LARANJA), L('onde você já morou?', s=54)], *fala('fecho', 1), y=380)
    a = win(t, I('fecho', 2), DUR, 0.8, 0.01)
    if a > 0:
        escurecer(fr, 0.3 * a)
        put(fr, spr([L('Próximo: a metade do Brasil que é quase vazia', 'SemiBold', 36, BRANCO)], alinhar='centro'), 960, 120, a, centro=True)
        put(fr, spr([L('PONTO CEGO DO MAPA', 'B', 40, BRANCO)]), 960, 960, a * e(t, Z('fecho', 2), Z('fecho', 2) + 1), centro=True)

    # créditos fixos
    if t < DUR - T.final:
        put(fr, spr([L('Mapas: IBGE (malhas e Censo 2022), Natural Earth', 'Regular', 20, (130, 146, 168))]), 1880, 1036, 0.85, direita=True)

if __name__ == '__main__':
    M.rodar(frame, DUR, AQUI)
