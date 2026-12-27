"""Radar de tendências do Ponto Cego do Mapa: o que está em alta e tem lugar ou mapa no meio.

  python ferramentas/radar_tendencias.py [dias=7]

Fontes públicas, sem chave e sem dados pessoais:
  Google Trends Brasil (RSS das buscas em alta do dia)
  Wikipédia em português (páginas mais lidas de cada um dos últimos dias, API da Wikimedia)
  Google Notícias (manchetes da semana com palavras de geografia)
Cruza tudo com lugares oficiais (municípios do Censo 2022, estados, países pela API do IBGE)
e com palavras de tema (enchente, fronteira, cachoeira...). Grava:
  reports/radar/AAAA-MM-DD.md   candidatos a vídeo, com a origem de cada sinal
  reports/radar/historico.csv   um registro por termo e dia, para ver o que sobe semana a semana
A leitura e a decisão ficam com a skill radar-tendencias.
"""
import os, sys, re, csv, json, math, datetime, unicodedata, collections
import xml.etree.ElementTree as ET
import requests

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SAIDA = os.path.join(RAIZ, 'reports', 'radar')
UA = {'User-Agent': 'radar-pauta/1.0 (canal educativo de mapas)'}
HOJE = datetime.date.today()

UFS = ['Acre', 'Alagoas', 'Amapá', 'Amazonas', 'Bahia', 'Ceará', 'Distrito Federal', 'Espírito Santo', 'Goiás',
       'Maranhão', 'Mato Grosso', 'Mato Grosso do Sul', 'Minas Gerais', 'Pará', 'Paraíba', 'Paraná', 'Pernambuco',
       'Piauí', 'Rio de Janeiro', 'Rio Grande do Norte', 'Rio Grande do Sul', 'Rondônia', 'Roraima',
       'Santa Catarina', 'São Paulo', 'Sergipe', 'Tocantins']
# Lugares e regiões que não são município nem estado, mas são assunto do canal.
REGIOES = ['Amazônia', 'Pantanal', 'Cerrado', 'Caatinga', 'Mata Atlântica', 'Pampa', 'Sertão', 'Nordeste',
           'Transamazônica', 'Fernando de Noronha', 'Itaipu', 'Sete Quedas', 'Rio São Francisco', 'Rio Amazonas',
           'Rio Paraná', 'Rio Paraguai', 'Rio Tietê', 'Rio Negro', 'Lençóis Maranhenses', 'Chapada Diamantina',
           'Serra do Mar', 'Antártida', 'Atlântico', 'Pacífico', 'Andes', 'Patagônia', 'Groenlândia', 'Ártico',
           'Saara', 'Sibéria', 'Himalaia', 'Everest', 'Canal do Panamá', 'Estreito de Ormuz', 'Mar Vermelho']
# Palavras que fazem de uma notícia um possível vídeo de mapa.
TEMAS = ['enchente', 'cheia', 'seca', 'estiagem', 'barragem', 'represa', 'hidrelétrica', 'cachoeira', 'fronteira',
         'divisa', 'território', 'anexação', 'ilha', 'arquipélago', 'terremoto', 'tremor', 'vulcão', 'tsunami',
         'ciclone', 'furacão', 'tornado', 'deslizamento', 'queimada', 'desmatamento', 'geleira', 'neve', 'geada',
         'onda de calor', 'nível do mar', 'erosão', 'censo', 'IBGE', 'população', 'novo município',
         'novo estado', 'emancipação', 'cratera', 'meteorito', 'eclipse', 'rodovia', 'ferrovia', 'ponte',
         'apagão', 'fuso horário', 'horário de verão', 'nível recorde']
CONSULTAS = ['enchente OR cheia OR seca OR estiagem', 'barragem OR hidrelétrica OR cachoeira OR rio',
             'fronteira OR divisa OR território OR anexação', 'terremoto OR vulcão OR tsunami OR ciclone',
             'censo OR IBGE OR "novo município" OR emancipação', 'ilha OR arquipélago OR geleira OR "nível do mar"',
             'ferrovia OR rodovia OR ponte OR canal OR porto', 'mapa OR "fuso horário" OR "horário de verão"']
