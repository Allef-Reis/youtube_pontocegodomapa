# Diário do canal

Registro do que foi conversado, decidido e deixado em aberto no projeto **Ponto Cego do Mapa**. Serve para consultar depois: por que algo foi feito de um jeito, o que já foi tentado e o que falta.

**Como usar**
- Uma entrada por dia de trabalho, da mais antiga para a mais nova. Horários de Brasília.
- Cada entrada tem: **O que foi feito**, **Decisões** (com o motivo), **Discutido** (o que foi considerado e não virou decisão) e **Pendências**.
- Ao fim de cada sessão de trabalho, o Claude acrescenta a entrada do dia. Decisões antigas não são apagadas: se mudarem, uma entrada nova registra a mudança e o motivo.
- Detalhes ficam nos documentos citados. O diário resume e aponta.

**Documentos de referência**
- [plano.md](plano.md): decisões de base, ordem de estreia, checklist e monetização.
- [identidade.md](identidade.md): nome, paleta, letras, persona e personalidade.
- [roteiros-30-videos.md](roteiros-30-videos.md): a pauta.
- [upload.md](upload.md): o que preencher no Studio.
- Relatórios em [reports/](../reports/): fatos de Sete Quedas, políticas do YouTube, canais de referência e skills.
- Skills do projeto em [.claude/skills/](../.claude/skills/).

---

## Painel: estado atual (atualizado em 27/12/2026)

| Item | Situação |
|---|---|
| Canal | @PontoCegodoMapa criado. Banner e foto com a malha do IBGE prontos em `canal/saida/` (subir de novo no Studio). |
| Telefone verificado | **Não.** Bloqueia a capa personalizada. |
| Vídeo 00 (piloto, trecho de 1 min) | Publicado como **público** em 26/12. Recomendação pendente: deixar não listado. |
| Vídeo 01, Sete Quedas | **Publicado** em 27/12 com o arquivo novo (malha do IBGE, título "Mais água que o Niágara..."). |
| Vídeo 02, Sergipe | Vídeo pronto com a malha do IBGE, voz Alex nas falas do autor. Falta o autor gravar `opiniao` e `fecho`. |
| Vídeo 03, cidades que viraram lago | Vídeo pronto e conferido (8min35s, -14,0 LUFS), capa A e kit de publicação. Voz Alex nas falas do autor; falta gravar `opiniao` e `fecho` até 07/01. |
| Skills do projeto | As 10 criadas em `.claude/skills/`: checagem-fatos, embalagem-ctr, radar-pauta, roteiro-ppp, anti-molde, mapa-animado, audio-narracao, kit-publicacao, derivar-shorts, pos-analise-48h. |
| Cronograma | `docs/cronograma.md`: longo a cada 15 dias (domingo 11h), próximo em 10/01 (vídeo 02). Radar de tendências às segundas. |
| Motor | Voo de van Wijk, curvas cúbica e quíntica, contador com algarismos fixos, volume em duas passagens, dicionário de pronúncia comum. |

---

## 26/12/2026 (sábado)

### Manhã: estrutura inicial (commit `9c1e094`)

**O que foi feito**
- Estrutura do repositório: `CLAUDE.md`, `README.md`, `docs/plano.md`, `docs/identidade.md`, `docs/roteiros-30-videos.md` com 30 roteiros.
- Dados dos 5.570 municípios do Censo 2022 (`dados/municipios_2022.csv`), fontes Archivo Black e Inter.
- Voz sintética Kokoro (`ferramentas/voz.py`) e o piloto `videos/00-piloto-brasil-vazio/` (trecho sobre o Brasil vazio).

