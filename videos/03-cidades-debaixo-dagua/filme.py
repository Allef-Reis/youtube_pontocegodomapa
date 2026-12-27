"""Filme do vídeo 03: "Onde foram parar as cidades que viraram lago? (Sobradinho e Canudos)".

  python filme.py q 12.5 80      -> quadros de teste em cache/quadros/
  python filme.py r 0 900 x.mp4  -> renderiza do quadro 0 ao 900
  python filme.py dur            -> total de quadros

Dados em cache/dados.pkl (preparar.py). Tempos em cache/tempos.json (ferramentas/narrar.py).
O que é desenho e não medida aparece rotulado na tela: a rua da abertura ("ilustração"), as sedes
velhas de Sobradinho ("posição aproximada"), o enchimento e o lago de 2015 ("simulação"), o arraial
de Canudos ("esquema") e as luzes do Nordeste ("ilustração").
"""
import os, sys, json, math, pickle
import numpy as np, cv2
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
from shapely.affinity import translate, scale
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
sys.path.insert(0, os.path.join(RAIZ, 'ferramentas')); sys.path.insert(0, AQUI)
import motor as M
from motor import (Cam, Quadro, foco, enquadrar, trilho, quintica, e, win, L, spr, put, ret, escurecer, coluna, grao,
                   barras, relogio, conta, contador, luzes, num, W, H, BRANCO, OURO, TURQ, AZUL, CINZA, VERM, LARANJA, VERDE)
M.configurar(-12)
T = M.Tempos(AQUI, final=20.0); I, Z, B0 = T.I, T.Z, T.bloco; DUR = T.dur
CACHE = os.path.join(AQUI, 'cache')

# ---------- dados ----------
_pkl = os.path.join(CACHE, 'dados.pkl')
if not os.path.exists(_pkl):
    import preparar; preparar.preparar()
D = pickle.load(open(_pkl, 'rb'))
EST = D['estados']; BRASIL = unary_union(list(EST.values())).buffer(0); VIZ = D['viz']
BA = EST['BA']; NE = unary_union([EST[u] for u in ('MA', 'PI', 'CE', 'RN', 'PB', 'PE', 'AL', 'SE', 'BA')]).buffer(0)
SF_NE = D['sf_ne']; SF = D['sf']; VAZA = D['vaza']
LAGOS = D['lagos']; LAGO = LAGOS[5]; LAGO15 = D['lago15']; COC = D['coc']; SP = D['sp']; ZL = D['zoom']
SEDES = D['sedes']; S = {s['nome']: s for s in SEDES}
NOVA = {s['nome']: (s['lon'], s['lat']) for s in SEDES}
ANT = D['antigas']; QUATRO = ['Casa Nova', 'Remanso', 'Sento Sé', 'Pilão Arcado']
KM = {'Casa Nova': 37, 'Sento Sé': 62, 'Remanso': 7, 'Pilão Arcado': 7}
BAR = D['barragem']
MUN = D['mun']
CANUDOS = MUN['2906824'][:2]; RUINAS = (-39.1246, -9.9074)       # sede atual (IBGE) e "Canudos Submersa" (OSM)
SERRA = MUN['2930154'][:2]
BAR_COC = (-39.039, -9.883)                                       # barragem de Cocorobó (ponta leste do açude)
DO_SF = [s['nome'] for s in SEDES if s['rio'] == 'São Francisco']
SAR = D['sar']

# luzes do Nordeste (ilustração da energia): sedes de município, peso pela população
_ne = [(v[0], v[1], v[2]) for c, v in MUN.items() if c[:2] in ('21', '22', '23', '24', '25', '26', '27', '28', '29')]
NE_PTS = np.array([(a, b) for a, b, _ in _ne]); NE_POP = np.array([p for _, _, p in _ne], np.float64)
NE_PESO = np.clip(np.sqrt(NE_POP / NE_POP.max()) * 2.2, 0.06, 1.0).astype(np.float32)
NE_ORDEM = np.hypot(NE_PTS[:, 0] - BAR[0], NE_PTS[:, 1] - BAR[1]); NE_ORDEM = NE_ORDEM / NE_ORDEM.max()

def transplantar(g, destino):
    """Leva a geometria para outro lugar mantendo a área real (corrige a largura pela latitude)."""
    c = g.centroid; f = math.cos(math.radians(c.y)) / math.cos(math.radians(destino[1]))
    return scale(translate(g, destino[0] - c.x, destino[1] - c.y), f, 1.0, origin=destino)

# duas cidades de São Paulo dentro do lago (posições que cabem melhor, sem se sobrepor)
_cands = [(x, y) for x in np.arange(LAGO.bounds[0], LAGO.bounds[2], 0.04) for y in np.arange(LAGO.bounds[1], LAGO.bounds[3], 0.04)
          if LAGO.contains(Point(x, y)) and x > -41.75]
_sc = sorted(((transplantar(SP, c).intersection(LAGO).area, c) for c in _cands), reverse=True)
SP2 = []
for _, c in _sc:
    g = transplantar(SP, c)
    if all(not g.intersects(transplantar(SP, d)) for d in SP2): SP2.append(c)
    if len(SP2) == 2: break

# rua da abertura (ilustração): quadras em volta de um ponto do vale
RUA_C = ANT['Casa Nova']
_cid = Point(RUA_C).buffer(0.010).union(Point(RUA_C[0] + 0.006, RUA_C[1] - 0.003).buffer(0.007))
RUAS = unary_union([LineString([(RUA_C[0] + dx, RUA_C[1] - 0.03), (RUA_C[0] + dx, RUA_C[1] + 0.03)]) for dx in np.arange(-0.03, 0.03, 0.0011)] +
                   [LineString([(RUA_C[0] - 0.03, RUA_C[1] + dy), (RUA_C[0] + 0.03, RUA_C[1] + dy)]) for dy in np.arange(-0.03, 0.03, 0.0011)]).intersection(_cid)
def agua_abertura(u):
    """A água entra pelas bordas: tudo menos um círculo que encolhe."""
    r = 0.022 * (1 - u)
    return box(RUA_C[0] - 0.1, RUA_C[1] - 0.1, RUA_C[0] + 0.1, RUA_C[1] + 0.1).difference(Point(RUA_C).buffer(r)) if r > 0 else box(RUA_C[0] - 0.1, RUA_C[1] - 0.1, RUA_C[0] + 0.1, RUA_C[1] + 0.1)

# arraial de Canudos (esquema): pontos em volta das ruínas
_rng = np.random.default_rng(1897)
ARRAIAL = RUINAS + np.c_[_rng.normal(0, 0.006, 900), _rng.normal(0, 0.004, 900)]
VILA = RUINAS + np.c_[_rng.normal(0, 0.003, 220), _rng.normal(0, 0.002, 220)]

# ---------- câmeras ----------
def enq(g, m=0.1, dx=300):
    """Enquadra no espaço à direita da coluna de texto (largura útil W - 2*dx)."""
    return enquadrar(g, m, dx, largura=W - 2 * dx)
