# Vídeo 03: dados para os mapas e para a conta de energia

Levantamento de 27/12/2026. Todos os links foram abertos nesta data. Nada foi baixado além de tabelas pequenas (SAR/ANA, ONS reservatórios e cota-área-volume, planilha da EPE). Arquivos grandes só tiveram o tamanho conferido por HEAD.

Legenda: **firme** = número lido na fonte primária nesta data; **não confirmado** = não achei fonte primária; **divergente** = fontes discordam.

Arquivos gerados nesta pasta:
- `sobradinho_sar_diario.csv`: série diária de Sobradinho (SAR/ANA), de 01/01/1980 a 27/12/2026, 17.175 linhas (cota, vazões, volume útil %).
- `cocorobo_sar.csv`: medições do açude Cocorobó (SAR/ANA, Nordeste e Semiárido), de 31/01/1983 a 23/12/2026, 5.009 linhas (irregulares antes de 2013).

---

## Tabela de fontes

| fonte | o que tem | formato | licença | URL |
|---|---|---|---|---|
| ANA/SNIRH, Massas d'água (BHO, v2019, atualização de maio de 2020) | polígonos de todos os espelhos d'água do país, naturais e artificiais, com domínio (União/estadual). Um só retrato, sem série no tempo | ZIP com shapefile (426 MB) e GPKG de pontos (84 MB); WMS | "É permitida a reprodução de dados e de informações, desde que citada a fonte" (texto da ANA, ver nota 1) | ficha: https://metadados.snirh.gov.br/geonetwork/srv/api/records/7d054e5a-8cc9-403c-9f1a-085fd933610c · ZIP: https://metadados.snirh.gov.br/files/7d054e5a-8cc9-403c-9f1a-085fd933610c/geoft_bho_massa_dagua_v2019.zip · WMS: https://www.snirh.gov.br/arcgis/services/SPR/Massa_dagua/MapServer/WMSServer |
| ANA, Base Hidrográfica Ottocodificada (BHO 2017, 5K e 50K) | trechos de drenagem com sentido de fluxo e ottocódigo, áreas de drenagem; São Francisco e Vaza-Barris completos | ArcGIS FeatureServer (consulta por caixa; deu 504 em uma consulta, instável) e downloads no portal | mesma frase da ANA ("permitida a reprodução... citada a fonte"), conferida no campo licenseInfo do portal | https://www.snirh.gov.br/arcgis/rest/services/SPR/BHO2017_50K_TRECHODRENAGEM/FeatureServer/0 · https://dadosabertos.ana.gov.br |
| ANA, SAR (Sistema de Acompanhamento de Reservatórios), SIN | série diária por reservatório: cota, afluência, defluência, vazão turbinada e vertida, volume útil % | tabela HTML por consulta GET (há botão "Exportar Excel") | ANA, cite a fonte (licença formal da página não encontrada; não confirmado se é a mesma frase) | https://www.ana.gov.br/sar0/MedicaoSin?dropDownListReservatorios=19121&dataInicial=01/01/2015&dataFinal=31/12/2015 (Sobradinho = 19121; Luiz Gonzaga = 19122; Furnas = 19004; Ilha Solteira = 19034) |
| ANA, SAR Nordeste e Semiárido | Cocorobó (código 12129), Castanhão (12112): cota, volume hm³ e % | tabela HTML por consulta GET | idem | https://www.ana.gov.br/sar0/Medicao?dropDownListEstados=5&dropDownListReservatorios=12129&dataInicial=01/01/1980&dataFinal=27/12/2026 |
| ONS, Reservatórios (cadastro) | cota máx./mín., volume máx./mín./útil, data de entrada, coordenada da barragem | CSV/Parquet (36 KB) | Creative Commons Atribuição (campo de licença do portal) | https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/reservatorio/RESERVATORIOS.csv |
| ONS, tabelas cota × área × volume | área do lago (km²) e volume (hm³) para cada cota, de milímetro em milímetro | CSV (3,3 MB) | Creative Commons Atribuição | https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/res_cotaareavolume/RES_COTAAREAVOLUME.csv |
| ONS, Dados hidráulicos por reservatório, base diária | série diária desde 1958 (arquivos por ano) | CSV/Parquet/XLSX (cerca de 4 MB por ano em CSV) | Creative Commons Atribuição | https://dados.ons.org.br/dataset/dados-hidrologicos-res |
| ONS, Geração por usina em base horária | geração verificada hora a hora, por usina, de 2000 em diante | Parquet/CSV (um arquivo por ano até 2021, depois mensal; Parquet de 2025 com cerca de 4,5 MB por mês) | Creative Commons Atribuição | https://dados.ons.org.br/dataset/geracao-usina-2 |
| ANEEL, SIGA | potência outorgada e fiscalizada (kW), garantia física (kW médios), data de entrada em operação, proprietário, municípios, coordenadas | CSV (7,8 MB) e API CKAN datastore (consulta sem baixar) | ODbL (Open Data Commons Open Database License) | https://dadosabertos.aneel.gov.br/dataset/siga-sistema-de-informacoes-de-geracao-da-aneel |
| EPE, Anuário Estatístico de Energia Elétrica 2026 (ano-base 2025), workbook | Tabela 3.62: consumo médio residencial por consumidor (kWh/mês), Brasil, regiões e UFs, 2011 a 2025 | XLSX (1,9 MB) | licença formal não encontrada; publicação pública da EPE, citar a fonte (não confirmado) | https://www.epe.gov.br/sites-pt/publicacoes-dados-abertos/publicacoes/PublicacoesArquivos/publicacao-160/topico-168/anuario-workbook.xlsx |
| JRC Global Surface Water (GSW), v1.4 (1984 a 2021) e v1.5 (2022 a 2024) | água em cada pixel de 30 m: ocorrência (% do tempo com água), extensão máxima, transições; histórico mensal e anual | GeoTIFF em blocos de 10°×10°; GEE | "produced under the Copernicus Programme and is provided free of charge, without restriction of use", com citação obrigatória (nota 2) | https://global-surface-water.appspot.com/download · ocorrência do bloco de Sobradinho: https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_50W_0Nv1_4_2021.tif (42,6 MB) · mensal 2022 a 2024: https://s3.waw4-1.cloudferro.com/swift/v1/global-surface-water/MonthlyHistory/2024/2024_03/monthlyhistory_50W_0N_v1_5_2024_03.tif (65 MB) |
| MapBiomas Água (Coleção 3: 1985 a 2023; Coleção 4, ATBD de nov. de 2025) | superfície de água anual e mensal no Brasil, Landsat de 30 m | GEE e plataforma MapBiomas | divergente: CC-BY-SA (portal Amazônia; e-mail da equipe publicado na wiki do OSM) ou CC-BY (outros portais). Os dois permitem uso comercial com crédito; a marca MapBiomas não pode ser usada comercialmente | https://brasil.mapbiomas.org/iniciativas-e-produtos/agua/ · https://wiki.openstreetmap.org/w/images/3/34/Autorizacao_MapBiomas.pdf |
| OpenStreetMap | "Represa de Sobradinho" (relação 6090315, water=reservoir); "Açude Cocorobó" (relação 9172324); pontos de ruínas (ver seção 2) | Overpass API / Nominatim | ODbL, com crédito "© colaboradores do OpenStreetMap" | https://www.openstreetmap.org/relation/6090315 · https://www.openstreetmap.org/relation/9172324 |
| IBGE, BC250 (versão 2025) | hidrografia, massas d'água, localidades atuais (cidades, vilas, aglomerados) em 1:250.000 | GPKG (864 MB) ou shapefiles (798 MB), em ZIP | IBGE: reprodução permitida com citação da fonte (a mesma que o canal já usa) | https://geoftp.ibge.gov.br/cartas_e_mapas/bases_cartograficas_continuas/bc250/versao2025/ |
| IBGE, cartas topográficas 1:100.000 (projeto conversão digital) | folhas "Casa Nova" (MI 1514) e "Pilão Arcado" (MI 1656) em PDF. A edição original não foi conferida (ver seção 2) | PDF (26,5 MB e 18,2 MB) | IBGE, citar a fonte | https://geoftp.ibge.gov.br/cartas_e_mapas/folhas_topograficas/editoradas/escala_100mil/projeto_conv_digital/casa_nova1514.pdf · .../pilao_arcado1656.pdf |
| Google Earth Engine (onde estão as séries mensais do GSW de 1984 a 2021 e do MapBiomas) | acesso por código às coleções | API | **uso não comercial gratuito; uso comercial exige licença paga** (nota 3) | https://earthengine.google.com/noncommercial · https://earthengine.google.com/terms |

