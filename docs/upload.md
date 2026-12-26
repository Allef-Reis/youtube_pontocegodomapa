# O que preencher ao subir um vídeo

Ordem das telas no YouTube Studio: **Criar → Enviar vídeos → Detalhes → Elementos do vídeo → Verificações → Visibilidade**.
Os campos marcados com ✅ já vêm preenchidos pelos padrões de upload do canal. Confira, mas não precisa digitar.

## Antes de abrir o Studio

Deixe numa pasta `videos/NN-nome/saida/`:

- [ ] `video.mp4`: 1920 × 1080, com narração
- [ ] `capa.png`: 1280 × 720, até 2 MB
- [ ] `legenda.srt`: `python ferramentas/legenda.py videos/NN-nome`. Para números aparecerem como algarismos, ponha um campo `"legenda"` na fala do `narracao.json`.
- [ ] `publicacao.md`: título, descrição, capítulos, fontes e comentário fixado, prontos para colar

## 1. Detalhes

| Campo | O que pôr | Regra |
| --- | --- | --- |
| **Título** | A pergunta do vídeo | Até 100 caracteres, mas o celular corta perto de 60. A palavra-chave vem no começo. Nada de caixa alta ou clickbait que o vídeo não cumpre. |
| **Descrição** ✅ | Modelo do canal: resumo, capítulos, fontes, aviso de voz sintética | As duas primeiras linhas aparecem na busca, então devem ter a pergunta e a promessa. |
| **Capítulos** | Dentro da descrição: `00:00 Abertura`, depois um por bloco do roteiro | Começam em `00:00`, no mínimo 3, cada um com pelo menos 10 s. |
| **Fontes** | Links das fontes abertas usadas, uma por linha | Obrigatório pela regra do canal. |
| **Miniatura (capa)** | Enviar `capa.png` | Só aparece depois de **verificar o telefone**. Sem isso, o YouTube escolhe um quadro do vídeo. |
| **Playlists** | Ex.: "Brasil no mapa", "História que sumiu do mapa" | Crie quando tiver 2 ou mais vídeos do mesmo tema. |
| **Público** ✅ | "Não, não é conteúdo para crianças" | Já é o padrão do canal. |
| **Restrição de idade** | Não | |

**Mostrar mais:**

| Campo | O que pôr |
| --- | --- |
| **Promoção paga** | Não marcar, a não ser que haja patrocínio |
| **Conteúdo alterado ou sintético** | Mapas animados com voz genérica normalmente **não** exigem. Marque se houver imagem realista gerada por IA de lugar, pessoa ou evento real. Na dúvida, leia o texto da regra na tela e marque. |
| **Capítulos automáticos** | Deixar ligado (os manuais da descrição têm prioridade) |
| **Lugares em destaque** | Ligado; ajuda em vídeos sobre lugares |
| **Tags** ✅ | As do canal + 2 ou 3 do tema (ex.: `sete quedas, itaipu, guaíra`) |
| **Idioma e legendas** ✅ | Português (Brasil); certificação: nenhuma |
| **Data e local da gravação** | Local: o lugar do vídeo (ex.: Guaíra, PR) |
| **Licença** ✅ | Licença padrão do YouTube |
| **Permitir incorporação** | Sim |
| **Categoria** ✅ | Educação |
| **Comentários** ✅ | Ativados, moderação básica |
| **Mostrar quantas pessoas curtiram** ✅ | Sim |

## 2. Elementos do vídeo

| Item | O que fazer |
| --- | --- |
| **Legendas** | Enviar `legenda.srt` (com tempo). Mais confiável que a legenda automática para nomes de lugares. |
| **Tela final** | Últimos 5 a 20 s: "Inscrever-se" + "Vídeo mais recente" (ou o vídeo que continua o tema). Deixe esse espaço livre no vídeo. |
| **Cards** | Opcional: um card apontando para o vídeo relacionado, no momento em que ele é citado. |

## 3. Verificações

O YouTube procura direitos autorais na trilha e nas imagens. Se aparecer algum aviso, **pare e resolva antes de publicar**.

## 4. Visibilidade

| Opção | Quando usar |
| --- | --- |
| **Privado** ✅ | Para subir, conferir no celular e só então decidir |
| **Não listado** | Para mostrar a alguém por link antes de publicar |
| **Programar** | Para publicar. Escolha um horário fixo, por exemplo quinta às 18h (Brasília), e mantenha a cada 15 dias. |

## Depois de publicar

- [ ] **Comentário fixado** em seu nome: uma pergunta que leve a pessoa a responder. Ex.: "Você sabia que Sete Quedas existia? Alguém da sua família chegou a ver?"
- [ ] Assistir no celular: capa, título cortado, legenda e tela final
- [ ] Responder os primeiros comentários nas primeiras 24 h
- [ ] Depois de 48 h, ver a taxa de cliques da capa e a retenção nos primeiros 30 s (em Insights)

---

## Exemplo: teste com o trecho do piloto (privado)

- **Arquivo:** `videos/00-piloto-brasil-vazio/saida/trecho-brasil-vazio-narrado.mp4` (cerca de 64 s)
- **Título:** `[teste] Por que quase metade do Brasil é tão vazia?`
- **Descrição:**

  ```
  Cada ponto de luz no mapa são dez mil brasileiros. Por que a Região Norte, com 45% do território, tem só 8,5% da população?

  Trecho de teste do canal.

  Fontes:
  - IBGE, Censo Demográfico 2022: população dos municípios

  Mapas feitos com dados abertos. A narração deste vídeo usa voz sintética.
  ```

- **Capítulos:** não use. O trecho é curto demais.
- **Capa:** `saida/capa.png`, gerada por `python videos/00-piloto-brasil-vazio/capa.py`. Só pode ser enviada depois de verificar o telefone.
- **Legenda:** `saida/legenda.srt`, gerada por `python ferramentas/legenda.py videos/00-piloto-brasil-vazio`. Envie em Elementos do vídeo → Legendas → "Com tempo".
- **Visibilidade:** Privado
- **O que conferir:** voz depois da compressão, volume da trilha, legibilidade no celular
