# Direitos autorais e licenças para o canal Ponto Cego do Mapa (mapas de dados abertos, citações, fotos de arquivo, música procedural)

> Pesquisa feita em 26/12/2026. Não é parecer jurídico. Cada item separa **regra oficial** (texto de licença, lei ou página de política) de **interpretação** (minha leitura ou de comentadores). As zonas cinzentas estão marcadas.

## 1. OpenStreetMap (ODbL): atribuição em vídeo e share-alike

### Takeaway
Quando o mapa OSM é o centro do vídeo (o caso do canal), a diretriz oficial pede o crédito **num canto do próprio mapa, na tela**, e também nos créditos finais ou na descrição, com o link openstreetmap.org/copyright. Só a descrição basta apenas quando o mapa não é o foco. O vídeo é uma "Produced Work" e **não** herda o share-alike. Só um banco de dados derivado o herda.

### Cited Findings
- **Regra oficial, vídeo em que o mapa é o foco:** "For productions where an OpenStreetMap map is a major component of what is shown to users, the attribution should typically appear in a corner of the map, in addition to attribution in the end credits or description. As long as the credit is on screen long enough to be read, it does not have to remain in view during panning or zooming." — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- **Regra oficial, mapa que não é o foco:** "For fictional productions or where the map is not the focus of the production, attribution may be given on the map, in end credits, or, if the video is distributed via a digital format that includes a description, within the description. When attributing via the end credits or the description, the URL to openstreetmap.org/copyright must be included." — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- **Texto aceito:** a atribuição deve ser a "OpenStreetMap" e deixar claro que os dados estão sob a ODbL, por exemplo com link para openstreetmap.org/copyright. "The historical forms of attribution '© OpenStreetMap contributors' or '© OpenStreetMap' are acceptable." Para dados renderizados com estilo próprio, a diretriz sugere "Map data from OpenStreetMap". — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- **Legibilidade:** "The text must be easily readable and understandable, taking into consideration the font, size, colour, contrast, positioning and amount of time that it is visible." — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- **Regras gerais:** a atribuição não pode exigir interação para ser vista, deve ficar "in the vicinity of the produced work or in a location where customarily attribution would be expected", e outros créditos não podem dar a falsa impressão de que os dados não vêm do OSM. — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- **Imagens estáticas pequenas:** imagens com menos de 100 elementos, ou de áreas menores que 10.000 m², dispensam atribuição. Miniaturas e ícones também. — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- **Crédito proporcional ao uso:** "If OpenStreetMap data is being used in some areas or for some features but not others, we prefer to only be attributed for those areas or features that actually contain OpenStreetMap data." — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- **A diretriz não substitui a licença:** "These guidelines are not a substitute for the legal text itself. If the two texts disagree, the legal text takes precedence." — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- **Texto da ODbL 4.3 (Produced Work):** quem usa publicamente uma Produced Work "must include a notice associated with the Produced Work reasonably calculated to make any Person that uses, views, accesses, interacts with, or is otherwise exposed to the Produced Work aware that Content was obtained from the Database... and that it is available under this License." Modelo de aviso: "Contains information from DATABASE NAME, which is made available here under the Open Database License (ODbL)." — [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
- **Share-alike não alcança o vídeo:** ODbL 4.5(b): "Using this Database, a Derivative Database... to create a Produced Work does not create a Derivative Database for purposes of Section 4.4". Mas extrair o todo ou uma parte substancial do conteúdo para um banco novo cria um Derivative Database (4.4b), que precisa sair sob ODbL. — [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)

### Inferences
- Texto sugerido para o canto do mapa, durante alguns segundos em cada cena com dados OSM: **"© OpenStreetMap contributors"** ou **"Dados do mapa: © OpenStreetMap (ODbL)"**. Na descrição: **"Dados de mapa © colaboradores do OpenStreetMap, disponíveis sob a Open Database License: https://www.openstreetmap.org/copyright"**.
- Os vídeos não precisam sair sob licença aberta. Se o projeto publicar no Git um GeoJSON recortado do OSM (por exemplo, rios e estradas de Guaíra), esse arquivo pode ser um Derivative Database e precisaria ficar sob ODbL. Há uma zona cinzenta sobre o que conta como "substancial".
- A diretriz usa "should typically" para o crédito no canto. Pôr o crédito só na descrição de um vídeo centrado em mapa provavelmente não segue a orientação da OSMF.

### Gaps
- Não achei uma duração mínima em segundos para o crédito em vídeo. A diretriz diz só "long enough to be read".

## 2. Copernicus DEM GLO-90

### Takeaway
O GLO-90 tem licença gratuita e mundial. O uso comercial é permitido na prática, porque a licença não o restringe, mas veja os Gaps. Como o canal transforma o DEM (relevo sombreado, cores, recorte), o aviso obrigatório é a versão **"produced using Copernicus WorldDEM-90..."**.

### Cited Findings
- "The GLO-30 and GLO-90 datasets are available worldwide with a free license." — [Copernicus Data Space, COP-DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)
- **Aviso obrigatório para dados adaptados ou modificados (GLO-90), texto oficial:** "produced using Copernicus WorldDEM-90 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved" — [Copernicus Data Space, COP-DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)
- **Ao comunicar ao público ou distribuir dados sem modificação:** "© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". A página mostra esse texto ligado ao GLO-30. — [Copernicus Data Space, COP-DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)
- DOI pedido para citações em pesquisa: https://doi.org/10.5270/ESA-c5d3d65 — [Copernicus Data Space, COP-DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)
- Os anos do copyright variam entre fontes. Uma apresentação da ESA de 2015 traz "© DLR e.V. 2016 and © Airbus Defence and Space GmbH 2019". A redação atual do site Copernicus é a de referência. — [ESA EO Gateway (apresentação)](https://earth.esa.int/eogateway/documents/20142/2982981/3_Leister_2.pdf/1f084495-7cf3-7b88-d4d6-cb363dadbfa0); [Copernicus Data Space](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)
- O licenciamento detalhado remete à ESA User License e ao Mission Specific Annex. — [Copernicus Data Space, COP-DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM); texto da licença GLO-30 em [License-COPDEM-30.pdf](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf)

### Inferences
- Texto sugerido para a descrição e os créditos finais, copiado literalmente: **"Relevo produced using Copernicus WorldDEM-90 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved."** O aviso é longo, então a descrição e a tela final são o lugar natural. Na tela do mapa, um crédito curto como "Relevo: Copernicus DEM (ESA/UE)" serve como cortesia, mas não substitui o aviso completo.
- Antes de publicar, vale conferir o arquivo de licença que vem junto com os tiles baixados, porque os anos variam.

### Gaps
- Não consegui ler o PDF do Mission Specific Annex da ESA para confirmar que ele menciona uso comercial de forma expressa. A afirmação "free license, worldwide" vem da página oficial. Licenças Copernicus costumam permitir uso comercial, mas isso não foi verificado palavra por palavra aqui.

## 3. Natural Earth

### Takeaway
Os dados são de domínio público. O crédito é opcional, e há textos sugeridos.

### Cited Findings
- "All versions of Natural Earth raster + vector map data found on this website are in the public domain. You may use the maps in any manner... for personal, educational, and commercial purposes. No permission is needed to use Natural Earth. Crediting the authors is unnecessary." — [Natural Earth, Terms of Use](https://www.naturalearthdata.com/about/terms-of-use/)
- Textos sugeridos: "Made with Natural Earth." (curto) e "Made with Natural Earth. Free vector and raster map data @ naturalearthdata.com." (longo) — [Natural Earth, Terms of Use](https://www.naturalearthdata.com/about/terms-of-use/)

### Inferences
- Colocar "Feito com Natural Earth" na descrição é uma cortesia barata que também ajuda na transparência das fontes, uma regra do projeto.

### Gaps
- Nenhum.

## 4. IBGE (dados do governo brasileiro)

### Takeaway
O padrão oficial é **citar "IBGE" como fonte**. As bases cartográficas pedem crédito ao IBGE nos trabalhos derivados. Não achei um termo de uso único do portal que trate de vídeo comercial. Dados em si não têm proteção autoral (art. 8º da Lei 9.610), mas os textos, imagens e layouts do IBGE podem ter.

### Cited Findings
- O termo de uso da base cartográfica BC250 diz: "Os trabalhos produzidos a partir desta base cartográfica devem conceder os créditos ao IBGE". O trecho foi lido no resultado de busca, não no PDF inteiro. — [IBGE, BC250 termo de uso 2019](https://geoftp.ibge.gov.br/cartas_e_mapas/bases_cartograficas_continuas/bc250/versao2019/informacoes_tecnicas/BC250_termo_uso_2019.pdf)
- A Biblioteca do IBGE diz que dados de publicações com o IBGE como fonte exclusiva podem ser usados por terceiros citando o instituto, e que as imagens são de uso gratuito com citação obrigatória. Vem de resultado de busca. — [Biblioteca IBGE, serviços](https://biblioteca.ibge.gov.br/biblioteca-servicos.html)
- **Lei, art. 8º:** não são objeto de proteção "V - as informações de uso comum tais como calendários, agendas, cadastros ou legendas" e "IV - os textos de tratados ou convenções, leis, decretos, regulamentos, decisões judiciais e demais atos oficiais". O art. 7º, §2º diz que a proteção de bases de dados "não abarca os dados ou materiais em si mesmos". — [Lei 9.610/98 (Câmara, texto atualizado)](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- Uma página da wiki do OSM, fonte secundária e não oficial, afirma que dados do portal do IBGE são tratados como de "Domínio Público", com a exigência de citar o IBGE. — [OSM Wiki, Brazilian data sources](https://wiki.openstreetmap.org/Pt-br:Tag:source=IBGE)

### Inferences
- Texto sugerido, já usado no projeto: **"Fonte: IBGE, Censo 2022"** na tela onde aparece o número, e **"Dados: IBGE (ibge.gov.br)"**, com o link da tabela ou página, na descrição.
- O risco é baixo, porque números e estatísticas são fatos. O cuidado maior é não reproduzir mapas temáticos ou infográficos prontos do IBGE como imagem. O canal deve redesenhar a partir dos dados.

### Gaps
- Não encontrei um termo de uso geral e atual do portal ibge.gov.br que trate explicitamente de reuso comercial ou audiovisual. Há indícios de que páginas gov.br usam CC BY-ND 3.0 no conteúdo editorial, mas isso não foi confirmado para o IBGE e deve ser checado. A Política de Dados Abertos (Decreto 8.777/2016) não foi verificada nesta pesquisa.

## 5. Citações de poemas e manchetes (Lei 9.610/98, art. 46) e comparação com o fair use

### Takeaway
A lei brasileira permite citar **trechos** para "estudo, crítica ou polêmica", **na medida justificada**, com **nome do autor e origem da obra** (art. 46, III). Permite também "pequenos trechos" quando a reprodução não é o objetivo principal da obra nova (art. 46, VIII). Para "Adeus a Sete Quedas", de Drummond, ainda protegido, a prática segura é ler ou mostrar **poucos versos**, inseridos na narrativa com comentário e com crédito na tela. O YouTube aplica um processo baseado no DMCA dos EUA e não julga fair use nem a lei brasileira.

### Cited Findings
- **Art. 46, III (oficial):** não constitui ofensa "a citação em livros, jornais, revistas ou qualquer outro meio de comunicação, de passagens de qualquer obra, para fins de estudo, crítica ou polêmica, na medida justificada para o fim a atingir, indicando-se o nome do autor e a origem da obra". — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html) (fonte oficial alternativa: [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l9610.htm), que estava fora do ar durante a pesquisa)
- **Art. 46, VIII (oficial):** "a reprodução, em quaisquer obras, de pequenos trechos de obras preexistentes, de qualquer natureza, ou de obra integral, quando de artes plásticas, sempre que a reprodução em si não seja o objetivo principal da obra nova e que não prejudique a exploração normal da obra reproduzida nem cause um prejuízo injustificado aos legítimos interesses dos autores." — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- **Art. 46, I, a (oficial):** reprodução "na imprensa diária ou periódica, de notícia ou de artigo informativo... com a menção do nome do autor, se assinados, e da publicação de onde foram transcritos". O dispositivo é dirigido à imprensa. — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- **Art. 8º, VI:** não são protegidos "os nomes e títulos isolados". O art. 10 protege o título quando ele é original. — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- **Art. 47:** "São livres as paráfrases e paródias que não forem verdadeiras reproduções da obra originária nem lhe implicarem descrédito." — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- **Direito moral (art. 24, II e IV):** o autor tem direito a ter seu nome indicado e a assegurar a integridade da obra. — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- **Prazo (art. 41):** os direitos patrimoniais "perduram por setenta anos contados de 1º de janeiro do ano subseqüente ao de seu falecimento". — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- **Jurisprudência (interpretação):** o STJ, no REsp 964.404/ES (3ª Turma, rel. Min. Paulo de Tarso Sanseverino, julgado em 15/03/2011), tratou as limitações dos arts. 46 a 48 como rol exemplificativo e adotou a "regra dos três passos" da Convenção de Berna e do TRIPS. O REsp 1.371.835 reafirmou o rol exemplificativo. A informação vem de comentários e trabalhos acadêmicos, não do acórdão lido diretamente. — [Allan Rocha de Souza, UFRJ (PDF)](https://agora.ie.ufrj.br/pdf/Allan_Rocha_de_Souza/9.Precedentes_Judiciais_e_os_Paradigmas_das_Limitacoes_aos_Direitos_Autorais.pdf); [STJ REsp 1.371.835 (TJMG)](https://bd-login.tjmg.jus.br/jspui/bitstream/tjmg/8024/2/STJ%20-%20RESP%201.371.835.pdf); [Migalhas](https://www.migalhas.com.br/depeso/449342/concurso-de-miss-propriedade-intelectual-e-limitacao-exemplificativa)
- **Fair use nos EUA, segundo o YouTube (oficial):** os tribunais pesam quatro fatores. Dizer que o vídeo é "for entertainment purposes only" não ajuda. Se a obra nova "doesn't add new expression, meaning, or message to the original, it probably isn't fair use". O programa de defesa de fair use do YouTube vale só para criadores nos EUA com vídeos disponíveis apenas nos EUA. — [YouTube Help, Fair use](https://support.google.com/youtube/answer/9783148?hl=en)
- "Automated systems like Content ID can't decide fair use... YouTube can't decide on fair use or mediate copyright disputes". A defesa passa pela contestação, pelo recurso e pela contranotificação DMCA. — [YouTube Help, Fair use](https://support.google.com/youtube/answer/9783148?hl=en)

### Inferences
- **Drummond:** o poeta morreu em 1987. A data não foi verificada nesta pesquisa. Pelo art. 41, a obra fica protegida até 31/12/2057. Os direitos são geridos por herdeiros e editora.
- **Prática segura para o poema (interpretação):** (a) usar 2 a 4 versos, não estrofes inteiras nem o poema completo; (b) o trecho deve servir à narrativa, como testemunho histórico da reação à perda das Sete Quedas, e vir seguido de comentário; (c) crédito visível: **"Carlos Drummond de Andrade, 'Adeus a Sete Quedas' (1982)"**, mais a obra ou edição de origem na descrição; (d) não alterar o texto (integridade, art. 24, IV); (e) não usar o poema na thumbnail nem no título como chamariz, porque aí a reprodução tende a virar o "objetivo principal" (art. 46, VIII). A expressão "na medida justificada" não tem número fixo, e essa é a principal zona cinzenta.
- **Manchetes:** uma manchete curta é quase sempre um título isolado ou trecho mínimo (art. 8º, VI; art. 46, III e VIII). Reproduzir o recorte do jornal como imagem também envolve o layout e possíveis fotos da página. É mais seguro redigitar a manchete com crédito ("Folha de S.Paulo, 27/10/1982") do que escanear a página inteira.
- **Dois sistemas:** a lei brasileira define o que é lícito se houver processo no Brasil. O YouTube só reage a notificações, e o titular pode notificar mesmo quando a citação é lícita. A defesa então segue a contranotificação, que exige aceitar a jurisdição citada no formulário. Não verifiquei o texto atual desse formulário.

### Gaps
- Não achei decisão do STJ sobre citação de poema em vídeo do YouTube.
- Não verifiquei se a editora ou os herdeiros de Drummond já registraram textos dele em algum sistema de detecção. Hoje o Content ID detecta áudio e vídeo, não texto. Uma narração lendo versos dificilmente gera claim automático. O risco real é uma notificação manual.

## 6. Fotos de arquivo (domínio público, Wikimedia Commons, Agência Brasil, Itaipu)

### Takeaway
No Brasil, a **foto** fica protegida por 70 anos a partir de 1º de janeiro do ano seguinte à **divulgação** (art. 44). Uma foto publicada até 1955 está em domínio público em 2026. As de Sete Quedas e da obra de Itaipu (anos 1970 e 1980) **ainda estão protegidas**. Fotos do Commons podem ser usadas conforme a licença de cada arquivo, com autor, licença e link. **A Agência Brasil exige contato com o licenciamento da EBC para uso comercial em produções audiovisuais e redes sociais.** Um canal monetizado não deve presumir CC BY.

### Cited Findings
- **Art. 44 (oficial):** "O prazo de proteção aos direitos patrimoniais sobre obras audiovisuais e fotográficas será de setenta anos, a contar de 1º de janeiro do ano subseqüente ao de sua divulgação." — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- **Art. 45:** também pertencem ao domínio público as obras "de autores falecidos que não tenham deixado sucessores" e as "de autor desconhecido". — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- **Art. 79, §1º:** "A fotografia, quando utilizada por terceiros, indicará de forma legível o nome do seu autor." O §2º proíbe reproduzir a foto fora de "absoluta consonância com o original". — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- **Art. 48:** obras situadas permanentemente em logradouros públicos podem ser representadas livremente por fotografia e audiovisual. — [Lei 9.610/98](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
- **Commons:** "Almost all images and other media on Wikimedia Commons are under some kind of free license (usually CC BY, CC BY-SA, or GFDL...) or in the public domain. Each media file has its licensing specified on its file description page." O crédito vai ao **criador original**, não a quem fez o upload. Se a licença exige link ou cópia da licença, é preciso fornecer. — [Commons: Reusing content outside Wikimedia](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia)
- A CC BY-SA 3.0 exige atribuir autor e licenciante de modo "reasonable to the medium or means". — [Commons: Reusing content](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia); [CC BY-SA 3.0 legalcode](https://creativecommons.org/licenses/by-sa/3.0/legalcode)
- **Agência Brasil (oficial, atual):** "Reprodução autorizada para veículos de comunicação com fins jornalísticos, mediante indicação da fonte." "Para reproduções com fins comerciais (livros, produções audiovisuais, redes sociais aliadas a produtos), favor entrar em contato com a área de Licenciamento em licenciamento@ebc.com.br." — [Agência Brasil, Sobre](https://agenciabrasil.ebc.com.br/sobre)
- O serviço gov.br do banco de imagens diz que o crédito é obrigatório ("Fotógrafo / Agência Brasil") e que fotos de agências parceiras trazem "direitos reservados" e dependem de autorização do veículo de origem. — [gov.br, Acessar material fotojornalístico](https://www.gov.br/pt-br/servicos/acessar-material-fotojornalistico-gratuitamente)
- **CC BY 3.0 BR antiga:** a Wikimedia cita o antigo site da Agência Brasil, que publicava o conteúdo sob CC BY 3.0 Brasil. Páginas de arquivo do Commons dizem que essa licença não vale para material produzido depois de 23/02/2017. — [Template Agência Brasil (espelho)](https://download.osmand.net/wiki/Template:Ag%C3%AAncia_Brasil); [Commons file page, exemplo](https://www.wikipedia.org/wiki/File:Fernando_Collor_official_portrait.jpg)

### Inferences
- **Itaipu e Sete Quedas:** fotos de imprensa da Itaipu Binacional ou de jornais das décadas de 1970 e 1980 ficam protegidas até pelo menos 2050. O canal precisa de licença explícita, como um termo de uso da Itaipu que não verifiquei, ou de uma foto no Commons com licença livre válida. Uma foto antiga da Agência Brasil anterior a 2017, que o Commons marca como CC BY 3.0 BR, pode ser usada com crédito, mas há zona cinzenta: a EBC hoje pede contato para uso audiovisual comercial. A abordagem mais conservadora é escrever para licenciamento@ebc.com.br.
- **Modelo de crédito em vídeo para Commons**, na tela durante o uso e também na descrição: **"Foto: [Autor], [Ano], CC BY-SA 4.0, via Wikimedia Commons"**. Na descrição, acrescentar o link do arquivo e o link da licença. Para domínio público: "Foto: [Autor/Arquivo], domínio público".
- **CC BY-SA no vídeo (zona cinzenta):** pela leitura comum das licenças CC 4.0, sincronizar uma imagem com áudio ou imagem em movimento cria uma "Adapted Material", o que puxaria o share-alike para o vídeo. Usar a foto como elemento numa montagem maior é mais defensável como "coleção" sem share-alike. Esse ponto não foi verificado nesta pesquisa. Na dúvida, prefira CC BY, CC0 ou domínio público.
- Não colorir, recortar de forma enganosa nem alterar fotos protegidas sem licença que permita (art. 79, §2º; integridade). Animação "Ken Burns" (zoom ou pan) é uso comum, mas a rigor também é zona cinzenta.

### Gaps
- Não verifiquei os termos de uso do banco de imagens da Itaipu Binacional.
- Não confirmei na FAQ da Creative Commons o tratamento de "Adapted Material" para foto em vídeo.

## 7. Content ID, claims, strikes e música procedural

### Takeaway
**Claim (Content ID)** é automático e não penaliza o canal. Pode bloquear o vídeo, desviar a monetização ou só rastrear. **Strike** vem de um pedido legal de remoção (DMCA): três em 90 dias levam ao encerramento do canal. A música procedural própria não tem como bater com nenhuma referência, a menos que alguém registre trilha parecida ou a própria trilha do canal. Se vier claim indevido, conteste citando a autoria (scripts no repositório como prova).

### Cited Findings
- **Claim (oficial):** gerado quando o vídeo bate com um arquivo de referência. Conforme a configuração do titular, o claim pode "Block a video from being viewed", "Monetize the video by running ads on it, sometimes sharing revenue with the uploader" ou "Track the video's viewership statistics". A ação pode variar por país. — [YouTube Help, Learn about copyright claims](https://support.google.com/youtube/answer/6013276?hl=en); [YouTube Help, How Content ID works](https://support.google.com/youtube/answer/2797370?hl=en)
- **Motivos válidos para contestar:** ter todos os direitos, usar exceção como fair use, ou "Believing your video was misidentified or an error was made". — [YouTube Help, Dispute a Content ID claim](https://support.google.com/youtube/answer/2797454?hl=en)
- **Prazos:** o reclamante tem 30 dias para responder à contestação. Pode liberar o claim, e a monetização volta automaticamente quando todos os claims são liberados, ou restabelecê-lo, quando então cabe recurso. No recurso, o reclamante tem 7 dias. "Escalate to Appeal" existe só para claims que bloqueiam o vídeo. — [YouTube Help, Dispute](https://support.google.com/youtube/answer/2797454?hl=en)
- **Escalada:** se o reclamante mantiver o claim após o recurso, precisa enviar um pedido formal de remoção, que gera strike. Depois de uma contranotificação, "the claimant is then required to file a lawsuit to keep your video down". — [YouTube Help, Dispute](https://support.google.com/youtube/answer/2797454?hl=en)
- Uma contestação "can't be canceled" depois de enviada. Um vídeo pode ter vários claims, mas só um strike de cada vez. — [YouTube Help, Dispute](https://support.google.com/youtube/answer/2797454?hl=en)
- **Strikes (oficial):** "Copyright strikes expire in 90 days if you complete Copyright School and your channel has fewer than 3 copyright strikes... Channels that get 3 copyright strikes in 90 days are subject to termination." No primeiro strike, o conteúdo é removido. Formas de resolver: Copyright School mais 90 dias, retratação do reclamante ou contranotificação válida. — [YouTube Help, Copyright strike basics](https://support.google.com/youtube/answer/2814000?hl=en)
- **Copyright School:** "consists of 4 questions" e só precisa ser feita uma vez. — [YouTube Help, Copyright strikes](https://support.google.com/youtube/answer/2814000?hl=en)
- **Strikes de diretrizes da comunidade são outra trilha:** uma semana de congelamento, strike ativo por 90 dias, possível perda de recursos avançados. — [YouTube Help, Community Guidelines strike basics](https://support.google.com/youtube/answer/2802032?hl=en)
- **Contestar não deve ser leviano:** "This decision shouldn't be taken lightly. Sometimes, you may need to carry that dispute through the appeal and DMCA counter notification process." — [YouTube Help, Fair use](https://support.google.com/youtube/answer/9783148?hl=en)

### Inferences
- **Música procedural:** guardar no repositório o script (`trilha.py`), a seed e o WAV gerado com data. Isso documenta a autoria se vier claim, com o motivo "misidentified" ou "I own all rights". Evitar samples, loops comerciais e timbres de bibliotecas com licença restritiva dentro do gerador.
- Se o canal quiser proteger a própria trilha, a distribuição por agregadores que inscrevem faixas no Content ID pode gerar **claims contra o próprio canal**. Não recomendado nesta fase.
- Claims em domínio público, como gravações de música clássica, são comuns porque gravações específicas são protegidas como fonograma por 70 anos (art. 96 da Lei 9.610, ver [Câmara](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)). A composição pode estar livre e a gravação não.
- Contestar um claim de música não essencial pode não valer o risco. O YouTube sugere remover ou trocar a faixa ([Fair use](https://support.google.com/youtube/answer/9783148?hl=en)).

### Gaps
- Não achei página oficial do YouTube específica sobre música gerada por algoritmo ou IA e o Content ID.

## 8. Biblioteca de Áudio do YouTube como alternativa

### Takeaway
As faixas da Biblioteca de Áudio podem ser monetizadas no YPP e não geram claim de Content ID. As faixas Creative Commons exigem crédito na descrição.

### Cited Findings
- "If you're in the YouTube Partner Program, you can monetize videos with music and sound effects from the Audio Library. Copyright-safe music and sound effects downloaded from the Audio Library won't be claimed by a rights holder through the Content ID system." — [YouTube Help, Audio Library](https://support.google.com/youtube/answer/3376882?hl=en)
- Faixas com licença Creative Commons: "you must credit the artist in your video's description". O Studio gera o texto de atribuição: filtro "Attribution required", ícone CC, botão "Copy". Também existe o filtro "Attribution not required" para a licença padrão. — [YouTube Help, Audio Library](https://support.google.com/youtube/answer/3376882?hl=en)
- O vídeo mostra a seção "Music in this Video", e a atribuição CC continua obrigatória na descrição. — [YouTube Help, Audio Library](https://support.google.com/youtube/answer/3376882?hl=en)
- O YouTube alerta que outros sites "royalty-free" podem não dar direito de monetizar no YouTube. — [YouTube Help, Fair use](https://support.google.com/youtube/answer/9783148?hl=en)

### Inferences
- Combinação recomendada: trilha procedural própria como padrão, e Biblioteca de Áudio com "Attribution not required" como reserva.
- A licença padrão da Biblioteca limita o uso a vídeos no YouTube, mas não li o texto integral. Reusar a faixa em Reels ou TikTok pode não estar coberto.

### Gaps
- Não li o texto integral dos termos da licença padrão da Biblioteca de Áudio sobre uso fora do YouTube.

---

### Bloco de créditos sugerido para a descrição (montado a partir das regras acima)
```
Fontes de dados e créditos
- Dados de mapa © colaboradores do OpenStreetMap, sob a Open Database License (ODbL): https://www.openstreetmap.org/copyright
- Relevo: produced using Copernicus WorldDEM-90 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
- Feito com Natural Earth (naturalearthdata.com), domínio público.
- Dados demográficos: IBGE, Censo 2022 (link da tabela).
- Trecho de "Adeus a Sete Quedas", Carlos Drummond de Andrade (1982), citado para fins de crítica e estudo (Lei 9.610/98, art. 46, III).
- Foto: [Autor], [Ano], [Licença], via Wikimedia Commons: [link do arquivo]
- Música: composição procedural original do canal.
```
E na tela: "© OpenStreetMap contributors" num canto do mapa, legível, por alguns segundos em cada cena com dados OSM.
