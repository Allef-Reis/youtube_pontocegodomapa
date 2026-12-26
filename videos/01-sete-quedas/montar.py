"""Monta o vídeo das Sete Quedas do zero: dados, voz, filme, trilha, legenda e mixagem.

  python montar.py            -> tudo (pula o que já está no cache)
  python montar.py --filme    -> refaz só o filme e a mixagem (depois de mudar filme.py)

O filme é renderizado em pedaços, em paralelo, e depois emendado sem recodificar.
"""
import os, sys, json, subprocess, shutil
from concurrent.futures import ProcessPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
C = os.path.join(AQUI, 'cache'); S = os.path.join(AQUI, 'saida'); P = os.path.join(C, 'partes')
for d in (C, S, P): os.makedirs(d, exist_ok=True)
PY = sys.executable
def py(*a): subprocess.run([PY, *a], check=True, cwd=AQUI)
def ffmpeg():
    f = shutil.which('ffmpeg')
    if f: return f
    base = os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\WinGet\Packages')
    for r, _, fs in os.walk(base):
        if 'ffmpeg.exe' in fs: return os.path.join(r, 'ffmpeg.exe')
    raise SystemExit('ffmpeg não encontrado')
FF = ffmpeg()

def parte(args):
    i, a, b = args
    out = os.path.join(P, f'p{i:03d}.mp4')
    if not os.path.exists(out):
        subprocess.run([PY, os.path.join(AQUI, 'filme.py'), 'r', str(a), str(b), out], check=True, cwd=AQUI,
                       stdout=subprocess.DEVNULL)
    return out

if __name__ == '__main__':
    so_filme = '--filme' in sys.argv
    if not so_filme:
        py(os.path.join(RAIZ, 'dados', 'baixar_sete_quedas.py'))
        if not os.path.exists(os.path.join(C, 'relevo.npz')): py(os.path.join(AQUI, 'preparar.py'))
        if not os.path.exists(os.path.join(C, 'tempos.json')): py(os.path.join(RAIZ, 'ferramentas', 'narrar.py'), AQUI)
    else:
        for f in os.listdir(P): os.remove(os.path.join(P, f))
    total = int(subprocess.run([PY, os.path.join(AQUI, 'filme.py'), 'dur'], capture_output=True, text=True,
                               cwd=AQUI, check=True).stdout.strip())
    passo = 300   # 10 s por pedaço
    tarefas = [(i, a, min(a + passo, total)) for i, a in enumerate(range(0, total, passo))]
    nproc = max(1, min(12, (os.cpu_count() or 4) - 2))
    print(f'{total} quadros em {len(tarefas)} pedaços, {nproc} processos')
    with ProcessPoolExecutor(nproc) as ex:
        for k, out in enumerate(ex.map(parte, tarefas), 1):
            if k % 5 == 0 or k == len(tarefas): print(f'  {k}/{len(tarefas)}', flush=True)
    lista = os.path.join(C, 'partes.txt')
    open(lista, 'w').write(''.join(f"file 'partes/p{i:03d}.mp4'\n" for i, _, _ in tarefas))
    subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy',
                    os.path.join(C, 'filme.mp4')], check=True)
    py(os.path.join(AQUI, 'trilha.py'), os.path.join(C, 'trilha.wav'))
    py(os.path.join(RAIZ, 'ferramentas', 'legenda.py'), AQUI)
    MIX = ("[2:a]highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,asplit[v][k];"
           "[1:a]loudnorm=I=-25:TP=-2,aresample=48000[m];"
           "[m][k]sidechaincompress=threshold=0.02:ratio=5:attack=60:release=600[d];"
           "[v]pan=stereo|c0=c0|c1=c0[v2];[v2][d]amix=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[a]")
    final = os.path.join(S, 'sete-quedas.mp4')
    # a voz é a referência de tempo; ela é completada com silêncio até o fim do filme
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', os.path.join(C, 'filme.mp4'), '-i', os.path.join(C, 'trilha.wav'),
                    '-i', os.path.join(C, 'voz.wav'), '-filter_complex', MIX.replace('[2:a]', f'[2:a]apad=whole_dur={total / 30:.2f},'), '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-shortest', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final], check=True)
    print('pronto:', final)
