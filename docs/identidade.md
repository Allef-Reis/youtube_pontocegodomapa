# Identidade do canal

- **Nome:** Ponto Cego do Mapa
- **@:** `@PontoCegodoMapa` (criado em 26/12/2026)
- **Promessa:** mostrar o que ninguém repara no mapa.
- **Formato:** vídeo horizontal de 7 a 12 minutos, um a cada 15 dias.
- **Onde:** YouTube primeiro. TikTok e Instagram ficam para depois.

## Descrição para colar no YouTube

> Todo mapa tem um ponto cego: um lugar que todo mundo vê e quase ninguém repara.
>
> Aqui, cada vídeo parte de uma pergunta. Por que quase metade do Brasil é tão vazia? Como uma das maiores cachoeiras do mundo desapareceu? Por que o maior rio do planeta não tem ponte?
>
> A resposta vem com mapas animados, dados e história, em português e sem complicação.
>
> Fontes na descrição de cada vídeo. A narração usa voz sintética.

## Voz

Voz provisória: **Alex** (Kokoro, `pm_alex`), velocidade 0,96. A ideia é avaliar a voz clonada do próprio autor mais para a frente.

## Personalidade (definida em 26/12/2026)

- **Tom:** contador de histórias. Cada vídeo começa por uma pessoa, uma cena ou um lugar concreto. Os números vêm depois, para responder ao que a história levantou.
- **Lugar de fala:** alguém de cidade grande do Sudeste/Sul. As comparações vêm do dia a dia de quem vive em metrópole: trânsito, prédio, aluguel e fila.
- **Voz:** Alex narra. A opinião e o fecho são gravados pelo autor, com a voz dele. No roteiro, essas falas aparecem como `[AUTOR]`.
- **Assinatura:** "a conta na tela". Em todo vídeo, uma conta é feita passo a passo sobre o mapa, com os números da fonte.
- **Evitar:** listas genéricas, frases de efeito vazias, abertura e trilha iguais às do vídeo anterior e lembranças inventadas.

## Visual

| Uso | Cor |
| --- | --- |
| Fundo | `#070E1A` |
| Terra | `#16283F` |
| Luzes e destaque principal | `#FFCE7A` |
| Região em foco | `#70DCCD` |
| Rios e litoral | `#6EBEFF` |
| Texto | `#F0F4FA` |

Títulos em **Archivo Black**, textos em **Inter**. Para celular, usar letras maiores que as do piloto.

## Banner e foto

Gerados por `canal/marca.py`, que salva em `canal/saida/`. O mapa mostra as sedes dos 5.570 municípios do Censo 2022, e o brilho de cada ponto cresce com a população. O anel turquesa no meio da Amazônia é o "ponto cego". A mesma imagem da foto serve de marca d'água.

## Configurações do Studio (26/12/2026)

- País: Brasil. Moeda: BRL. Palavras-chave do canal preenchidas.
- Público: não é conteúdo para crianças.
- Padrões de upload: vídeo privado, categoria Educação, idioma Português (Brasil), moderação básica de comentários e descrição-modelo com capítulos, fontes e aviso de voz sintética.
- Falta: verificar o telefone, para liberar miniaturas personalizadas e vídeos com mais de 15 minutos.

## Revisão das imagens antes do upload (26/12/2026)

Leitura do Claude, para o autor decidir:

- **Batem com a proposta:** nome, promessa, paleta, letras e área segura do banner. O anel turquesa funciona como assinatura, porque marca "o ponto que ninguém repara". Ele serve para os 30 roteiros, e não só para o vazio amazônico.
- **Ajuste antes de subir:** a cor **Terra** (`#16283F`) não está sendo usada. Sem o contorno do Brasil, o oeste da Amazônia some, e o anel parece estar fora do mapa. Na foto em 98 px isso fica pior. Preencher a terra resolve, e aproxima a marca dos mapas dos vídeos, que vão precisar de contorno, rios e fronteiras (roteiros 9, 11, 16, 22 a 24).
- **Regra para as capas dos 30 vídeos:** mesmo fundo e mesma terra; o anel turquesa no lugar do vídeo (Sete Quedas, Sergipe, Noronha…); no máximo 4 palavras em Archivo Black; nada de rosto nem de foto de banco.
- **Feito em 26/12 (aguardando aprovação do autor):** `canal/marca.py` agora pinta a terra com a cor Terra, as divisas dos estados (só no banner) e um litoral suave em `#6EBEFF`. O contorno vem do `click_that_hood` (`dados/baixados/brazil-states.geojson`). O mapa do banner caiu de 322 para 310 px para a terra caber na área segura. As versões anteriores ficaram em `canal/saida/*_antes.png`, e as comparações em `canal/saida/comparar_*.png`.
- **Pendente:** verificar o telefone no Studio para liberar a miniatura personalizada.