**Decisões**
- Tema: perguntas sobre lugares, contadas com mapas. O tema de livros ficou de fora por exigir mais tempo.
- O autor não aparece. Tempo disponível: 4 a 6 horas por semana.
- Produção com o máximo de IA; a pergunta, a opinião e a aprovação final são do autor.
- Ordem de estreia: Sete Quedas (roteiro 21), Sergipe (roteiro 30), Brasil vazio (roteiro 1). O Brasil vazio não abre o canal porque vários canais já fizeram o tema.
- O segundo vídeo deve estar pronto antes de publicar o primeiro.

### Tarde: configuração do canal e primeiro envio

**O que foi feito**
- Roteiro de configuração do Studio. Banner (2048×1152) e foto (800×800) gerados por `canal/marca.py`, com o mapa de luzes dos municípios e o anel turquesa do "ponto cego".
- Perfil, descrição, marca d'água, país, palavras-chave, "não é para crianças" e padrões de upload configurados no Studio (categoria Educação, pt-BR, modelo de descrição com aviso de voz sintética).
- Pasta `canal/saida/` limpa: ficam só os arquivos oficiais.
- [upload.md](upload.md): mapa completo do que preencher ao subir um vídeo.
- Capa e legenda (`.srt`) do piloto. A legenda usa o campo `legenda` (algarismos) e a voz lê o campo `texto` (por extenso).

**Decisões**
- Vídeo sempre com narração; o arquivo sem voz é só base de edição.
- Conteúdo sintético: **"Não"** para mapas por código e voz sintética genérica.
- O autor publicou o piloto como **público**. Recomendação dada: voltar para não listado ou tirar o "[teste]" do título. Ficou sem resposta.

**Pendências**
- Verificar o telefone no Studio (capa personalizada).

### Tarde: vídeo 01, Sete Quedas (commit `d10bb33`)

**O que foi feito**
- Pesquisa aprofundada em quatro frentes (geografia e números, história e fronteira, últimos dias de 1982, Itaipu e quem perdeu). Relatório em `reports/Fatos sobre Sete Quedas.md`.
- Instalação do ffmpeg (WinGet) e do ambiente `.venv`.
- Narração, mapas com relevo Copernicus e lago do OSM, voz, trilha procedural e montagem.

**Decisões**
- O autor pediu o segundo vídeo "mais profissional, com mais conteúdo" e autorizou buscas aprofundadas e instalação de ferramentas.

### Fim da tarde: fluxo de produção e políticas

**O que foi feito**
- O autor colou um modelo de produção em 5 etapas (CTR-first). Ficou registrado na memória do projeto e passou a valer.
- Análise das políticas do YouTube: `reports/Políticas do YouTube para o canal.md`, com checklist de conformidade por vídeo.
- Vídeo 01 ajustado ao fluxo: gancho com pergunta, pergunta para comentário perto de 4:10, tela final de 20 s, crédito do OpenStreetMap na tela.

**Decisões**
- Fluxo em 5 etapas: embalagem aprovada antes do roteiro, gancho PPP nos primeiros 30 s, render 1080p30 com conferência de quadros, kit de publicação, Shorts e análise de 48 h.
- Mantidas as ferramentas do projeto (Kokoro, motor em Python/Cairo, paleta da identidade, pastas `videos/NN-nome/`) em vez das do modelo colado (edge-tts, Playwright).
- Vídeo 01: título "A cachoeira gigante que o Brasil afogou (Sete Quedas)" com a capa A ("SUMIU EM 14 DIAS", 1982 × hoje). *Mudou em 27/12, ver abaixo.*
- Políticas: crédito do OSM no canto do mapa e o aviso literal do Copernicus na descrição; fotos da Agência Brasil e de Itaipu não são livres para uso comercial; 3 a 5 hashtags; moderação rigorosa no vídeo de Sete Quedas (Avá-Guarani e fronteira).

**Discutido**
- Alavancas de crescimento: o risco de "conteúdo inautêntico" para canal com voz de IA, a importância da opinião do autor, divulgação em comunidades de Guaíra e do oeste do Paraná, séries e playlists, Shorts como porta de entrada (as horas dos Shorts não contam para a monetização), estoque de 2 ou 3 vídeos antes da estreia.
- Monetização: a partir de 1º/02/2027, 1.000 inscritos e 8.000 horas em 12 meses. A primeira meta realista é o nível de apoio dos fãs (500 inscritos, 3.000 horas).

