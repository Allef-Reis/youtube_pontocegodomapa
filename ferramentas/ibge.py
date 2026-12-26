"""Malha oficial dos estados do Brasil, do IBGE (API de malhas v3), para todos os mapas do canal.

    from ibge import estados
    E = estados()          # {'SP': shapely (Multi)Polygon, ...}, lon/lat

Baixa uma vez para dados/baixados/municipios/brasil_uf.geojson (qualidade intermediária, ~250 KB).
Fonte: https://servicodados.ibge.gov.br/api/docs/malhas?versao=3
"""
import os, json, urllib.request
from shapely.geometry import shape

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ = os.path.join(RAIZ, 'dados', 'baixados', 'municipios', 'brasil_uf.geojson')
URL = ('https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF'
       '&formato=application/vnd.geo%2Bjson&qualidade=intermediaria')
SIGLA = {'11': 'RO', '12': 'AC', '13': 'AM', '14': 'RR', '15': 'PA', '16': 'AP', '17': 'TO', '21': 'MA', '22': 'PI',
         '23': 'CE', '24': 'RN', '25': 'PB', '26': 'PE', '27': 'AL', '28': 'SE', '29': 'BA', '31': 'MG', '32': 'ES',
         '33': 'RJ', '35': 'SP', '41': 'PR', '42': 'SC', '43': 'RS', '50': 'MS', '51': 'MT', '52': 'GO', '53': 'DF'}

def baixar():
    if os.path.exists(ARQ): return ARQ
    os.makedirs(os.path.dirname(ARQ), exist_ok=True)
    req = urllib.request.Request(URL, headers={'User-Agent': 'ponto-cego-do-mapa/1.0'})
    open(ARQ + '.tmp', 'wb').write(urllib.request.urlopen(req, timeout=120).read())
    os.replace(ARQ + '.tmp', ARQ)
    return ARQ

def estados():
    d = json.load(open(baixar(), encoding='utf8'))
    return {SIGLA[f['properties']['codarea']]: shape(f['geometry']).buffer(0) for f in d['features']}

def aneis(g):
    """Anéis externos de um (Multi)Polygon, como listas de (lon, lat)."""
    ps = g.geoms if g.geom_type == 'MultiPolygon' else [g]
    return [list(p.exterior.coords) for p in ps]
