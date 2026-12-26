"""Baixa os contornos oficiais de municípios usados no vídeo 02 (malha do IBGE, API de malhas v3).

  python dados/baixar_sergipe.py

Salva em dados/baixados/municipios/<código>.geojson. Fonte: IBGE, Malha Municipal
(https://servicodados.ibge.gov.br/api/docs/malhas?versao=3).
"""
import os, time, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(AQUI, 'baixados', 'municipios'); os.makedirs(DEST, exist_ok=True)
CODIGOS = {
    2800308: 'Aracaju', 3550308: 'São Paulo', 3552809: 'Taboão da Serra', 3513801: 'Diadema',
    3305109: 'São João de Meriti', 3534401: 'Osasco', 3510609: 'Carapicuíba', 3548807: 'São Caetano do Sul',
    2609600: 'Olinda', 2304400: 'Fortaleza', 3304557: 'Rio de Janeiro', 3303203: 'Nilópolis',
}
URL = 'https://servicodados.ibge.gov.br/api/v3/malhas/municipios/{}?formato=application/vnd.geo%2Bjson&qualidade=maxima'
for cod, nome in CODIGOS.items():
    alvo = os.path.join(DEST, f'{cod}.geojson')
    if os.path.exists(alvo): continue
    req = urllib.request.Request(URL.format(cod), headers={'User-Agent': 'ponto-cego-do-mapa/1.0'})
    open(alvo + '.tmp', 'wb').write(urllib.request.urlopen(req, timeout=60).read())
    os.replace(alvo + '.tmp', alvo); print('baixado:', nome); time.sleep(0.3)
# estados (malha oficial do IBGE, para Sergipe com contorno fiel)
for uf in ('SE', 'AM', 'RR'):
    alvo = os.path.join(DEST, f'uf_{uf}.geojson')
    if os.path.exists(alvo): continue
    u = f'https://servicodados.ibge.gov.br/api/v3/malhas/estados/{uf}?formato=application/vnd.geo%2Bjson&qualidade=maxima'
    req = urllib.request.Request(u, headers={'User-Agent': 'ponto-cego-do-mapa/1.0'})
    open(alvo + '.tmp', 'wb').write(urllib.request.urlopen(req, timeout=60).read())
    os.replace(alvo + '.tmp', alvo); print('baixado: estado', uf); time.sleep(0.3)
# Brasil inteiro dividido por estado (malha oficial do IBGE, qualidade intermediária)
alvo = os.path.join(DEST, 'brasil_uf.geojson')
if not os.path.exists(alvo):
    u = 'https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF&formato=application/vnd.geo%2Bjson&qualidade=intermediaria'
    req = urllib.request.Request(u, headers={'User-Agent': 'ponto-cego-do-mapa/1.0'})
    open(alvo + '.tmp', 'wb').write(urllib.request.urlopen(req, timeout=120).read())
    os.replace(alvo + '.tmp', alvo); print('baixado: Brasil por estado')
print('ok')
