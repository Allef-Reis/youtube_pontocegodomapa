# Técnicas e ferramentas para vídeos de mapas animados em Python (estado em dez/2026)

Nota de método: fiz cerca de 16 buscas. Licenças, a API do IBGE, o geobr, o Test & Compare e o van Wijk têm fonte citada. As técnicas de renderização (easing, hillshade, bloom, filtros do ffmpeg, manim, datashader) aparecem em "Inferências" como conhecimento técnico corrente, **não verificado nesta pesquisa**. Os links de documentação dessas técnicas estão listados para conferir, mas não foram abertos.

---

## 1. Linguagem visual dos grandes canais de mapa (câmera, relevo, basemap, tipografia, efeitos)

### Takeaway
Quatro coisas fazem o salto de qualidade: câmera com easing e zoom-pan ótimo (van Wijk), relevo sombreado sob o mapa, basemap de cor natural com licença limpa e acabamento (halo nos rótulos, glow, grão, color grading). Para basemap comercial, use Natural Earth (domínio público) e Copernicus DEM (livre, com atribuição). O Sentinel-2 cloudless da EOX **não** é livre para uso comercial.

### Cited Findings
- **Natural Earth (rasters e vetores) é domínio público.** Não precisa de permissão e o crédito é opcional ("Made with Natural Earth"). Inclui relevo sombreado em cinza derivado de SRTM Plus e o raster "Natural Earth I/II with Shaded Relief" em paleta natural, nas escalas 1:10m e 1:50m — [Wikipedia: Natural Earth](https://en.wikipedia.org/wiki/Natural_Earth); [OSGeo Live overview](https://live.osgeo.org/en/overview/naturalearth_overview.html); [NE 10m raster downloads](https://www.naturalearthdata.com/downloads/10m-raster-data); [NE II with Shaded Relief](https://naturalearthdata.com/?p=692)
- O catálogo da EEA lembra que o Natural Earth é um produto gráfico derivado, com retoques manuais, e não um dado de medição — [EEA catalogue](https://sdi.eea.europa.eu/catalogue/srv/api/records/8d75bac9-3773-4c1e-97dc-3a4825a601f0)
- **Copernicus DEM GLO-30 (30 m):** licença gratuita, mundial e sem limite de tempo. Ao divulgar ao público, é preciso citar "© DLR e.V."; se o dado for modificado (hillshade conta), vale um aviso de que foi produzido a partir do WorldDEM-30. Alguns tiles de poucos países ficaram restritos (Armênia e Azerbaijão foram liberados em dez/2023). O Brasil não está entre os restritos — [Licença COPDEM-30 (PDF)](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf); [Google Earth Engine catalog](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30_2024_1); [ESA: dataset freely available](https://sentinels.copernicus.eu/-/copernicus-dem-30-metre-dataset-now-freely-available); [AWS registry](https://aws.amazon.com/marketplace/pp/prodview-yl3hc4awgb5pu)
- **Sentinel-2 cloudless (EOX):** o uso não comercial é CC BY-NC-SA 4.0. O uso comercial exige a "EOX Commercial Attribution-RestrictedUse 1.2 License", contratada com a EOX (cloudless@eox.at). A edição de 2016, a primeira, era CC BY 4.0, mas as atuais não são. A linha de crédito é "Sentinel-2 cloudless - https://s2maps.eu by EOX IT Services GmbH (Contains modified Copernicus Sentinel data [ano])" — [EOX license](https://cloudless.eox.at/documentation/license); [license non-commercial](https://cloudless.eox.at/license-non-commercial); [EOX 2017 post](https://eox.at/2017/08/sentinel-2-global-cloudless-mosaic); [GitHub issue WorldWind](https://github.com/WorldWindEarth/explorer/issues/75)
- **NASA Blue Marble:** as fontes se contradizem. A página atual de diretrizes da NASA diz que a imagética da NASA "não está em domínio público". Páginas antigas (Visible Earth e Earth Observatory) dizem que ela não tem copyright e só pedem o crédito "NASA". O uso editorial em obras não promocionais é amplamente permitido — [NASA guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/); [Visible Earth terms (espelho)](https://public.data.npolar.no/quantarctica/Quantarctica/Basemap/World/1st_ReadMe_NASA_BlueMarbleNextGeneration_NASA%20Visible%20Earth%20Terms%20of%20Use.htm); [Earth Observatory FAQ](https://www.earthobservatory.nasa.gov/faq)
- **Zoom-pan ótimo:** o `d3.interpolateZoom` implementa van Wijk & Nuij ("Smooth and efficient zooming and panning"). Cada vista é um vetor `[cx, cy, width]`, o parâmetro `rho` (padrão √2) controla a curvatura e o interpolador devolve uma duração recomendada proporcional ao comprimento do caminho. O método minimiza o custo perceptual e mantém contínuas posição e velocidade — [d3-interpolate zoom](https://d3js.org/d3-interpolate/zoom); [Observable: smooth zooming](https://observablehq.com/notebook-kit/ex/d3/smooth-zooming)
- **Limitação do van Wijk:** a trajetória viola a suavidade no início e no fim da animação, ou seja, arranca e para de forma seca. Reach & North propõem uma variante em espaço hiperbólico, suave e interrompível — [arXiv 1801.09358](https://arxiv.org/pdf/1801.09358)
- **Hillshade no Blender por script:** o projeto `StyXman/blender_hilllshading` é uma versão roteirizada do tutorial de relevo de Daniel Huffman. O BlenderGIS importa GeoTIFF DEM, shapefile e OSM, e funciona sem GDAL. Quase toda operação da interface é scriptável via `bpy`, mas os workshops antigos são de antes do Blender 2.8 e usam API defasada — [blender_hilllshading](https://www.github.com/StyXman/blender_hilllshading); [Automating blender hillshading](https://www.grulic.org.ar/~mdione/glob/posts/automating-blender-based-hillshading-with-python/); [BlenderGIS README](https://raw.githubusercontent.com/domlysz/BlenderGIS/master/README.md); [BlenderGIS: Import DEM](https://github.com/domlysz/BlenderGIS/wiki/Import-DEM-grid); [ICC 2017 workshop](https://github.com/ptabriz/ICC_2017_Workshop)
- O USGS publicou um fluxo de relevo e rios renderizados no Blender ("topo-riv-blender"), referência de qualidade para tomadas 3D de bacias (ANA/Paraná, por exemplo) — [USGS water data blog](https://waterdata.usgs.gov/blog/topo-riv-blender/)

### Inferences
(Conhecimento técnico corrente; as técnicas não foram verificadas nesta rodada.)

- **Câmera:**
  - Troque interpolação linear por easing `easeInOutCubic` ou `easeInOutSine` em todo movimento.
  - Para saltos grandes (Brasil → município), use van Wijk.
  - O algoritmo cabe em cerca de 20 linhas de numpy:
    - `u0=0`, `u1=|c1-c0|`, `w0`, `w1`;
    - `b_i = (w1²-w0²±rho⁴·u1²)/(2·w_i·rho²·u1)`;
    - `r_i = ln(-b_i+√(b_i²+1))`;
    - `S=(r1-r0)/rho`;
    - `u(s) = w0/rho² · (cosh(r0)·tanh(rho·s+r0) - sinh(r0))`;
    - `w(s) = w0·cosh(r0)/cosh(rho·s+r0)`.
  - Aplique easing sobre `s` para corrigir o início e o fim secos que Reach & North apontam.
  - Esforço: baixo (meio dia).
- **Parallax e 2.5D:**
  - Separe as camadas (relevo, polígonos, rótulos, UI) e desloque cada uma a uma velocidade diferente.
  - Para inclinação, aplique `cv2.warpPerspective` ao quadro do mapa (tilt de 20–35°) antes da UI.
  - É barato e dá sensação de 3D sem Blender. Esforço: baixo.
- **Hillshade em numpy:**
  - Calcule o gradiente do DEM com `np.gradient` e depois `hs = cos(zen)·cos(slope) + sin(zen)·sin(slope)·cos(az - aspect)`.
  - Combine em modo multiply (opacidade de 30–50%) sobre as cores das camadas.
  - Para um visual "Swiss style", misture 2 ou 3 azimutes (315°, 270°, 0°).
  - Fonte de DEM: Copernicus GLO-30, ou GLO-90 para o Brasil inteiro, reprojetado com rasterio.
  - Esforço: baixo a médio.
- **Rótulos:**
  - Desenhe um halo com `cairo` (`text_path` + `stroke` largo na cor do fundo, depois `fill`).
  - Para evitar colisões, faça um greedy por prioridade (população/importância) e teste interseção de bounding boxes com `shapely.STRtree`, com 4 a 8 posições candidatas por ponto.
  - Esforço: médio.
- **Revelação de linhas (rios, fronteiras, rotas):**
  - Em cairo, use `set_dash([L*t, L])`.
  - Em shapely, use `line.interpolate()` / `substring(line, 0, t*length)`.
  - Desenhe a ponta brilhante com um pequeno glow.
- **Glow e bloom:**
  - Recorte os pixels acima de um limiar, aplique `cv2.GaussianBlur` em 2 ou 3 raios e some em modo screen.
  - Grão: ruído gaussiano de 2–4%, novo a cada quadro.
  - Vinheta e color grading via LUT 3D (`ffmpeg lut3d=file.cube`).
- **Motion blur:**
  - Renderize N sub-quadros por quadro (de 4 a 8) e tire a média em numpy. Fica mais limpo que `minterpolate`.
  - Alternativa barata: `ffmpeg -vf "tmix=frames=3"`.
- **Extrusão 3D (spike maps, barras de população):** projete a base em 2D e desenhe triângulos ou prismas com altura proporcional, ordenados de trás para frente (painter's algorithm). Em escala maior, use Blender.
- **Choropleth e dot density:**
  - Choropleth com classes por quantis ou Jenks (`mapclassify`) e paletas sequenciais (viridis/cividis, acessíveis a daltônicos).
  - Dot density com `datashader` (um ponto = N pessoas, sorteio dentro do polígono com `shapely`).

### Gaps
- Não achei uma análise publicada do pipeline de canais específicos (RealLifeLore, Geography Now, Atlas Pro, MapMen). Muitos usam GeoLayers (After Effects) ou Blender, mas sem fonte nesta rodada.
- O status atual da Blue Marble para uso comercial em vídeo ficou ambíguo, porque as páginas da NASA se contradizem. Para evitar a dúvida, prefira Natural Earth com hillshade do Copernicus.
- Não verifiquei se a edição de 2016 do Sentinel-2 cloudless (CC BY 4.0) ainda pode ser baixada e usada comercialmente.

---

## 2. Ferramentas Python (renderização 2D/3D, vídeo, desempenho)

### Takeaway
Manter o pycairo como motor 2D é razoável. O skia-python costuma ser mais rápido, mas não existe benchmark direto entre os dois bindings. O maior ganho de velocidade vem de multiprocessing por quadro, cache de camadas estáticas e pipe direto para o ffmpeg. Blender (bpy) entra só para tomadas 3D de relevo.

### Cited Findings
- **skia-python** é um binding pybind11 com wheels prontas (`pip install skia-python`), CPython 3.8–3.13, inclusive Windows x86_64 — [PyPI skia-python](https://pypi.org/project/skia-python); [GitHub kyamagu/skia-python (fork)](https://github.com/HinTak/skia-python)
- Comparações gerais apontam o Cairo como mais simples, mais bem documentado e "device-independent", e o Skia como "um pouco mais rápido", sobretudo com GPU. A diferença depende muito das opções de antialiasing, então o certo é medir no próprio workload — [wxPython discuss](https://discuss.wxpython.org/t/skia-vs-cairo-for-wxpython/35271); [Cairo mailing list (antialias)](https://lists.freedesktop.org/archives/pixman/2011-February/000989.html)
- Sinal de tendência: o WebKitGTK/WPE trocou o Cairo pelo Skia na renderização 2D — [Igalia blog](https://blogs.igalia.com/carlosgc/tag/cairo/)
- O BlenderGIS e o `bpy` permitem roteirizar a importação do DEM, o material, a escala Z e o render em Cycles. O tutorial de Berkeley mostra que o ângulo do sol é controlado pela rotação — [Berkeley Blender tutorial](https://multimedia.journalism.berkeley.edu/tutorials/blender/); [BlenderGIS](https://raw.githubusercontent.com/domlysz/BlenderGIS/master/README.md)
- Não achei documentação oficial do BlenderGIS em modo `blender --background --python`. Há relatos de erro de argumentos quando a chamada é montada de forma incorreta — [busca; sem fonte primária](https://github.com/domlysz/BlenderGIS/wiki/Import-DEM-grid)

### Inferences
(Não verificadas nesta rodada; a documentação para conferir vem ao fim da lista.)

- **Arquitetura de render recomendada:**
  1. Pré-renderize em PNG/numpy, uma vez, as camadas estáticas (hillshade, oceano, polígonos de fundo) em resolução 2× a 4× maior que a tela (por exemplo 4K–8K). Cada quadro só recorta e reamostra (`cv2.warpAffine` com `INTER_AREA`/`LINEAR`).
  2. Desenhe só os elementos dinâmicos em cairo, com superfície ARGB32 → `np.frombuffer`.
  3. Paralelize com `multiprocessing.Pool` por bloco de quadros. Cada worker grava num pipe ffmpeg próprio (segmentos), concatenados no fim com o `concat` demuxer.
  4. Envie quadros brutos direto: `ffmpeg -f rawvideo -pix_fmt bgra -s 1920x1080 -r 30 -i - -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p`. Isso evita gravar PNGs.
  5. Para o upload no YouTube, prefira CRF 14–18 ou um bitrate alto. Subir em 1440p (2560×1440) faz o YouTube usar o codec VP9/AV1 e preserva melhor linhas finas e gradientes (prática conhecida de criadores, não verificada).
- **ManimCE** (licença MIT) é bom para "a conta na tela": `MathTex`, `TransformMatchingTex` e `DecimalNumber` com `ChangeDecimalToValue`. Renderize com fundo transparente (`--transparent`, saída .mov ProRes 4444 ou PNGs) e componha no ffmpeg com `overlay`. Esforço: médio.
- **datashader** para dot density de milhões de pontos (censo), **matplotlib+cartopy** só para estáticos e checagens, **pydeck/deck.gl** offline exige navegador headless (pesado; não recomendado para esse pipeline).
- **moderngl** só compensa se o render passar de cerca de 1 s por quadro. Ele dá bloom, blur e tilt na GPU, com mais complexidade.
- **PyAV** dá controle fino de encoding pelo próprio Python, mas o pipe para o ffmpeg já atende. **MoviePy** é lento para 1080p longo.
- **Filtros úteis do ffmpeg:**
  - `xfade` (transições);
  - `zoompan` (Ken Burns em imagens estáticas, com tremor; prefira o zoom próprio em numpy);
  - `minterpolate` (motion blur ou interpolação; lento e com artefatos em linhas finas);
  - `tmix`, `lut3d`, `unsharp`, `subtitles`/`ass`.
- **Documentação para conferir:**
  - https://ffmpeg.org/ffmpeg-filters.html
  - https://docs.manim.community
  - https://datashader.org
  - https://pycairo.readthedocs.io
  - https://kyamagu.github.io/skia-python
  - https://docs.blender.org/api/current/

### Gaps
- Faltou um benchmark real de skia-python contra pycairo em polígonos com antialiasing. Sugestão: medir no próprio pipeline (100 quadros de um mapa do Brasil com 5.570 municípios).
- Não confirmei a receita headless do BlenderGIS em Blender 4.x.

---

## 3. Projeções e generalização para zooms do Brasil

### Takeaway
Para o Brasil, as malhas oficiais vêm em SIRGAS 2000 (EPSG:4674). Para animar, reprojete para uma projeção métrica e simplifique a geometria por nível de zoom. A interpolação de câmera ideal é a de van Wijk (seção 1).

### Cited Findings
- O geobr entrega dados em SIRGAS 2000 (CRS 4674) e, por padrão, na escala 1:250.000 — [CRAN geobr read_municipality](https://search.r-project.org/CRAN/refmans/geobr/html/read_municipality.html); [geobr reference](https://ipeagit.github.io/geobr/reference/read_municipality.html)
- A função do R tem `simplified = TRUE` por padrão, ou seja, já existe uma versão generalizada pronta — [CRAN geobr refman](https://cloud.r-project.org/web/packages/geobr/refman/geobr.html)
- A API de malhas do IBGE tem o parâmetro `qualidade` (níveis de resolução) — [IBGE API malhas v3](https://servicodados.ibge.gov.br/api/docs/malhas?versao=3)

### Inferences
- **Projeção:**
  - Para o país inteiro, use a Cônica Equivalente de Albers da América do Sul, com paralelos-padrão em torno de −2° e −22° e meridiano central −54° (há definições "SIRGAS 2000 / Brazil Albers" e "Policônica" no epsg.io), ou a Policônica do IBGE.
  - Em zoom estadual ou municipal, use UTM SIRGAS 2000 da zona (EPSG 31978–31985) ou uma Transversa de Mercator local.
  - Num zoom contínuo do país até o município, mantenha uma projeção só (Albers) para não "pular" no meio. Abaixo de cerca de 500 km a distorção é desprezível.
- **Simplificação por zoom:**
  - Gere 3 ou 4 níveis com mapshaper (`-simplify visvalingam weighted 5% keep-shapes`). O mapshaper preserva a topologia, e fronteiras vizinhas não abrem frestas; o `shapely.simplify` isolado não garante isso.
  - Em Python, `topojson` (pacote) com `toposimplify` também preserva a topologia.
  - Escolha o nível pela regra "tolerância ≈ 0,5 px na escala atual" e faça crossfade de 0,3 s entre níveis para esconder a troca.

### Gaps
- Não busquei fontes sobre o EPSG exato do Albers Brasil nem um comparativo de projeções para vídeo. Confira no epsg.io antes de fixar.

---

## 4. Áudio: TTS pt-BR, clonagem de voz, loudness, ducking, sound design e música

### Takeaway
O Kokoro (Apache 2.0) continua sendo uma base comercialmente segura, mas tem só três vozes pt-BR. XTTS-v2 e F5-TTS **não** servem para uso comercial (pesos com licença não comercial). O ElevenLabs só é comercial em plano pago, e a clonagem exige ser a própria voz ou ter autorização. Para a mixagem: normalização em duas passagens com `loudnorm` a −14 LUFS e música de 18 a 22 dB abaixo da voz.

### Cited Findings
- **Kokoro-82M:** pesos e voicepacks em Apache 2.0. O pt-BR usa o código de idioma `'p'`, com as vozes `pf_dora`, `pm_alex` e `pm_santa` — [HF hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M); [PyPI kokoro](https://pypi.org/project/kokoro/); [tutorial Kokoro pt](https://thomazrb.github.io/posts/python-tts-kokoro)
- Existe um Kokoro de português europeu (`kokoro_tts_eu_pt`, Apache 2.0) que avisa explicitamente que **não** serve para pt-BR — [HF logus2k/kokoro_tts_eu_pt](https://huggingface.co/logus2k/kokoro_tts_eu_pt)
- **XTTS-v2:** a Coqui Public Model License só permite uso não comercial do modelo **e das saídas**, e atividade que gera receita não conta como não comercial. Com o fim da Coqui, o status ficou "em limbo" — [HF coqui/XTTS-v2 LICENSE](https://huggingface.co/coqui/XTTS-v2/commits/v2.0.3/LICENSE.txt); [GitHub discussion #4145](https://github.com/coqui-ai/TTS/discussions/4145)
- **F5-TTS:** o código é MIT, mas os pesos pré-treinados são CC-BY-NC-4.0 por causa do dataset Emilia (mudança de out/2024) — [GitHub SWivid/F5-TTS](https://github.com/SWivid/F5-TTS); [README](https://raw.githubusercontent.com/SWivid/F5-TTS/main/README.md)
- **Piper pt_BR "faber":** o model card diz CC0 (dataset NabuCasa) e fine-tune a partir da voz inglesa lessac. O repositório geral está marcado como MIT — [HF piper-voices faber MODEL_CARD](https://huggingface.co/rhasspy/piper-voices/blob/refs%2Fpr%2F11/pt/pt_BR/faber/medium/MODEL_CARD)
- **ElevenLabs:**
  - O plano gratuito não tem licença comercial e exige atribuição ("elevenlabs.io" no título).
  - Os planos pagos incluem licença comercial (exceto Beta Services), válida por tempo indeterminado para o que foi gerado durante a assinatura.
  - A clonagem só vale para a própria voz ou para uma voz que você tenha autorização de usar.
  - [ElevenLabs: Can I publish](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform); [ElevenLabs Terms](https://elevenlabs.io/terms-of-use)
- **Loudness:**
  - −14 LUFS é o alvo citado para YouTube e Spotify. Vários guias recomendam de −14 a −16.
  - O `loudnorm` de passagem única usa modo dinâmico e pode "bombear" o som. O certo são duas passagens: medir (`loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json`) e aplicar os valores medidos com `linear=true`.
  - O `ffmpeg-normalize` automatiza o processo, e o filtro `ebur128` serve para verificar o resultado.
  - [Wikipedia: Audio normalization](https://en.wikipedia.com/wiki/Audio_normalization); [dev.to two-pass loudnorm](https://dev.to/masonwritescode/two-pass-loudness-normalization-with-ffmpeg-loudnorm-the-right-way-1nm3); [dev.to loudnorm guide](https://dev.to/javidjamae/ffmpeg-loudnorm-filter-ebu-r128-loudness-normalization-guide-15d4); [ffmpeg-normalize](https://pypi.python.org/pypi/ffmpeg-normalize)
- Regra prática citada por um só guia: música de 18 a 22 dB abaixo da voz — [getly guide](https://www.getly.store/store/takumi30320-studio-mxuvv8pz/posts/how-to-normalize-youtube-shorts-reels-audio-to-14-lufs-using-ffmpeg-mxuyct1j)
- **YouTube Audio Library:** as faixas baixadas de lá não recebem reivindicação do Content ID. Há faixas "Attribution not required" e faixas Creative Commons, que exigem crédito na descrição (o próprio Studio copia o texto) — [YouTube Help 3376882](https://support.google.com/youtube/answer/3376882)

### Inferences
- **Melhorar o Kokoro sem trocar de modelo:**
  - Gere frase por frase, com pausas controladas (silêncio de 150–400 ms conforme a pontuação).
  - Mantenha um dicionário de pronúncia por respelling: "Sete Quedas", siglas soletradas, números por extenso ("1.200" → "mil e duzentos").
  - Misture estilos de voz (os voicepacks são tensores: `0.7*pm_alex + 0.3*pm_santa`) para criar uma voz própria do canal.
  - Ajuste `speed` (0,95–1,05) por trecho para dar ênfase.
  - Pós-processe com EQ leve (high-pass em 80 Hz e presença em +2 dB perto de 3–5 kHz), de-esser e compressão suave: `ffmpeg acompressor=threshold=-18dB:ratio=3:attack=5:release=80`.
- **Clonar a voz do autor de forma comercialmente limpa:**
  - Use o ElevenLabs pago (Professional Voice Cloning), sendo a voz do próprio autor.
  - Ou faça fine-tune de Piper/VITS com dados próprios (cerca de 1–2 h de gravação). A licença depende só dos seus dados e do modelo-base: o checkpoint do faber é CC0 e o lessac é de outro dataset, então confira.
  - XTTS e F5 ficam fora para monetização.
- **Ducking no ffmpeg:**
  - `[music][voice]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=400[ducked]` e depois `amix`.
  - Ou faça ducking determinístico em numpy usando os timestamps do `narracao.json`, com envelope suave de 200 ms. Fica mais previsível.
- **Sound design procedural (numpy):**
  - **Whoosh:** ruído branco → filtro passa-banda com frequência varrida (de 300 Hz a 4 kHz) e envelope de ataque e decaimento, sincronizado ao movimento de câmera (duração = duração do movimento).
  - **Tick de UI:** senoide de 2–4 kHz com 10–30 ms e decaimento exponencial, a cada número que incrementa.
  - **Impacto no "número-revelação":** sub de 50–60 Hz com 300 ms mais um transiente de ruído.
  - Mixe os efeitos a cerca de −24 a −20 LUFS de curto prazo, abaixo da voz.
- **Música:**
  - Música procedural é viável (pads com acordes e arpejos lentos sintetizados em numpy/`pyo`), mas a qualidade percebida costuma ficar abaixo de faixas compostas por gente.
  - Rota híbrida: Audio Library ("Attribution not required") para cenas-chave e procedural para camas longas.

### Gaps
- Não verifiquei em fonte o Chatterbox Multilingual (Resemble AI, supostamente MIT, com pt), nem outros TTS de 2026 com pt-BR comercial (Kokoro v1.x com mais vozes, OpenAI/Google/Azure Neural pt-BR). Vale uma pesquisa específica.
- Não achei a documentação oficial do YouTube com o alvo exato de LUFS. O −14 vem da Wikipedia e de guias.
- Não confirmei a licença do dataset da voz lessac (base do faber) para uso comercial.

---

## 5. Legendas queimadas vs SRT, tipografia cinética e acessibilidade

### Takeaway
Use as duas: envie SRT/VTT ao YouTube (indexável, acessível, traduzível) e queime na imagem só os textos de destaque (números, termos-chave) como tipografia cinética, nunca a legenda inteira no vídeo longo. Nos Shorts, a legenda queimada palavra por palavra é o padrão.

### Cited Findings
- Não encontrei fontes primárias nesta rodada; tudo abaixo está em Inferências.

### Inferences
- O SRT gerado a partir do `narracao.json` (timestamps por frase do TTS) sai com sincronia perfeita e de graça. O YouTube indexa as legendas enviadas, e as automáticas em pt-BR erram nomes próprios de lugares.
- Legenda queimada no vídeo longo atrapalha quem já usa as legendas do YouTube (texto duplicado) e "suja" o mapa. Reserve o recurso para os números que são o argumento ("a conta na tela").
- **Tipografia cinética de números:**
  - Contador com easing (`easeOutExpo`) e dígitos tabulares (fonte com `tnum`, como Inter ou IBM Plex Sans) para o número não "dançar".
  - Separador de milhar no padrão brasileiro (1.234.567).
  - Unidade menor e mais leve que o número.
  - Tick sonoro a cada passo (seção 4).
- **Acessibilidade:**
  - Contraste de pelo menos 4,5:1 nos rótulos (verificável com a fórmula WCAG).
  - Paletas seguras para daltônicos (viridis/cividis, ColorBrewer) e nada de vermelho contra verde como única distinção.
  - Texto mínimo de cerca de 36 px a 1080p para leitura no celular.
  - Nos Shorts, mantenha tudo dentro da área segura vertical.

### Gaps
- Faltou dado de fonte confiável sobre o impacto de legenda queimada na retenção em vídeos longos.

---

## 6. Miniaturas programáticas e teste A/B (Test & Compare)

### Takeaway
O Test & Compare do YouTube testa até 3 títulos, miniaturas ou combinações dos dois e escolhe o vencedor pela **participação no tempo de exibição** (watch time share), não pelo CTR. Gerar 3 variantes de miniatura pelo próprio pipeline de mapas custa pouco e alimenta esse teste.

### Cited Findings
- Até 3 títulos ou miniaturas, ou combinações. Vence a variação com maior tempo de exibição, e "watch time share" é a porcentagem do tempo total de exibição gerada por cada variação — [YouTube Help 16391400](https://support.google.com/youtube/answer/16391400); [YouTube Help 13861714](https://support.google.com/youtube/answer/13861714)
- O YouTube explica que usa tempo de exibição em vez de CTR porque ele "inclui ambos" (clique e retenção). Ferramentas que otimizam só o CTR podem apontar outro vencedor — [YouTube blog](https://blog.youtube/creator-and-artist-stories/renes-top-five-june-14-2024/); [YouTube Help 16391400](https://support.google.com/youtube/answer/16391400)
- O teste de títulos chegou depois (fim de 2025, segundo guias). Os resultados vêm como "vencedor" ou "preferido"; "preferido" significa que a melhora não foi suficiente para declarar um vencedor com confiança. Testes rodam até cerca de 2 semanas — [Search Engine Journal: title testing](https://www.searchenginejournal.com/youtube-title-a-b-testing-rolls-out-globally-to-creators); [influencermarketinghub](https://influencermarketinghub.com/youtube-test-compare/)
- Há conflito: a Routenote fala em "watch time per impression", métrica diferente de watch time share. Vale conferir o tooltip atual do Studio — [Routenote](https://routenote.com/blog/youtube-expand-test-compare-how-to-use-it/)

### Inferences
- **Pipeline de miniatura** (reusa o renderizador):
  - Saída 1280×720 PNG (abaixo de 2 MB).
  - Um mapa recortado bem fechado no "ponto cego", com contorno grosso e glow.
  - No máximo 3 ou 4 palavras de texto, ou um número grande.
  - Uma seta ou um círculo.
  - Varie **uma** dimensão por vez entre as 3 variantes (por exemplo, com número × com pergunta × só o mapa) para aprender algo com o teste.
- Faça uma prévia de legibilidade renderizando a 168×94 px (tamanho no feed do celular) e veja se o texto ainda lê. Dá para automatizar uma "folha de contato" com as 3 variantes ao lado de miniaturas de concorrentes.
- Mantenha um registro dos testes (variante, resultado, vencedor ou preferido) para virar diretriz de marca.

### Gaps
- Sem fonte sobre os requisitos mínimos de elegibilidade do Test & Compare em 2026 (algumas versões exigiam recursos avançados no Studio ou acesso via desktop).

---

## 7. Dados abertos do Brasil para mapas (IBGE, geobr, OSM, MapBiomas, INPE, ANA)

### Takeaway
IBGE (API de malhas) e geobr (Ipea) cobrem as fronteiras oficiais. O MapBiomas permite uso comercial com CC-BY-SA e atribuição, mas a marca não pode ser usada comercialmente. O OSM é ODbL (atribuição "© OpenStreetMap contributors"; não verificado nesta rodada).

### Cited Findings
- **API de malhas do IBGE (v3, existe v4):**
  - Endpoint `https://servicodados.ibge.gov.br/api/v3/malhas/municipios/{id}`, com os parâmetros `periodo` e `qualidade`, e metadados em `/metadados`.
  - O parâmetro `formato` aparece na documentação dos endpoints de estados e regiões, mas não está claro na de municípios. Wrappers de terceiros usam `Accept: application/vnd.geo+json` para receber GeoJSON.
  - [IBGE API malhas v3](https://servicodados.ibge.gov.br/api/docs/malhas?versao=3); [v4](https://servicodados.ibge.gov.br/api/docs/malhas?versao=4); [ibge-br-mcp (terceiro)](https://glama.ai/mcp/servers/@SidneyBissoli/ibge-br-mcp/blob/6443da3b606068ac38325443a7339b122c3987d9/src/tools/malhas.ts)
- O IBGE também publica as malhas territoriais para baixar em bloco (municípios, regiões imediatas e intermediárias, UFs) — [IBGE malhas territoriais](https://ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/15774-malhas.html)
- O BNGB (Banco de Nomes Geográficos) tem API própria, útil para rotular localidades — [IBGE API BNGB](https://servicodados.ibge.gov.br/api/docs/bngb?versao=1)
- **geobr (Ipea), Python:**
  - `read_municipality(code_muni=..., year=...)` devolve um GeoDataFrame. Aceita `"all"`, uma sigla de UF ou um código IBGE (3550308 = São Paulo).
  - Desde a v1.0 usa GeoParquet.
  - Em SIRGAS 2000, escala 1:250.000.
  - [geobr GitHub](https://github.com/ipeaGIT/geobr); [PyPI geobr](https://pypi.org/project/geobr); [py intro](https://ipeagit.github.io/geobr/articles/python-intro/py-intro-to-geobr.html)
- **MapBiomas:** dados públicos e gratuitos, inclusive para uso comercial, sob CC-BY-SA, com citação no formato prescrito. A página de alertas fala em CC-BY. A marca e o logo não podem ser usados para fins comerciais, apenas para citar o projeto — [MapBiomas Terms of Use](https://sites.mapbiomas.org/conheca-o-mapbiomas/termos-de-uso/); [brasil.mapbiomas.org](https://brasil.mapbiomas.org/en/?p=779); [alerta terms](https://alerta.mapbiomas.org/en/termos-de-uso/); [brand guidelines](https://brasil.mapbiomas.org/en/?p=904)

### Inferences
- **CC-BY-SA do MapBiomas:** um vídeo que exibe um mapa derivado provavelmente é "obra adaptada". Na leitura mais conservadora, o share-alike se aplicaria ao *mapa derivado*, não ao vídeo inteiro. Na prática: crédito na tela e na descrição, sem usar o logo.
- **OSM (Overpass):** a licença é ODbL, e a atribuição "© OpenStreetMap contributors" deve ficar visível no vídeo e na descrição. Use Overpass para rios, estradas e ferrovias pontuais, e Geofabrik para extratos em massa.
- **INPE** (PRODES/DETER, queimadas via TerraBrasilis) e **ANA** (hidrografia e bacias via portal de metadados/SNIRH) costumam publicar como dados abertos governamentais, mas confira a licença de cada camada antes de usar.
- Fluxo recomendado: geobr (rápido, já simplificado) para protótipo, IBGE API ou malha oficial do ano vigente para o vídeo final, e o link registrado em `fontes`.

### Gaps
- Não busquei licenças de INPE (TerraBrasilis), ANA nem OSM nesta rodada, e não confirmei o parâmetro de formato GeoJSON para municípios na API v3/v4 do IBGE. Teste a chamada direto.
