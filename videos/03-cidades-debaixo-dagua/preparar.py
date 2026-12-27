"""Prepara os dados do vídeo 03 em cache/dados.pkl (rode uma vez; filme.py chama sozinho se faltar).

Fontes em dados/baixar_cidades_lagos.py. As sedes antigas de Sobradinho não têm coordenada publicada:
cada uma é marcada no antigo leito do rio (linha do São Francisco no OSM, que atravessa o lago), no
ponto à distância que o IBGE dá da sede nova. Na tela: "posição aproximada".
"""
import os, sys, csv, json, math, pickle
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, shape
from shapely.ops import unary_union, linemerge, polygonize
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
sys.path.insert(0, os.path.join(RAIZ, 'ferramentas'))
import ibge
BAIX = os.path.join(RAIZ, 'dados', 'baixados'); CL = os.path.join(BAIX, 'cidades-lagos'); CACHE = os.path.join(AQUI, 'cache')

# As 24 sedes (pesquisa/sedes_cobertas.md): nome, UF, barragem, ano em que a água chegou ou a sede mudou,
# rio, fonte firme?
SEDES = [
    ('Casa Nova', 'BA', 'Sobradinho', 1977, 'São Francisco', True), ('Remanso', 'BA', 'Sobradinho', 1977, 'São Francisco', True),
    ('Sento Sé', 'BA', 'Sobradinho', 1977, 'São Francisco', True), ('Pilão Arcado', 'BA', 'Sobradinho', 1977, 'São Francisco', True),
    ('Glória', 'BA', 'Moxotó', 1975, 'São Francisco', True), ('Petrolândia', 'PE', 'Itaparica', 1988, 'São Francisco', True),
    ('Itacuruba', 'PE', 'Itaparica', 1988, 'São Francisco', True), ('Rodelas', 'BA', 'Itaparica', 1988, 'São Francisco', True),
    ('Canindé de São Francisco', 'SE', 'Xingó', 1994, 'São Francisco', False),
    ('Jaguaribara', 'CE', 'Castanhão', 2001, 'Jaguaribe', True), ('Itá', 'SC', 'Itá', 1999, 'Uruguai', True),
    ('Nova Ponte', 'MG', 'Nova Ponte', 1993, 'Araguari', True), ('Guapé', 'MG', 'Furnas', 1963, 'Grande', True),
    ('Itueta', 'MG', 'Aimorés', 2004, 'Doce', True), ('Igaratá', 'SP', 'Jaguari', 1969, 'Jaguari', True),
    ('Natividade da Serra', 'SP', 'Paraibuna', 1973, 'Paraitinga', True), ('Redenção da Serra', 'SP', 'Paraibuna', 1979, 'Paraitinga', True),
    ('Rubinéia', 'SP', 'Ilha Solteira', 1973, 'Paraná', True), ('Itapura', 'SP', 'Jupiá', 1968, 'Paraná', True),
    ('São Simão', 'GO', 'São Simão', 1975, 'Paranaíba', True), ('Jacundá', 'PA', 'Tucuruí', 1984, 'Tocantins', True),
    ('São Rafael', 'RN', 'Armando Ribeiro Gonçalves', 1983, 'Piranhas-Açu', True),
    ('Nova Iorque', 'MA', 'Boa Esperança', 1968, 'Parnaíba', True), ('Guadalupe', 'PI', 'Boa Esperança', 1969, 'Parnaíba', False),
]
UF_COD = {'BA': '29', 'PE': '26', 'SE': '28', 'CE': '23', 'SC': '42', 'MG': '31', 'SP': '35', 'GO': '52', 'PA': '15', 'RN': '24', 'MA': '21', 'PI': '22'}
DIST_IBGE = {'Casa Nova': 37, 'Sento Sé': 62, 'Remanso': 7, 'Pilão Arcado': 7}

def osm_multipoligono(el):
    ext, inn = [], []
    for m in el.get('members', []):
        pts = [(p['lon'], p['lat']) for p in (m.get('geometry') or []) if p]
        if len(pts) < 2: continue
        (ext if m.get('role') != 'inner' else inn).append(LineString(pts))
    g = unary_union(list(polygonize(unary_union(ext)))) if ext else Polygon()
    if inn: g = g.difference(unary_union(list(polygonize(unary_union(inn)))))
    return g.buffer(0)

