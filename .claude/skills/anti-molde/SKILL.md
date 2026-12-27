---
name: anti-molde
description: Confere se um vídeo novo do Ponto Cego do Mapa não parece feito em molde (risco de "conteúdo inautêntico" ou "repetitivo" na monetização do YouTube), comparando roteiro, abertura, trilha, paleta de cenas, títulos e capas com os vídeos anteriores do canal. Use depois do roteiro e antes do render, e ao revisar um vídeo que vai ser publicado.
---

# Anti-molde

O YouTube tira a monetização de canais cujos vídeos parecem produzidos em série: mesma estrutura, mesmas frases, só trocando o tema. Veja `reports/Políticas do YouTube para o canal.md`. A IA no processo é permitida; o que pesa é a cara de molde.

## O que comparar com cada vídeo anterior (`videos/*/narracao.json`, `filme.py`, `trilha.py`, `publicacao.md`)

| Item | Sinal de molde | O que fazer |
|---|---|---|
| Primeira frase | Mesma construção ("Como some...", "E se...") em dois vídeos seguidos | Reescrever a abertura a partir de uma cena diferente |
| Frases-ponte | Expressões repetidas entre vídeos ("Mas tem um detalhe", "E é aqui que...") | Medir com o script abaixo e trocar as que passam de 2 vídeos |
| Ordem dos capítulos | Mesmo esqueleto (número, história, conta, fecho) sem variação | Mudar a ordem ou o tipo de capítulo (história, conta, comparação, mito desmontado) |
| Trilha | Mesmo `seed`, andamento e tom | Seed novo, andamento e tom diferentes, clima por capítulo |
| Visual | Mesma primeira cena ou mesma paleta de destaque | Abrir em outra escala ou outra cor de destaque da identidade |
| Título e capa | Mesma fórmula de título em sequência, mesma composição de capa | Alternar famílias da skill embalagem-ctr |
| Fala do autor | Ausente | Pelo menos uma fala [AUTOR] gravada por vídeo |

## Medida automática das frases repetidas

```python
import json, glob, re, collections
def frases(p):
    n = json.load(open(p, encoding='utf8'))
    if 'blocos' not in n: return set()          # o piloto usa o formato antigo
    t = ' '.join(f['texto'] for b in n['blocos'] for f in b['falas']).lower()
    ps = re.findall(r'\w+', t)
    return {' '.join(ps[i:i+4]) for i in range(len(ps) - 3)}
v = {p: frases(p) for p in sorted(glob.glob('videos/*/narracao.json'))}
novo = list(v)[-1]
for p, g in v.items():
    if p != novo: print(p, len(v[novo] & g), sorted(v[novo] & g)[:15])
```

Quatro palavras em comum são normais em português ("o que a gente"); olhe as que carregam estilo. Mais de 25 sequências estilísticas em comum com um mesmo vídeo pede reescrita.

## Saída

Uma linha por item da tabela: ok ou o que foi mudado. Resolver sozinho (memória `minimo-de-validacoes`); só levar ao autor se a mudança mexer em título ou capa já aprovados.
