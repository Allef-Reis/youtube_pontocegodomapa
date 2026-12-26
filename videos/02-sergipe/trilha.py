"""Trilha do vídeo 02, gerada por código: python trilha.py saida.wav

Diferente da do vídeo 01 de propósito: tom maior, pulso de cidade (96 bpm) e arpejo leve.
Clima por capítulo (lido de cache/tempos.json): abertura em suspense, manhã animada,
revelação (18h) crescendo, noite calma e fecho caloroso. Semente fixa: 202.
Tudo é sintetizado aqui; não há música de terceiros.
"""
import os, sys, json, wave
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
AQUI = os.path.dirname(os.path.abspath(__file__))
TP = json.load(open(os.path.join(AQUI, 'cache', 'tempos.json'), encoding='utf8'))
FINAL = 20.0; DUR = TP['duracao'] + FINAL - 4.0
sr = 48000; N = int((DUR + 1) * sr); rng = np.random.default_rng(202)
def b0(b): return min(f['inicio'] for f in TP['falas'] if f['bloco'] == b)
BPM = 96; BAT = 60 / BPM; COMP = 4 * BAT
def hz(semi): return 261.63 * 2 ** (semi / 12)          # C4 = 0
# progressões (semitons a partir de C4): I, V, vi, IV em Dó; e uma versão suspensa
VIVA = [[0, 4, 7, 11], [-5, 2, 7, 11], [-3, 4, 9, 12], [-7, 0, 5, 9]]
SUSP = [[0, 5, 7, 14], [-3, 2, 7, 12], [-7, 0, 5, 14], [-5, 2, 7, 14]]
CALMA = [[-12, 0, 4, 7], [-15, -3, 4, 9], [-19, -7, 0, 5], [-17, -5, 2, 7]]
# (início, progressão, pad, pulso, arpejo)
SECOES = [(0, SUSP, 0.8, 0.0, 0.25), (b0('conta') - 1, VIVA, 0.8, 0.6, 0.7), (b0('almoco') - 1, VIVA, 0.7, 0.5, 0.5),
          (b0('volta') - 1, SUSP, 0.9, 0.35, 0.4), (b0('volta') + 20, VIVA, 1.0, 0.8, 0.9), (b0('noite') - 1, CALMA, 0.8, 0.0, 0.3),
          (b0('fecho') - 1, VIVA, 0.9, 0.3, 0.6)]
def secao(t):
    s = SECOES[0]
    for x in SECOES:
        if t >= x[0]: s = x
    return s
o = np.zeros((N, 2), np.float32)
def somar(t0, w):
    i0 = int(t0 * sr); i1 = min(N, i0 + len(w))
    if i1 > i0: o[i0:i1] += w[:i1 - i0]

# pad: um acorde por compasso duplo
k = 0; t0 = 0.0
while t0 < DUR:
    _, prog, pad, _, _ = secao(t0 + 1)
    d = 2 * COMP + 2.5; n = int(d * sr); u = np.arange(n) / sr
    env = np.clip(u / 1.8, 0, 1) * np.clip((d - u) / 2.2, 0, 1); env = env * env * (3 - 2 * env)
    w = np.zeros((n, 2), np.float32)
    for j, s in enumerate(prog[k % 4]):
        f = hz(s - 12)
        for dt, pan in ((-0.3, 0.25), (0.3, 0.75)):
            x = (np.sin(2 * np.pi * (f + dt) * u) + 0.35 * np.sin(4 * np.pi * (f + dt) * u + 1) + 0.12 * np.sin(6 * np.pi * f * u)) * env
            w[:, 0] += x * (1 - pan) * 0.5; w[:, 1] += x * pan * 0.5
    somar(max(0, t0 - 1.0), w * 0.045 * pad)
    k += 1; t0 += 2 * COMP

# pulso grave (colcheias abafadas) e arpejo (semicolcheias leves)
def nota(t, f, dur, g, brilho=2.0, pan=0.5):
    n = int(dur * sr); u = np.arange(n) / sr
    x = (np.sin(2 * np.pi * f * u) + 0.25 * np.sin(2 * np.pi * 2 * f * u) * np.exp(-u * 8)) * np.exp(-u * brilho) * np.minimum(1, u / 0.004) * g
    somar(t, np.stack([x * (1 - pan), x * pan], 1).astype(np.float32))
t = 0.0; i = 0
while t < DUR - 2:
    _, prog, _, pulso, arp = secao(t)
    acorde = prog[(int(t // (2 * COMP))) % 4]
    if pulso > 0 and i % 2 == 0:
        nota(t, hz(acorde[0] - 24), 0.35, 0.11 * pulso, 9, 0.5)
    if arp > 0 and rng.random() < 0.55 + 0.3 * arp:
        s = acorde[(i // 1) % len(acorde)] + 12 * (1 if (i // 4) % 2 else 0)
        nota(t, hz(s), 0.6, 0.035 * arp, 5.5, 0.3 + 0.4 * rng.random())
    t += BAT / 2; i += 1

# "cidade": ruído rosa bem baixo, mais presente quando Sergipe está lotada
tt = np.arange(N, dtype=np.float32) / sr
ruido = sosfilt(butter(2, [180, 1800], btype='band', fs=sr, output='sos'), rng.normal(size=(N, 2)), axis=0).astype(np.float32)
cheio = np.clip((tt - b0('abertura') - 14) / 6, 0, 1) * np.clip((b0('noite') + 12 - tt) / 6, 0, 1)
o += ruido * (0.004 + 0.008 * cheio)[:, None]

# reverberação, fades e nível
L = int(2.4 * sr); ir = rng.normal(size=(L, 2)) * np.exp(-np.arange(L) / sr * 2.4)[:, None]
ir = sosfilt(butter(2, 4200, fs=sr, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
o = o * 0.78 + 0.32 * np.stack([fftconvolve(o[:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32)
o *= (np.clip(tt / 1.5, 0, 1) * np.clip((DUR - tt) / 4.0, 0, 1))[:, None]
o *= 0.35 / np.abs(o).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((o * 32767).astype('<i2').tobytes()); w.close()
print(sys.argv[1], f'{DUR:.1f} s')
