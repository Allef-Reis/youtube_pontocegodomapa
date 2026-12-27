# Cronograma de postagens e roteiros

Atualizado em 27/12/2026. Vale até o fim de junho de 2027; revisar a cada 6 vídeos ou quando a pós-análise de 48 h pedir.

## O ritmo

| O quê | Quando | Por quê |
|---|---|---|
| Vídeo longo | **Domingo, a cada 15 dias, às 11h** | Cabe nas 4 a 6 h por semana do autor e cumpre com folga a regra de canal ativo de 2027 (2 vídeos longos a cada 90 dias). Domingo foi o dia da estreia; a hora é um ponto de partida, a ser trocada pela hora em que o público do canal mais assiste quando o Studio tiver dados (aba Público). |
| Shorts | **Terça e quinta às 12h** depois do longo, e a terça seguinte | 3 Shorts por vídeo longo, sempre com "Vídeo relacionado" apontando para ele. Espalhados para levar gente ao longo durante as duas semanas. |
| Radar de tendências | **Toda segunda de manhã** | Vê o que está em alta com lugar ou mapa no meio (`ferramentas/radar_tendencias.py` e skill `radar-tendencias`). |
| Pós-análise | **Terça depois de cada longo** (48 h) | Skill `pos-analise-48h`: o autor manda 2 prints do Studio. |
| Estoque | **1 vídeo longo pronto à frente** | Um imprevisto na semana do autor não quebra o ritmo. |

## O que o autor faz em cada vídeo (cerca de 1 h no total)

| Quando | O quê | Tempo |
|---|---|---|
| Segunda, 4 semanas antes | Responder **uma** mensagem: aprovar título e capa (já vêm com recomendação) | 5 min |
| Quinta, 2 semanas e meia antes | Gravar as 2 ou 3 falas [AUTOR] no celular e salvar em `videos/NN/autor/` | 15 min |
| Domingo da estreia | Subir o vídeo com o `publicacao.md` e fixar o comentário | 20 min |
| Terças e quinta seguintes | Subir cada Short com o `shorts.md` | 5 min cada |
| Terça depois da estreia | Mandar os prints de Alcance e Engajamento | 2 min |

O resto (pesquisa, checagem, roteiro, voz, mapas, render, legenda, capa, kits e Shorts) é feito e conferido pelo Claude, conforme as skills em `.claude/skills/`.

## Calendário dos vídeos longos

Ordem proposta a partir do relatório `reports/Canais de referência e skills.md`: temas sem dono e séries primeiro, temas saturados depois e com ângulo próprio. "Embalagem" e "gravar" são os prazos do autor.

| # | Estreia (dom) | Vídeo | Roteiro | Série ou frente | Embalagem | Gravar | Situação |
|---|---|---|---|---|---|---|---|
| 01 | 27/12/2026 | Mais água que o Niágara: a cachoeira que o Brasil afogou (Sete Quedas) | 21 | O que a água cobriu | ok | ok | **Publicado** |
| 02 | 10/01/2027 | Coloquei 203 milhões de brasileiros no menor estado do país | 30 | E se... com a conta | ok | até 06/01 | Pronto, faltam as 2 falas do autor |
| 03 | 24/01/2027 | Onde foram parar as cidades que viraram lago? (Sobradinho e Canudos) | 27 | O que a água cobriu | ok | 07/01 | Vídeo pronto (8min35s), capa e kit; faltam as 2 falas do autor |
| 04 | 07/02/2027 | O menor e o maior município do Brasil (tema novo) | novo | Brasil em números do IBGE | 11/01 | 21/01 | Pauta |
| 05 | 21/02/2027 | Noronha fica perto do RN. Por que é de Pernambuco? | 16 | Brasil oceânico | 25/01 | 04/02 | Pauta |
| 06 | 07/03/2027 | A França faz fronteira com o Brasil | 23 | Fronteiras estranhas | 08/02 | 18/02 | Pauta |
| 07 | 21/03/2027 | Municípios dentro de outros: enclaves e exclaves do Brasil (tema novo) | novo | Fronteiras estranhas | 22/02 | 04/03 | Pauta |
| 08 | 04/04/2027 | Quem disse que metade do Brasil está vazia? | 1 | Brasil em números do IBGE | 08/03 | 18/03 | Pauta (reaproveita o piloto; ângulo novo, o tema é concorrido) |
| 09 | 18/04/2027 | O lugar que some debaixo d'água todo ano | 15 | O que a água cobriu | 22/03 | 01/04 | Pauta (o radar de 27/12 já mostra cheia no Rio Paraguai: candidato a antecipar) |
| 10 | 02/05/2027 | Os dois vizinhos que o Brasil não tem | 24 | Fronteiras estranhas | 05/04 | 15/04 | Pauta |
| 11 | 16/05/2027 | O rio que foge do mar | 9 | Rios do avesso | 19/04 | 29/04 | Pauta |
| 12 | 30/05/2027 | Quando o Uruguai era Brasil | 22 | Fronteiras estranhas | 03/05 | 13/05 | Pauta |
| 13 | 13/06/2027 | Onde neva no Brasil, e por que só ali | 28 | Clima no mapa | 17/05 | 27/05 | Pauta (sazonal: sai antes do inverno, quando a busca por frio e neve costuma subir; conferir no radar) |
| 14 | 27/06/2027 | Como Salvador perdeu a capital | 25 | Capitais que mudaram | 31/05 | 10/06 | Pauta |

