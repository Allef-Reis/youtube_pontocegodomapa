"""Refaz o vídeo piloto do zero: mapa, filme, trilha, voz e mixagem. Precisa do ffmpeg."""
import os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, "..", "..")
C = os.path.join(AQUI, "cache"); S = os.path.join(AQUI, "saida")
os.makedirs(C, exist_ok=True); os.makedirs(S, exist_ok=True)
py = lambda *a: subprocess.run([sys.executable, *a], check=True)
py(os.path.join(RAIZ, "dados", "baixar_dados.py"))
if not os.path.exists(os.path.join(C, "camadas.npz")): py(os.path.join(AQUI, "preparar.py"))
py(os.path.join(AQUI, "filme.py"), "r", "0", "1920", os.path.join(C, "filme.mp4"))
py(os.path.join(AQUI, "trilha.py"), os.path.join(C, "trilha.wav"))
py(os.path.join(RAIZ, "ferramentas", "voz.py"), os.path.join(AQUI, "narracao.json"), os.path.join(C, "voz.wav"))
MIX = ("[2:a]highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,asplit[v][k];"
       "[1:a]loudnorm=I=-25:TP=-2,aresample=48000[m];"
       "[m][k]sidechaincompress=threshold=0.02:ratio=5:attack=60:release=600[d];"
       "[v]pan=stereo|c0=c0|c1=c0[v2];[v2][d]amix=2:normalize=0,loudnorm=I=-15:TP=-1.5[a]")
final = os.path.join(S, "trecho-brasil-vazio-narrado.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(C, "filme.mp4"), "-i", os.path.join(C, "trilha.wav"),
                "-i", os.path.join(C, "voz.wav"), "-filter_complex", MIX, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final], check=True)
print("pronto:", final)
