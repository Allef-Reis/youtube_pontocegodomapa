"""Baixa os mapas abertos usados nos vídeos para dados/baixados/."""
import os, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(AQUI, "baixados")
os.makedirs(DEST, exist_ok=True)
B = "https://raw.githubusercontent.com/"
URLS = [
    B + "codeforamerica/click_that_hood/master/public/data/brazil-states.geojson",
    B + "nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
    B + "nvkelso/natural-earth-vector/master/geojson/ne_50m_rivers_lake_centerlines.geojson",
]
for u in URLS:
    alvo = os.path.join(DEST, u.rsplit("/", 1)[1])
    if os.path.exists(alvo):
        print("já existe:", os.path.basename(alvo)); continue
    urllib.request.urlretrieve(u, alvo + ".tmp")
    os.replace(alvo + ".tmp", alvo)
    print("baixado:", os.path.basename(alvo))
