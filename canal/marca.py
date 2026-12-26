"""Gera o banner e a foto do canal em canal/saida/.

O mapa usa as sedes dos 5.570 municípios do Censo 2022 (dados/municipios_2022.csv).
Cada ponto é uma cidade; o brilho cresce com a população.
"""
import os, csv, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, '..')
SAIDA = os.path.join(AQUI, 'saida'); os.makedirs(SAIDA, exist_ok=True)
FONTE = os.path.join(RAIZ, 'fontes')

FUNDO = (7, 14, 26)        # #070E1A
TERRA = (22, 40, 63)       # #16283F
LUZ = (255, 206, 122)      # #FFCE7A
FOCO = (112, 220, 205)     # #70DCCD
TEXTO = (240, 244, 250)    # #F0F4FA
LITORAL = (110, 190, 255)  # #6EBEFF
DIVISA = (32, 56, 86)      # Terra um pouco mais clara, só para as divisas

CONTORNO = os.path.join(RAIZ, 'dados', 'baixados', 'brazil-states.geojson')

def fonte(nome, t): return ImageFont.truetype(os.path.join(FONTE, nome), t)

cidades = []
for r in csv.DictReader(open(os.path.join(RAIZ, 'dados', 'municipios_2022.csv'), encoding='utf8')):
    cidades.append((float(r['longitude']), float(r['latitude']), int(r['populacao_2022'])))
COS = math.cos(math.radians(-15))
xs = [c[0] * COS for c in cidades]; ys = [c[1] for c in cidades]
MINX, MAXX, MINY, MAXY = min(xs), max(xs), min(ys), max(ys)

def mapa(W, H, altura, cx, cy, escala=1.0):
    """Desenha o mapa de luzes numa camada RGBA de W x H, com o Brasil de `altura` px centrado em (cx, cy)."""
    k = altura / (MAXY - MINY)
    def P(lon, lat):
        return cx + (lon * COS - (MINX + MAXX) / 2) * k, cy - (lat - (MINY + MAXY) / 2) * k
    pontos = Image.new('L', (W, H), 0); d = ImageDraw.Draw(pontos)
    for lon, lat, pop in cidades:
        x, y = P(lon, lat)
        r = min(5.5, 0.45 + 0.0028 * math.sqrt(pop)) * escala * altura / 330
        a = int(min(255, 20 + 38 * math.log10(pop)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=a)
    brilho = pontos.filter(ImageFilter.GaussianBlur(4 * altura / 330))
    camada = Image.new('RGBA', (W, H), LUZ + (0,))
    alpha = Image.eval(Image.merge('L', [pontos]), lambda v: v)
    from PIL import ImageChops
    alpha = ImageChops.add(alpha, brilho.point(lambda v: min(255, int(v * 1.3))))
    camada.putalpha(alpha)
    return camada, P

def terra(img, P, divisas=True, litoral=2):
    """Pinta o Brasil com a cor Terra (contorno: click_that_hood, baixado por dados/baixar_dados.py)."""
    import json
    if not os.path.exists(CONTORNO):
        raise SystemExit('Falta o contorno: rode python dados/baixar_dados.py')
    estados = json.load(open(CONTORNO, encoding='utf8'))['features']
    aneis = [[P(lon, lat) for lon, lat in anel[0]]
             for f in estados for anel in f['geometry']['coordinates']]
    W, H = img.size
    mascara = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(mascara)
    for a in aneis: dm.polygon(a, fill=255)
    # litoral: borda da máscara, suave, na cor dos rios e do litoral
    borda = ImageChops.subtract(mascara.filter(ImageFilter.MaxFilter(2 * litoral + 1)), mascara)
    borda = borda.filter(ImageFilter.GaussianBlur(litoral / 2)).point(lambda v: int(v * 0.45))
    img.paste(Image.new('RGB', (W, H), TERRA), (0, 0), mascara)
    if divisas:
        d = ImageDraw.Draw(img)
        for a in aneis: d.line(a + [a[0]], fill=DIVISA, width=1)
    img.paste(Image.new('RGB', (W, H), LITORAL), (0, 0), borda)

def grade(img, passo, cor, larg=1):
    d = ImageDraw.Draw(img)
    for x in range(0, img.width, passo): d.line([(x, 0), (x, img.height)], fill=cor, width=larg)
    for y in range(0, img.height, passo): d.line([(0, y), (img.width, y)], fill=cor, width=larg)

def banner():
    W, H = 2048, 1152
    img = Image.new('RGB', (W, H), FUNDO)
    g = Image.new('RGB', (W, H), FUNDO); grade(g, 64, (14, 26, 44)); img = g
    # área segura: 1235 x 338 no centro
    sx0, sy0 = (W - 1235) // 2, (H - 338) // 2
    luzes, P = mapa(W, H, 310, sx0 + 1235 - 170, H / 2)  # 310 px: a terra cabe na área segura
    terra(img, P)
    img.paste(luzes, (0, 0), luzes)
    d = ImageDraw.Draw(img)
    # o "ponto cego": anel no meio do vazio amazônico
    x, y = P(-66.5, -6.0); r = 30
    d.ellipse([x - r, y - r, x + r, y + r], outline=FOCO, width=4)
    d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=FOCO)
    tx = sx0 + 20
    d.text((tx, H / 2 - 62), 'PONTO CEGO', font=fonte('ArchivoBlack-Regular.ttf', 92), fill=TEXTO, anchor='ls')
    d.text((tx, H / 2 + 40), 'DO MAPA', font=fonte('ArchivoBlack-Regular.ttf', 92), fill=LUZ, anchor='ls')
    d.text((tx + 4, H / 2 + 104), 'O que todo mundo vê e quase ninguém repara.',
           font=fonte('Inter-Medium.otf', 36), fill=(170, 186, 208), anchor='ls')
    img.save(os.path.join(SAIDA, 'banner.png'), optimize=True)

def foto():
    S = 800
    img = Image.new('RGB', (S, S), FUNDO)
    grade(img, 80, (14, 26, 44), 2)
    luzes, P = mapa(S, S, 560, S / 2 + 10, S / 2, escala=0.9)
    terra(img, P, divisas=False, litoral=3)
    img.paste(luzes, (0, 0), luzes)
    d = ImageDraw.Draw(img)
    x, y = P(-66.5, -6.0); r = 62
    d.ellipse([x - r, y - r, x + r, y + r], outline=FOCO, width=12)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=FOCO)
    img.save(os.path.join(SAIDA, 'foto.png'), optimize=True)

if __name__ == '__main__':
    banner(); foto()
    print('ok:', os.listdir(SAIDA))
