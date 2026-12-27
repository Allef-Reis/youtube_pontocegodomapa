"""Trilha do vídeo 03, gerada por código: python trilha.py saida.wav

Diferente das dos vídeos 01 e 02 de propósito: Ré dórico, 72 bpm, notas soltas de "piano"
(seno com harmônicos que decaem), um rumor de água (ruído filtrado) que fica abafado quando
a água cobre a cidade, gotas na seca de 2015 e o fecho em Fá maior.
Clima por capítulo (lido de cache/tempos.json). Semente fixa: 303. Tudo sintetizado aqui.
"""
import os, sys, json, wave
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
AQUI = os.path.dirname(os.path.abspath(__file__))
TP = json.load(open(os.path.join(AQUI, 'cache', 'tempos.json'), encoding='utf8'))
FINAL = 20.0; DUR = TP['duracao'] + FINAL - 4.0
sr = 48000; N = int((DUR + 1) * sr); rng = np.random.default_rng(303)
def b0(b): return min(f['inicio'] for f in TP['falas'] if f['bloco'] == b)
def fala(b, n): return next(f for f in TP['falas'] if f['bloco'] == b and f['n'] == n)
BPM = 72; BAT = 60 / BPM; COMP = 4 * BAT
def hz(semi): return 293.66 * 2 ** (semi / 12)          # D4 = 0
# Ré dórico: i - IV - i - VII; versões escura, aberta e maior (fecho)
DORICO = [[-12, 0, 3, 7], [-7, 0, 4, 9], [-12, 0, 3, 10], [-14, -2, 2, 5]]
ESCURO = [[-24, -12, 3, 7], [-22, -10, 1, 5], [-24, -12, 0, 3], [-26, -14, -2, 5]]
ABERTO = [[-12, 0, 7, 14], [-9, 3, 7, 10], [-7, 0, 5, 12], [-14, -2, 5, 9]]
MAIOR = [[-9, 3, 7, 12], [-14, -2, 2, 7], [-16, -4, 3, 7], [-11, 1, 5, 8]]
# (início, progressão, pad, piano, pulso)
SECOES = [(0, ESCURO, 0.9, 0.25, 0.0), (b0('mapa') - 1, DORICO, 0.8, 0.6, 0.0), (b0('sobradinho') - 1, DORICO, 0.9, 0.5, 0.35),
          (b0('seca') - 1, ABERTO, 0.6, 0.35, 0.0), (b0('canudos') - 1, ESCURO, 1.0, 0.4, 0.0), (b0('outras') - 1, ABERTO, 0.8, 0.6, 0.0),
          (b0('conta') - 1, DORICO, 0.8, 0.45, 0.45), (b0('fecho') - 1, MAIOR, 0.9, 0.55, 0.0)]
def secao(t):
    s = SECOES[0]
    for x in SECOES:
        if t >= x[0]: s = x
    return s
o = np.zeros((N, 2), np.float32)
def somar(t0, w):
    i0 = int(t0 * sr); i1 = min(N, i0 + len(w))
    if i1 > i0: o[i0:i1] += w[:i1 - i0]

# pad: um acorde por dois compassos, com batimento lento entre as duas vozes
k = 0; t0 = 0.0
while t0 < DUR:
    _, prog, pad, _, _ = secao(t0 + 1)
    d = 2 * COMP + 3.0; n = int(d * sr); u = np.arange(n) / sr
    env = np.clip(u / 2.4, 0, 1) * np.clip((d - u) / 2.6, 0, 1); env = env * env * (3 - 2 * env)
    w = np.zeros((n, 2), np.float32)
    for s in prog[k % 4]:
        f = hz(s - 12)
        for dt, pan in ((-0.22, 0.2), (0.22, 0.8)):
            x = (np.sin(2 * np.pi * (f + dt) * u) + 0.22 * np.sin(4 * np.pi * (f + dt) * u + 0.5)) * env
            w[:, 0] += x * (1 - pan) * 0.5; w[:, 1] += x * pan * 0.5
    somar(max(0, t0 - 1.5), w * 0.05 * pad)
    k += 1; t0 += 2 * COMP

