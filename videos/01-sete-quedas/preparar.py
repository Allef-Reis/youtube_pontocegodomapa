"""Prepara as camadas de mapa do vídeo das Sete Quedas em cache/.

Precisa de dados/baixados/sete-quedas/ (relevo Copernicus GLO-90 e recortes do OpenStreetMap):
rode antes `python dados/baixar_dados.py` e `python dados/baixar_sete_quedas.py`.

Saídas:
  cache/relevo.npz  sombreamento do relevo (uint8) e altitude (float16), grade de 1/1200 grau
  cache/vetores.pkl lago de Itaipu, rios, Ilha Grande, países, estados e cidades (lon/lat)
"""
import os, sys, json, glob, pickle
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'ferramentas'))
import ibge
import numpy as np
import tifffile
from shapely.geometry import Polygon, MultiPolygon, LineString, shape, box
from shapely.ops import unary_union, linemerge, polygonize

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..', '..')
D = os.path.join(RAIZ, 'dados', 'baixados'); SQ = os.path.join(D, 'sete-quedas')
CACHE = os.path.join(AQUI, 'cache'); os.makedirs(CACHE, exist_ok=True)

# ---------- relevo ----------
LAT0, LAT1, LON0, LON1 = -27, -22, -56, -51   # cobertura dos ladrilhos baixados
N = 1200
def relevo():
    alt = np.zeros(((LAT1 - LAT0) * N, (LON1 - LON0) * N), np.float32)
    for f in glob.glob(os.path.join(SQ, 'Copernicus_DSM_COG_30_S*_W*_DEM.tif')):
        b = os.path.basename(f).split('_')
        lat_n = -int(b[4][1:]) + 1; lon_w = -int(b[6][1:])   # S25 -> -24 no topo; W055 -> -55
        if not (LAT0 < lat_n <= LAT1 and LON0 <= lon_w < LON1): continue
        a = tifffile.imread(f).astype(np.float32)
        r = (LAT1 - lat_n) * N; c = (lon_w - LON0) * N
        alt[r:r + N, c:c + N] = a[:N, :N]
    # sombreamento: luz do noroeste, exagero vertical para um relevo suave ficar legível
    dy = 111320 / N; dx = dy * np.cos(np.radians(-24))
    gy, gx = np.gradient(alt * 3.0, dy, dx)
    inc = np.radians(40); az = np.radians(315)
    sl = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
    hs = np.sin(inc) * np.cos(sl) + np.cos(inc) * np.sin(sl) * np.cos(az - asp)
    hs = (np.clip(hs, 0, 1) * 255).astype(np.uint8)
    np.savez_compressed(os.path.join(CACHE, 'relevo.npz'), sombra=hs, alt=alt.astype(np.float16),
                        limites=np.array([LAT0, LAT1, LON0, LON1, N]))
    print('relevo', hs.shape, 'alt', alt.min(), alt.max())

# ---------- vetores do OSM ----------
def osm_multipoligono(el):
    """Monta um (Multi)Polygon a partir de uma relação do Overpass com 'out geom'."""
    ext, inn = [], []
    for m in el['members']:
        pts = [(p['lon'], p['lat']) for p in (m.get('geometry') or []) if p]
        if len(pts) < 2: continue
        ls = LineString(pts)
        (ext if m.get('role') != 'inner' else inn).append(ls)
    E = list(polygonize(unary_union(ext))) if ext else []
    I = list(polygonize(unary_union(inn))) if inn else []
    g = unary_union(E)
    if I: g = g.difference(unary_union(I))
    return g

def osm_linhas(el):
    """Une os trechos de um rio. O recorte do Overpass deixa pontos nulos fora da caixa: viram cortes."""
    ls = []
    for m in el.get('members', []):
        if m.get('type') != 'way': continue
        trecho = []
        for p in m.get('geometry') or []:
            if p: trecho.append((p['lon'], p['lat']))
            else:
                if len(trecho) > 1: ls.append(LineString(trecho))
                trecho = []
        if len(trecho) > 1: ls.append(LineString(trecho))
    u = unary_union(ls)
    return linemerge(u) if u.geom_type == 'MultiLineString' else u

