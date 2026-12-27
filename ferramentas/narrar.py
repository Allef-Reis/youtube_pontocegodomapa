"""Gera a narração de um vídeo organizado em blocos e calcula os tempos sozinho.

  python ferramentas/narrar.py videos/01-sete-quedas

Lê narracao.json (com "blocos" e "falas"), sintetiza cada fala com a voz do canal
(ferramentas/voz.py), encaixa as falas uma atrás da outra com "pausa" entre falas e
"pausa_bloco" entre blocos, e grava em cache/:
  voz.wav      a narração inteira, 48 kHz
  tempos.json  início e fim de cada fala, para o filme e para a legenda
Falas longas são sintetizadas frase a frase e coladas com uma pausa curta.

Falas com "autor": true são gravadas pelo autor. Grave no celular e salve em
<pasta>/autor/<id>.<qualquer formato> (o id está no campo "id" da fala). Enquanto o
arquivo não existir, a voz do canal lê o texto sugerido, só para marcar o tempo.
"""
import os, sys, json, re, glob, shutil, subprocess, tempfile
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voz

# Correções de pronúncia do sintetizador (só no áudio; a legenda mantém a grafia certa).
# O dicionário comum fica em ferramentas/pronuncia.json; cada vídeo pode acrescentar
# as suas em narracao.json, no campo "pronuncia".
PRONUNCIA = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
             'pronuncia.json'), encoding='utf8')).items() if not k.startswith('_')}

def pronunciar(texto, extra):
    regras = {**PRONUNCIA, **extra}
    for a in list(regras):
        if a[:1].islower(): regras.setdefault(a[0].upper() + a[1:], regras[a][0].upper() + regras[a][1:])
    for a in sorted(regras, key=len, reverse=True):          # "hab/km²" antes de "km²" e de "km"
        texto = re.sub(r'(?<![\w/])%s(?![\w²])' % re.escape(a), regras[a], texto)
    return texto

def frases(texto):
    return [f for f in re.split(r'(?<=[.!?:])\s+', texto.strip()) if f]

def ffmpeg():
    f = shutil.which('ffmpeg')
    if f: return f
    for r, _, fs in os.walk(os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\WinGet\Packages')):
        if 'ffmpeg.exe' in fs: return os.path.join(r, 'ffmpeg.exe')
    raise SystemExit('ffmpeg não encontrado')

def gravacao(pasta, fid, SR):
    """Áudio gravado pelo autor, limpo e nivelado, ou None se ainda não existe."""
    achados = [a for a in glob.glob(os.path.join(pasta, 'autor', fid + '.*'))]
    if not achados: return None
    tmp = os.path.join(tempfile.gettempdir(), f'autor_{fid}.wav')
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-i', achados[0], '-ac', '1', '-ar', str(SR),
                    '-af', 'highpass=f=80,afftdn=nf=-25,silenceremove=start_periods=1:start_threshold=-45dB:'
                           'stop_periods=-1:stop_duration=0.6:stop_threshold=-45dB,loudnorm=I=-18:TP=-2',
                    tmp], check=True)
    som, _ = sf.read(tmp, dtype='float32')
    return som * 0.9

def main(pasta, inicio=1.0, fim=4.0):
    n = json.load(open(os.path.join(pasta, 'narracao.json'), encoding='utf8'))
    motor = voz.carregar(); SR = voz.SR
    pedacos, tempos, t = [], [], inicio
    for b, bloco in enumerate(n['blocos']):
        if b: t += n.get('pausa_bloco', 1.5) - n.get('pausa', 0.4)
        for k, f in enumerate(bloco['falas']):
            som = gravacao(pasta, f['id'], SR) if f.get('autor') else None
            if f.get('autor') and som is None: print(f"  (falta autor/{f['id']}: usando a voz do canal no lugar)")
            if som is None:
                sons = []
                for fr in frases(pronunciar(f['texto'], n.get('pronuncia', {}))):
                    s = voz.falar(motor, fr, n['voz'], n['velocidade'])
                    sons += [s, np.zeros(int(0.22 * SR), np.float32)]
                som = np.concatenate(sons[:-1])
            pedacos.append((t, som))
            d = len(som) / SR
            tempos.append({'bloco': bloco['id'], 'n': k, 'inicio': round(t, 3), 'fim': round(t + d, 3),
                           'texto': f['texto'], 'legenda': f.get('legenda', f['texto']), 'tela': f.get('tela', ''), 'autor': bool(f.get('autor'))})
            print(f"{t:7.2f}s  {d:5.2f}s  {f['texto'][:60]}")
            t += d + n.get('pausa', 0.4)
    total = t + fim
    trilha = np.zeros(int(total * SR) + 1, np.float32)
    for t0, som in pedacos:
        k = int(t0 * SR); trilha[k:k + len(som)] += som
    cache = os.path.join(pasta, 'cache'); os.makedirs(cache, exist_ok=True)
    sf.write(os.path.join(cache, 'voz.wav'), trilha, SR)
    json.dump({'duracao': round(total, 3), 'falas': tempos}, open(os.path.join(cache, 'tempos.json'), 'w', encoding='utf8'),
              ensure_ascii=False, indent=1)
    m, s = divmod(total, 60)
    print(f'total: {int(m)}min{s:04.1f}s, {len(tempos)} falas')

if __name__ == '__main__':
    main(sys.argv[1])
