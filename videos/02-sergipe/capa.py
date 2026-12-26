"""Capa (miniatura) do vídeo 02: saida/capa.png, 1280 x 720.

O mapa do Brasil apagado, com toda a luz dos 5.570 municípios espremida em Sergipe. Texto: "CABE?".
"""
import os, sys
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import filme as F
import motor as M

cam = M.enquadrar(F.BRASIL, 0.05, 330)
q = M.Quadro(cam)
q.area(F.VIZ, M.TERRA, 0.35); q.area(F.BRASIL, M.TERRA, 0.75)
for g in F.EST.values(): q.contorno(g, M.DIVISA, 1.4, 0.6)
q.contorno(F.SE, M.FOCO, 3.0, 0.9)
fr = q.numpy()
xy = np.c_[960 + (F.ALVO[:, 0] - cam.lon) * M.COS * cam.zoom, 540 - (F.ALVO[:, 1] - cam.lat) * cam.zoom]
fr = M.luzes(fr, xy, F.PESO, M.LARANJA, raio=2.6, brilho=0.75, halo=30)
# um rastro fraco das luzes saindo do resto do país
fr = M.luzes(fr, np.c_[960 + (F.PTS[:, 0] - cam.lon) * M.COS * cam.zoom, 540 - (F.PTS[:, 1] - cam.lat) * cam.zoom],
             F.PESO * 0.25, M.OURO, raio=1.4, brilho=0.6, halo=4)
g = np.clip(1 - np.arange(1920) / 1100, 0, 1)[None, :, None] * 0.55
fr = (fr * (1 - g)).astype(np.uint8)
M.put(fr, M.spr([M.L('CABE?', 'B', 270, M.LARANJA)]), 70, 380)
x, y = cam.xy(F.SE.centroid.x, F.SE.centroid.y)
M.put(fr, M.spr([M.L('Sergipe', 'B', 54, M.TURQ)]), x - 40, y + 70, direita=True)
out = cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA)
os.makedirs(os.path.join(AQUI, 'saida'), exist_ok=True)
p = os.path.join(AQUI, 'saida', 'capa.png'); cv2.imwrite(p, out)
print(p, os.path.getsize(p) // 1024, 'KB')