# piano: notas soltas, mais na cabeça do tempo; e um pulso grave nos capítulos de obra e de conta
def nota(t, f, dur, g, queda=2.2, pan=0.5):
    n = int(dur * sr); u = np.arange(n) / sr
    x = (np.sin(2 * np.pi * f * u) + 0.4 * np.sin(4 * np.pi * f * u) * np.exp(-u * 5) + 0.15 * np.sin(6 * np.pi * f * u) * np.exp(-u * 9))
    x *= np.exp(-u * queda) * np.minimum(1, u / 0.003) * g
    somar(t, np.stack([x * (1 - pan), x * pan], 1).astype(np.float32))
t = 0.0; i = 0
while t < DUR - 3:
    _, prog, _, piano, pulso = secao(t)
    acorde = prog[(int(t // (2 * COMP))) % 4]
    p = (0.55 if i % 4 == 0 else 0.18) * piano
    if rng.random() < p:
        s = acorde[1 + rng.integers(0, 3)] + 12 * rng.integers(0, 2)
        nota(t, hz(s), 2.6, 0.05 * (0.7 + 0.3 * rng.random()), 1.6, 0.25 + 0.5 * rng.random())
    if pulso > 0 and i % 4 == 0:
        nota(t, hz(acorde[0] - 12), 0.9, 0.09 * pulso, 4.5, 0.5)
    t += BAT; i += 1

# rumor de água: ruído rosa filtrado; abafa (passa-baixa) quando a água cobre a cidade
tt = np.arange(N, dtype=np.float32) / sr
branco = rng.normal(size=(N, 2)).astype(np.float32)
claro = sosfilt(butter(2, [120, 2200], btype='band', fs=sr, output='sos'), branco, axis=0).astype(np.float32)
fundo = sosfilt(butter(2, 260, fs=sr, output='sos'), branco, axis=0).astype(np.float32) * 3.0
def rampa(a, b): return np.clip((tt - a) / max(0.1, b - a), 0, 1)
ab0 = fala('abertura', 0)
submerso = rampa(ab0['inicio'] + 0.5, ab0['fim'] + 0.5) * (1 - rampa(fala('abertura', 1)['inicio'], fala('abertura', 1)['inicio'] + 3))
enche = fala('sobradinho', 1); submerso = np.maximum(submerso, rampa(enche['inicio'], enche['inicio'] + 5) * (1 - rampa(enche['fim'], enche['fim'] + 4)))
coc = fala('canudos', 4); submerso = np.maximum(submerso, rampa(coc['inicio'] + 4, coc['fim']) * (1 - rampa(coc['fim'], coc['fim'] + 4)))
seco = rampa(b0('seca'), b0('seca') + 4) * (1 - rampa(b0('canudos') - 2, b0('canudos') + 1))
nivel = 0.006 * (1 - 0.8 * seco)
o += claro * (nivel * (1 - submerso))[:, None] + fundo * (nivel * 1.3 * submerso)[:, None]
# gotas na seca: senos curtos que descem de tom
t = b0('seca') + 1.0
while t < b0('canudos') - 2:
    f0 = 900 + 700 * rng.random(); d = 0.12; n = int(d * sr); u = np.arange(n) / sr
    x = np.sin(2 * np.pi * (f0 * u - 2600 * u * u)) * np.exp(-u * 38) * 0.035
    pan = rng.random(); somar(t, np.stack([x * (1 - pan), x * pan], 1).astype(np.float32))
    t += 0.9 + 2.2 * rng.random()

# reverberação longa (lago), fades e nível
L = int(3.2 * sr); ir = rng.normal(size=(L, 2)) * np.exp(-np.arange(L) / sr * 1.9)[:, None]
ir = sosfilt(butter(2, 3600, fs=sr, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
o = o * 0.72 + 0.38 * np.stack([fftconvolve(o[:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32)
o *= (np.clip(tt / 2.0, 0, 1) * np.clip((DUR - tt) / 4.0, 0, 1))[:, None]
o *= 0.35 / np.abs(o).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((o * 32767).astype('<i2').tobytes()); w.close()
print(sys.argv[1], f'{DUR:.1f} s')