### Noite: personalidade do canal e vídeo 02, Sergipe

**O que foi feito**
- Personalidade registrada em [identidade.md](identidade.md) e na memória do projeto.
- Vídeo 02 do zero: embalagem, pesquisa com fontes (`videos/02-sergipe/fatos.md`), roteiro (`roteiro.md`), narração com falas do autor, motor de mapas reutilizável (`ferramentas/motor.py`), montagem genérica (`ferramentas/montar.py`), filme, trilha própria, capa "CABE?" e kit de publicação.
- `ferramentas/narrar.py` passou a aceitar gravações do autor em `videos/NN-nome/autor/<id>.*`, com limpeza de ruído e nivelamento.

**Decisões**
- **Personalidade:** contador de histórias; olhar de quem vive em cidade grande do Sudeste ou Sul; a voz Alex narra e o autor grava só a opinião e o fecho no celular; assinatura do canal: **"a conta na tela"**. Nada de lembranças inventadas: o roteiro deixa espaço marcado para o autor.
- Vídeo 02: título "Coloquei 203 milhões de brasileiros no menor estado do país" com a capa A ("CABE?"). Roteiro aprovado.
- A pesquisa mudou a premissa: Sergipe com 203 milhões (9.257 por km²) seria menos apertada que Taboão da Serra (13.417). Isso virou a virada da história.
- Frases sem fonte foram reescritas (ex.: "maior metrópole" saiu; "Aracaju nasceu pensando nisso" virou "tem um detalhe curioso").

### Noite: malha oficial do IBGE (commit `90fed9d`)

**Decisões**
- Os contornos dos estados vinham do projeto Click That Hood, de licença não confirmada. Trocados pela **malha oficial do IBGE** (API de malhas v3) no vídeo 02, no vídeo 01 e no banner e na foto do canal. O piloto, já publicado, ficou como está.
- Um módulo único, `ferramentas/ibge.py`, baixa e entrega a malha para todos.

**Pendências**
- Ficaram fora do Git três arquivos soltos na raiz, de origem desconhecida: `tmp.pdf`, `mun_dens.json`, `uf_all.json`.

---

## 27/12/2026 (domingo)

### Manhã: upload do vídeo 01

**O que foi feito**
- O autor começou o upload do vídeo 01 no Studio e colou a descrição.
- Capítulos recalculados a partir dos tempos atuais da narração (0:00, 0:35, 1:39, 2:59, 4:35, 6:20, 7:38, 8:15).
- Os renders dos vídeos 01 e 02 com a malha do IBGE tinham parado quando a sessão anterior fechou.

**Discutido**
- A borda vermelha da descrição no Studio: não havia `<` nem `>`, e os 3.604 caracteres estavam dentro do limite. Ficou de o autor mandar a mensagem de erro, se houver.
- O YouTube não deixa trocar o arquivo depois de publicado: por isso o envio fica como rascunho até o arquivo com a malha do IBGE ficar pronto.

### Tarde: canais de referência e skills

**O que foi feito**
- Pesquisa em quatro frentes: canais internacionais, canais brasileiros, técnicas e ferramentas de mapa animado, crescimento e skills. Relatório: `reports/Canais de referência e skills.md`.
- Três skills do projeto criadas em `.claude/skills/`: **checagem-fatos**, **embalagem-ctr**, **radar-pauta**.
- Vídeo 01 renderizado com a malha do IBGE e o título novo. A conferência achou o crédito do rodapé encostando nas notas de fonte de cada cena: as notas subiram uma linha e o vídeo foi para um novo render.
- Vídeo 02 terminado com a malha do IBGE e conferido (8min21s, −14,1 LUFS).

