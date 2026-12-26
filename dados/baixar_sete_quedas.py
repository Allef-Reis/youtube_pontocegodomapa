"""Baixa os dados abertos do vídeo das Sete Quedas para dados/baixados/sete-quedas/.

Fontes:
- Relevo: Copernicus DEM GLO-90 (ESA), ladrilhos públicos na AWS.
  © DLR e Airbus, distribuído pela ESA sob licença Copernicus (uso livre, com crédito).
- Lago de Itaipu, rio Paraná e afluentes da região, Ilha Grande, cidades:
  OpenStreetMap, via Overpass API. © colaboradores do OpenStreetMap, licença ODbL.
- Rios da bacia do Paraná em escala continental: Natural Earth 1:10m (domínio público).
"""
import os, urllib.request, urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(AQUI, 'baixados', 'sete-quedas'); os.makedirs(DEST, exist_ok=True)
UA = {'User-Agent': 'pontocego-mapas/1.0'}

def baixar(url, alvo, dados=None):
    if os.path.exists(alvo): print('já existe:', os.path.basename(alvo)); return
    req = urllib.request.Request(url, data=dados, headers=UA)
    with urllib.request.urlopen(req, timeout=400) as r, open(alvo + '.tmp', 'wb') as f: f.write(r.read())
    os.replace(alvo + '.tmp', alvo); print('baixado:', os.path.basename(alvo))

def overpass(consulta, nome):
    baixar('https://overpass-api.de/api/interpreter', os.path.join(DEST, nome),
           urllib.parse.urlencode({'data': consulta}).encode())

# relevo: latitudes 22 a 27 S, longitudes 51 a 56 W
for lat in range(23, 28):
    for lon in range(52, 57):
        n = f'Copernicus_DSM_COG_30_S{lat}_00_W{lon:03d}_00_DEM'
        baixar(f'https://copernicus-dem-90m.s3.amazonaws.com/{n}/{n}.tif', os.path.join(DEST, n + '.tif'))

overpass('[out:json][timeout:240];relation(102679);out geom;', 'itaipu_lago.json')
overpass('[out:json][timeout:240];(relation["waterway"="river"]["name"~"Paran"](-26.2,-55.2,-22.5,-52.5);'
         'relation["waterway"="river"]["name"~"Piquiri|Iguaçu|Iguazu|Ivaí|Paranapanema|Tietê|Ivinhema|Amambai|Iguatemi"]'
         '(-26.5,-56,-22,-50););out geom(-27,-56.5,-21.5,-50);', 'rios.json')
overpass('[out:json][timeout:240];(relation["natural"="water"]["water"="river"](-24.4,-54.5,-22.8,-53.3);'
         'way["natural"="water"]["water"="river"](-24.4,-54.5,-22.8,-53.3);'
         'relation["place"="island"]["name"~"Grande"](-24.4,-54.5,-22.8,-53.3);'
         'way["place"="island"]["name"~"Grande"](-24.4,-54.5,-22.8,-53.3);'
         'node["place"~"city|town"](-26,-55.2,-23,-53););out geom;', 'guaira_agua.json')

baixar('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_rivers_lake_centerlines.geojson',
       os.path.join(AQUI, 'baixados', 'ne_10m_rivers_lake_centerlines.geojson'))