def caixa(*pts, m=0.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; return box(min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m)
V_RUA = foco(*RUA_C, 42000)
V_BA = enq(BA, 0.06, 260)
V_BR = enq(BRASIL, 0.04, 250)
V_BRc = enquadrar(BRASIL, 0.04, 0)
V_SOB = enq(LAGO.union(caixa(*[NOVA[n] for n in QUATRO])), 0.06, 320)
V_SOBc = enquadrar(LAGO.union(caixa(*[NOVA[n] for n in QUATRO])), 0.07, 0)
V_SERRA = enq(LAGO.union(Point(SERRA).buffer(0.2)), 0.06, 300)
V_CN = foco(*NOVA['Casa Nova'], 1500, 260, -40)
V_VALE = enq(caixa((-42.6, -10.9), (-38.8, -9.0)), 0.04, 280)
V_COC = enq(COC.union(Point(CANUDOS).buffer(0.02)), 0.10, 300)
V_NE = enq(NE, 0.04, 300)
V_CAN = foco((RUINAS[0] + CANUDOS[0]) / 2, (RUINAS[1] + CANUDOS[1]) / 2, 30000, 300)
def vz(k, nomes, m=0.12): return enq(ZL[k].union(caixa(*[NOVA[n] for n in nomes], m=0.05)), m, 300)
V_ITA = vz('ita', ['Itá']); V_PET = vz('petrolandia', ['Petrolândia'], 0.2)
V_ITAP = vz('petrolandia', ['Petrolândia', 'Itacuruba', 'Rodelas'], 0.08)
V_IGA = vz('igarata', ['Igaratá']); V_JAG = vz('jaguaribara', ['Jaguaribara'], 0.08)
V_ITC = foco(*NOVA['Itacuruba'], 1400, 280)
V_SENTO = foco(*NOVA['Sento Sé'], 900, 280)
CORTE = 0.08

KEYS = [
    (0, V_RUA), (I('abertura', 0) + 4.5, V_RUA), (I('abertura', 1) + 1.5, V_BA), (Z('abertura', 1), V_BA),
    (I('abertura', 2) + 1.2, V_BRc), (I('abertura', 3) + 2.0, V_BRc), (I('abertura', 3) + 2.0 + CORTE, V_SOBc), (Z('abertura', 3) + 0.6, V_SOBc),
    (Z('abertura', 3) + 0.6 + CORTE, V_BR), (I('mapa', 4) + 0.5, V_BR), (Z('mapa', 4) + 0.8, V_SOB),
    (I('sobradinho', 6), V_SOB), (I('sobradinho', 6) + 1.8, V_CN), (Z('sobradinho', 6), V_CN),
    (I('sobradinho', 7) + 1.2, V_SERRA), (Z('sobradinho', 7), V_SERRA), (Z('sobradinho', 7) + 1.6, V_SOB),
    (I('canudos', 0) + 0.2, V_SOB), (Z('canudos', 0), V_COC),
    (I('canudos', 5) + 5.0, V_COC), (I('canudos', 5) + 7.0, V_CAN), (Z('canudos', 5), V_CAN), (I('canudos', 6) + 0.5, V_COC), (I('canudos', 6) + 2.0, V_SOB), (Z('canudos', 6), V_SOB), (I('canudos', 7) + 1.6, V_COC),
    (I('canudos', 8) + 6, V_COC), (Z('canudos', 8), V_VALE),
    (B0('outras') + 0.4, V_BR), (I('outras', 1) + 0.2, V_BR), (I('outras', 1) + 2.2, V_ITA), (Z('outras', 1), V_ITA),
    (I('outras', 2) + 1.4, V_PET), (Z('outras', 2), V_PET), (I('outras', 3) + 1.2, V_ITAP), (Z('outras', 3), V_ITAP),
    (I('outras', 4) + 1.8, V_IGA), (Z('outras', 4), V_IGA), (I('outras', 5) + 1.8, V_JAG), (Z('outras', 5), V_JAG),
    (I('outras', 6) + 1.6, V_ITC), (Z('outras', 6) + 0.3, V_ITC),
    (B0('conta') + 1.0, V_SOB), (I('conta', 1) + 0.5, V_SOB), (I('conta', 1) + 3.0, V_NE), (Z('conta', 3), V_NE),
    (I('conta', 4) + 1.5, V_SENTO), (Z('conta', 4), V_SENTO), (I('conta', 5) + 1.5, V_NE), (Z('conta', 5), V_NE),
    (B0('fecho') + 1.0, V_BRc), (DUR, enquadrar(BRASIL, 0.02, 0)),
]
camera = trilho(KEYS, voo='vanwijk', curva=quintica)

# ---------- lago de Sobradinho no tempo ----------
ENCHER = [100, 99, 98, 96, 94, 92, 90, 85, 80, 70, 60, 50, 40, 30, 20, 10, 5]
SECAR = [5, 10, 20, 30, 40, 50, 60, 70, 80, 85, 90, 92, 94, 96, '15']
def estado(k): return LAGO15 if k == '15' else LAGOS[k]
def sequencia(q, seq, u, cor, alpha):
    """Passa pela lista de contornos com fusão entre vizinhos (u de 0 a 1)."""
    x = min(len(seq) - 1, max(0.0, u * (len(seq) - 1))); i = int(x); f = x - i
    q.area(estado(seq[i]), cor, alpha * (1 - f) if i + 1 < len(seq) else alpha)
    if f > 0 and i + 1 < len(seq): q.area(estado(seq[i + 1]), cor, alpha * f)

T_ENCHE = (I('sobradinho', 1) - 0.3, I('sobradinho', 1) + 4.5)
T_SECA = (I('seca', 0) + 1.0, I('seca', 2) + 1.5)
T_VOLTA = (B0('canudos') - 1.0, B0('canudos') + 0.5)
T_PREVIA = (I('abertura', 3) + 2.0, Z('abertura', 3) + 0.6)
def lago(q, t):
    cor = M.AGUA
    if T_PREVIA[0] <= t <= T_PREVIA[1]:
        sequencia(q, SECAR, e(t, T_PREVIA[0] + 0.2, T_PREVIA[1] - 0.3), cor, 0.85); return
    if t < B0('sobradinho') - 0.5: q.area(LAGO, cor, 0.85 * e(t, I('abertura', 1), I('abertura', 1) + 1)); return
    if t < T_ENCHE[0]: q.area(LAGO, cor, 0.85 * (1 - e(t, B0('sobradinho') - 0.5, B0('sobradinho') + 1.0))); return
    if t < T_ENCHE[1]: sequencia(q, ENCHER, e(t, *T_ENCHE), cor, 0.85); return
    if t < T_SECA[0]: q.area(LAGO, cor, 0.85); return
    if t < T_VOLTA[0]:
        u = e(t, *T_SECA)
        q.contorno(LAGO, M.AGUA, 1.5, 0.55 * e(t, I('seca', 2), I('seca', 2) + 1), tracejado=[5, 6])
        sequencia(q, SECAR, u, cor, 0.85); return
    u = e(t, *T_VOLTA); sequencia(q, SECAR[::-1], u, cor, 0.85) if u < 1 else q.area(LAGO, cor, 0.85)

# ---------- ajudas de desenho ----------
def arco(a, b, s, curva):
    m = ((a[0] + b[0]) / 2 - (b[1] - a[1]) * curva, (a[1] + b[1]) / 2 + (b[0] - a[0]) * curva)
    return ((1 - s) ** 2 * a[0] + 2 * (1 - s) * s * m[0] + s * s * b[0], (1 - s) ** 2 * a[1] + 2 * (1 - s) * s * m[1] + s * s * b[1])
def seta(q, a, b, u, cor, alpha=1.0, largura=3.0, curva=0.12):
    """Seta em arco de a até b, desenhada até a fração u."""
    if u <= 0 or alpha <= 0: return None
    m = ((a[0] + b[0]) / 2 - (b[1] - a[1]) * curva, (a[1] + b[1]) / 2 + (b[0] - a[0]) * curva)
    pts = [((1 - s) ** 2 * a[0] + 2 * (1 - s) * s * m[0] + s * s * b[0], (1 - s) ** 2 * a[1] + 2 * (1 - s) * s * m[1] + s * s * b[1])
           for s in np.linspace(0, u, 24)]
    q.linha(LineString(pts), cor, largura, alpha)
    (x0, y0), (x1, y1) = q.cam.xy(*pts[-3]), q.cam.xy(*pts[-1])
    ang = math.atan2(y1 - y0, x1 - x0); ctx = q.ctx; k = 9 + largura * 2
    ctx.set_source_rgba(*cor, alpha); ctx.move_to(x1, y1)
    ctx.line_to(x1 - k * math.cos(ang - 0.45), y1 - k * math.sin(ang - 0.45))
    ctx.line_to(x1 - k * math.cos(ang + 0.45), y1 - k * math.sin(ang + 0.45)); ctx.close_path(); ctx.fill()
    return m

def rotulo(fr, cam, txt, lonlat, a, dx=16, dy=-14, cor=BRANCO, tam=28, f='SemiBold'):
    if a <= 0: return
    x, y = cam.xy(*lonlat); put(fr, spr([L(txt, f, tam, cor)]), x + dx, y + dy, a)

X = 110
def T_(fr, t, linhas, a, b, y=380, i=0.6, o=0.5):
    al = win(t, a, b, i, o)
    if al > 0: put(fr, spr(linhas), X, y + (1 - e(t, a, a + i)) * 16, al)
    return al
def fala(bl, n, ini=0.2, fim=0.4): return I(bl, n) + ini, Z(bl, n) + fim

TITULOS = {b['id']: b.get('titulo', '') for b in json.load(open(os.path.join(AQUI, 'narracao.json'), encoding='utf8'))['blocos']}
ANOS = sorted(set(s['ano'] for s in SEDES))
T_LINHA = (I('mapa', 3) + 0.5, Z('mapa', 3) - 1.0)
def ano_linha(t): return 1963 + (2004 - 1963) * e(t, *T_LINHA)

def grafico(fr, t, a, marca2017=False):
    """Volume útil de Sobradinho, 1980 a 2026 (ANA, SAR), com os mínimos marcados."""
    x0, y0, x1, y1 = 560, 300, 1780, 820
    ret(fr, x0 - 40, y0 - 90, x1 + 40, y1 + 80, (10, 20, 36), 0.88 * a, raio=22)
    put(fr, spr([L('Volume útil de Sobradinho (%)', 'SemiBold', 30, BRANCO)]), x0, y0 - 70, a)
    for v in (0, 50, 100):
        yy = y1 - (y1 - y0) * v / 100
        cv2.line(fr, (x0, int(yy)), (x1, int(yy)), (60, 74, 96), 1, cv2.LINE_AA)
        put(fr, spr([L(f'{v}%', 'Regular', 20, CINZA)]), x0 - 12, yy - 14, a, direita=True)
    for ano in range(1980, 2030, 10):
        xx = x0 + (x1 - x0) * (ano - 1980) / 47
        put(fr, spr([L(str(ano), 'Regular', 20, CINZA)]), xx, y1 + 12, a, centro=True)
    u = e(t, I('seca', 1) + 0.3, I('seca', 1) + 3.5) if not marca2017 else 1.0
    pts = [(x0 + (x1 - x0) * (s[0] - 1980) / 47, y1 - (y1 - y0) * min(100, s[1]) / 100) for s in SAR[::7]]
    n = max(2, int(len(pts) * u))
    o = fr.copy(); cv2.polylines(o, [np.array(pts[:n], np.int32)], False, AZUL[::-1], 3, cv2.LINE_AA)
    cv2.addWeighted(o, a, fr, 1 - a, 0, fr)
    for ano, pct, data, quando, cor in ((2015.919, 1.03, '02/12/2015', I('seca', 1) + 3.5, VERM), (2017.872, 1.98, '15/11/2017', I('seca', 4) + 0.5, LARANJA)):
        b = a * e(t, quando, quando + 0.6)
        if b <= 0 or (cor == LARANJA and not marca2017): continue
        xx, yy = x0 + (x1 - x0) * (ano - 1980) / 47, y1 - (y1 - y0) * pct / 100
        o = fr.copy(); cv2.circle(o, (int(xx), int(yy)), 10, cor[::-1], -1, cv2.LINE_AA); cv2.addWeighted(o, b, fr, 1 - b, 0, fr)
        sp = spr([L(f'{num(pct, 2)}%', 'B', 40, cor), L(data, 'Medium', 24, BRANCO)])
        put(fr, sp, xx - 24 if cor == VERM else xx + 24, yy - 120, b, direita=(cor == VERM))
    put(fr, spr([L('Fonte: ANA, Sistema de Acompanhamento de Reservatórios (série diária desde 1980)', 'Regular', 20, CINZA)]), x0, y1 + 46, a)

def frame(t):
    cam = camera(t)
    q = Quadro(cam)
    perto = cam.zoom > 9000
    q.area(VIZ, M.TERRA, 0.55)
    q.area(BRASIL, M.TERRA, 1.0)
    if cam.zoom < 2500:
        for g in EST.values(): q.contorno(g, M.DIVISA, 1.0 if cam.zoom < 300 else 1.6, 0.7)
    # rios
    if cam.zoom < 400: q.linha(SF_NE, M.AGUA, 1.4, 0.55 + 0.45 * win(t, I('mapa', 2), Z('mapa', 2) + 0.4))
    else:
        q.linha(SF, M.AGUA, min(4.0, 1.5 + cam.zoom / 700), 0.8)
        q.linha(VAZA, M.AGUA, min(3.5, 1.2 + cam.zoom / 900), 0.6)
    # Sobradinho
    lago(q, t)
    a = win(t, B0('sobradinho') + 0.5, B0('canudos') + 1, 0.8, 0.8)
    if a > 0 and cam.zoom > 300:
        q.ponto(*BAR, BRANCO, 5, alpha=a)
    # duas São Paulos dentro do lago
    a = win(t, I('sobradinho', 1) + 3.5, Z('sobradinho', 1) + 0.5)
    if a > 0:
        for k, c in enumerate(SP2):
            ak = a * e(t, I('sobradinho', 1) + 3.8 + 0.8 * k, I('sobradinho', 1) + 4.5 + 0.8 * k)
            q.area(transplantar(SP, c), M.LUZ, 0.16 * ak, borda=(*M.LUZ, 0.9 * ak), largura=2.5)
    # Cocorobó e Canudos
    if cam.zoom > 300:
        u = e(t, I('canudos', 4) + 4, Z('canudos', 4) - 1)
        if t < I('canudos', 4): q.area(COC, M.AGUA, 0.85 * (1 - e(t, I('canudos', 1) - 0.5, I('canudos', 1) + 0.5)))
        else: q.area(COC.intersection(Point(BAR_COC).buffer(0.005 + 0.16 * u)) if u < 1 else COC, M.AGUA, 0.85)
    # a rua da abertura (ilustração)
    a = win(t, 0, I('abertura', 1) + 1.0, 0.01, 1.0)
    if a > 0 and perto:
        q.area(_cid, M.TERRA, 1.0); q.linha(RUAS, M.LUZ, 2.0, 0.65 * a)
        q.area(agua_abertura(e(t, I('abertura', 0) + 0.5, Z('abertura', 0) + 0.5)), M.AGUA, 0.72 * a)

    # ---------- pontos das 24 sedes ----------
    if cam.zoom < 400 and t > I('abertura', 2):
        for k, s in enumerate(SEDES):
            if t < B0('mapa'): ak = e(t, I('abertura', 2) + 1.2 + 0.18 * k, I('abertura', 2) + 1.5 + 0.18 * k)
            elif I('mapa', 3) <= t < Z('mapa', 3) + 0.5: ak = 0.25 + 0.75 * (ano_linha(t) >= s['ano'])
            else: ak = 1.0
            if I('mapa', 2) <= t < Z('mapa', 2) + 0.4 and s['rio'] != 'São Francisco': ak *= 0.35
            ak *= 1 - 0.7 * win(t, I('abertura', 3) + 2.0, Z('abertura', 3) + 0.6, 0.01, 0.01)
            sf = s['rio'] == 'São Francisco' and I('mapa', 2) <= t < Z('mapa', 2) + 0.4
            q.ponto(s['lon'], s['lat'], M.FOCO, 4.5, anel=11 if sf else (0 if s['firme'] else 9), alpha=ak, pulso=t + k,
                    largura=2.5)
            if not s['firme'] and I('mapa', 1) <= t < Z('mapa', 1) + 0.4:
                q.ctx.set_dash([3, 3]); q.ponto(s['lon'], s['lat'], M.ALERTA, 0, anel=13, alpha=ak, largura=2); q.ctx.set_dash([])
    q.contorno(BA, M.FOCO, 2.0, 0.8 * win(t, I('abertura', 1) + 0.8, Z('abertura', 1) + 0.6))
    # abertura: as quatro de Sobradinho no mapa da Bahia
    a = win(t, I('abertura', 1), Z('abertura', 1) + 1.0)
    if a > 0:
        for k, n in enumerate(QUATRO):
            ak = a * e(t, I('abertura', 1) + (3.6 if n == 'Remanso' else 1.6), I('abertura', 1) + (4.2 if n == 'Remanso' else 2.2))
            q.ponto(*ANT[n], M.FOCO, 5, anel=14, alpha=ak, pulso=t + k)
    # ---------- Sobradinho: velhas, novas e setas ----------
    zs = 150 < cam.zoom < 2500
    a_vel = win(t, I('sobradinho', 2) + 0.5, Z('sobradinho', 8) + 0.5) + win(t, I('seca', 3), Z('seca', 4) + 0.3) + \
            0.6 * win(t, I('conta', 5) + 1.5, Z('conta', 5) + 0.3)
    a_nov = win(t, I('sobradinho', 3) + 0.3, Z('sobradinho', 8) + 0.5) + win(t, I('seca', 3), Z('seca', 4) + 0.3) + \
            win(t, I('canudos', 6) + 2, Z('canudos', 6))
    if zs:
        for k, n in enumerate(QUATRO):
            ak = min(1, a_vel) * e(t, I('sobradinho', 2) + 0.5 + 0.5 * k, I('sobradinho', 2) + 1.0 + 0.5 * k)
            seco = I('seca', 3) <= t < Z('seca', 4) + 0.3
            apag = I('conta', 5) <= t
            q.ponto(*ANT[n], (M.MUTED if apag else M.FOCO), 5, anel=(18 if seco else 13), alpha=ak, pulso=t + k)
            bk = min(1, a_nov) * e(t, I('sobradinho', 3) + 0.3 + 0.4 * k, I('sobradinho', 3) + 0.8 + 0.4 * k)
            q.ponto(*NOVA[n], M.LUZ, 6, alpha=bk)
            u = e(t, I('sobradinho', 4) + 2.0 + 1.6 * k, I('sobradinho', 4) + 3.4 + 1.6 * k) if t < Z('sobradinho', 8) + 0.5 else 1.0
            ck = win(t, I('sobradinho', 4) + 1.5, Z('sobradinho', 8) + 0.5) + 0.8 * win(t, B0('fecho'), Z('fecho', 0) + 0.5)
            seta(q, ANT[n], NOVA[n], u, M.LUZ, min(1, ck), 3.0, 0.18 if n != 'Pilão Arcado' else -0.18)
        # a mudança de Casa Nova: pontos indo da velha para a nova
        a = win(t, I('sobradinho', 6) + 1.5, Z('sobradinho', 6) + 0.4)
        if a > 0:
            for j in range(26):
                u = ((t - I('sobradinho', 6)) * 0.22 + j / 26) % 1
                q.ponto(*arco(ANT['Casa Nova'], NOVA['Casa Nova'], u, 0.18), M.LUZ, 3, alpha=a * math.sin(math.pi * u))
        # Serra do Ramalho
        a = win(t, I('sobradinho', 7) + 0.8, Z('sobradinho', 7) + 0.5)
        if a > 0:
            seta(q, ANT['Pilão Arcado'], SERRA, e(t, I('sobradinho', 7) + 1.2, I('sobradinho', 7) + 4.5), M.MUTED, a, 2.5, 0.1)
            q.ponto(*SERRA, M.ALERTA, 6, anel=16, alpha=a * e(t, I('sobradinho', 7) + 4, I('sobradinho', 7) + 4.6), pulso=t)
        # Sento Sé na Justiça
        a = win(t, I('conta', 4) + 0.5, Z('conta', 4) + 0.4)
        if a > 0: q.ponto(*NOVA['Sento Sé'], M.ALERTA, 6, anel=20, alpha=a, pulso=t)
    # ---------- Canudos ----------
    if cam.zoom > 1500:
        a = win(t, I('canudos', 1), Z('canudos', 2) - 1.0, 0.8, 2.5)
        if a > 0:
            for k, (dx, dy) in enumerate(((-0.05, 0.02), (0.04, 0.03), (-0.04, -0.03), (0.05, -0.02))):
                u = e(t, I('canudos', 1) + 6.5 + 1.4 * k, I('canudos', 1) + 7.6 + 1.4 * k)
                seta(q, (RUINAS[0] + dx, RUINAS[1] + dy), (RUINAS[0] + dx * 0.25, RUINAS[1] + dy * 0.25), u, M.ALERTA, a, 3.0, 0.08)
        a = win(t, I('canudos', 5) + 7, Z('canudos', 5) + 0.5)
        if a > 0:
            seta(q, RUINAS, CANUDOS, e(t, I('canudos', 5) + 7.5, I('canudos', 5) + 9.5), M.LUZ, a, 3.0, 0.25)
            q.ponto(*CANUDOS, M.LUZ, 6, alpha=a * e(t, I('canudos', 5) + 9, I('canudos', 5) + 9.6))
        a = win(t, I('canudos', 5), Z('canudos', 5) + 0.5) + win(t, I('canudos', 7), Z('canudos', 8) - 2)
        if a > 0: q.ponto(*RUINAS, M.FOCO, 5, anel=18, alpha=min(1, a), pulso=t)
    # ---------- as outras ----------
    for k, nomes, bl, n in (('ita', ['Itá'], 'outras', 1), ('petrolandia', ['Petrolândia'], 'outras', 2),
                            ('petrolandia', ['Petrolândia', 'Itacuruba', 'Rodelas'], 'outras', 3), ('igarata', ['Igaratá'], 'outras', 4),
                            ('jaguaribara', ['Jaguaribara'], 'outras', 5), ('petrolandia', ['Itacuruba'], 'outras', 6)):
        a = win(t, I(bl, n) + 1.0, Z(bl, n) + 0.3, 0.6, 0.3)
        if a <= 0 or cam.zoom < 400: continue
        q.area(ZL[k], M.AGUA, 0.85 * a)
        for j, nm in enumerate(nomes):
            fim = 1 - e(t, I(bl, n) + 5.0, I(bl, n) + 6.5) if n == 6 else 1.0      # Itacuruba apaga sem anel
            q.ponto(*NOVA[nm], M.LUZ, 6, anel=(0 if n == 6 else 16), alpha=a * fim * e(t, I(bl, n) + 1.5 + 0.6 * j, I(bl, n) + 2 + 0.6 * j), pulso=t + j)

    fr = q.numpy()
    # luzes do Nordeste (ilustração da energia de Sobradinho)
    a = win(t, I('conta', 1) + 3.0, Z('conta', 3) + 0.3) + win(t, I('conta', 5) + 1.0, B0('fecho') + 1)
    if a > 0 and cam.zoom < 900:
        u = e(t, I('conta', 1) + 3.0, I('conta', 1) + 9.0) if t < I('conta', 4) else 1.0
        m = NE_ORDEM <= u
        xy = np.c_[960 + (NE_PTS[m, 0] - cam.lon) * M.COS * cam.zoom, 540 - (NE_PTS[m, 1] - cam.lat) * cam.zoom]
        fr = luzes(fr, xy, NE_PESO[m], OURO, raio=1.4, brilho=1.1, halo=7, alpha=min(1, a))
    # arraial de Canudos (esquema) e a vila que voltou
    if cam.zoom > 1500:
        a = win(t, I('canudos', 1) + 0.5, I('canudos', 2) + 5.0, 1.0, 2.5)
        xy = np.c_[960 + (ARRAIAL[:, 0] - cam.lon) * M.COS * cam.zoom, 540 - (ARRAIAL[:, 1] - cam.lat) * cam.zoom]
        fr = luzes(fr, xy, np.full(len(ARRAIAL), 0.35, np.float32), OURO, 1.2, 0.9, 5, alpha=a)
        a = win(t, I('canudos', 3) + 1.5, I('canudos', 4) + 10.0, 1.0, 2.0)
        xy = np.c_[960 + (VILA[:, 0] - cam.lon) * M.COS * cam.zoom, 540 - (VILA[:, 1] - cam.lat) * cam.zoom]
        fr = luzes(fr, xy, np.full(len(VILA), 0.35, np.float32), OURO, 1.2, 0.9, 5, alpha=a)
    sobre(fr, t, cam)
    fr = grao(fr)
    f = min(e(t, 0, 1.0), 1 - e(t, DUR - 1.0, DUR))
    return cv2.convertScaleAbs(fr, alpha=f) if f < 1 else fr

def selo_autor(fr, t, a, b):
    al = win(t, a, b, 0.8, 0.6)
    if al <= 0: return
    ret(fr, X - 20, 880, X + 430, 950, (16, 28, 46), 0.85 * al, raio=16)
    o = fr.copy(); cv2.circle(o, (X + 22, 915), 12, LARANJA[::-1], -1, cv2.LINE_AA); cv2.addWeighted(o, al, fr, 1 - al, 0, fr)
    put(fr, spr([L('na voz do autor', 'SemiBold', 30, BRANCO)]), X + 48, 896, al)

def sobre(fr, t, cam):
    coluna(fr, 0.85 * win(t, I('abertura', 1) + 1, DUR - T.final, 1, 1))
    for b in T.blocos():
        tit = TITULOS.get(b) or ''
        if not tit: continue
        a = win(t, B0(b) - 0.6, B0(b) + 3.0, 0.5, 0.7)
        if a > 0: put(fr, spr([L(tit, 'B', 44, BRANCO)]), X, 150, a)
    # selo de ano no canto
    for txt, a in ((str(int(1973 + 4 * e(t, I('sobradinho', 0) + 4, I('sobradinho', 0) + 9))), win(t, I('sobradinho', 0) + 1, Z('sobradinho', 1))),
                   ('2015', win(t, I('seca', 0), Z('seca', 3))), ('2017', win(t, I('seca', 4), Z('seca', 4) + 0.3)),
                   (str(int(1951 + 18 * e(t, I('canudos', 4) + 5, I('canudos', 4) + 10))), win(t, I('canudos', 4) + 2, Z('canudos', 4) + 0.3)),
                   (str(int(1974 + 49 * e(t, I('conta', 4) + 2, I('conta', 4) + 6))), win(t, I('conta', 4) + 1, Z('conta', 4) + 0.3))):
        if a > 0: relogio(fr, txt, a)

    # ---------- abertura ----------
    a = win(t, 0.5, Z('abertura', 0) + 0.6)
    if a > 0:
        ret(fr, 560, 180, 1360, 330, (10, 20, 36), 0.85 * a, raio=20)
        put(fr, spr([L('AVISO', 'B', 30, LARANJA), L('Esta cidade vai ficar debaixo d\'água.', 'SemiBold', 36, BRANCO)], alinhar='centro'), 960, 200, a, centro=True)
        put(fr, spr([L('ilustração', 'Regular', 22, CINZA)]), 1880, 1000, a, direita=True)
    T_(fr, t, [L('Dezembro de 1974', s=50, c=OURO), L('Uma lei, três cidades', s=50), L('da Bahia de uma vez.', s=50)], I('abertura', 1) + 1.5, Z('abertura', 1) + 0.5, 380)
    for k, n in enumerate(QUATRO):
        ak = win(t, I('abertura', 1) + (3.6 if n == 'Remanso' else 1.8 + 0.2 * k), Z('abertura', 1) + 0.6)
        rotulo(fr, cam, n, ANT[n], ak * (cam.zoom > 200), 18, -16 + (22 if n == 'Pilão Arcado' else 0), TURQ, 22)
    a = win(t, I('abertura', 2) + 1.0, I('abertura', 3) + 2.0, 0.5, 0.2)
    if a > 0:
        contador(fr, t, I('abertura', 2) + 1.2, I('abertura', 2) + 1.2 + 0.18 * 24, 0, 24, X, 380, s=170, cor=TURQ, al=a)
        put(fr, spr([L('cidades do Brasil', 'SemiBold', 40), L('que viraram lago', 'SemiBold', 40, TURQ)]), X, 600, a)
    a = win(t, I('abertura', 3) + 2.0, Z('abertura', 3) + 0.6, 0.01, 0.01)
    if a > 0:
        put(fr, spr([L('E o que ficou', s=54), L('no fundo.', s=54, c=TURQ)]), X, 400, a)
        put(fr, spr([L('lago de Sobradinho · simulação', 'Regular', 22, CINZA)]), 1880, 1000, a, direita=True)

    # ---------- mapa: 24 cidades ----------
    a = win(t, *fala('mapa', 0))
    if a > 0:
        put(fr, spr([L('O critério', 'B', 46, OURO, 16), L('Entra: sede de município', 'SemiBold', 38, BRANCO, 4), L('(a cidade da prefeitura)', 'Regular', 28, CINZA, 18),
                     L('Fica de fora: povoado e distrito', 'SemiBold', 38, CINZA, 18), L('E só com fonte:', 'SemiBold', 38, BRANCO, 4),
                     L('histórico de cada município no IBGE', 'Regular', 28, CINZA)]), X, 300, a)
    a = win(t, *fala('mapa', 1))
    if a > 0:
        put(fr, spr([L('24 cidades · 12 estados', 'B', 40, TURQ, 14)]), X, 250, a)
        nomes = [f"{s['nome']} ({s['uf']}){'' if s['firme'] else ' *'}" for s in SEDES]
        for c in range(2):
            put(fr, spr([L(n, 'Medium', 24, BRANCO if '*' not in n else LARANJA, 2) for n in nomes[c * 12:(c + 1) * 12]]), X + c * 400, 330, a)
        put(fr, spr([L('* uma fonte só, por enquanto', 'Regular', 24, LARANJA)]), X, 830, a)
    a = win(t, *fala('mapa', 2))
    if a > 0:
        contador(fr, t, I('mapa', 2) + 1.5, I('mapa', 2) + 3.5, 0, 9, X, 340, s=170, cor=AZUL, al=a)
        put(fr, spr([L('no rio São Francisco', 'SemiBold', 44, AZUL), L('Nenhum outro rio', 'SemiBold', 40), L('chega perto.', 'SemiBold', 40)]), X, 570, a)
    a = win(t, *fala('mapa', 3))
    if a > 0:
        ano = ano_linha(t)
        put(fr, spr_ano(int(ano)), X, 340, a)
        prontas = [s for s in SEDES if s['ano'] <= ano]
        put(fr, spr([L(f'{len(prontas)} de 24', 'SemiBold', 40, TURQ)]), X, 540, a)
        x0, x1, yb = 300, 1800, 990
        ret(fr, x0 - 30, yb - 50, x1 + 30, yb + 40, (10, 20, 36), 0.8 * a, raio=14)
        cv2.line(fr, (x0, yb), (x1, yb), (90, 110, 140), 2, cv2.LINE_AA)
        for an in ANOS:
            xx = int(x0 + (x1 - x0) * (an - 1963) / 41); acesa = ano >= an
            cv2.circle(fr, (xx, yb), 7 if acesa else 4, (TURQ if acesa else CINZA)[::-1], -1, cv2.LINE_AA)
        for an, txt in ((1963, 'Guapé 1963'), (2004, 'Itueta 2004')):
            xx = x0 + (x1 - x0) * (an - 1963) / 41
            put(fr, spr([L(txt, 'SemiBold', 24, OURO if ano >= an else CINZA)]), xx, yb - 44, a, centro=True)
    T_(fr, t, [L('Para entender por quê,', s=50), L('o maior lago', s=50, c=AZUL), L('dessa história.', s=50)], *fala('mapa', 4), y=380)

    # ---------- Sobradinho ----------
    T_(fr, t, [L('Sobradinho', s=60, c=AZUL), L('norte da Bahia', 'Medium', 36, BRANCO, 20), L('obra: 1973', 'SemiBold', 36, BRANCO),
               L('rio fechado: dez/1977', 'SemiBold', 36, OURO)], *fala('sobradinho', 0), y=330)
    rotulo(fr, cam, 'barragem', BAR, win(t, I('sobradinho', 0) + 2, Z('sobradinho', 1)) * (cam.zoom > 300), 14, -34, BRANCO, 24)
    a = win(t, *fala('sobradinho', 1))
    if a > 0:
        conta(fr, t, I('sobradinho', 1) + 1.0, ['lago: ~4.000 km²', '÷ 1.521 km² (cidade de São Paulo)', '= 2,6 cidades'],
              fonte_txt='Chesf e ONS (área do lago); IBGE (área de São Paulo)', al=a, ritmo=1.8)
        put(fr, spr([L('enchimento: simulação (JRC)', 'Regular', 22, CINZA)]), 1880, 1000, a, direita=True)
    a = win(t, I('sobradinho', 2), Z('sobradinho', 3) + 0.4)
    if a > 0:
        put(fr, spr([L('4 cidades', s=60, c=TURQ), L('dentro do lago', 'Medium', 36, BRANCO, 20),
                     L('posições antigas: aproximadas', 'Regular', 24, CINZA)]), X, 330, a)
        if t > I('sobradinho', 3):
            put(fr, spr([L('4 cidades novas', 'B', 48, OURO), L('planejadas pelo governo federal', 'Medium', 30, BRANCO)]), X, 620, a * e(t, I('sobradinho', 3), I('sobradinho', 3) + 0.6))
    for n in QUATRO:
        ak = win(t, I('sobradinho', 2) + 0.8, Z('sobradinho', 8) + 0.5) * (300 < cam.zoom < 2500)
        rotulo(fr, cam, n, NOVA[n], ak, 16, -36 if n != 'Sento Sé' else 10, OURO, 26)
    a = win(t, *fala('sobradinho', 4))
    if a > 0:
        put(fr, spr([L('Onde foram parar', 'B', 46, BRANCO, 16)] +
                    [L([(f'{n}  ', BRANCO), (f'{KM[n]} km', OURO)], 'SemiBold', 38, g=6) for n in ('Remanso', 'Pilão Arcado', 'Casa Nova', 'Sento Sé')] +
                    [L('distância da cidade velha · IBGE', 'Regular', 24, CINZA)]), X, 320, a)
    for k, n in enumerate(QUATRO):
        ak = win(t, I('sobradinho', 4) + 3.0 + 1.6 * k, Z('sobradinho', 8) + 0.5) * (300 < cam.zoom < 2500)
        p = ((ANT[n][0] + NOVA[n][0]) / 2, (ANT[n][1] + NOVA[n][1]) / 2)
        rotulo(fr, cam, f'{KM[n]} km', p, ak, -20, 8, OURO, 30, 'B')
    a = win(t, *fala('sobradinho', 5))
    if a > 0:
        put(fr, spr([L('Quantas pessoas', 'B', 46), L('saíram?', 'B', 46, OURO)]), X, 300, a)
        barras(fr, [('Chesf', 59265, OURO, '59.265'), ('estudos', 72000, LARANJA, '~72 mil')], X, 480, 380,
               e(t, I('sobradinho', 5) + 3, I('sobradinho', 5) + 6), a, maxv=72000, rot_w=160)
        put(fr, spr([L('Fontes: Chesf; UNIVASF, Memória das Lutas', 'Regular', 22, CINZA)]), X, 650, a)
    a = win(t, *fala('sobradinho', 6))
    if a > 0:
        put(fr, spr([L('Casa Nova hoje', 'SemiBold', 40, OURO), L(num(S['Casa Nova']['pop']), 'B', 110, BRANCO),
                     L('habitantes · IBGE, Censo 2022', 'Medium', 30, CINZA)]), X, 330, a)
    a = win(t, *fala('sobradinho', 7))
    if a > 0:
        put(fr, spr([L('Serra do Ramalho', s=54, c=VERM), L('assentamento no oeste da Bahia', 'Medium', 32, BRANCO, 30),
                     L('"cativeiro"', 'B', 64, BRANCO), L('como chamava quem voltou', 'Regular', 26, CINZA)]), X, 330, a)
        rotulo(fr, cam, 'Serra do Ramalho', SERRA, a * e(t, I('sobradinho', 7) + 4, I('sobradinho', 7) + 4.6), 20, -14, VERM, 26)
    selo_autor(fr, t, I('sobradinho', 8), Z('sobradinho', 8) + 0.5)

    # ---------- 2015: o lago devolve ----------
    T_(fr, t, [L('2015', s=90, c=LARANJA), L('seca longa', s=50), L('no São Francisco', s=50, c=AZUL)], *fala('seca', 0), y=360)
    a = win(t, *fala('seca', 1))
    if a > 0: escurecer(fr, 0.55 * a); grafico(fr, t, a)
    a = win(t, *fala('seca', 2))
    if a > 0:
        conta(fr, t, I('seca', 2) + 0.6, ['cheio: 3.985 km²', 'em 02/12/2015: 1.184 km²', '= 30% da área'],
              fonte_txt='ONS, tabela cota-área · contorno no mapa: simulação (JRC)', al=a, ritmo=1.8, cor_res=LARANJA)
    a = win(t, *fala('seca', 3))
    if a > 0:
        put(fr, spr([L('Depois de', 'SemiBold', 40), L('quase 40 anos', 'B', 56, OURO), L('as ruínas voltam', 'SemiBold', 40, TURQ, 24),
                     L('Remanso: a margem', 'Medium', 32), L('recuou uns 7 km', 'B', 40, LARANJA)]), X, 320, a)
    a = win(t, *fala('seca', 4))
    if a > 0: escurecer(fr, 0.55 * a); grafico(fr, t, a, marca2017=True)
    a = win(t, I('seca', 5), Z('seca', 5) + 0.8)
    if a > 0:
        escurecer(fr, 0.5 * a)
        put(fr, spr([L('Na sua família, tem alguma história', 'B', 52), L('de mudança forçada por uma obra?', 'B', 52, OURO),
                     L('Deixa escrito aqui embaixo.', 'Medium', 36, BRANCO)], alinhar='centro'), 960, 380, a, centro=True)

    # ---------- Canudos ----------
    T_(fr, t, [L('Canudos', s=70, c=OURO), L('a que nem entrou', 'Medium', 38), L('na minha conta', 'Medium', 38)], *fala('canudos', 0), y=380)
    a = win(t, *fala('canudos', 1))
    if a > 0:
        put(fr, spr([L('Belo Monte', s=60, c=OURO), L('o arraial de Canudos', 'Medium', 34, BRANCO, 26), L('1896–1897', 'B', 48),
                     L('4 expedições do Exército', 'SemiBold', 34, VERM)]), X, 320, a)
        put(fr, spr([L('arraial: esquema', 'Regular', 22, CINZA)]), 1880, 1000, a, direita=True)
    for k, (dx, dy, txt) in enumerate(((-0.05, 0.02, '1ª · 1896'), (0.04, 0.03, '2ª · 1897'), (-0.04, -0.03, '3ª · 1897'), (0.05, -0.02, '4ª · 1897'))):
        ak = win(t, I('canudos', 1) + 7.0 + 1.4 * k, Z('canudos', 2) - 1.0, 0.5, 2.0) * (cam.zoom > 1500)
        rotulo(fr, cam, txt, (RUINAS[0] + dx, RUINAS[1] + dy), ak, -40, -40 if dy > 0 else 14, VERM, 24)
    a = win(t, *fala('canudos', 2))
    if a > 0:
        put(fr, spr([L('outubro de 1897', 'SemiBold', 40, BRANCO), L('20 a 25 mil', 'B', 90, VERM), L('mortos', 'Medium', 36, BRANCO, 24),
                     L('estimativa: não houve contagem', 'Regular', 26, CINZA)]), X, 330, a)
    T_(fr, t, [L('Canudos voltou.', s=56), L('E aí veio', s=56), L('a segunda vez.', s=56, c=AZUL)], *fala('canudos', 3), y=380)
    a = win(t, *fala('canudos', 4))
    if a > 0:
        put(fr, spr([L('Açude de Cocorobó', s=52, c=AZUL), L('DNOCS · rio Vaza-Barris', 'Medium', 32, BRANCO, 26),
                     L('obra: 1951–1968', 'SemiBold', 36), L('cheio: março de 1969', 'SemiBold', 36, OURO)]), X, 330, a)
    a = win(t, *fala('canudos', 5))
    if a > 0:
        put(fr, spr([L('distrito', 'B', 56, CINZA)]), X, 340, a)
        w = spr([L('distrito', 'B', 56, CINZA)])[1].shape[1]
        u = e(t, I('canudos', 5) + 3, I('canudos', 5) + 4)
        hh = spr([L('distrito', 'B', 56, CINZA)])[1].shape[0]
        if u > 0: cv2.line(fr, (X, 340 + hh // 2), (int(X + w * u), 340 + hh // 2), VERM[::-1], 6, cv2.LINE_AA)
        put(fr, spr([L('por isso fora das 24', 'Medium', 30, BRANCO, 30), L('município', 'B', 56, OURO), L('desde 1985', 'SemiBold', 36)]), X, 440, a * e(t, I('canudos', 5) + 4, I('canudos', 5) + 5))
        put(fr, spr([L('a 2,6 km das ruínas', 'SemiBold', 32, OURO)]), X, 720, a * e(t, I('canudos', 5) + 9, I('canudos', 5) + 9.6))
    rotulo(fr, cam, 'Canudos hoje', CANUDOS, win(t, I('canudos', 5) + 9, Z('canudos', 5) + 0.5) * (cam.zoom > 1500), -190, -50, OURO, 30)
    rotulo(fr, cam, 'ruínas', RUINAS, (win(t, I('canudos', 5), Z('canudos', 5) + 0.5) + win(t, I('canudos', 7), Z('canudos', 8) - 2)) * (cam.zoom > 1500), 22, -14, TURQ, 26)
    a = win(t, *fala('canudos', 6))
    if a > 0:
        conta(fr, t, I('canudos', 6) + 1.0, ['Sobradinho: 34,1 bilhões de m³', '÷ Cocorobó: 245 milhões de m³', '= 139 Cocorobós'],
              fonte_txt='ANA e DNOCS (volumes)', al=a, ritmo=2.2, cor_res=AZUL)
        ret(fr, X - 30, 700, X + 800, 990, (10, 20, 36), 0.82 * a, raio=18)
        k = int(139 * e(t, I('canudos', 6) + 7.0, I('canudos', 6) + 11.0))
        for i in range(139):
            cx, cy = X + (i % 20) * 38, 720 + (i // 20) * 38
            ret(fr, cx, cy, cx + 28, cy + 28, AZUL if i < k else (34, 48, 70), a * (0.95 if i < k else 0.5), raio=6)
    a = win(t, *fala('canudos', 7))
    if a > 0:
        put(fr, spr([L('Nas secas fortes', 'SemiBold', 40), L('a igreja antiga', 'SemiBold', 40), L('sai da água', 'B', 50, TURQ, 26),
                     L('1997 · 2013', 'B', 64, OURO)]), X, 330, a)
    a = win(t, *fala('canudos', 8))
    if a > 0:
        put(fr, spr([L('"o sertão vai virar mar"', 'B', 48, BRANCO), L('profecia registrada em Os Sertões como', 'Regular', 26, CINZA),
                     L('"o sertão vai virar praia"', 'Regular', 26, CINZA)]), X, 380, a)

    # ---------- as outras ----------
    T_(fr, t, [L('E as outras?', s=60), L('Muitas deixaram', s=50), L('um sinal na água.', s=50, c=TURQ)], *fala('outras', 0), y=380)
    a = win(t, *fala('outras', 1))
    if a > 0:
        put(fr, spr([L('Itá (SC)', s=60, c=OURO), L('cidade nova: 1996', 'SemiBold', 36, BRANCO, 26), L('as duas torres', 'SemiBold', 36),
                     L('ficam fora d\'água', 'B', 44, TURQ)]), X, 330, a)
        for k in range(2): ret(fr, X + 20 + k * 60, 700, X + 50 + k * 60, 860, TURQ, a * 0.9, raio=6)
        ret(fr, X - 10, 820, X + 170, 870, AZUL, a * 0.85)
        put(fr, spr([L('desenho', 'Regular', 22, CINZA)]), X + 190, 840, a)
    rotulo(fr, cam, 'Itá', NOVA['Itá'], win(t, I('outras', 1) + 2, Z('outras', 1)), 20, -14, OURO, 28)
    a = win(t, *fala('outras', 2))
    if a > 0: put(fr, spr([L('Petrolândia (PE)', s=56, c=OURO), L('a torre da igreja', 'SemiBold', 36), L('aparece quando', 'SemiBold', 36), L('o lago baixa', 'B', 44, TURQ)]), X, 330, a)
    rotulo(fr, cam, 'Petrolândia', NOVA['Petrolândia'], win(t, I('outras', 2) + 2, Z('outras', 3)), 20, -14, OURO, 26)
    a = win(t, *fala('outras', 3))
    if a > 0:
        put(fr, spr([L('Itaparica levou 3', s=52, c=AZUL), L('Petrolândia · Itacuruba · Rodelas', 'SemiBold', 32, BRANCO, 26),
                     L('~40 mil', 'B', 90, OURO), L('pessoas', 'Medium', 34), L('plano de desocupação da Chesf, 1985 (via Fundaj)', 'Regular', 22, CINZA)]), X, 300, a)
        for n in ('Itacuruba', 'Rodelas'): rotulo(fr, cam, n, NOVA[n], a, 20, -14, OURO, 26)
    a = win(t, *fala('outras', 4))
    if a > 0:
        put(fr, spr([L('Igaratá (SP)', s=56, c=OURO), L('seca de 2015', 'SemiBold', 36, BRANCO, 20), L('igreja, rua e praça', 'SemiBold', 36, TURQ)]), X, 330, a)
        h = 30 * e(t, I('outras', 4) + 2, I('outras', 4) + 6)
        ret(fr, X, 620, X + 70, 920, (34, 48, 70), a); ret(fr, X, 620 + h * 10, X + 70, 920, AZUL, a)
        put(fr, spr([L(f'-{int(h)} m', 'B', 56, LARANJA)]), X + 100, 620 + h * 10 - 30, a)
    rotulo(fr, cam, 'Igaratá', NOVA['Igaratá'], win(t, I('outras', 4) + 2, Z('outras', 4)), 20, -14, OURO, 28)
    a = win(t, *fala('outras', 5))
    if a > 0:
        put(fr, spr([L('Jaguaribara (CE)', s=56, c=OURO), L('Castanhão, 2021', 'SemiBold', 36, BRANCO, 20), L('cidade nova a', 'SemiBold', 36),
                     L('50 ou 60 km', 'B', 56, OURO), L('depende de quem mede', 'Regular', 26, CINZA)]), X, 330, a)
    rotulo(fr, cam, 'Jaguaribara', NOVA['Jaguaribara'], win(t, I('outras', 5) + 2, Z('outras', 5)), 20, -14, OURO, 28)
    a = win(t, *fala('outras', 6))
    if a > 0: put(fr, spr([L('Itacuruba (PE)', s=56, c=OURO), L('não sobrou', 'SemiBold', 40), L('nada.', 'B', 60, VERM)]), X, 360, a)
    rotulo(fr, cam, 'Itacuruba', NOVA['Itacuruba'], win(t, I('outras', 6) + 2, I('outras', 6) + 6.5), 20, -14, OURO, 28)

    # ---------- a conta da luz ----------
    a = win(t, *fala('conta', 0))
    if a > 0:
        put(fr, spr([L('Valeu a pena?', 'B', 64, BRANCO, 30), L([('a luz  ', OURO), ('×  ', CINZA), ('quem saiu', TURQ)], 'B', 48)]), X, 360, a)
    a = win(t, *fala('conta', 1))
    if a > 0:
        conta(fr, t, I('conta', 1) + 1.0, ['504,5 MW médios × 8.760 h', '= 4,4 milhões de MWh por ano', '÷ 179 kWh por mês, por casa', '≈ 2 milhões de casas'],
              fonte_txt='ANEEL (garantia física); EPE, Anuário 2026, ano-base 2025 (consumo residencial)', al=a, ritmo=2.6)
    a = win(t, *fala('conta', 2))
    if a > 0:
        conta(fr, t, I('conta', 2) + 0.8, ['2,05 milhões de casas', '÷ 59 a 72 mil pessoas', '= 28 a 35 casas por pessoa'],
              fonte_txt='cálculo do canal · Chesf; UNIVASF', al=a, ritmo=1.8, cor_res=TURQ)
    a = win(t, *fala('conta', 3))
    if a > 0:
        conta(fr, t, I('conta', 3) + 0.6, ['Itaparica: 911 MW médios', '≈ 3,7 milhões de casas ÷ 40 mil', '= 93 casas por pessoa'],
              fonte_txt='ANEEL; EPE; Chesf (via Fundaj) · cálculo do canal', al=a, ritmo=1.8, cor_res=TURQ)
    a = win(t, I('conta', 1) + 3.0, Z('conta', 3)) * (cam.zoom < 900)
    if a > 0: put(fr, spr([L('luzes: cidades do Nordeste (ilustração)', 'Regular', 22, CINZA)]), 1880, 1000, a, direita=True)
    a = win(t, *fala('conta', 4))
    if a > 0:
        put(fr, spr([L('Conta de divisão', 'SemiBold', 40), L('não paga mudança.', 'B', 50, VERM, 26), L('2023: famílias de Sento Sé', 'SemiBold', 34),
                     L('ainda na Justiça', 'SemiBold', 34, OURO)]), X, 330, a)
    rotulo(fr, cam, 'Sento Sé', NOVA['Sento Sé'], win(t, I('conta', 4) + 1.5, Z('conta', 4)), 24, -16, VERM, 28)
    T_(fr, t, [L('A luz chegou', s=52), L('para milhões.', s=52, c=OURO), L('O preço, para', 'Medium', 40, BRANCO), L('dezenas de milhares.', 'B', 44, TURQ)], *fala('conta', 5), y=360)

    # ---------- fecho ----------
    a = win(t, I('fecho', 0), Z('fecho', 0) + 0.6)
    if a > 0:
        escurecer(fr, 0.35 * a)
        put(fr, spr([L('Uma cidade pode mudar de endereço.', 'B', 56), L('A memória nem sempre vai junto.', 'B', 56, TURQ)], alinhar='centro'), 960, 400, a, centro=True)
    selo_autor(fr, t, I('fecho', 0), Z('fecho', 0) + 0.5)
    T_(fr, t, [L('Tem uma cidade', s=54), L('debaixo de um lago', s=54, c=TURQ), L('perto de você?', s=54), L('Me fala qual.', 'Medium', 38, BRANCO)], *fala('fecho', 1), y=360)
    a = win(t, I('fecho', 2), DUR, 0.8, 0.01)
    if a > 0:
        escurecer(fr, 0.3 * a)
        put(fr, spr([L('Próximo: o menor e o maior município do Brasil', 'SemiBold', 36, BRANCO)], alinhar='centro'), 960, 120, a, centro=True)
        put(fr, spr([L('PONTO CEGO DO MAPA', 'B', 40, BRANCO)]), 960, 960, a * e(t, Z('fecho', 2), Z('fecho', 2) + 1), centro=True)

    # créditos fixos
    if t < DUR - T.final:
        put(fr, spr([L('Mapas: IBGE · © colaboradores do OpenStreetMap · Água: EC JRC/Google · ANA, ONS', 'Regular', 20, (130, 146, 168))]), 1880, 1036, 0.85, direita=True)

def spr_ano(a): return M.spr_num(str(a), 'B', 150, OURO)

if __name__ == '__main__':
    M.rodar(frame, DUR, AQUI)