**Decisões**
- **Vídeo 01 troca de título** para "Mais água que o Niágara: a cachoeira que o Brasil afogou (Sete Quedas)". Motivo: o anterior era quase igual a "Sete Quedas - O gigante que o Brasil afogou", do SSC Brasil (562 mil views em 3 meses). O cartão de título dentro do vídeo também mudou. A capa continua ("SUMIU EM 14 DIAS").
- **Skills próprias** em vez de instalar as da comunidade, que estão em beta e sem auditoria. Para analytics do canal, no futuro, um script próprio só de leitura.

**Discutido (do relatório)**
- Concorrentes diretos no Brasil: Capital Financeiro (511 mil inscritos; "Por que ninguém vive em..." passa de 1 milhão) e Mundo Entrópico (cresce rápido desde 2024). Nenhum faz "a conta na tela" nem usa dado oficial à vista.
- Referências internacionais: RealLifeLore (mediana de 1,3 mi por vídeo) e Map Men (2,4 mi com cerca de 6 vídeos por ano).
- Maior risco: os canais clonados de 2026, que repetem as mesmas perguntas e ficam com menos de 1.500 views. Um deles, "Mapa de Bolso", tem descrição quase igual à nossa. A defesa: ângulo próprio, conta e fonte na tela, voz do autor.
- Pauta: Sete Quedas pode abrir a série "lugares que o Brasil afogou" (roteiro 27 logo depois); o roteiro 3 (Acre) acabou de ser feito por outro canal; temas sem dono: enclaves, menor e maior município, Censo 2022, Brasil oceânico, fronteiras estranhas.
- Técnica: voz Kokoro é Apache 2.0 (uso comercial liberado); XTTS-v2 e F5-TTS não servem para canal monetizado; Sentinel-2 cloudless atual da EOX não é livre para uso comercial.

### Tarde: diário

**Decisões**
- Criado este diário. O Claude atualiza ao fim de cada sessão de trabalho.

### Tarde: vídeo 01 publicado

**O que foi feito**
- O autor subiu o arquivo novo do vídeo 01 (o de 27/12, 13:54).

**Decisões**
- **Mínimo de validações para o autor** a partir do vídeo 03. O Claude decide e confere sozinho o que for técnico ou verificável (fatos, quadros, legenda, capítulos, créditos, áudio, descrição, campos do Studio). O autor só: escolhe a pergunta, aprova título e capa num passo só, grava as falas [AUTOR] e publica.

### Fim da tarde: Shorts do vídeo 01

**O que foi feito**
- `ferramentas/shorts.py`: gera Shorts 1080×1920 a partir do vídeo longo e de um `shorts.json` (trechos, manchete, recorte do quadro, crédito). Layout: manchete no topo, o quadro recortado em 1500 px no centro, legenda grande embaixo e a chamada "Vídeo completo no link abaixo" no fim.
- Três Shorts do vídeo 01 em `videos/01-sete-quedas/saida/shorts/`: "14 dias" (43 s), "5 vezes o Niágara" (39 s) e "Ainda está lá" (40 s). Kit de publicação em `videos/01-sete-quedas/shorts.md`.
- `ferramentas/legenda.py` corrigido: não deixa mais blocos com 1 ou 2 palavras soltas ("Iguaçu juntos?", "Em 2025,"). Legendas dos vídeos 00, 01 e 02 refeitas.

**Decisões**
- Shorts com o quadro inteiro do mapa (recortado), não um corte vertical do centro, para manter texto e mapa juntos. O crédito do OSM é redesenhado no Short porque o recorte corta o canto original.
- Publicar um Short por dia, começando pelo "14 dias", sempre com "Vídeo relacionado" apontando para o vídeo longo.
- No título do terceiro Short, evitar a palavra "gigante" (parecida com o título do concorrente).

### Noite: motor e as 7 skills restantes

