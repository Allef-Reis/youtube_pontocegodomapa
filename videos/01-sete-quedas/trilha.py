"""Trilha ambiente sintetizada para o filme inteiro: python trilha.py saida.wav

Acordes longos (pad) com reverberação, notas soltas espaçadas e um grave de rio.
O clima muda por capítulo, lendo os tempos de cache/tempos.json:
abertura e quedas em menor aberto; barreira e fronteira mais tensos;
últimos dias e Avá-Guarani mais escuros e rarefeitos; fecho volta ao tema inicial.
Tudo é gerado aqui: não há música de terceiros.
"""
import os, sys, json, wave
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
AQUI = os.path.dirname(os.path.abspath(__file__))
TP = json.load(open(os.path.join(AQUI, 'cache', 'tempos.json'), encoding='utf8'))
FINAL = 20.0
DUR = TP['duracao'] + FINAL - 4.0
sr = 48000; N = int((DUR + 1) * sr); rng = np.random.default_rng(7)
def b0(b): return min(f['inicio'] for f in TP['falas'] if f['bloco'] == b)

A = 220.0
def nota(semi): return A * 2 ** (semi / 12)
# progressões em semitons a partir de lá (A3)
CLARO = [[-12, -5, 0, 3, 7], [-16, -9, -4, 0, 3], [-19, -12, -7, -3, 0], [-14, -7, -2, 2, 5]]   # Am, F, D, G (aberto)
TENSO = [[-12, -5, 0, 3, 6], [-11, -4, 1, 4, 8], [-16, -9, -4, 0, 3], [-13, -6, -1, 3, 6]]
ESCURO = [[-24, -12, -5, 0, 3], [-20, -8, -1, 3, 7], [-24, -12, -5, -2, 3], [-19, -7, 0, 3, 5]]
SECOES = [(0, CLARO, 1.0, 1.0), (b0('barreira') - 1.5, TENSO, 0.9, 0.7), (b0('ultimos_dias') - 1.5, CLARO, 0.9, 0.8),
          (b0('ultimos_dias') + 40, ESCURO, 1.0, 0.35), (b0('o_que_ficou') - 1.5, CLARO, 0.8, 0.6),
          (b0('ava_guarani') - 1.5, ESCURO, 0.75, 0.3), (b0('fecho') - 1.5, CLARO, 1.0, 1.0)]
def secao(t):
    s = SECOES[0]
    for x in SECOES:
        if t >= x[0]: s = x
    return s

o = np.zeros((N, 2), np.float32)
PER = 8.0
def somar(i0, w):
    i1 = min(N, i0 + len(w)); o[i0:i1] += w[:i1 - i0]

# pad: um acorde a cada 8 s, com sobreposição suave
k = 0; t0 = 0.0
while t0 < DUR:
    _, prog, ganho, _ = secao(t0 + 2)
    dur = PER + 3.5; n = int(dur * sr); u = np.arange(n) / sr
    env = np.clip(u / 3, 0, 1) * np.clip((dur - u) / 3, 0, 1); env = env * env * (3 - 2 * env)
    w = np.zeros((n, 2), np.float32)
    for j, s in enumerate(prog[k % 4]):
        f = nota(s)
        for d, pan in ((-0.25, 0.3), (0.25, 0.7)):
            x = sum(np.sin(2 * np.pi * (f + d) * h * u + rng.random() * 6) / h ** 2.2 for h in (1, 2, 3))
            x *= env * (0.8 if j == 0 else 0.5)
            w[:, 0] += x * (1 - pan); w[:, 1] += x * pan
    somar(int(max(0, t0 - 1.5) * sr), w * 0.05 * ganho)
    k += 1; t0 += PER

# notas soltas: frase curta a cada acorde, mais rara nas seções escuras
def pluck(a, f, g):
    n = int(2.8 * sr); u = np.arange(n) / sr
    x = (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(4 * np.pi * f * u)) * np.exp(-u * 2.4) * np.minimum(1, u / 0.008) * g
    somar(int(a * sr), np.stack([x * 0.55, x * 0.45], 1).astype(np.float32) * 0.5)
k = 0; t0 = 1.6
while t0 < DUR - 4:
    _, prog, _, dens = secao(t0)
    if rng.random() < dens:
        alto = sorted(prog[k % 4])[-2:]
        pluck(t0, nota(alto[0] + 12), 0.12)
        if rng.random() < dens * 0.7: pluck(t0 + 0.32, nota(alto[1] + 12), 0.10)
    k += 1; t0 += PER * (1 if dens > 0.5 else 2) / 2 * 2

# grave de rio: ruído rosa filtrado, mais presente onde a água ainda corre
ruido = rng.normal(size=(N, 2)).astype(np.float32)
rio = sosfilt(butter(2, [60, 420], btype='band', fs=sr, output='sos'), ruido, axis=0).astype(np.float32)
t = np.arange(N, dtype=np.float32) / sr
fim_quedas = b0('ultimos_dias') + 75       # o rio "some" junto com as quedas
pres = np.clip((fim_quedas - t) / 20, 0, 1) * 0.6 + 0.15
o += rio * pres[:, None] * 0.012

# reverberação
L = int(3.2 * sr); ir = rng.normal(size=(L, 2)) * np.exp(-np.arange(L) / sr * 1.9)[:, None]
ir = sosfilt(butter(2, 3200, fs=sr, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
o = o * 0.72 + 0.42 * np.stack([fftconvolve(o[:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32)
o *= (np.clip(t / 2.0, 0, 1) * np.clip((DUR - t) / 4.0, 0, 1))[:, None]
o *= 0.35 / np.abs(o).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((o * 32767).astype('<i2').tobytes()); w.close()
print(sys.argv[1], f'{DUR:.1f} s')