# Nomes de lugar que quase sempre querem dizer outra coisa.
AMBIGUOS = {'natal', 'vitória', 'brasil', 'esperança', 'união', 'paraíso', 'independência', 'bonito', 'serra',
            'capital', 'pedra', 'palmeira', 'cruz', 'jardim', 'liberdade', 'primavera', 'canoas', 'barra',
            'franca', 'santana', 'américa', 'geórgia', 'chade', 'guiné', 'colombo', 'oriente', 'presidente',
            'mundo novo', 'planalto', 'formosa', 'lucas', 'vera', 'cláudia', 'rio', 'mar', 'porto', 'sertão',
            'mirante', 'cabo', 'estrela', 'patos', 'sobral', 'toledo', 'cascavel', 'marília', 'luziânia'}

def norm(t):
    """Minúsculas, com acento: sem ele, "Pará" vira a preposição "para"."""
    return unicodedata.normalize('NFC', t.lower())

def baixar_json(url, **kw):
    r = requests.get(url, headers=UA, timeout=40, **kw); r.raise_for_status(); return r.json()

def lugares():
    """{termo normalizado: (nome, tipo, peso)}; peso maior para lugar grande ou do tema do canal."""
    L = {}
    with open(os.path.join(RAIZ, 'dados', 'municipios_2022.csv'), encoding='utf8') as f:
        for m in csv.DictReader(f):
            p = int(m['populacao_2022'])
            if p >= 40000 and norm(m['nome']) not in AMBIGUOS:
                L[norm(m['nome'])] = (m['nome'], 'município', 1 + math.log10(p / 40000))
    for u in UFS: L[norm(u)] = (u, 'estado', 1.6)
    for r in REGIOES: L[norm(r)] = (r, 'região', 2.0)
    cache = os.path.join(RAIZ, 'dados', 'baixados', 'paises_ibge.json')
    if not os.path.exists(cache):
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        json.dump(baixar_json('https://servicodados.ibge.gov.br/api/v1/localidades/paises'),
                  open(cache, 'w', encoding='utf8'), ensure_ascii=False)
    for p in json.load(open(cache, encoding='utf8')):
        n = p['nome'] if isinstance(p['nome'], str) else p['nome']['abreviado']
        if norm(n) not in AMBIGUOS and norm(n) not in L: L[norm(n)] = (n, 'país', 1.3)
    return L

def achar(texto, L):
    """Lugares citados num texto (o nome mais longo ganha: 'Mato Grosso do Sul' antes de 'Mato Grosso')."""
    t = ' ' + re.sub(r'[^\w]+', ' ', norm(texto)) + ' '; achados = []
    for k in sorted(L, key=len, reverse=True):
        if f' {k} ' in t: achados.append(k); t = t.replace(f' {k} ', ' # ')
    return achados

def temas_em(texto):
    t = norm(texto); return [x for x in TEMAS if re.search(r'\b%s\b' % re.escape(norm(x)), t)]

# ---------- fontes ----------
def google_trends():
    raiz = ET.fromstring(requests.get('https://trends.google.com/trending/rss?geo=BR', headers=UA, timeout=40).content)
    ns = {'ht': 'https://trends.google.com/trending/rss'}; itens = []
    for it in raiz.iter('item'):
        trafego = int(re.sub(r'\D', '', it.findtext('ht:approx_traffic', '0', ns)) or 0)
        noticias = [(n.findtext('ht:news_item_title', '', ns), n.findtext('ht:news_item_url', '', ns))
                    for n in it.findall('ht:news_item', ns)]
        itens.append({'termo': it.findtext('title', ''), 'trafego': trafego, 'noticias': noticias})
    return itens