Notas:
1. A frase da ANA está na ficha "Corpos Hídricos Superficiais" (https://metadados.snirh.gov.br/geonetwork/srv/api/records/2fb4464c-fc83-41d0-b63a-d020395a4a99) e no campo licenseInfo dos itens da BHO no portal de dados abertos da ANA. A ficha específica das massas d'água não traz campo de licença. Usei a mesma regra porque o órgão e a base são os mesmos, mas a ficha não diz isso (não confirmado).
2. Citação pedida pelo JRC: Pekel, J.-F., Cottam, A., Gorelick, N., Belward, A. S. (2016). High-resolution mapping of global surface water and its long-term changes. Nature 540, 418–422. Crédito sugerido no mapa: "Source: EC JRC/Google".
3. É inferência minha, não está escrito pelo Google: vídeo monetizado conta como uso comercial pelos termos do GEE. Por isso a recomendação abaixo evita o GEE e usa só arquivos de download direto.

---

## 1. Polígonos dos reservatórios

**Para o contorno "cheio" do lago:**
- **OSM** (relação 6090315 para Sobradinho, 9172324 para Cocorobó). É o mais leve e o canal já credita o OSM. Mostra o lago mapeado num único momento, que costuma ser o nível cheio.
- **ANA Massas d'água v2019**: oficial, mas o ZIP nacional tem 426 MB. O ArcGIS da ANA expira (timeout/504) nas consultas por caixa. Use só se precisar do selo oficial.

**Para o lago "enchendo" ou "secando" (o que cada fonte permite):**
- **Ninguém cobre o enchimento de Sobradinho (1977 a 1979).** O GSW e o MapBiomas Água começam em 1984/1985. Pelo ONS, a entrada do reservatório foi em 30/04/1979. Para mostrar o enchimento de verdade, o caminho seria Landsat 1 a 3 MSS de 1973 a 1979 (USGS, domínio público). Não conferi quais cenas existem (não confirmado).
- **JRC GSW, ocorrência v1.4** (download direto de 42,6 MB, sem GEE): cada pixel diz em que % dos meses de 1984 a 2021 ele teve água. Cortando a camada em limiares (100%, 75%, 50%, 25%, 1%), saem contornos encaixados: o núcleo que nunca secou até a borda que só molha com o lago cheio. Com isso dá para animar o lago "encolhendo" sem inventar geometria.
- **JRC GSW, histórico mensal**: de 1984 a 2021 só pelo GEE (v1.4, problema de licença). De 2022 a 2024 há download direto (v1.5, cerca de 65 MB por bloco por mês). As secas de 2015 e 2017 caem na parte que só existe no GEE.
- **MapBiomas Água**: série anual e mensal de 1985 a 2023/2024, também via GEE ou plataforma. Download direto não conferido (não confirmado).
- **Método recomendado para "o lago em 2015" sem GEE:** pegar a cota diária do SAR, converter em área pela tabela cota-área do ONS e escolher o limiar de ocorrência do GSW cuja área bate com esse valor. Na tela, chamar de "simulação a partir da frequência de água (JRC) e da área oficial por cota (ONS)". É uma aproximação: precisa ser explicada assim no vídeo.

**Área de Sobradinho por cota (tabela cota-área-volume do ONS, firme):**

| situação | cota (m) | área (km²) | volume (hm³) |
|---|---|---|---|
| nível máximo normal (cadastro ONS) | 392,50 | 3.984,97 | 34.790,6 |
| mínimo de 2021 (28/10/2021) | 386,33 | 2.335,11 | 15.700,6 |
| mínimo de 2017 (15/11/2017) | 380,99 | 1.221,33 | 6.391,1 |
| **mínimo da série, 02/12/2015** | 380,76 | **1.183,85** | 6.114,5 |
| nível mínimo operacional | 380,50 | 1.142,07 | 5.812,2 |

Conta possível na tela: em 2/12/2015 o espelho d'água tinha cerca de 30% da área do lago cheio (1.184 de 3.985 km²). Atenção: os 4.214 km² que circulam em reportagens não batem com os 3.985 km² do ONS na cota 392,5. Pode ser área no nível máximo maximorum ou outra base (não confirmado). Use o valor do ONS e diga qual é.

## 2. Posição das sedes antigas

- **Camada oficial:** não achei nenhuma. A BC250 e a base de localidades do IBGE trazem só as sedes atuais.
- **Cartas topográficas do IBGE:** existem as folhas 1:100.000 "Casa Nova" (MI 1514) e "Pilão Arcado" (MI 1656), em PDF vetorizado de 2006 (projeto conversão digital). **Não conferi o ano do levantamento original.** Se for anterior a 1977, elas mostram as sedes velhas antes do lago (hipótese; é preciso abrir os PDFs). Não achei folhas com os nomes "Remanso" nem "Sento Sé" na listagem 1:100.000.
- **OpenStreetMap** (pontos de colaboradores, ODbL; precisam ser conferidos em imagem de satélite antes de usar):

| local | lat | lon | objeto OSM | observação |
|---|---|---|---|---|
| velha Remanso | -9,67218 | -42,06607 | node 14070400273, historic=ruins | perto dele há o way 1548878852 (ruínas, submarine=yes) em -9,6758, -42,0735 |
| velha Pilão Arcado | -10,14947 | -42,42370 | node 14070400272, historic=ruins | cerca de 30 ways de ruínas mapeados em volta, um deles marcado como igreja (way 1548878818) |
| Canudos Submersa | -9,90740 | -39,12456 | node 13109049033, historic=ruins | dentro do açude Cocorobó |
| Ruínas da Igreja de Santo Antônio (Canudos) | -9,90676 | -39,12539 | node 13109049042 | os arcos que aparecem na seca |
| Ruínas do Antigo Cemitério de Canudos | -9,90655 | -39,12429 | node 13121465944 | |
| Sede da Antiga Fazenda Canudos | -9,91059 | -39,12408 | node 13121433842 | |
| "Canudos Velho" (povoado atual) | -9,90235 | -39,14238 | node 7131503538, place=hamlet | povoado na margem; **não é** o sítio submerso |
| Casa Nova velha | não confirmado | | não está no OSM | |
| Sento Sé velha | não confirmado | | não está no OSM | |

- Barragem de Cocorobó: 9°52′58″S, 39°02′21″W, segundo a Wikipedia (https://en.wikipedia.org/wiki/Cocorob%C3%B3_Dam). Barragem de Sobradinho no cadastro ONS: -9,4297, -40,83.
- Sugestão para conferir: as ruínas aparecem nas imagens das secas (Sentinel-2 de dez. de 2015 e nov. de 2017; Landsat 8). Se o ponto do OSM cair em terra exposta com traçado urbano, ele está confirmado.

## 3. Hidrografia

- **ANA BHO 2017 (50K para o mapa regional, 5K para detalhe):** é a melhor opção, porque os trechos são conectados e têm sentido de fluxo. Dá para selecionar só o curso principal do São Francisco e do Vaza-Barris pelo ottocódigo ou pelo nome. Licença: reprodução permitida com citação da ANA. O FeatureServer é instável: baixe uma vez e guarde em `dados/`.
- **IBGE BC250 2025:** a alternativa com a mesma licença que o canal já usa (IBGE). O pacote nacional, porém, tem cerca de 800 a 860 MB.
- **OSM waterway=river:** a mais leve, ODbL.

## 4. Energia

**Potência e garantia física (ANEEL SIGA, conjunto gerado em 01/12/2026, consultado pela API em 27/12/2026; firme):**

| usina | CEG | potência fiscalizada (MW) | garantia física (MW médios) | entrada em operação (SIGA) | proprietário no SIGA |
|---|---|---|---|---|---|
| Sobradinho (BA) | UHE.PH.BA.002755-3.1 | 1.050,3 | 504,5 | 03/03/1982 | 100% AXIA Energia Nordeste |
| Luiz Gonzaga / Itaparica (PE/BA) | UHE.PH.PE.001174-6.1 | 1.479,6 | 911,1 | 31/01/1988 | 100% AXIA Energia Nordeste |
| Itá (SC/RS) | UHE.PH.RS.001152-5.1 | 1.450,0 | 704,5 | 15/06/2000 | 60,5% Itá Energética, 39,5% Engie Brasil |
| Ilha Solteira (SP/MS) | UHE.PH.SP.001120-7.1 | 3.444,0 | 1.645,0 | 18/07/1973 | 100% Rio Paraná Energia |
| Furnas (MG) | UHE.PH.MG.001007-3.1 | 1.216,0 | 582,0 | 04/09/1963 | 100% AXIA Energia |

Atenções:
- No SIGA, as usinas da antiga Chesf e de Furnas aparecem como "AXIA Energia (Nordeste)". Confira o nome atual da empresa antes de dizer "Chesf" no presente.
- A data de 03/03/1982 para Sobradinho no SIGA não bate com outras: o cadastro do ONS dá a entrada do reservatório em 30/04/1979. Pode ser que o SIGA registre uma data de outorga ou da última unidade. Na narração, use o ano do enchimento do lago e cite a fonte (divergente).
- Garantia física é a energia média oficial que a usina pode vender. Não é a geração medida. A geração verificada fica no ONS (geracao-usina-2), mas não calculei: exigiria baixar 12 arquivos por ano e não havia leitor de Parquet no ambiente (não calculado).

**Pessoas deslocadas:**

| obra | número | fonte | situação |
|---|---|---|---|
| Sobradinho | cerca de 70 mil pessoas (1973 a 1980) | apresentação de Marta Rodrigues dos Santos (IPEA) à Câmara, 2018: https://www2.camara.leg.br/atividade-legislativa/comissoes/comissoes-permanentes/cffc/apresentacoes-em-eventos/2018/marta-rodrigues-dos-santos-2 | divergente: 72 mil em reportagens sem fonte primária. Número oficial da Chesf não encontrado |
| Itaparica (Luiz Gonzaga) | cerca de 10.400 a 10.500 famílias (4,6 mil urbanas e 5,9 mil rurais, mais 200 famílias Tuxá); cerca de 40 mil pessoas | Câmara/CDHM: https://www2.camara.leg.br/atividade-legislativa/comissoes/comissoes-permanentes/cdhm/noticias/situacao-das-populacoes-atingidas-pelo-sistema-itaparica-sera-discutida-na-cdhm · Polo Sindical: https://www2.camara.leg.br/atividade-legislativa/comissoes/comissoes-permanentes/capadr/apresentacoes-em-eventos/eventos-2023/ContextualizaoJosePoloSindicalPE_BA.pdf | divergente: 45 mil (Codevasf, "na região do lago") e 7 mil famílias (artigo da UNEB) |
| Itá | 3.560 famílias atingidas, das quais 827 com deslocamento compulsório (atribuído a relatório da Tractebel, 2000) | artigos acadêmicos (UFSC e outros, resultado de busca; não li a fonte primária) | divergente: 824 + 48 famílias (Brasil de Fato) |
| Furnas | não confirmado (cerca de 8.000 desapropriações em um artigo sobre Boa Esperança; não é contagem de pessoas) | https://periodicos.sbu.unicamp.br/ojs/index.php/labore/article/download/96/pdf_48/2059 | não confirmado |
| Ilha Solteira | não confirmado (Rubinéia quase toda desapropriada e inundada em 1973; não há total) | https://repositorio.unesp.br/items/1929a724-d0ff-4795-a024-39d870015999 | não confirmado |

**Consumo médio residencial (EPE, Anuário 2026, Tabela 3.62, ano 2025; firme):** Brasil 179,31 kWh/mês; região Nordeste 134,88; Bahia 108,83; Pernambuco 129,72; Santa Catarina 253,22; São Paulo 203,21; Minas Gerais 154,48.

**Método da "conta na tela" (casas abastecidas):**
casas = garantia física (MW médios) × 8.760 h × 1.000 ÷ (consumo médio residencial kWh/mês × 12)

| usina | energia média por ano (MWh) | casas, média Brasil | casas, média Nordeste | casas, média Bahia |
|---|---|---|---|---|
| Sobradinho | 4.419.420 | cerca de 2,05 milhões | cerca de 2,73 milhões | cerca de 3,38 milhões |
| Luiz Gonzaga | 7.981.236 | cerca de 3,71 milhões | cerca de 4,93 milhões | |
| Itá | 6.171.420 | cerca de 2,87 milhões | | (média SC: cerca de 2,03 milhões) |
| Ilha Solteira | 14.410.200 | cerca de 6,70 milhões | | |
| Furnas | 5.098.320 | cerca de 2,37 milhões | | |

Ressalvas para dizer na tela ou na descrição: a conta ignora as perdas na transmissão e na distribuição, e supõe toda a energia indo para residências. Por isso é um teto ("o equivalente ao consumo de"), não "abastece". Use a média do Brasil para não parecer escolha conveniente.

**"Por pessoa deslocada" (Sobradinho, com 70 mil pessoas):** 1.050,3 MW ÷ 70.000 = cerca de 15 kW de potência por pessoa; em energia média, cerca de 29 casas brasileiras médias por pessoa deslocada (2,05 milhões ÷ 70 mil). Itaparica (40 mil pessoas): cerca de 37 kW por pessoa, cerca de 93 casas por pessoa. Itá (827 famílias): cerca de 1,75 MW por família, cerca de 3.470 casas por família deslocada. Itá não é comparável com os outros, porque a conta é por família.

## 5. Volume útil histórico de Sobradinho (SAR/ANA, firme)

Fonte: https://www.ana.gov.br/sar0/MedicaoSin (reservatório 19121). Série diária completa em `sobradinho_sar_diario.csv`, de 01/01/1980 a 27/12/2026. Valores acima de 100% aparecem em 1980 (cota acima do máximo normal).

Mínimos anuais do volume útil (%, data, cota em m):

| ano | mínimo | data | cota |
|---|---|---|---|
| 1987 | 10,92 | 11/12 | 382,90 |
| 1999 | 11,34 | 17/11 | 382,98 |
| 2001 | 5,37 | 23/11 | 381,76 |
| 2003 | 10,45 | 15/12 | 382,81 |
| 2007 | 12,49 | 07/12 | 383,20 |
| 2014 | 15,61 | 02/12 | 383,77 |
| **2015** | **1,03** | **02/12** | **380,76** (mínimo de toda a série) |
| 2016 | 2,02 | 12/01 | 381,00 |
| **2017** | **1,98** | **15/11** | 380,99 |
| 2018 | 9,79 | 01/01 | 382,68 |
| 2019 | 25,78 | 06/12 | 385,38 |
| 2021 | 32,88 | 28/10 | 386,33 (não foi ano crítico em Sobradinho) |
| 2022 | 100,00 em 27/05 (máximo) | | |
| 2026 | mínimo de 43,12 em 13/01; 100,00 em 30/04; 53,03 em 26/12 | | |

Leitura: a crise foi de 2015 a 2017, com dois fundos perto de 1% a 2% (dez. de 2015 e nov. de 2017). 2021 não serve como "ano de seca" para Sobradinho. Uma reportagem cita "1,98% em dezembro de 2015", que na série do SAR é o valor de 15/11/2017. Em dez. de 2015 o mínimo foi 1,03%. Use o SAR.

**Cocorobó (Canudos), SAR Nordeste, firme mas irregular:** mínimos válidos de 5,21% (30/09/1999), 8,58% (29/12/2023), 12,93% (30/11/2018) e 13,31% (17/12/2013). Em 23/12/2026 estava em 48,61%. Há registros com cota 0,00 e volume 0% (ex.: 04/08/2010), que são erro de dado e não seca. A série está em `cocorobo_sar.csv`.

---

## Recomendação para os mapas

1. Base: malhas do IBGE (já em uso) e hidrografia da BHO 50K da ANA (São Francisco e Vaza-Barris).
2. Lago cheio: polígono do OSM (Sobradinho 6090315, Cocorobó 9172324), crédito ODbL.
3. Lago encolhendo: contornos por limiar da ocorrência do JRC GSW v1.4 (download direto, sem GEE), calibrados pela área por cota do ONS e pela série diária do SAR. Rotular como simulação.
4. Sedes velhas: pontos do OSM para Remanso, Pilão Arcado e Canudos (conferir em imagem de satélite de 2015/2017). Casa Nova e Sento Sé ficam como "posição aproximada" ou sem ponto até achar fonte (carta do IBGE, se for de antes de 1977).
5. Créditos na tela: "ANA/SNIRH", "ONS (CC BY)", "EC JRC/Google" (com citação de Pekel et al. 2016 na descrição), "© colaboradores do OpenStreetMap", "IBGE", "ANEEL SIGA (ODbL)", "EPE, Anuário Estatístico de Energia Elétrica 2026".