def osm_lagos(arq):
    """Todos os polígonos de água de um arquivo do Overpass (relações e ways fechados)."""
    d = json.load(open(arq, encoding='utf8')); gs = []
    for el in d['elements']:
        if el['type'] == 'relation': gs.append(osm_multipoligono(el))
        elif el['type'] == 'way' and el.get('geometry') and len(el['geometry']) > 3:
            pts = [(p['lon'], p['lat']) for p in el['geometry']]
            if pts[0] == pts[-1]: gs.append(Polygon(pts).buffer(0))
    return [g for g in gs if not g.is_empty]

def osm_linhas(arq):
    d = json.load(open(arq, encoding='utf8')); ls = []
    for el in d['elements']:
        for m in el.get('members', []):
            if m.get('type') != 'way': continue
            tr = []
            for p in m.get('geometry') or []:
                if p: tr.append((p['lon'], p['lat']))
                else:
                    if len(tr) > 1: ls.append(LineString(tr))
                    tr = []
            if len(tr) > 1: ls.append(LineString(tr))
    u = unary_union(ls); return linemerge(u) if u.geom_type == 'MultiLineString' else u

def km(a, b):
    (lo1, la1), (lo2, la2) = a, b; la1, la2, dl = map(math.radians, (la1, la2, lo2 - lo1))
    return 6371 * 2 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dl / 2) ** 2))

def sede_antiga(nova, dist, rio, lago):
    """Ponto do leito antigo (dentro do lago) cuja distância em linha reta à sede nova é a do IBGE."""
    from shapely.prepared import prep
    melhor = None; dentro = prep(lago.simplify(0.002).buffer(0.01))
    trecho = rio.intersection(lago.envelope.buffer(0.1))
    for g in (trecho.geoms if hasattr(trecho, 'geoms') else [trecho]):
        n = max(2, int(g.length / 0.002))
        for k in range(n + 1):
            p = g.interpolate(k / n, normalized=True)
            if not dentro.contains(p): continue
            err = abs(km(nova, (p.x, p.y)) - dist)
            if melhor is None or err < melhor[0]: melhor = (err, (p.x, p.y))
    return melhor[1], melhor[0]

