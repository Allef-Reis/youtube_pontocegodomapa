"""Capa (miniatura) do vídeo 03: saida/capa.png, 1280 x 720. Aprovada em 27/12/2026 (capa A).

O lago de Sobradinho visto de cima; as 4 sedes velhas em turquesa dentro d'água e setas douradas
até as sedes novas na margem. Texto: "MUDARAM DE LUGAR" (não repete o título).
"""
import os, sys
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import filme as F
import motor as M

_c = M.enquadrar(F.LAGO.union(F.caixa(*[F.NOVA[n] for n in F.QUATRO])), 0.04, 380, largura=1180)
cam = M.Cam(_c.lon, _c.lat + 120 / _c.zoom, _c.zoom)       # lago mais para baixo, texto em cima
q = M.Quadro(cam)
q.area(F.BRASIL, M.TERRA, 1.0)
for g in F.EST.values(): q.contorno(g, M.DIVISA, 2.0, 0.6)
q.linha(F.SF, M.AGUA, 3.0, 0.8)
q.area(F.LAGO, M.AGUA, 0.9)
for n in F.QUATRO:
    F.seta(q, F.ANT[n], F.NOVA[n], 1.0, M.LUZ, 1.0, 7.0, 0.18 if n != 'Pilão Arcado' else -0.18)
for n in F.QUATRO:
    q.ponto(*F.ANT[n], M.FOCO, 13, anel=30, alpha=1.0, largura=6)
    q.ponto(*F.NOVA[n], M.LUZ, 13, alpha=1.0)
fr = q.numpy()
g = np.clip(1 - np.arange(1920) / 1150, 0, 1)[None, :, None] * 0.6
fr = (fr * (1 - g)).astype(np.uint8)
M.put(fr, M.spr([M.L('MUDARAM', 'B', 150, M.BRANCO), M.L('DE LUGAR', 'B', 150, M.OURO)]), 60, 60)
out = cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA)
os.makedirs(os.path.join(AQUI, 'saida'), exist_ok=True)
p = os.path.join(AQUI, 'saida', 'capa.png'); cv2.imwrite(p, out)
cv2.imwrite(os.path.join(AQUI, 'cache', 'capa_celular.png'), cv2.resize(out, (246, 138), interpolation=cv2.INTER_AREA))
print(p, os.path.getsize(p) // 1024, 'KB')