def wikipedia(dias, desde=1):
    vistas = collections.Counter()
    for k in range(desde, desde + dias):
        d = (HOJE - datetime.timedelta(days=k)).strftime('%Y/%m/%d')
        try: arts = baixar_json(f'https://wikimedia.org/api/rest_v1/metrics/pageviews/top/pt.wikipedia/all-access/{d}')
        except Exception as ex: print('  wikipédia', d, 'falhou:', ex); continue
        for a in arts['items'][0]['articles']:
            if ':' in a['article']: continue                    # páginas especiais, ficheiros
            vistas[a['article']] += a['views']
    return vistas

def google_noticias(dias):
    itens = []
    for q in CONSULTAS:
        url = 'https://news.google.com/rss/search'
        par = {'q': f'{q} when:{dias}d', 'hl': 'pt-BR', 'gl': 'BR', 'ceid': 'BR:pt-419'}
        try: raiz = ET.fromstring(requests.get(url, params=par, headers=UA, timeout=40).content)
        except Exception as ex: print('  notícias falhou:', ex); continue
        for it in raiz.iter('item'):
            tit = it.findtext('title', '').rsplit(' - ', 1)[0]          # tira o nome do jornal do fim
            itens.append({'titulo': tit, 'fonte': it.findtext('source', ''), 'link': it.findtext('link', ''), 'data': it.findtext('pubDate', '')})
    vistos, unicos = set(), []
    for i in itens:
        k = norm(i['titulo'])[:80]
        if k not in vistos: vistos.add(k); unicos.append(i)
    return unicos

# ---------- pauta ----------
def roteiros():
    """[(número, título, texto normalizado da seção)] de docs/roteiros-30-videos.md."""
    txt = open(os.path.join(RAIZ, 'docs', 'roteiros-30-videos.md'), encoding='utf8').read()
    cab = list(re.finditer(r'^### (\d+)\. (.+?)(?: \(\d+ min\))?$', txt, re.M)); out = []
    for a, b in zip(cab, cab[1:] + [None]):
        sec = txt[a.start():b.start() if b else len(txt)]
        out.append((int(a.group(1)), a.group(2), ' ' + re.sub(r'[^\w]+', ' ', norm(sec)) + ' '))
    return out

