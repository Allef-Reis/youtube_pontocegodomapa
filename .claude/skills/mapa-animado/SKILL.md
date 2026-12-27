---
name: mapa-animado
description: Monta e confere o filme (filme.py) de um vídeo do Ponto Cego do Mapa com o motor do canal (ferramentas/motor.py): dados, câmera, cenas, a conta na tela, créditos de mapa e o render em pedaços. Use ao começar os mapas de um vídeo novo, ao mexer em cenas ou câmera, e para conferir quadros antes de entregar.
---

# Mapa animado

Base: `ferramentas/motor.py` (leia a docstring do topo). Exemplos completos: `videos/02-sergipe/filme.py` (motor compartilhado) e `videos/01-sete-quedas/filme.py` (relevo e água). Dados oficiais: `ferramentas/ibge.py` (divisas), `dados/` (scripts de download, nunca os arquivos no Git).

## Passos

1. **Dados**: script em `dados/baixar_<tema>.py` com a URL e a licença de cada fonte; cache em `videos/NN/cache/dados.pkl`. Fontes aceitas: IBGE, OSM (crédito no canto), Copernicus DEM (aviso literal na descrição), Natural Earth. Nada de fotos de agência ou de Itaipu.
2. **Projeção**: `configurar(lat0)` com a latitude média da área.
3. **Câmera**: `trilho([(t, Cam)], voo='vanwijk', curva=quintica)` para voos longos (afasta, atravessa, aproxima); `voo='log'` para aproximações curtas no mesmo lugar. Chaves presas aos tempos da fala (`T.I(bloco, n)`, `T.Z(bloco, n)`), nunca a segundos fixos.
4. **Cenas**: uma troca visual a cada 15 a 30 s (seguir o campo `"tela"` do roteiro). Peças prontas: `conta()` (assinatura), `contador()` (número que corre sem tremer), `barras()`, `relogio()`, `luzes()`, `coluna()` para texto à esquerda.
5. **Legibilidade**: texto mínimo de 30 px, 46 px na conta; nada importante a menos de 60 px das bordas; rodapé de fontes em y 996 e crédito em y 1036, sem encostar.
6. **Crédito fixo** no canto inferior direito com todas as fontes de mapa daquele vídeo.
7. **Tela final**: últimos 20 s com fundo limpo e espaço para 2 vídeos e o botão de inscrição.

## Conferência (sem pedir ao autor)

- `python videos/NN/filme.py q t1 t2 ...` gera quadros de teste em `cache/quadros/`. Montar uma grade e olhar: um quadro por cena, mais o primeiro segundo, a pergunta do meio e a tela final.
- Conferir: texto cortado, sobreposição de rótulos, número que encosta no mapa, contagem que para antes do valor final, crédito visível.
- Render: `python ferramentas/montar.py videos/NN nome` (12 processos, pedaços de 300 quadros; `--manter` reaproveita pedaços se o filme não mudou). Depois, extrair 10 a 12 quadros do mp4 final com ffmpeg e olhar de novo.
- Um render completo leva de 1h30 a 2h: rodar em segundo plano e não disputar processador com outras tarefas pesadas.