def gsw_janela(lon0, lat0, lon1, lat1, passo=8):
    """Ocorrência de água do JRC na caixa, lendo só os ladrilhos necessários; reduz por média em blocos de passo px."""
    import tifffile
    px = 0.00025; partes = []
    for bloco, topo in (('50W_0N', 0.0), ('50W_10S', -10.0)):
        la_a, la_b = min(lat1, topo), max(lat0, topo - 10)
        if la_a <= la_b: continue
        t = tifffile.TiffFile(os.path.join(CL, f'gsw_occurrence_{bloco}.tif')); p = t.pages[0]
        r0, r1 = int((topo - la_a) / px), int((topo - la_b) / px); c0, c1 = int((lon0 + 50) / px), int((lon1 + 50) / px)
        out = np.zeros((r1 - r0, c1 - c0), np.uint8); tw, th = p.tilewidth, p.tilelength; ntx = math.ceil(p.imagewidth / tw)
        fh = t.filehandle
        for ty in range(r0 // th, (r1 - 1) // th + 1):
            for tx in range(c0 // tw, (c1 - 1) // tw + 1):
                i = ty * ntx + tx; fh.seek(p.dataoffsets[i]); dado = fh.read(p.databytecounts[i])
                seg = p.decode(dado, i)[0].reshape(th, tw)
                ya, xa = ty * th, tx * tw
                y0, y1, x0, x1 = max(ya, r0), min(ya + th, r1), max(xa, c0), min(xa + tw, c1)
                out[y0 - r0:y1 - r0, x0 - c0:x1 - c0] = seg[y0 - ya:y1 - ya, x0 - xa:x1 - xa]
        partes.append(out); t.close()
    a = np.vstack(partes).astype(np.float32); a[a > 100] = 0          # 255 = sem dado
    h, w = (a.shape[0] // passo) * passo, (a.shape[1] // passo) * passo
    a = a[:h, :w].reshape(h // passo, passo, w // passo, passo).mean(axis=(1, 3))
    return a, (lon0, lat1, px * passo)                                    # origem no canto superior esquerdo

LIMIARES = [100, 99, 98, 96, 94, 92, 90, 85, 80, 70, 60, 50, 40, 30, 20, 10, 5]   # do canal ao lago cheio
AREA_2015 = 1184.0     # km², ONS, tabela cota-área, cota de 02/12/2015

def area_km2(mask, lat1, passo):
    lat = lat1 - (np.arange(mask.shape[0]) + 0.5) * passo
    return float(((passo * 111.32) ** 2 * np.cos(np.radians(lat))[:, None] * mask).sum())

def contornos(mask, lon0, lat1, passo, min_px=6):
    """Máscara -> (Multi)Polygon em lon/lat, com ilhas como buracos."""
    import cv2
    cs, hier = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if hier is None: return Polygon()
    xy = lambda c: [(lon0 + (p[0][0] + 0.5) * passo, lat1 - (p[0][1] + 0.5) * passo) for p in c]
    polis = []
    for i, c in enumerate(cs):
        if hier[0][i][3] != -1 or len(c) < 3 or cv2.contourArea(c) < min_px: continue
        furos = []; j = hier[0][i][2]
        while j != -1:
            if len(cs[j]) >= 3 and cv2.contourArea(cs[j]) >= min_px: furos.append(xy(cs[j]))
            j = hier[0][j][0]
        polis.append(Polygon(xy(c), furos).buffer(0))
    return unary_union(polis).simplify(passo * 0.6)

def lagos_jrc(occ, geo, sob):
    """Contornos de Sobradinho por limiar de ocorrência (JRC), só perto do lago do OSM.
    O limiar de 2015 é o que dá a área do ONS para 02/12/2015 (simulação)."""
    import cv2
    lon0, lat1, passo = geo
    perto = np.zeros(occ.shape, np.uint8)
    for g in (sob.buffer(0.04).geoms if hasattr(sob.buffer(0.04), 'geoms') else [sob.buffer(0.04)]):
        pts = np.array([[(x - lon0) / passo, (lat1 - y) / passo] for x, y in g.exterior.coords], np.int32)
        cv2.fillPoly(perto, [pts], 1)
    occ = occ * perto
    por = {thr: contornos(occ >= thr, lon0, lat1, passo) for thr in LIMIARES}
    areas = {thr: area_km2(occ >= thr, lat1, passo) for thr in LIMIARES}
    lo, hi = 90.0, 100.0                                   # área cai quando o limiar sobe
    for _ in range(30):
        m = (lo + hi) / 2
        if area_km2(occ >= m, lat1, passo) > AREA_2015: lo = m
        else: hi = m
    thr15 = (lo + hi) / 2
    return por, areas, thr15, contornos(occ >= thr15, lon0, lat1, passo), area_km2(occ >= thr15, lat1, passo)

def serie_sar(arq):
    """Volume útil diário (%) da ANA: [(ano decimal, %)]."""
    out = []
    for l in open(arq, encoding='utf8', errors='replace').read().splitlines()[1:]:
        c = l.split(';')
        if len(c) < 11 or not c[8]: continue
        d, m, a = map(int, c[10].split('/'))
        out.append((a + (m - 1) / 12 + (d - 1) / 365, float(c[8].replace(',', '.')), c[10]))
    return out

def preparar():
    os.makedirs(CACHE, exist_ok=True)
    estados = ibge.estados()
    paises = json.load(open(os.path.join(BAIX, 'ne_50m_admin_0_countries.geojson'), encoding='utf8'))
    viz = unary_union([shape(f['geometry']) for f in paises['features']
                       if f['properties'].get('CONTINENT') == 'South America' and f['properties'].get('ADM0_A3') != 'BRA']).buffer(0)
    rios = json.load(open(os.path.join(BAIX, 'ne_10m_rivers_lake_centerlines.geojson'), encoding='utf8'))
    sf_ne = linemerge(unary_union([shape(f['geometry']) for f in rios['features'] if 'Francisco' in str(f['properties'].get('name'))]))
    mun = {r['codigo_ibge']: r for r in csv.DictReader(open(os.path.join(RAIZ, 'dados', 'municipios_2022.csv'), encoding='utf8'))}
    por_nome = {(r['nome'], r['codigo_ibge'][:2]): r for r in mun.values()}
    sedes = []
    for nome, uf, barr, ano, rio, firme in SEDES:
        r = por_nome[(nome, UF_COD[uf])]
        sedes.append(dict(nome=nome, uf=uf, barragem=barr, ano=ano, rio=rio, firme=firme, cod=r['codigo_ibge'],
                          lon=float(r['longitude']), lat=float(r['latitude']), pop=int(r['populacao_2022'])))
    sob = max(osm_lagos(os.path.join(CL, 'sobradinho_lago.json')), key=lambda g: g.area)
    coc = max(osm_lagos(os.path.join(CL, 'cocorobo_lago.json')), key=lambda g: g.area)
    sf_osm = osm_linhas(os.path.join(CL, 'sao_francisco.json')); vaza = osm_linhas(os.path.join(CL, 'vaza_barris.json'))
    antigas = {}
    for s in sedes:
        if s['nome'] in DIST_IBGE:
            p, err = sede_antiga((s['lon'], s['lat']), DIST_IBGE[s['nome']], sf_osm, sob)
            antigas[s['nome']] = p; print(f"  {s['nome']}: sede antiga aproximada {p[0]:.3f}, {p[1]:.3f} (erro {err:.1f} km)")
    zoom = {}
    for k in ('ita', 'petrolandia', 'igarata', 'jaguaribara', 'itacuruba'):
        gs = osm_lagos(os.path.join(CL, f'lago_{k}.json')); zoom[k] = max(gs, key=lambda g: g.area) if gs else None
    occ, geo_occ = gsw_janela(-43.5, -10.9, -40.5, -9.1)
    sar = serie_sar(os.path.join(BAIX, 'sar', 'sobradinho_sar_diario.csv'))
    lagos, areas, thr15, lago15, area15 = lagos_jrc(occ, geo_occ, sob)
    print(f'  JRC: cheio (>= 5%) {areas[5]:.0f} km²; 2015 = limiar {thr15:.1f}% -> {area15:.0f} km²')
    sp = shape(json.load(open(os.path.join(BAIX, 'municipios', '3550308.geojson'), encoding='utf8'))['features'][0]['geometry'])
    sob_cid = mun['2930774']; c = (float(sob_cid['longitude']), float(sob_cid['latitude']))
    from shapely.ops import nearest_points
    barragem = nearest_points(Point(c), sob)[1]
    d = dict(estados=estados, viz=viz, sf_ne=sf_ne, sf=sf_osm, vaza=vaza, sedes=sedes, sob=sob, coc=coc, antigas=antigas,
             zoom=zoom, lagos=lagos, areas=areas, lago15=lago15, area15=area15, sar=sar, sp=sp,
             barragem=(barragem.x, barragem.y), sobradinho_cidade=c,
             mun={c: (float(r['longitude']), float(r['latitude']), int(r['populacao_2022'])) for c, r in mun.items()})
    pickle.dump(d, open(os.path.join(CACHE, 'dados.pkl'), 'wb')); return d

if __name__ == '__main__':
    d = preparar()
    print('Sobradinho (OSM):', round(d['sob'].area * 111.32 ** 2 * math.cos(math.radians(-9.8)), 0), 'km² aprox.')
    print('Cocorobó (OSM):', round(d['coc'].area * 111.32 ** 2 * math.cos(math.radians(-9.9)), 1), 'km² aprox.')
    print('zoom:', {k: (None if v is None else round(v.area * 111.32 ** 2, 1)) for k, v in d['zoom'].items()})
    s = d['sar']; print('SAR:', s[0], s[-1], 'mínimo:', min(s, key=lambda r: r[1]))
    print('  2017:', min([r for r in s if 2017 <= r[0] < 2018], key=lambda r: r[1]), '| barragem:', d['barragem'])
