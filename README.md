# Ponto Cego do Mapa

Projeto do canal **Ponto Cego do Mapa** no YouTube: vídeos de 7 a 12 minutos que respondem perguntas curiosas sobre lugares, com mapas animados e narração, sem aparecer rosto.

## Estrutura

```text
docs/
  identidade.md          nome, descrição, voz e visual
  plano.md               decisões, próximos passos e rotina
  roteiros-30-videos.md  30 roteiros estruturados, com tempo médio
dados/
  municipios_2022.csv    população do Censo 2022 (IBGE) e sede de cada município
  baixar_dados.py        baixa os contornos dos mapas
ferramentas/
  voz.py                 narração em português, sem custo
fontes/                  letras usadas nos vídeos
videos/
  00-piloto-brasil-vazio/  trecho de 1min04 já pronto
```

## Refazer o piloto

Precisa de Python 3.11 ou mais novo, `ffmpeg` e a biblioteca Cairo. No Windows, o caminho mais simples é o WSL (Ubuntu), com `sudo apt install ffmpeg libcairo2`.

```bash
pip install -r requirements.txt
python videos/00-piloto-brasil-vazio/montar.py
```

O resultado fica em `videos/00-piloto-brasil-vazio/saida/`. Vídeos, áudios e modelos de voz não vão para o Git, por causa do tamanho.

## Fontes e licenças

- População: IBGE, Censo 2022, tabela 4714 do Sidra.
- Coordenadas das sedes: [kelvins/municipios-brasileiros](https://github.com/kelvins/municipios-brasileiros).
- Contornos: Natural Earth e [click_that_hood](https://github.com/codeforamerica/click_that_hood).
- Voz: Kokoro, pelo pacote do [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx).
- Letras: Archivo Black e Inter, ambas com licença SIL Open Font.
