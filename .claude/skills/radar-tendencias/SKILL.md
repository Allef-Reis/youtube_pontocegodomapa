---
name: radar-tendencias
description: Varre o que está em alta no Brasil (Google Trends, Wikipédia, Google Notícias) com lugar ou mapa no meio, avalia se algum tema vira vídeo ou Short do Ponto Cego do Mapa e se deve antecipar um roteiro do docs/cronograma.md. Use toda segunda de manhã, quando o usuário pedir "o que está em alta", "varredura", "radar", "tendências", ou antes de escolher o próximo vídeo.
---

# Radar de tendências

## 1. Rodar a varredura

```bash
PYTHONIOENCODING=utf8 .venv/Scripts/python ferramentas/radar_tendencias.py 7
```

Grava `reports/radar/AAAA-MM-DD.md` (lugares em alta, por que, roteiros da pauta que batem, manchetes) e acrescenta ao `reports/radar/historico.csv`. Leva cerca de 1 minuto. Sem chave de API e sem dados pessoais.

O script só acha sinais; **a decisão é desta skill**. Ele erra de propósito para o lado de achar demais: nome de jornal, homônimos e lugares que aparecem sempre. Descarte esses ao ler.

## 2. Ler o relatório

Para os 5 a 8 primeiros lugares que têm um **tema** (coluna Temas não vazia) ou crescimento forte na Wikipédia:

- Ler as manchetes do relatório e, se preciso, fazer 1 ou 2 buscas na web para entender o fato. Tratar manchete como pista, não como fato: nada entra num roteiro sem passar pela skill `checagem-fatos`.
- Ver a coluna "Semanas no radar": tema que volta várias semanas é tendência; tema de 1 semana é notícia.

## 3. Os quatro filtros (todos precisam passar)

1. **Lugar e mapa**: a pergunta se entende melhor com um mapa (cheia de rio, fronteira, ilha, barragem, divisa, população).
2. **Pergunta que sobrevive à notícia**: escrever a pergunta do vídeo em uma frase ("Por que o Rio Dourados alaga onde nunca alagou?"). Se ela morre quando a manchete some, no máximo vira Short.
3. **Prazo e dado**: dá para fazer em 2 semanas com dado oficial (IBGE, ANA, INMET, Cemaden, OSM, Copernicus).
4. **Sem exploração de tragédia**: com mortos ou desabrigados, só depois da fase de emergência, explicando a geografia, sem imagens fortes. Nunca usar a tragédia na capa.

Depois, para o que passou, rodar a skill `radar-pauta` (concorrência no YouTube em português).

## 4. Decidir (sem pedir validação ao autor, memória `minimo-de-validacoes`)

| Resultado | Ação |
|---|---|
| Nada passou | Registrar "nada" no diário. Não falar com o autor. |
| Bate com um roteiro da pauta | Propor antecipar esse roteiro no `docs/cronograma.md` (o vídeo que sai volta duas posições). |
| Tema novo e forte | Propor como vaga coringa do mês, já com título e capa recomendados (skill `embalagem-ctr`), para o autor aprovar junto. |
| Rápido demais para um longo | Fazer um Short em até 48 h com o motor (mapa, conta, fonte) e apontar para o longo mais próximo do tema. |

Só a troca na fila de vídeos longos vai ao autor, numa única mensagem com a recomendação pronta. Short de resposta rápida segue direto para o `shorts.md`.

## 5. Registrar

- `docs/diario.md`, na entrada do dia: o que o radar achou, o que passou nos filtros e o que foi decidido.
- Se a fila mudou: `docs/cronograma.md` (tabela e "Situação").
- Ideias boas que não couberam agora: na seção "Esperando" do `docs/cronograma.md`, com a data do radar.