def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    os.makedirs(SAIDA, exist_ok=True); L = lugares()
    sinais = collections.defaultdict(lambda: {'pontos': 0.0, 'fontes': set(), 'provas': [], 'temas': set()})
    def somar(k, pts, fonte, prova, temas=()):
        s = sinais[k]; s['pontos'] += pts * L[k][2]; s['fontes'].add(fonte); s['temas'].update(temas)
        if prova and len(s['provas']) < 4: s['provas'].append(prova)

    print('Google Trends...'); gt = google_trends()
    for it in gt:
        texto = it['termo'] + ' ' + ' '.join(t for t, _ in it['noticias'])
        tm = temas_em(texto)
        for k in achar(texto, L):
            somar(k, math.log10(max(it['trafego'], 100)) * (2 if tm else 1), 'Trends',
                  f"Trends: \"{it['termo']}\" ({it['trafego']}+ buscas)" + (f" · {it['noticias'][0][0]}" if it['noticias'] else ''), tm)
    print('Wikipédia...'); wp = wikipedia(dias); antes = wikipedia(dias, desde=dias + 1)
    for art, v in wp.most_common(1000):
        nome = art.replace('_', ' '); base = re.sub(r'\s*\(.*\)$', '', nome)
        k = norm(base)
        if k not in L or not (nome == base or '(' in nome): continue   # a página é do lugar, não de outra coisa
        cresc = v / max(antes.get(art, 0), v * 0.1)               # fora do top na semana anterior conta como x10
        if cresc < 1.5: continue                                  # lugar sempre lido (capitais) não é tendência
        somar(k, math.log10(max(v, 10)) * min(cresc, 5) * 0.5, 'Wikipédia',
              f'Wikipédia: "{nome}" com {v:,} leituras em {dias} dias, {cresc:.1f}x a semana anterior'.replace(',', '.'))
    print('Google Notícias...'); gn = google_noticias(dias)
    por_lugar = collections.Counter()
    for it in gn:
        tm = temas_em(it['titulo'])
        if not tm: continue
        for k in achar(it['titulo'], L):
            por_lugar[k] += 1
            somar(k, 0.6, 'Notícias', f"Notícia: {it['titulo']} ({it['fonte']})", tm)

    pauta = roteiros(); ranking = sorted(sinais.items(), key=lambda kv: -kv[1]['pontos'])
    hist = os.path.join(SAIDA, 'historico.csv'); anteriores = collections.defaultdict(list)
    velhas = []                                         # rodar de novo no mesmo dia substitui as linhas do dia
    if os.path.exists(hist):
        velhas = [r for r in csv.DictReader(open(hist, encoding='utf8')) if r['data'] != HOJE.isoformat()]
        for r in velhas: anteriores[r['termo']].append(r['data'])
    with open(hist, 'w', encoding='utf8', newline='') as f:
        w = csv.writer(f); w.writerow(['data', 'termo', 'tipo', 'pontos', 'fontes'])
        for r in velhas: w.writerow([r['data'], r['termo'], r['tipo'], r['pontos'], r['fontes']])
        for k, s in ranking[:40]: w.writerow([HOJE.isoformat(), L[k][0], L[k][1], f"{s['pontos']:.1f}", '+'.join(sorted(s['fontes']))])

    linhas = [f'# Radar de tendências, {HOJE.strftime("%d/%m/%Y")}', '',
              f'Janela: últimos {dias} dias. Fontes: Google Trends Brasil ({len(gt)} buscas em alta), '
              f'Wikipédia pt (top 1.000 por dia, só o que cresceu 1,5x ou mais sobre a semana anterior), Google Notícias ({len(gn)} manchetes com palavras de geografia).',
              'Pontos = intensidade do sinal x peso do lugar (região do tema > estado > país > município grande). '
              'Sinal em mais de uma fonte vale mais que pontos altos numa só.', '',
              '## Lugares em alta', '', '| # | Lugar | Tipo | Pontos | Fontes | Temas | Semanas no radar |', '|---|---|---|---|---|---|---|']
    for i, (k, s) in enumerate(ranking[:25], 1):
        linhas.append(f"| {i} | {L[k][0]} | {L[k][1]} | {s['pontos']:.1f} | {', '.join(sorted(s['fontes']))} | "
                      f"{', '.join(sorted(s['temas'])) or '-'} | {len(set(anteriores.get(L[k][0], []))) + 1} |")
    linhas += ['', '## Por que cada um está em alta (até 4 sinais)', '']
    for k, s in ranking[:12]:
        linhas.append(f'**{L[k][0]}**'); linhas += [f'- {p}' for p in s['provas']]; linhas.append('')
    linhas += ['## Roteiros da pauta que a tendência puxa', '']
    achou = False
    for n, tit, sec in pauta:
        hits = [L[k][0] for k, sg in ranking[:40] if sg['temas'] and f' {k} ' in sec]
        if hits: achou = True; linhas.append(f'- Roteiro {n}, "{tit}": {", ".join(hits[:4])}')
    if not achou: linhas.append('- Nenhum roteiro da pauta bate com os lugares em alta desta semana.')
    linhas += ['', '## Manchetes de geografia da semana (amostra)', '']
    for it in [i for i in gn if temas_em(i['titulo']) and achar(i['titulo'], L)][:20]:
        linhas.append(f"- {it['titulo']} ({it['fonte']})")
    linhas += ['', '---', 'Gerado por `ferramentas/radar_tendencias.py`. A avaliação (encaixe, concorrência, prazo) é feita pela skill `radar-tendencias`.']
    out = os.path.join(SAIDA, HOJE.isoformat() + '.md')
    open(out, 'w', encoding='utf8').write('\n'.join(linhas) + '\n'); print('pronto:', out)

if __name__ == '__main__':
    main()
