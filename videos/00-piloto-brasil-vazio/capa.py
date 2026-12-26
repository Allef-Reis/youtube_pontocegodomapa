"""Capa (1280 x 720) do vídeo "Por que quase metade do Brasil é tão vazia?". Salva em saida/capa.png.

Reaproveita o mapa de luzes da marca (canal/marca.py): cada ponto é um município do Censo 2022.
O Norte ganha contorno turquesa (cor de região em foco); o canto inferior direito fica livre
porque o YouTube põe a duração do vídeo ali.
"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', 'canal'))
import marca as m

NORTE = {'AC', 'AM', 'RR', 'PA', 'AP', 'RO', 'TO'}
W, H = 1280, 720

def contorno_norte(img, P, larg=5):
    estados = json.load(open(m.CONTORNO, encoding='utf8'))['features']
    masc = Image.new('L', img.size, 0); d = ImageDraw.Draw(masc)
    for f in estados:
        if f['properties']['sigla'] in NORTE:
            for anel in f['geometry']['coordinates']:
                d.polygon([P(lon, lat) for lon, lat in anel[0]], fill=255)
    # a borda da união dos estados: dilata e subtrai, para não desenhar as divisas internas
    from PIL import ImageChops
    borda = ImageChops.subtract(masc.filter(ImageFilter.MaxFilter(2 * larg + 1)), masc)
    brilho = borda.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.8))
    img.paste(Image.new('RGB', img.size, m.FOCO), (0, 0), brilho)
    img.paste(Image.new('RGB', img.size, m.FOCO), (0, 0), borda)

def capa():
    img = Image.new('RGB', (W, H), m.FUNDO)
    m.grade(img, 64, (14, 26, 44))
    luzes, P = m.mapa(W, H, 640, 455, 362, escala=0.85)
    m.terra(img, P, divisas=False, litoral=3)
    contorno_norte(img, P)
    img.paste(luzes, (0, 0), luzes)
    d = ImageDraw.Draw(img)
    x0 = 1235  # alinhado à direita
    f = m.fonte('ArchivoBlack-Regular.ttf', 108)
    d.text((x0, 220), 'METADE', font=f, fill=m.TEXTO, anchor='rs', stroke_width=6, stroke_fill=m.FUNDO)
    d.text((x0, 340), 'VAZIA?', font=f, fill=m.LUZ, anchor='rs', stroke_width=6, stroke_fill=m.FUNDO)
    os.makedirs(os.path.join(AQUI, 'saida'), exist_ok=True)
    caminho = os.path.join(AQUI, 'saida', 'capa.png')
    img.save(caminho, optimize=True)
    print(caminho, os.path.getsize(caminho) // 1024, 'KB')

if __name__ == '__main__':
    capa()
