"""Capa (miniatura) do vídeo: saida/capa.png, 1280 x 720.

Antes e depois lado a lado: dois painéis do mesmo trecho do rio Paraná, de Guaíra a Itaipu:
à esquerda o rio com as quedas, à direita o lago. Texto: "SUMIU EM 14 DIAS".
"""
import os, sys
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import filme as F
import mapa as M
from mapa import Quadro, QUEDAS

cam = M.Cam(-54.36, -24.64, 560)
def quadro(frac):
    q = Quadro(cam); q.terra(relevo=0.8, vizinhos=0.8); q.divisas(alpha=0.4)
    q.rios(alpha=1.0, largura=1.4)
    if frac: q.lago(1, cor=(0.30, 0.62, 0.95))
    q.ponto(*QUEDAS, M.FOCO if frac == 0 else M.ALERTA, 10, anel=40, alpha=1.0, largura=5)
    return q.numpy()
a, b = quadro(0), quadro(1)
H, W = a.shape[:2]; m = W // 4
img = np.hstack([a[:, m:W - m], b[:, m:W - m]])
cv2.line(img, (W // 2, 0), (W // 2, H), (235, 235, 235), 6, cv2.LINE_AA)
g = np.clip(1 - (np.arange(H) / (H * 0.40)), 0, 1)[:, None, None] * 0.7
img = (img * (1 - g)).astype(np.uint8)
F.put(img, F.spr([F.L([('SUMIU EM ', F.BRANCO), ('14 DIAS', F.OURO)], 'B', 150)]), W / 2, 30, centro=True)
F.put(img, F.spr([F.L('1982', 'B', 70, F.TURQ)]), 60, 940)
x, y = cam.xy(*QUEDAS); F.put(img, F.spr([F.L('Sete Quedas', 'B', 46, F.TURQ)]), x - W // 4 - 350, y - 30)
F.put(img, F.spr([F.L('HOJE', 'B', 70, F.AZUL)]), W - 280, 940)
out = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA)
os.makedirs(os.path.join(AQUI, 'saida'), exist_ok=True)
p = os.path.join(AQUI, 'saida', 'capa.png'); cv2.imwrite(p, out)
cv2.imwrite(os.path.join(AQUI, 'cache', 'capa_mini.png'), cv2.resize(out, (246, 138), interpolation=cv2.INTER_AREA))
print(p, os.path.getsize(p) // 1024, 'KB')
