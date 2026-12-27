"""Baixa os dados abertos do vídeo 03 (as cidades que viraram lago) para dados/baixados/cidades-lagos/.

Fontes:
- Lagos de Sobradinho e Cocorobó, reservatórios das outras cidades, rio Vaza-Barris:
  OpenStreetMap, via Overpass API. © colaboradores do OpenStreetMap, licença ODbL.
- Água ao longo de 1984 a 2021 (ocorrência, % do tempo com água em cada pixel de 30 m):
  JRC Global Surface Water v1.4 (EC JRC/Google), "provided free of charge, without restriction of use".
  Pekel et al. (2016), Nature 540, 418-422.
- Volume útil diário de Sobradinho e Cocorobó: ANA, SAR (já em dados/baixados/sar/).
- Divisas, Censo 2022 e rios em escala continental: ferramentas/ibge.py, dados/municipios_2022.csv,
  Natural Earth 1:10m (dados/baixados/ne_10m_rivers_lake_centerlines.geojson).
"""
import os, time, urllib.request, urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(AQUI, 'baixados', 'cidades-lagos'); os.makedirs(DEST, exist_ok=True)
UA = {'User-Agent': 'pontocego-mapas/1.0'}

def baixar(url, alvo, dados=None):
    if os.path.exists(alvo): print('já existe:', os.path.basename(alvo)); return
    req = urllib.request.Request(url, data=dados, headers=UA)
    with urllib.request.urlopen(req, timeout=600) as r, open(alvo + '.tmp', 'wb') as f: f.write(r.read())
    os.replace(alvo + '.tmp', alvo); print('baixado:', os.path.basename(alvo))

def overpass(consulta, nome):
    if not os.path.exists(os.path.join(DEST, nome)): time.sleep(8)          # o Overpass recusa rajadas (HTTP 429)
    baixar('https://overpass-api.de/api/interpreter', os.path.join(DEST, nome),
           urllib.parse.urlencode({'data': consulta}).encode())

overpass('[out:json][timeout:300];relation(6090315);out geom;', 'sobradinho_lago.json')
overpass('[out:json][timeout:300];relation(9172324);out geom;', 'cocorobo_lago.json')
overpass('[out:json][timeout:300];relation["waterway"="river"]["name"~"Vaza"](-11.6,-40.6,-9.3,-37.0);out geom;', 'vaza_barris.json')
overpass('[out:json][timeout:300];relation["waterway"="river"]["name"~"Francisco"](-11.5,-43.6,-8.5,-37.8);out geom;', 'sao_francisco.json')
# reservatório em volta de cada cidade das cenas de zoom (o maior polígono da caixa é o lago)
ZOOM = {'ita': (-27.29, -52.32), 'petrolandia': (-8.98, -38.22), 'igarata': (-23.20, -46.16),
        'jaguaribara': (-5.66, -38.62), 'itacuruba': (-8.82, -38.69)}
for nome, (lat, lon) in ZOOM.items():
    s, w, n, e = lat - 0.35, lon - 0.35, lat + 0.35, lon + 0.35
    overpass(f'[out:json][timeout:300];(relation["natural"="water"]["water"="reservoir"]({s},{w},{n},{e});'
             f'way["natural"="water"]["water"="reservoir"]({s},{w},{n},{e}););out geom;', f'lago_{nome}.json')
# JRC GSW, ocorrência: blocos de 10°; Sobradinho fica entre 0-10 S e 10-20 S, de 50 a 40 W
for bloco in ('50W_0N', '50W_10S'):
    baixar(f'https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_{bloco}v1_4_2021.tif',
           os.path.join(DEST, f'gsw_occurrence_{bloco}.tif'))
