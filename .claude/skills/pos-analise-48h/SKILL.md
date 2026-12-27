---
name: pos-analise-48h
description: Analisa os números de um vídeo do Ponto Cego do Mapa 24 a 48 h depois de publicado (CTR, retenção aos 30 s, retenção média, origem do tráfego, comentários) e decide o que trocar: capa, título reserva, comentário fixado, ou o que mudar no próximo roteiro. Use quando o autor mandar prints ou números do YouTube Studio, ou perguntar como um vídeo está indo.
---

# Pós-análise de 48 h

O Claude não acessa o YouTube Studio do autor por API. Peça uma vez, numa só mensagem, os prints de: **Alcance** (impressões, CTR, origem do tráfego) e **Engajamento** (retenção com o gráfico, duração média). Não peça nada além disso.

## Regras de decisão

| Sinal | Limite | Ação |
|---|---|---|
| CTR | abaixo de 5 % com mais de 1.000 impressões | Trocar a capa primeiro (ou usar Testar e comparar); se não melhorar em 48 h, o título reserva do `publicacao.md` |
| Retenção aos 30 s | abaixo de 60 % | No próximo vídeo, gancho mais curto e prova visual antes de 15 s; neste, nada a fazer |
| Retenção média | abaixo de 35 % | Ver onde o gráfico cai: capítulo longo, conta lenta, troca visual ausente. Anotar no diário para o próximo roteiro |
| Queda brusca num ponto | mais de 10 pontos em 20 s | Ler a fala e a cena daquele tempo em `cache/tempos.json` e dizer a causa provável |
| Comentários | menos de 1 a cada 200 visualizações | Trocar o comentário fixado por uma pergunta de escolha (A ou B) e responder os que existem com pergunta aberta |
| Tráfego | Pesquisa acima de 30 % | O tema tem busca: considerar continuação ou Short sobre o mesmo termo |

Com menos de 500 impressões, os números ainda não dizem nada: registrar e olhar de novo em 7 dias.

## Saída

- 3 a 5 linhas: o que os números dizem e as ações, já com o texto pronto (capa nova gerada, título reserva escolhido, comentário novo).
- Registrar em `docs/diario.md` (números com data e ações) e, se a lição valer para todos os vídeos, em `docs/plano.md`.