def vetores():
    V = {}
    lago = json.load(open(os.path.join(SQ, 'itaipu_lago.json'), encoding='utf8'))['elements'][0]
    V['lago'] = osm_multipoligono(lago).buffer(0)
    rios = json.load(open(os.path.join(SQ, 'rios.json'), encoding='utf8'))['elements']
    V['rios'] = {e['tags']['name']: osm_linhas(e) for e in rios}
    ga = json.load(open(os.path.join(SQ, 'guaira_agua.json'), encoding='utf8'))['elements']
    agua = []
    for e in ga:
        t = e.get('tags', {})
        if t.get('natural') == 'water':
            if e['type'] == 'way' and len(e.get('geometry', [])) > 3:
                agua.append(Polygon([(p['lon'], p['lat']) for p in e['geometry']]).buffer(0))
            elif e['type'] == 'relation':
                agua.append(osm_multipoligono(e).buffer(0))
        if t.get('place') == 'island' and e['type'] == 'relation': V['ilha_grande'] = osm_multipoligono(e).buffer(0)
    V['agua_rio'] = unary_union([a for a in agua if not a.is_empty])
    V['cidades'] = {e['tags']['name']: (e['lon'], e['lat'], e['tags'].get('place'))
                    for e in ga if e['type'] == 'node' and 'name' in e.get('tags', {})}
    paises = json.load(open(os.path.join(D, 'ne_50m_admin_0_countries.geojson'), encoding='utf8'))['features']
    V['paises'] = {f['properties']['ADM0_A3']: shape(f['geometry']).buffer(0) for f in paises
                   if f['properties']['CONTINENT'] == 'South America' or f['properties']['ADM0_A3'] == 'FRA'}
    V['estados'] = ibge.estados()          # malha oficial do IBGE
    # rios da bacia em escala continental (Natural Earth 1:10m)
    ne = json.load(open(os.path.join(D, 'ne_10m_rivers_lake_centerlines.geojson'), encoding='utf8'))['features']
    BACIA = {'Paraná', 'Grande', 'Paranaíba', 'Tietê', 'Paranapanema', 'Ivaí', 'Ivinheima', 'Pardo', 'Verde'}
    V['bacia'] = {}
    for f in ne:
        nome = f['properties'].get('name')
        if nome not in BACIA: continue
        g = shape(f['geometry'])
        if g.intersects(box(-60, -30, -44, -15)):
            V['bacia'][nome] = unary_union([V['bacia'][nome], g]) if nome in V['bacia'] else g
    pickle.dump(V, open(os.path.join(CACHE, 'vetores.pkl'), 'wb'))
    print('bacia:', sorted(V['bacia']))
    print('lago km² ~', round(V['lago'].area * 111.32 ** 2 * np.cos(np.radians(-24.9)), 0),
          '| rios', list(V['rios']), '| água do rio', V['agua_rio'].geom_type,
          '| ilha', 'ilha_grande' in V)

# ---------- enchimento do lago ----------
QUEDAS = (-54.2833, -24.0675)   # coordenada da World Waterfall Database
BARRAGEM = (-54.588, -25.408)   # aproximada, eixo da barragem de Itaipu
def enchimento(V=None):
    """Raster com a ordem em que cada ponto do lago é coberto (0 = primeiro, 1 = último).

    É um esquema visual, não uma simulação hidráulica: a água avança da barragem para
    montante e, em cada trecho, se espalha a partir do leito do rio para as margens.
    """
    import cv2
    V = V or pickle.load(open(os.path.join(CACHE, 'vetores.pkl'), 'rb'))
    lago = V['lago']; x0, y0, x1, y1 = lago.bounds; n = 1200
    Wd, Hd = int((x1 - x0) * n) + 2, int((y1 - y0) * n) + 2
    def px(c): return [((x - x0) * n, (y1 - y) * n) for x, y in c]
    msk = np.zeros((Hd, Wd), np.uint8)
    for p in getattr(lago, 'geoms', [lago]):
        cv2.fillPoly(msk, [np.int32(px(p.exterior.coords))], 255)
        for i in p.interiors: cv2.fillPoly(msk, [np.int32(px(i.coords))], 0)
    leito = np.full((Hd, Wd), 255, np.uint8)
    rio = V['rios']['Rio Paraná'].intersection(lago.buffer(0.02))
    for l in getattr(rio, 'geoms', [rio]):
        if l.geom_type == 'LineString': cv2.polylines(leito, [np.int32(px(l.coords))], False, 0, 3)
    dist = cv2.distanceTransform(leito, cv2.DIST_L2, 5) / n * 111.0   # km até o leito
    lat = y1 - (np.arange(Hd) + 0.5) / n
    avanco = ((lat - BARRAGEM[1]) / (QUEDAS[1] - BARRAGEM[1])).clip(0, 1)[:, None]
    ordem = 0.62 * avanco + 0.38 * np.clip(dist / 12, 0, 1)
    ordem = np.where(msk > 0, ordem, 2.0)
    q = ordem[msk > 0]; ordem = np.where(msk > 0, (ordem - q.min()) / (q.max() - q.min()), 2.0)
    np.savez_compressed(os.path.join(CACHE, 'enchimento.npz'), ordem=(ordem * 1000).astype(np.uint16),
                        limites=np.array([x0, y1, n]))
    print('enchimento', ordem.shape)

if __name__ == '__main__':
    import sys
    if 'vetores' not in sys.argv and 'enchimento' not in sys.argv: relevo()
    if 'enchimento' not in sys.argv: vetores()
    enchimento()