## Esperando

Temas fora do calendário, à espera de ângulo novo ou de vaga. O radar acrescenta aqui as ideias boas que não couberam.

- Roteiro 3 (Acre, feito há pouco pelo Professor HOC) 
- Roteiro 6 (o Brasil não se dividiu), que disputa com a BBC News Brasil e pede um mapa-linha do tempo.

## Calendário dos Shorts

| Longo | Short 1 (ter) | Short 2 (qui) | Short 3 (ter) |
|---|---|---|---|
| 01 Sete Quedas | 29/12 "14 dias" | 31/12 "5 vezes o Niágara" | 05/01 "Ainda está lá" |
| 02 Sergipe | 12/01 | 14/01 | 19/01 |
| 03 Cidades debaixo d'água | 26/01 | 28/01 | 02/02 |
| 04 Menor e maior município | 09/02 | 11/02 | 16/02 |
| 05 Noronha | 23/02 | 25/02 | 02/03 |
| 06 França | 09/03 | 11/03 | 16/03 |

Daí em diante, o mesmo padrão: terça e quinta depois do longo, e a terça seguinte.

## A vaga coringa (tendências)

Uma vez por mês o radar pode trocar o próximo vídeo da fila por um tema em alta, se ele passar nos quatro filtros da skill `radar-tendencias`:

1. **Tem lugar e mapa**: a pergunta só se entende bem com um mapa.
2. **Continua valendo depois da notícia**: a pergunta de fundo ("por que essa cidade alaga?") sobrevive quando a manchete some.
3. **Cabe no prazo**: dá para fazer em 2 semanas com dado oficial.
4. **Não é exploração de tragédia**: com mortos ou desabrigados, o vídeo explica a geografia, sem imagens fortes e sem sensacionalismo, e espera a fase de emergência passar.

O vídeo que sai da fila volta duas posições depois. Quando a notícia é rápida demais para um longo, sai **um Short em até 48 h**, feito com o motor (mapa, conta e fonte), apontando para o longo mais próximo do tema.

## Marcos

| Data | Marco |
|---|---|
| 01/02/2027 | Nova regra do Programa de Parcerias: 1.000 inscritos e 8.000 horas em 12 meses para quem entrar a partir dessa data. |
| 24/01/2027, 3º vídeo | Cumpre a parte de envios da primeira meta, o nível de apoio dos fãs (3 envios em 90 dias); faltam 500 inscritos e 3.000 horas. |
| 6 vídeos publicados (07/03) | Revisar ordem, horário e formato com a pós-análise dos 6. Avaliar versão em espanhol. |
| Telefone verificado | Liberar capas personalizadas e o "Testar e comparar" de capas. |
