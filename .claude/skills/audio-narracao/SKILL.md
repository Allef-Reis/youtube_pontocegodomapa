---
name: audio-narracao
description: Gera e confere o áudio de um vídeo do Ponto Cego do Mapa: narração Kokoro (pm_alex), pronúncia, gravações do autor, trilha procedural e mixagem final a -14 LUFS. Use ao gerar ou refazer a voz, quando o autor mandar gravações para videos/NN/autor/, ao criar a trilha.py de um vídeo novo, ou se algo soar errado.
---

# Áudio e narração

## Voz

- Voz do canal: Kokoro `pm_alex`, velocidade 0,96 (`ferramentas/voz.py`). Licença Apache 2.0, uso comercial ok. Não usar XTTS-v2 nem F5-TTS (licenças não comerciais).
- `python ferramentas/narrar.py videos/NN` gera `cache/voz.wav` e `cache/tempos.json`.
- **Pronúncia**: o dicionário comum é `ferramentas/pronuncia.json` (a variante com maiúscula é automática). Palavra própria do vídeo vai em `narracao.json` → `pronuncia`. Siglas que o sintetizador soletra errado, nomes indígenas e estrangeiros, unidades: conferir sempre.
- Para ouvir uma palavra isolada antes de gerar tudo: `python ferramentas/voz.py "texto" teste.wav`.

## Gravações do autor

- Arquivos em `videos/NN/autor/<id>.<m4a|mp3|wav>`, com o `id` da fala `"autor": true`.
- O `narrar.py` limpa sozinho (passa-alta 80 Hz, redução de ruído, silêncio das pontas, -18 LUFS). Depois de gravar: `python ferramentas/montar.py videos/NN nome --voz` e refazer os capítulos do `publicacao.md` com os tempos novos.
- Conferir: a gravação não pode estar clipada (pico perto de 0 dBFS antes da limpeza) nem ter mais de 2 s a mais que o texto sugerido sem motivo.

## Trilha

- `videos/NN/trilha.py` própria, gerada por código (sem direitos de terceiros), com `seed`, andamento e tom diferentes dos vídeos anteriores (skill anti-molde). Clima por capítulo, lido de `cache/tempos.json`.
- A mixagem do `montar.py` abaixa a trilha sob a voz (sidechain) e aplica o volume final em **duas passagens** (`motor.loudnorm2`): alvo -14 LUFS, pico -1,5 dBTP.

## Conferência final (sem pedir ao autor)

```bash
ffmpeg -hide_banner -nostats -i saida/nome.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|LRA|Peak):"
```

Esperado: I entre -14,5 e -13,5 LUFS; Peak até -1,0 dBFS. Ouvir (ou medir com `silencedetect`) a primeira fala, a pergunta do meio e o fecho.
