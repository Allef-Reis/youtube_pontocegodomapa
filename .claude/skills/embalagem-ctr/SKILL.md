---
name: embalagem-ctr
description: Cria e critica a embalagem (títulos e conceitos de capa) de um vídeo do Ponto Cego do Mapa antes de escrever o roteiro, na etapa 1 do fluxo CTR-first, e gera a capa em Python quando aprovada. Use quando o usuário escolher um tema novo, pedir títulos ou capa, quiser trocar um título por CTR baixo, ou quando um título puder parecer com o de um concorrente.
---

# Embalagem CTR-first

O roteiro só começa depois que título e capa forem aprovados pelo usuário (memória `fluxo-ctr-first`). Leia antes `docs/identidade.md` (paleta, letras, persona) e, se existir, `videos/NN-nome/concorrencia.md` (da skill radar-pauta).

## Passos

1. **Promessa em uma frase.** O que o espectador vai saber ou ver que não sabia. Tem de ser cumprida nos primeiros 10 s do vídeo.
2. **Gerar de 10 a 20 títulos**, de 5 a 9 palavras, nestas famílias (pelo menos 2 de cada):
   - **Estranheza concreta**: "Por que [coisa estranha e específica de um lugar]?"
   - **Escala / a conta**: um número que surpreende ("Mais água que o Niágara...", "Coloquei 203 milhões...").
   - **E se**: experimento mental com conta.
   - **Primeira pessoa / história**: "Eu fiz a conta", "Fui conferir" (persona contador de histórias).
   - **Série**: "[Lugar]: o Brasil que sumiu", quando o vídeo pertence a uma série.
3. **Filtrar** cada título:
   - Clickbait honesto: o vídeo entrega exatamente o que o título promete.
   - Não usar a palavra "geografia" nem jargão.
   - Nome do lugar no título ou entre parênteses no fim, para busca (ex.: "(Sete Quedas)").
   - **Distância de concorrentes:** comparar com os títulos de `concorrencia.md`. Se repetir a estrutura e as palavras principais de um vídeo existente do mesmo tema (ex.: "o gigante que o Brasil afogou" vs. "a cachoeira gigante que o Brasil afogou"), descartar.
   - Até 70 caracteres de preferência (cabe no celular).
4. **Dois ou três conceitos de capa**, variando uma coisa só entre eles (texto, ou foco visual, ou cor), para poder testar depois no Test & Compare:
   - No máximo 4 palavras grandes em Archivo Black; preferir um número ou uma pergunta curta.
   - **Não repetir o título**: a capa completa o título.
   - Um único foco visual do mapa, legível em 168×94 px; o anel turquesa marca o "ponto cego" quando fizer sentido.
   - Canto inferior direito livre (duração do vídeo).
   - Fundo escuro da paleta e contraste alto.
5. **Recomendar** uma combinação título + capa, com o motivo, e mostrar 2 reservas para trocar se o CTR ficar abaixo de 5% em 48 h.
6. **Aguardar aprovação** do usuário. Depois gravar `videos/NN-nome/embalagem.md` (aprovado, reservas, data).
7. **Gerar a capa** com `videos/NN-nome/capa.py` (1280×720, PNG), reaproveitando os dados do `filme.py` e o `ferramentas/motor.py`. Conferir a imagem e uma versão reduzida para 168×94 (`cv2.resize(..., (168, 94), interpolation=cv2.INTER_AREA)`) antes de entregar.

## Saída esperada para o usuário

- Tabela com os títulos filtrados (família, caracteres, observação).
- Os conceitos de capa descritos em 1 a 2 linhas cada.
- A recomendação e a pergunta de aprovação.

## Cuidados

- Todo número de título ou capa passa pela skill `checagem-fatos`.
- Nada de rostos, setas vermelhas gratuitas ou promessas que o vídeo não cumpre: a política de metadados enganosos se aplica (ver `reports/Políticas do YouTube para o canal.md`).
