"""Gera videos/NN/roteiro.md a partir do narracao.json e dos tempos reais (cache/tempos.json).

  python ferramentas/roteiro_md.py videos/03-cidades-debaixo-dagua

Tabela de capítulos com o tempo de cada um, cada fala com a nota de tela, as falas [AUTOR]
com a sugestão de gravação, e no fim o TEXTO LIMPO PARA VOZ.
"""
import os, sys, json

def mmss(s): return f'{int(s // 60)}:{int(s % 60):02d}'

def main(pasta):
    n = json.load(open(os.path.join(pasta, 'narracao.json'), encoding='utf8'))
    tp = os.path.join(pasta, 'cache', 'tempos.json')
    tempos = json.load(open(tp, encoding='utf8')) if os.path.exists(tp) else None
    ini = {}
    if tempos:
        for f in tempos['falas']: ini.setdefault(f['bloco'], f['inicio'])
    L = [f"# Roteiro: {n['titulo']}", '']
    if tempos:
        total = tempos['duracao'] - 4.0 + 20.0
        L += [f"Narração de rascunho: {mmss(tempos['duracao'] - 4.0)}; com a tela final de 20 s: **{mmss(total)}**.", '']
    L += ['| Tempo | Capítulo | Falas |', '|---|---|---|']
    for b in n['blocos']:
        L.append(f"| {mmss(ini[b['id']]) if b['id'] in ini else '-'} | {b['titulo'] or b['id'].capitalize()} | {len(b['falas'])} |")
    L += ['']
    for b in n['blocos']:
        L += [f"## {mmss(ini[b['id']]) + ' · ' if b['id'] in ini else ''}{b['titulo'] or b['id'].capitalize()}", '']
        for f in b['falas']:
            if f.get('autor'):
                L += [f"**[AUTOR: grave `autor/{f['id']}`]** Texto sugerido: \"{f['texto']}\"", f"> {f.get('sugestao', '')}", f"*Tela:* {f['tela']}", '']
            else:
                L += [f.get('legenda') or f['texto'], f"*Tela:* {f['tela']}", '']
    L += ['---', '', '## TEXTO LIMPO PARA VOZ', '']
    for b in n['blocos']:
        L.append(' '.join(('[AUTOR] ' if f.get('autor') else '') + f['texto'] for f in b['falas'])); L.append('')
    open(os.path.join(pasta, 'roteiro.md'), 'w', encoding='utf8').write('\n'.join(L))
    print('pronto:', os.path.join(pasta, 'roteiro.md'))

if __name__ == '__main__':
    main(sys.argv[1])