**O que foi feito**
- `ferramentas/motor.py`:
  - `trilho(..., voo='vanwijk', curva=quintica)`: voo de van Wijk e Nuij (o mesmo do d3), que afasta, atravessa e aproxima nos deslocamentos longos. O padrão continua `'log'`, então os vídeos 01 e 02 não mudam.
  - Curvas `cubica` e `quintica` para câmera.
  - `contador()` e `spr_num()`: número que corre com algarismos de largura fixa, sem tremer (o Pillow daqui não tem raqm, então cada algarismo vai numa célula fixa).
  - `loudnorm2()`: volume final em duas passagens.
- `ferramentas/montar.py`: a mixagem vai para `cache/mix.wav` e o volume final é aplicado com as medidas da primeira passagem. Vídeo 02 remixado: -14,0 LUFS, pico -1,4 dB (antes -14,1).
- `ferramentas/pronuncia.json`: dicionário de pronúncia comum a todos os vídeos (antes ficava dentro do `narrar.py`). A variante com maiúscula é criada sozinha, e as expressões longas são trocadas antes das curtas ("hab/km²" antes de "km").
- Sete skills novas em `.claude/skills/`, todas escritas para pedir o mínimo ao autor: roteiro-ppp, anti-molde, mapa-animado, audio-narracao, kit-publicacao, derivar-shorts, pos-analise-48h.

**Decisões**
- Novidades do motor entram como opção, não como padrão, para não mudar vídeos já conferidos.
- "Itaipu" e "Paraguai" ficaram fora do dicionário: a leitura comum já acerta, e entrada sem teste de ouvido pode piorar.
- A pós-análise pede ao autor só dois prints do Studio (Alcance e Engajamento), numa mensagem.

**Discutido**
- O teste da anti-molde entre os vídeos 01 e 02 achou só 9 sequências de 4 palavras em comum, quase todas números por extenso. A de estilo, "conta aqui nos comentários", deve variar no vídeo 03.

### Noite: cronograma e radar de tendências

**O que foi feito**
- `docs/cronograma.md`: ritmo (longo a cada 15 dias, domingo 11h; Shorts terça e quinta 12h e a terça seguinte; radar às segundas; pós-análise às terças), o que o autor faz em cada vídeo (cerca de 1 h), calendário de 14 vídeos longos até 27/06/2027 com os prazos do autor, calendário dos Shorts, a vaga coringa para tendências e os marcos.
- `ferramentas/radar_tendencias.py`: varre Google Trends Brasil, Wikipédia pt (só o que cresceu 1,5x sobre a semana anterior) e Google Notícias (manchetes com palavras de geografia), cruza com municípios do Censo, estados, países (API do IBGE) e regiões, e grava `reports/radar/AAAA-MM-DD.md` e `historico.csv`.
- Skill `radar-tendencias`: lê o relatório, aplica 4 filtros (lugar e mapa, pergunta que sobrevive à notícia, prazo e dado, sem exploração de tragédia), roda a `radar-pauta` e decide.
- Tarefa agendada do Windows "PontoCegoDoMapa - Radar de tendencias": toda segunda às 8h roda o script e grava o relatório (log em `reports/radar/ultimo.log`, fora do Git). Testada em 27/12: resultado 0.
- Corrigido o dia da semana no diário: 26/12 foi sábado e 27/12, domingo.

**Decisões**
- Nova ordem a partir do vídeo 03: cidades debaixo d'água (série com Sete Quedas), menor e maior município, Noronha, França, enclaves, Brasil vazio com ângulo novo, o lugar que some debaixo d'água...
- Uma vaga coringa por mês para tendência; notícia rápida demais vira Short em 48 h.
- Domingo 11h é ponto de partida; trocar pela hora do público quando o Studio tiver dados.

