---
name: derivar-shorts
description: Escolhe e gera de 2 a 3 Shorts verticais (1080x1920, 35 a 55 s) a partir de um vídeo longo pronto do Ponto Cego do Mapa, com ferramentas/shorts.py, e escreve o videos/NN/shorts.md com títulos, descrições e comentários. Use depois que o vídeo longo estiver publicado ou pronto, ou quando o autor pedir Shorts.
---

# Derivar Shorts

Ferramenta: `ferramentas/shorts.py` (lê `videos/NN/shorts.json`). Exemplo: `videos/01-sete-quedas/shorts.json` e `shorts.md`.

## Escolher os trechos

- Ler `cache/tempos.json` e a legenda; procurar momentos que se entendem sem o resto do vídeo: um número espantoso, uma reviravolta, uma conta com resultado.
- Cada Short: 1 a 3 trechos que somem 35 a 55 s. O primeiro trecho precisa prender em 3 s (de preferência a pergunta do gancho do vídeo longo).
- Começar e terminar em fim de frase (tempos de `inicio`/`fim` das falas, com 0,1 s de folga).
- Manchete de 2 linhas curtas em maiúsculas, sem repetir o título do Short.

## shorts.json

```json
{"video": "saida/nome.mp4", "srt": "saida/legenda.srt", "cta": ["Vídeo completo", "no link abaixo"],
 "recorte": [60, 1500], "credito": "<o mesmo crédito do vídeo longo>",
 "shorts": [{"id": "slug", "manchete": ["LINHA 1", "LINHA 2"], "trechos": [[ini, fim], ...]}]}
```

`recorte` é a faixa horizontal do quadro 16:9 que vai para o centro do Short (corta as bordas para o mapa ficar maior).

## Gerar e conferir (sem pedir ao autor)

- `python ferramentas/shorts.py videos/NN [id]` grava `saida/shorts/<id>.mp4`.
- Conferir: duração abaixo de 60 s; quadros em 0,5 s, no meio e no fim; legenda sem bloco solto de 1 ou 2 palavras; nada importante abaixo de y 1560 nem à direita de x 930 entre y 900 e 1700 (botões do app); crédito visível; volume perto de -14 LUFS.
- `shorts.md`: para cada Short, título (até 60 caracteres, diferente do longo), descrição curta com fontes e créditos, 3 hashtags, comentário fixado. Instrução comum: marcar **Vídeo relacionado** = o vídeo longo; um Short por dia.
