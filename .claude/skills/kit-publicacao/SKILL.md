---
name: kit-publicacao
description: Gera o kit de publicação de um vídeo longo do Ponto Cego do Mapa (videos/NN/publicacao.md): título e reservas, descrição com capítulos exatos dos tempos reais, fontes, créditos obrigatórios, tags, hashtags, comentário fixado, campos do Studio e checklist. Use quando o render final estiver pronto, ou depois de qualquer mudança na voz que mexa nos tempos.
---

# Kit de publicação

Modelo: `videos/02-sergipe/publicacao.md`. Passo a passo do Studio para o autor: `docs/upload.md`. Regras: `reports/Políticas do YouTube para o canal.md`.

## Gerar a partir dos dados, não de memória

1. **Capítulos**: um por bloco com título, do `cache/tempos.json` (`inicio` da primeira fala do bloco), arredondado para baixo em segundos. O primeiro é sempre `0:00`; mínimo 3 capítulos, cada um com pelo menos 10 s.
2. **Título**: o aprovado no `embalagem.md`, mais as 2 reservas para trocar se o CTR ficar abaixo de 5 % em 48 h.
3. **Descrição**:
   - 2 primeiras linhas fortes (aparecem antes do "mais"), sem repetir o título;
   - capítulos; pergunta para comentar; fontes do `fatos.md` como texto (links só clicam depois que o canal libera);
   - créditos obrigatórios: "© colaboradores do OpenStreetMap" se usar OSM; aviso literal do Copernicus se usar o DEM; IBGE (malhas, Censo);
   - aviso: "A narração deste vídeo usa voz sintética.";
   - 3 a 5 hashtags no fim.
4. **Tags**: 10 a 15, do tema para o geral, sem nomes de concorrentes.
5. **Comentário fixado**: pergunta fácil de responder, ligada ao vídeo, em até 2 linhas.
6. **Campos do Studio**: não é para crianças; conteúdo alterado ou sintético **Não** (mapas por código e voz sintética genérica); categoria Educação; idioma e legenda pt-BR com `saida/legenda.srt`; tela final com o próximo vídeo e inscrição; playlist da série.

## Conferência (sem pedir ao autor)

- Descrição até 5.000 caracteres e sem `<` nem `>` (o Studio recusa).
- Capítulos batendo com os tempos do mp4 final (`ffprobe` da duração; último capítulo antes da tela final).
- Toda fonte citada na tela aparece na descrição.
- Ao autor, entregar só: arquivos a subir (mp4, legenda, capa) e o `publicacao.md` pronto para copiar.