**Discutido**
- Primeiro radar (27/12): cheia histórica do Rio Dourados e do Rio Paraguai em MS, com rompimento de barragem; "tsunami meteorológico" em Santa Catarina; Cuba e a fronteira de Roraima. A cheia bate com o roteiro 15, candidato a antecipar. Nada checado ainda: manchete é pista, não fato.
- Primeiros testes do radar acharam erros, corrigidos: "para" lido como "Pará" (comparação sem acento), nome de jornal contando como lugar, cruzamento com a pauta frouxo demais.

### Noite: embalagem do vídeo 03

**O que foi feito**
- Concorrência levantada (`videos/03-cidades-debaixo-dagua/concorrencia.md`): tema quente, sem dono e cheio de clones. Seis vídeos de canais pequenos sem rosto passaram de 100 mil views entre agosto e novembro; cerca de 30 cópias do último mês ficaram abaixo de 1.000. Ninguém mostra o mapa único com todas as sedes cobertas e onde cada cidade foi parar.
- Primeira checagem dos números da embalagem: as 4 sedes cobertas por Sobradinho estão firmes; os deslocados divergem (72 mil pelos movimentos sociais, 59.265 pela Chesf); "maior lago artificial" depende de área ou volume.

**Decisões**
- **Aprovados pelo autor:** título "Onde foram parar as cidades que viraram lago? (Sobradinho e Canudos)" e capa A, "MUDARAM DE LUGAR". Reservas: título "Fui procurar no mapa as cidades que mudaram de endereço" e capa B, "A VELHA FICOU LÁ".
- Série renomeada para "O que a água cobriu": "afogou" e "engoliu" são fórmulas dos concorrentes, e "afogou" já está no título do vídeo 01.
- Números que divergem não entram na capa nem no título; no vídeo, aparecem com as duas fontes.

### Noite: checagem e roteiro do vídeo 03

**O que foi feito**
- Três pesquisas em paralelo, com notas em `videos/03-cidades-debaixo-dagua/pesquisa/`: a lista das sedes cobertas (24, sendo 22 com fonte firme), Sobradinho e Canudos, e os dados para mapas e energia (licenças, ANEEL, ONS, ANA). As séries diárias do reservatório (SAR/ANA) foram para `dados/baixados/sar/`, fora do Git.
- `fatos.md`: cada afirmação da narração com valor, fonte e situação (firme, divergente, estimativa, imprensa), mais o que ficou fora de propósito.
- `narracao.json` e `roteiro.md`: 8 capítulos, 8min32s com a tela final; gancho termina em 0:28; pergunta do meio em 43 %; 2 falas [AUTOR] (`opiniao` e `fecho`).
- `ferramentas/roteiro_md.py`: gera o `roteiro.md` a partir da narração e dos tempos reais.

**Decisões**
- Canudos fica fora da contagem das 24 (era distrito em 1969) e entra como capítulo próprio, "a cidade que acabou duas vezes".
- Números que divergem aparecem com as duas pontas: deslocados de Sobradinho (59 mil pela Chesf, 72 mil por estudos), área do lago ("cerca de 4.000 km²"), distância de Jaguaribara (50 ou 60 km).
- Fora do vídeo: "maior lago artificial" (depende do critério), soma nacional de deslocados, nome atual da empresa, números de irrigação.
- A pergunta do meio foi reescrita porque repetia a construção do vídeo 01 ("Antes de seguir: você..."), achada pela anti-molde.

### Noite: mapas, trilha, capa e render do vídeo 03 (commit `6a051aa`)

