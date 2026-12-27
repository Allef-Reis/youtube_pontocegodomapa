"""Monta qualquer vídeo do canal: voz, filme em pedaços paralelos, trilha, legenda e mixagem.

  python ferramentas/montar.py videos/02-sergipe nome-do-arquivo [--voz] [--manter]

A pasta do vídeo precisa ter narracao.json, filme.py (que usa ferramentas/motor.py) e trilha.py.
--voz     refaz a narração (depois de mudar o texto ou gravar falas do autor)
--manter  reaproveita os pedaços já renderizados (só use se filme.py não mudou)
Saída: <pasta>/saida/<nome>.mp4 e <pasta>/saida/legenda.srt
"""
import os, sys, json, subprocess
from concurrent.futures import ProcessPoolExecutor
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(RAIZ, 'ferramentas'))
from motor import ffmpeg, FPS, loudnorm2
PY = sys.executable

def parte(args):
    pasta, i, a, b = args
    out = os.path.join(pasta, 'cache', 'partes', f'p{i:03d}.mp4')
    if not os.path.exists(out):
        subprocess.run([PY, os.path.join(pasta, 'filme.py'), 'r', str(a), str(b), out], check=True, cwd=pasta,
                       stdout=subprocess.DEVNULL)
    return out

def main():
    pasta = os.path.abspath(sys.argv[1]); nome = sys.argv[2]
    C = os.path.join(pasta, 'cache'); S = os.path.join(pasta, 'saida'); P = os.path.join(C, 'partes')
    for d in (C, S, P): os.makedirs(d, exist_ok=True)
    if '--voz' in sys.argv or not os.path.exists(os.path.join(C, 'tempos.json')):
        subprocess.run([PY, os.path.join(RAIZ, 'ferramentas', 'narrar.py'), pasta], check=True)
    if '--manter' not in sys.argv:
        for f in os.listdir(P): os.remove(os.path.join(P, f))
    total = int(subprocess.run([PY, os.path.join(pasta, 'filme.py'), 'dur'], capture_output=True, text=True,
                               cwd=pasta, check=True).stdout.strip())
    passo = 300
    tarefas = [(pasta, i, a, min(a + passo, total)) for i, a in enumerate(range(0, total, passo))]
    nproc = max(1, min(12, (os.cpu_count() or 4) - 2))
    print(f'{total} quadros em {len(tarefas)} pedaços, {nproc} processos', flush=True)
    with ProcessPoolExecutor(nproc) as ex:
        for k, _ in enumerate(ex.map(parte, tarefas), 1):
            if k % 5 == 0 or k == len(tarefas): print(f'  {k}/{len(tarefas)}', flush=True)
    lista = os.path.join(C, 'partes.txt')
    open(lista, 'w').write(''.join(f"file 'partes/p{i:03d}.mp4'\n" for _, i, _, _ in tarefas))
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy',
                    os.path.join(C, 'filme.mp4')], check=True)
    subprocess.run([PY, os.path.join(pasta, 'trilha.py'), os.path.join(C, 'trilha.wav')], check=True, cwd=pasta)
    subprocess.run([PY, os.path.join(RAIZ, 'ferramentas', 'legenda.py'), pasta], check=True)
    dur = total / FPS
    MIX = (f"[2:a]apad=whole_dur={dur:.2f},highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,asplit[v][k];"
           "[1:a]loudnorm=I=-25:TP=-2,aresample=48000[m];"
           "[m][k]sidechaincompress=threshold=0.02:ratio=5:attack=60:release=600[d];"
           "[v]pan=stereo|c0=c0|c1=c0[v2];[v2][d]amix=2:normalize=0:duration=first[a]")
    mix = os.path.join(C, 'mix.wav')            # mixagem antes do volume final
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-i', os.path.join(C, 'trilha.wav'), '-i', os.path.join(C, 'trilha.wav'),
                    '-i', os.path.join(C, 'voz.wav'), '-filter_complex', MIX, '-map', '[a]',
                    '-t', f'{dur:.3f}', '-ar', '48000', mix], check=True)
    final = os.path.join(S, nome + '.mp4')
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-i', os.path.join(C, 'filme.mp4'), '-i', mix,
                    '-af', loudnorm2(mix) + ',aresample=48000', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-shortest', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final], check=True)
    print('pronto:', final)

if __name__ == '__main__':
    main()
