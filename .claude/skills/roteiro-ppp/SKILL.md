---
name: roteiro-ppp
description: Escreve o roteiro de um vídeo longo do Ponto Cego do Mapa (videos/NN-nome/roteiro.md e narracao.json) depois que título e capa foram aprovados, com gancho PPP nos primeiros 30 s, capítulos com "a conta na tela", falas [AUTOR], pergunta no meio e tela final de 20 s. Use quando a embalagem estiver aprovada e for hora de escrever ou reescrever a narração.
---

# Roteiro com gancho PPP

Pré-requisitos: `videos/NN-nome/embalagem.md` aprovado e `fatos.md` da skill checagem-fatos (ou rodar a checagem logo depois do rascunho). Leia `docs/identidade.md` (persona contador de histórias, olhar de cidade grande) e as memórias `persona-do-canal` e `minimo-de-validacoes`.

## Estrutura (8 a 10 min, 1.250 a 1.550 palavras)

1. **Gancho PPP, 0:00 a 0:30**
   - 0 a 10 s, **pergunta ou cena concreta**: começa numa pessoa, num lugar ou num momento ("Segunda-feira, sete da manhã, Aracaju..."). Cumpre a promessa do título e da capa já aqui.
   - 10 a 20 s, **prova visual**: o mapa mostra o resultado (o lago enchendo, as luzes indo para Sergipe).
   - 20 a 30 s, **preview e laço aberto**: o que vem e uma pergunta que só se fecha no fim.
   - Sem vinheta, sem "inscreva-se", sem "neste vídeo".
2. **Capítulos de 45 a 90 s**, cada um com:
   - abertura que puxa do capítulo anterior (micro-laço);
   - **a conta na tela** em pelo menos metade dos capítulos: 3 a 5 linhas, a última é o resultado, fonte embaixo (`motor.conta`);
   - uma comparação do cotidiano de cidade grande (metrô, trânsito, aluguel, prédio) quando couber;
   - uma troca visual a cada 15 a 30 s, anotada no campo `"tela"`.
3. **Pergunta de comentário perto de 40 a 50 %**, simples de responder ("Você toparia...?", "Você chegou a ver...?").
4. **Falas [AUTOR]**: 2 a 3, com `"autor": true` e `"id"` (`opiniao`, `fecho`). Texto sugerido curto, em tom de conversa, sem inventar lembranças do autor; deixe `[...]` onde só ele sabe.
5. **Fecho, 30 a 45 s**: resumo em 1 frase, pergunta final e ponte específica para o próximo vídeo (pelo tema, não "por hoje é só").
6. **Tela final de 20 s** limpa (o `Tempos(final=20)` do motor reserva o tempo).

## Formato dos arquivos

- `roteiro.md`: tabela de capítulos com tempo estimado, cada fala com a nota de tela, e no fim a seção **TEXTO LIMPO PARA VOZ**.
- `narracao.json`: `titulo`, `pausa`, `pausa_bloco`, `pronuncia` (só o que não está em `ferramentas/pronuncia.json`), `blocos: [{id, titulo, falas: [{texto, legenda?, tela, autor?, id?}]}]`. Use `legenda` quando o texto falado escreve números por extenso.
- Números no `texto` por extenso como se fala ("duzentos e três milhões"); na `legenda`, em algarismos.

## Conferência antes de entregar (sem pedir ao autor)

- Rodar `python ferramentas/narrar.py videos/NN-nome` e ler a duração em `cache/tempos.json`: entre 8 e 10 min com a tela final.
- Gancho até 30 s; pergunta do meio entre 40 e 50 %; nenhuma afirmação sem linha no `fatos.md`.
- Passar a skill anti-molde.
- Ao autor, mostrar só: a tabela de capítulos, as falas [AUTOR] para gravar e a duração. A aprovação do roteiro vem junto com o pedido das gravações, numa só mensagem.