**O que foi feito**
- `dados/baixar_cidades_lagos.py`: contornos dos lagos e rios no OSM (Sobradinho, Cocorobó, Itá, Itaparica, Igaratá, Castanhão), o Vaza-Barris e os blocos de ocorrência de água do JRC.
- `preparar.py`: sedes antigas de Sobradinho no leito antigo do rio, à distância do IBGE (erro de 0 a 1 km; 4,7 km em Pilão Arcado); contornos do lago por limiar do JRC; série diária da ANA; barragem.
- `filme.py`: 49 quadros de teste e 35 quadros do arquivo final conferidos. Voo de van Wijk e contador do motor usados pela primeira vez.
- `trilha.py` (Ré dórico, 72 bpm, rumor de água que abafa quando a água cobre a cidade, gotas na seca), `capa.py` (capa A, conferida em tamanho de celular) e `publicacao.md` (capítulos dos tempos reais, 19 fontes, créditos).
- Arquivo final: `saida/cidades-que-viraram-lago.mp4`, 8min35s, 1080p30, -14,0 LUFS; legenda com 113 blocos.

**Decisões**
- Canudos atual: medido no mapa, fica a 0,2 km da água e 2,6 km das ruínas. A frase "a uns dez quilômetros" saiu da narração; o vídeo usa a medida.
- Lago cheio e lago de 2015 vêm do mesmo dado (JRC), para os dois contornos serem comparáveis. O de 2015 é o limiar que dá os 1.184 km² do ONS (97,9 %). Na tela: "simulação"; os números da conta são os do ONS.
- Os 139 Cocorobós viram quadrados num painel, não carimbos no lago: a conta é de volume e carimbar área daria outro número (cerca de 187).
- Torres de Itá, torre de Petrolândia e cidade velha de Jaguaribara não têm posição publicada: aparecem como texto e desenho no painel, sem ponto inventado no mapa.
- Comentário fixado sem atribuir sentimento ao autor; "a mudança mais longa" restrita às quatro de Sobradinho (só elas têm distância).

---

## Pendências em aberto

**Do autor**
- [ ] Subir os 3 Shorts do vídeo 01 (um por dia), com vídeo relacionado. Ver `videos/01-sete-quedas/shorts.md`.
- [ ] Opcional: trocar a legenda do vídeo 01 no Studio pelo `legenda.srt` novo (sem blocos soltos).
- [ ] Verificar o telefone no Studio (libera a capa personalizada).
- [ ] Decidir o piloto: não listado, ou público sem "[teste]" no título.
- [ ] Gravar `videos/02-sergipe/autor/opiniao` e `fecho` no celular **até 06/01** (estreia em 10/01).
- [ ] Gravar `videos/03-cidades-debaixo-dagua/autor/opiniao` e `fecho` **até 07/01** (estreia em 24/01).
- [ ] Subir de novo o banner e a foto (malha do IBGE) no Studio.
- [x] Subir o arquivo novo do vídeo 01 e publicar (27/12).
- [ ] Dizer o que fazer com `tmp.pdf`, `mun_dens.json` e `uf_all.json`.

**Do Claude**
- [x] Conferir os quadros do novo render do vídeo 01 (27/12: rodapé sem sobreposição, título novo no quadro).
- [ ] Refazer o vídeo 02 e os capítulos quando as gravações do autor chegarem.
- [ ] Derivar de 2 a 4 Shorts do vídeo 02, com "Related video" para o longo.
- [x] Shorts do vídeo 01 (27/12).
- [x] Ajustes de áudio e de câmera no motor (27/12).
- [x] As outras 7 skills (27/12).
- [x] Usar o voo de van Wijk e o contador no vídeo 03 (27/12).
- [x] Embalagem do vídeo 03 aprovada (27/12).
- [x] Vídeo 03: checagem de fatos e roteiro (27/12).
- [x] Vídeo 03: mapas, trilha, capa e render com a voz Alex no lugar (27/12).
- [ ] Vídeo 03: refazer com as gravações do autor (`montar.py ... --voz`) e atualizar os capítulos.
- [ ] Derivar de 2 a 3 Shorts do vídeo 03.
- [ ] Ler o radar toda segunda e decidir (a tarefa do Windows "PontoCegoDoMapa - Radar de tendencias" roda o script às 8h; se o computador estiver desligado, roda quando ligar).
- [ ] Reordenar a pauta conforme o relatório de canais de referência, com aprovação do autor.
