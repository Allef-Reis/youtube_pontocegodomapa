"""Gera a narração de um vídeo organizado em blocos e calcula os tempos sozinho.

  python ferramentas/narrar.py videos/01-sete-quedas

Lê narracao.json (com "blocos" e "falas"), sintetiza cada fala com a voz do canal
(ferramentas/voz.py), encaixa as falas uma atrás da outra com "pausa" entre falas e
"pausa_bloco" entre blocos, e grava em cache/:
  voz.wav      a narração inteira, 48 kHz
  tempos.json  início e fim de cada fala, para o filme e para a legenda
Falas longas são sintetizadas frase a frase e coladas com uma pausa curta.
"""
import os, sys, json, re
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voz

# Correções de pronúncia do sintetizador (só no áudio; a legenda mantém a grafia certa).
# Cada vídeo pode acrescentar as suas em narracao.json, no campo "pronuncia".
PRONUNCIA = {
    'queda': 'quêda', 'quedas': 'quêdas', 'Queda': 'Quêda', 'Quedas': 'Quêdas',
    'Drummond': 'Drumõ',
}

def pronunciar(texto, extra):
    for a, b in {**PRONUNCIA, **extra}.items():
        texto = re.sub(r'\b%s\b' % re.escape(a), b, texto)
    return texto

def frases(texto):
    return [f for f in re.split(r'(?<=[.!?:])\s+', texto.strip()) if f]

def main(pasta, inicio=1.0, fim=4.0):
    n = json.load(open(os.path.join(pasta, 'narracao.json'), encoding='utf8'))
    motor = voz.carregar(); SR = voz.SR
    pedacos, tempos, t = [], [], inicio
    for b, bloco in enumerate(n['blocos']):
        if b: t += n.get('pausa_bloco', 1.5) - n.get('pausa', 0.4)
        for k, f in enumerate(bloco['falas']):
            sons = []
            for fr in frases(pronunciar(f['texto'], n.get('pronuncia', {}))):
                s = voz.falar(motor, fr, n['voz'], n['velocidade'])
                sons += [s, np.zeros(int(0.22 * SR), np.float32)]
            som = np.concatenate(sons[:-1])
            pedacos.append((t, som))
            d = len(som) / SR
            tempos.append({'bloco': bloco['id'], 'n': k, 'inicio': round(t, 3), 'fim': round(t + d, 3),
                           'texto': f['texto'], 'legenda': f.get('legenda', f['texto']), 'tela': f.get('tela', '')})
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
