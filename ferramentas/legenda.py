"""Gera saida/legenda.srt a partir do narracao.json de um vídeo.

Uso: python ferramentas/legenda.py videos/00-piloto-brasil-vazio

Cada fala vira um ou mais blocos de até 2 linhas com 42 caracteres.
Falas longas são divididas em frases (e, se preciso, nas vírgulas), e o tempo é repartido
pelo número de letras. Se a fala tiver o campo "legenda", ele é usado no lugar de "texto"
(serve para mostrar números como algarismos: "45%" em vez de "quarenta e cinco por cento").
"""
import os, sys, json, re

MAX_LINHA, MAX_LINHAS = 42, 2

def tempo(s):
    ms = int(round(s * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'

def quebrar(texto):
    """Divide em linhas de até MAX_LINHA, sem cortar palavras. Em 2 linhas, equilibra o tamanho."""
    ps = texto.split()
    if len(texto) <= MAX_LINHA: return [texto]
    opcoes = [(' '.join(ps[:i]), ' '.join(ps[i:])) for i in range(1, len(ps))]
    cabem = [o for o in opcoes if len(o[0]) <= MAX_LINHA and len(o[1]) <= MAX_LINHA]
    def nota(o):  # menor é melhor: linhas parecidas, quebra no fim de frase, sem palavra curta solta
        n = abs(len(o[0]) - len(o[1]))
        if o[0][-1] in '.!?': n -= 1000
        elif o[0][-1] in ',;:': n -= 15
        if len(o[0].split()[-1]) <= 2: n += 25
        resto = re.split(r'[.!?]\s+', o[0])[-1]  # frase nova que mal começou antes da quebra
        if resto != o[0] and len(resto.split()) <= 2: n += 25
        return n
    if cabem: return list(min(cabem, key=nota))
    linhas, atual = [], ''
    for p in ps:
        if atual and len(atual) + 1 + len(p) > MAX_LINHA: linhas.append(atual); atual = p
        else: atual = f'{atual} {p}'.strip()
    return linhas + [atual] if atual else linhas

def blocos(texto):
    """Agrupa frases em blocos que cabem em MAX_LINHAS linhas."""
    frases = []
    for f in re.split(r'(?<=[.!?])\s+', texto.strip()):
        if len(quebrar(f)) <= MAX_LINHAS: frases.append(f); continue
        pedacos = []
        for x in re.split(r'(?<=,)\s+', f):   # pedaço de 1 ou 2 palavras ("Em 2025,") vai junto do seguinte
            if pedacos and len(pedacos[-1].split()) <= 2: pedacos[-1] += ' ' + x
            else: pedacos.append(x)
        frases += pedacos
    saida, atual = [], ''
    for f in frases:
        junto = f'{atual} {f}'.strip()
        if atual and len(quebrar(junto)) > MAX_LINHAS: saida.append(atual); atual = f
        else: atual = junto
    saida.append(atual)
    final = []
    for b in saida:  # frase que sozinha passa de 2 linhas: reparte em blocos de tamanho parecido
        final += b and (repartir(b) if len(quebrar(b)) > MAX_LINHAS else [b]) or []
    return final

def repartir(b):
    """Divide em n blocos equilibrados (sem sobra de 1 ou 2 palavras soltas no fim)."""
    ps = b.split()
    for n in range(2, len(ps) + 1):
        alvo = len(b) / n; partes, atual = [], []
        for p in ps:
            if atual and len(partes) < n - 1 and len(' '.join(atual + [p])) > alvo + 6:
                partes.append(' '.join(atual)); atual = [p]
            else: atual.append(p)
        partes.append(' '.join(atual))
        if all(len(quebrar(x)) <= MAX_LINHAS for x in partes): return partes
    return [b]

def main(pasta):
    tp = os.path.join(pasta, 'cache', 'tempos.json')
    if os.path.exists(tp):   # formato em blocos: tempos medidos por ferramentas/narrar.py
        n = json.load(open(tp, encoding='utf8'))
    else:
        n = json.load(open(os.path.join(pasta, 'narracao.json'), encoding='utf8'))
    falas = n['falas']; fim_video = n['duracao']
    srt, i = [], 1
    for k, f in enumerate(falas):
        ini = f['inicio']
        prox = falas[k + 1]['inicio'] - 0.15 if k + 1 < len(falas) else min(fim_video, ini + 6)
        fim = min(prox, f['fim'] + 0.4) if 'fim' in f else prox
        if not f.get('legenda'): f.pop('legenda', None)
        partes = blocos(f.get('legenda', f['texto'])); total = sum(len(p) for p in partes); t = ini
        for p in partes:
            d = (fim - ini) * len(p) / total
            srt.append(f'{i}\n{tempo(t)} --> {tempo(t + d - (0.05 if p is not partes[-1] else 0))}\n' + '\n'.join(quebrar(p)) + '\n')
            i += 1; t += d
    os.makedirs(os.path.join(pasta, 'saida'), exist_ok=True)
    caminho = os.path.join(pasta, 'saida', 'legenda.srt')
    open(caminho, 'w', encoding='utf8').write('\n'.join(srt))
    print(caminho, f'({i - 1} blocos)')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
