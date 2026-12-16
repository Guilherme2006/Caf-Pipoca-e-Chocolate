"""Gera todas as páginas HTML do site a partir dos arquivos em dados/.

Uso:  python automacao/gerar_site.py
"""
import json, os, re, html, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = RAIZ
DADOS = os.path.join(RAIZ, 'dados')


def carregar(nome):
    with open(os.path.join(DADOS, nome), encoding='utf-8') as f:
        return json.load(f)


SITE = carregar('site.json')
SOBRE, LINKS = SITE['sobre'], SITE['links']
FAVICON = "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>☕</text></svg>"
MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']

CATS = [('romance', 'Romance', '💕'), ('fantasia', 'Fantasia', '🐉'), ('classicos', 'Clássicos', '🏛️'),
        ('suspense', 'Suspense & sombrios', '🌑'), ('nacionais', 'Nacionais', '🇧🇷'),
        ('historias-reais', 'Histórias reais', '🕯️'), ('lendo-agora', 'Lendo agora', '📖')]
CAT_SLUG = {'Romance': 'romance', 'Fantasia': 'fantasia', 'Clássicos': 'classicos', 'Suspense': 'suspense',
            'Nacionais': 'nacionais', 'Histórias reais': 'historias-reais', 'Lendo agora': 'lendo-agora'}


def slug(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def esc(t):
    return html.escape(t, quote=True)


def linkifica(t):
    return re.sub(r'@([A-Za-z0-9_.]+[A-Za-z0-9_])',
                  r'<a href="https://www.instagram.com/\1/" target="_blank" rel="noopener">@\1</a>', t)


# ------------------------------------------------------------------ modelo único de resenha
resenhas = []
for n in sorted(carregar('resenhas.json'), key=lambda x: x['data'], reverse=True):
    a, m, d = n['data'].split('-')
    resenhas.append(dict(
        url=f"resenha-{n['slug']}.html", titulo=n['titulo'], autor=n.get('autor'), emoji=n.get('emoji') or '📖',
        cats=n['cats'], tags=n.get('gosta') or [], gancho=n['gancho'], tipo=n.get('tipo') or 'Resenha',
        dia=d, mes=MESES[int(m) - 1], data_txt=f"{int(d)} de {MESES[int(m)-1]}. {a}",
        capa=None, imagem=n.get('imagem'), nota=None, ficha=None, citacao=None, paragrafos=n['texto'],
        pergunta=n.get('pergunta'), obs=n.get('nota'), post=n.get('post'), notas=n.get('notas'),
        extra=(n['primeiras_impressoes'], 'Primeiras impressões (reel)') if n.get('primeiras_impressoes') else None,
        nova=True))

for v in carregar('acervo.json'):
    resenhas.append(dict(
        url=f"resenha-livro{v['num']}.html", titulo=v['titulo'], autor=v.get('autor'), emoji=v['emoji'],
        cats=v['cats'], tags=[], gancho=v['gancho'], tipo='Acervo', dia=None, mes=None, data_txt=None,
        capa=v['capa'], imagem=None, nota=v['nota'], ficha=v['ficha'], citacao=v['citacao'],
        paragrafos=v['paragrafos'], pergunta=None, obs=None, post=None, extra=None, nova=False, num=v['num'],
        notas=v.get('notas')))

# tags que mais aparecem (para a nuvem)
contagem = {}
for r in resenhas:
    for t in r['tags']:
        contagem[t] = contagem.get(t, 0) + 1
TAGS_NUVEM = sorted(contagem, key=lambda t: (-contagem[t], len(t)))[:24]


# ------------------------------------------------------------------ pedaços comuns
def mil(n):
    return f"{n/1000:.1f} mil".replace('.', ',') if n >= 1000 else str(n)


NOTAS = [('escrita', '☕', 'Escrita'), ('diversao', '🍿', 'Diversão'), ('coracao', '🍫', 'Coração')]


def icones(n, icone='☕'):
    n = max(0, min(5, int(n)))
    return ''.join(f'<i class="cheia">{icone}</i>' for _ in range(n)) + \
        ''.join(f'<i class="vazia">{icone}</i>' for _ in range(5 - n))


def xicaras(n, rotulo='Nota da Giu'):
    return f'<span class="xicaras" role="img" aria-label="{rotulo}: {n} de 5">{icones(n)}</span>'


def notas_validas(r):
    ns = r.get('notas') or {}
    return {k: int(ns[k]) for k, _, _ in NOTAS if isinstance(ns.get(k), (int, float)) and 0 <= ns[k] <= 5} or None


def notas_mini(r):
    """Notas compactas para os cards."""
    ns = notas_validas(r)
    if ns:
        partes = ''.join(f'<span>{ic}<b>{ns[k]}</b></span>' for k, ic, _ in NOTAS if k in ns)
        desc = ', '.join(f'{rot} {ns[k]}' for k, _, rot in NOTAS if k in ns)
        return f'<span class="notas-mini" role="img" aria-label="Notas da Giu: {desc}, de 5">{partes}</span>'
    if r.get('nota'):
        return xicaras(r['nota'])
    return ''


def boletim(r):
    """Quadro de notas da página da resenha."""
    ns = notas_validas(r)
    if ns:
        linhas = ''.join(f'''<div class="nota-linha"><span class="nota-rotulo">{ic} {rot}</span>
                            <span class="xicaras" role="img" aria-label="{rot}: {ns[k]} de 5">{icones(ns[k], ic)}</span><b>{ns[k]}/5</b></div>'''
                         for k, ic, rot in NOTAS if k in ns)
    elif r.get('nota'):
        linhas = f'''<div class="nota-linha"><span class="nota-rotulo">☕ Nota geral</span>
                            {xicaras(r['nota'])}<b>{r['nota']}/5</b></div>'''
    else:
        return ''
    return f'<div class="boletim"><span class="boletim-titulo">As notas da Giu</span>{linhas}</div>'


def tempo_leitura(r):
    texto = ' '.join([r.get('citacao') or ''] + list(r['paragrafos']))
    palavras = len(re.sub(r'<[^>]+>', ' ', texto).split())
    minutos = max(1, round(palavras / 200))
    bebida = 'dá um espresso' if minutos <= 2 else 'dá um cafezinho' if minutos <= 5 else 'pega um cappuccino'
    return f'☕ {minutos} min de leitura · {bebida}'


def livro3d(img):
    return f'<span class="livro3d">{img}</span>'


def head(root, titulo, desc):
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{esc(titulo)}</title>
    <meta name="description" content="{esc(desc)}">
    <meta name="theme-color" content="#341f1f">
    <meta property="og:title" content="{esc(titulo)}">
    <meta property="og:description" content="{esc(desc)}">
    <meta property="og:type" content="website">
    <meta property="og:locale" content="pt_BR">
    <link rel="icon" href="{FAVICON}">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Caveat:wght@600;700&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600;1,700&family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="{root}css/style.css">
    <script src="{root}js/tema.js"></script>
</head>
<body>
    <a class="pular" href="#conteudo">Pular para o conteúdo</a>
'''


def cabecalho(root, ativo):
    def item(nome, href, chave, cls=''):
        cur = ' aria-current="page"' if chave == ativo else ''
        c = f' class="{cls}"' if cls else ''
        return f'<li><a href="{root}{href}"{cur}{c}>{nome}</a></li>'
    return f'''
    <header class="topo">
        <div class="container">
            <a href="{root}index.html" class="logo-ribbon" aria-label="Café Pipoca &amp; Chocolate, página inicial">
                <span class="logo-text">Café Pipoca &amp; Chocolate</span>
            </a>
            <button class="tema-btn" type="button" aria-pressed="false" aria-label="Modo sessão da meia-noite" title="Sessão da meia-noite">🌙</button>
            <button class="menu-btn" aria-expanded="false" aria-controls="nav" aria-label="Abrir menu">☰</button>
            <nav class="nav" id="nav" aria-label="Principal">
                <ul>
                    {item("Início", "index.html", "inicio")}
                    {item("Resenhas", "resenhas.html", "resenhas")}
                    {item("Sobre", "sobre.html", "sobre")}
                    {item("Parcerias", "sobre.html#parcerias", "parcerias")}
                    {item("Fale comigo", "contato.html", "contato", "nav-cta")}
                </ul>
            </nav>
        </div>
    </header>
'''


def redes(root, todas=True):
    base = [('Instagram', LINKS['instagram'], f'{root}images/instagram.svg'),
            ('YouTube', LINKS['youtube'], f'{root}images/youtube-icon.webp'),
            ('TikTok', LINKS['tiktok'], f'{root}images/tiktok.svg'),
            ('Facebook', LINKS['facebook'], f'{root}images/facebook.svg')]
    extra = [('Skoob', LINKS['skoob'], '📚'), ('Pinterest', LINKS['pinterest'], '📌'), ('Kwai', LINKS['kwai'], '🎬')]
    out = []
    for nome, url, ic in base + (extra if todas else []):
        icone = f'<img src="{ic}" alt="">' if ic.endswith(('.svg', '.webp')) else f'<span aria-hidden="true">{ic}</span>'
        out.append(f'<a class="rede" href="{url}" target="_blank" rel="noopener noreferrer">{icone}{nome}</a>')
    return '<div class="redes">' + ''.join(out) + '</div>'


def rodape(root, extra=''):
    cats = ''.join(f'<li><a href="{root}resenhas.html?cat={s}">{e} {n}</a></li>' for s, n, e in CATS)
    return f'''
    <footer>
        <div class="container">
            <p class="rodape-grande">Histórias<br><em>em cartaz.</em></p>
            <div class="rodape-grid">
                <div>
                    <h3>Café, Pipoca &amp; Chocolate</h3>
                    <p style="margin-bottom:18px;max-width:380px">Transformando histórias em experiências. Resenhas de livros e filmes feitas com café meio frio, chocolate quente e muito carinho, direto de Tietê/SP. ☕🍿🍫</p>
                    {redes(root)}
                </div>
                <div>
                    <h3>Navegue</h3>
                    <ul>
                        <li><a href="{root}index.html">Início</a></li>
                        <li><a href="{root}resenhas.html">Todas as resenhas</a></li>
                        <li><a href="{root}sobre.html">Sobre a Giu</a></li>
                        <li><a href="{root}sobre.html#parcerias">Parcerias &amp; Mídia Kit</a></li>
                        <li><a href="{root}contato.html">Contato</a></li>
                    </ul>
                </div>
                <div>
                    <h3>Categorias</h3>
                    <ul>{cats}</ul>
                </div>
            </div>
            <div class="copy">
                <span>&copy; 2024–<span data-ano>2026</span> Café Pipoca &amp; Chocolate · Giulianna Sucigan</span>
                <span>Feito com ☕ 🍿 🍫</span>
            </div>
        </div>
    </footer>
    <button class="topo-btn" aria-label="Voltar ao topo">↑</button>
    <script src="{root}js/script.js" defer></script>{extra}
</body>
</html>
'''


def escrever(caminho, texto):
    p = os.path.join(OUT, caminho)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(texto)


def pagina(caminho, root, titulo, desc, ativo, corpo, extra=''):
    escrever(caminho, head(root, titulo, desc) + cabecalho(root, ativo) + corpo + rodape(root, extra))


def ingresso(r, root='./'):
    cats = '|'.join(CAT_SLUG[c] for c in r['cats'])
    tags = '|'.join(slug(t) for t in r['tags'])
    if r['nova']:
        canhoto = f'<span class="emoji">{r["emoji"]}</span><span class="dia">{r["dia"]}</span><span class="mes">{r["mes"]}</span>'
    else:
        canhoto = f'<span class="emoji">{r["emoji"]}</span><span class="mes">acervo</span>'
    if r['capa']:
        capa = f'<img class="ingresso-capa" src="{root}images/{r["capa"]}" alt="" loading="lazy">'
    elif r['imagem']:
        capa = f'<img class="ingresso-capa" src="{root}{r["imagem"]}" alt="" loading="lazy">'
    else:
        capa = ''
    por = f'<p class="por">por {esc(r["autor"])}</p>' if r['autor'] else ''
    nota = notas_mini(r)
    etqs = f'<span class="etiqueta tipo">{r["tipo"]}</span>' + ''.join(f'<span class="etiqueta">{c}</span>' for c in r['cats'] if c != 'Lendo agora')
    return f'''<a class="ingresso" href="{root}{r["url"]}" data-cats="{cats}" data-tags="{tags}">
                <div class="canhoto" aria-hidden="true">{canhoto}</div>
                <div class="ingresso-corpo">
                    {capa}
                    <div class="etiquetas">{etqs}</div>
                    <h3>{esc(r["titulo"])}</h3>
                    {por}{nota}
                    <p class="gancho">{esc(r["gancho"])}</p>
                    <span class="ler">Ler resenha</span>
                </div>
            </a>'''


def embed(post, rotulo='Ver este post no Instagram ↗'):
    url = f'https://www.instagram.com/{post}/'
    return f'''<blockquote class="instagram-media" data-instgrm-permalink="{url}" data-instgrm-version="14">
                    <a class="insta-fallback" href="{url}" target="_blank" rel="noopener">📸 {rotulo}</a>
                </blockquote>'''


EMBED_JS = '\n    <script async src="https://www.instagram.com/embed.js"></script>'
novas = [r for r in resenhas if r['nova']]
velhas = [r for r in resenhas if not r['nova']]

# ------------------------------------------------------------------ páginas de resenha
ordem = resenhas
for idx, r in enumerate(ordem):
    ant, prox = ordem[idx - 1], ordem[(idx + 1) % len(ordem)]
    if r['imagem']:
        arte = f'<img class="capa foto-post" src="./{r["imagem"]}" alt="Foto do post sobre {esc(r["titulo"])}">'
    elif r['capa']:
        arte = livro3d(f'<img src="./images/{r["capa"]}" alt="Capa de {esc(r["titulo"])}">')
    else:
        arte = f'<div class="arte-emoji" aria-hidden="true">{r["emoji"]}</div>'
    etqs = f'<span class="etiqueta tipo">{r["tipo"]}</span>' + ''.join(f'<a class="etiqueta" href="./resenhas.html?cat={CAT_SLUG[c]}" style="text-decoration:none">{c}</a>' for c in r['cats'])
    por = f'<p class="por">por <strong>{esc(r["autor"])}</strong></p>' if r['autor'] else ''
    data = f'<p class="por">Publicada em {r["data_txt"]}</p>' if r['data_txt'] else ''
    nota = f'<p class="por tempo">{tempo_leitura(r)}</p>' + boletim(r)

    corpo = []
    if r['citacao']:
        corpo.append(f'<blockquote>{esc(r["citacao"])}</blockquote>')
    sep = ['☕', '🍿', '🍫']
    for k, p in enumerate(r['paragrafos']):
        corpo.append(f'<p>{linkifica(esc(p)) if r["nova"] else p}</p>')
        if not r['nova'] and k < len(r['paragrafos']) - 1:
            corpo.append(f'<div class="divisor" aria-hidden="true">{sep[k % 3]}</div>')
    if r['pergunta']:
        corpo.append(f'''<div class="pergunta"><strong>E você?</strong><p>{esc(r["pergunta"])}</p>
                    <a href="https://www.instagram.com/{r["post"]}/" target="_blank" rel="noopener">Responde lá nos comentários do Instagram ↗</a></div>''')
    corpo.append('<span class="assinatura">Com amor, Giu ☕🍿🍫</span>')

    lateral = []
    if r['ficha']:
        dl = ''.join(f'<dt>{k}</dt><dd>{esc(v)}</dd>' for k, v in r['ficha'].items())
        lateral.append(f'<div class="caixa"><h2>Ficha do livro</h2><dl class="ficha">{dl}</dl></div>')
    if r['tags']:
        lis = ''.join(f'<li><a href="./resenhas.html?tag={slug(t)}" style="text-decoration:none">{esc(t)}</a></li>' for t in r['tags'])
        lateral.append(f'<div class="caixa"><h2>Um livro para quem gosta de:</h2><ul>{lis}</ul></div>')
    if r['obs']:
        lateral.append(f'<div class="caixa nota">📌 {linkifica(esc(r["obs"]))}</div>')
    if r['post']:
        extra = ''
        if r['extra']:
            extra = f'<br><a href="https://www.instagram.com/{r["extra"][0]}/" target="_blank" rel="noopener">🎬 {r["extra"][1]}</a>'
        lateral.append(f'<div class="caixa"><h2>No Instagram</h2><a class="btn" href="https://www.instagram.com/{r["post"]}/" target="_blank" rel="noopener">Ver o post ↗</a>{extra}</div>')
    else:
        lateral.append(f'<div class="caixa"><h2>Mais resenhas</h2><p style="margin-bottom:12px">Tem resenha nova todo dia no Instagram!</p><a class="btn" href="{LINKS["instagram"]}" target="_blank" rel="noopener">Seguir @cafepipocaechocolate</a></div>')

    emb = f'<section class="embed-post" aria-label="Post no Instagram">{embed(r["post"])}</section>' if r['post'] else ''
    html_ = f'''
    <main id="conteudo">
        <div class="pipoca-progresso" aria-hidden="true"><div class="pipoca-barra"><span class="pipoca-ponta">🍿</span></div></div>
        <section class="resenha-topo">
            <div class="container">
                <a class="voltar" href="./resenhas.html">← Todas as resenhas</a>
                <div class="resenha-cabeca">
                    {arte}
                    <div>
                        <div class="etiquetas">{etqs}</div>
                        <h1>{esc(r["titulo"])}</h1>
                        {por}{data}{nota}
                    </div>
                </div>
            </div>
        </section>

        <div class="resenha-corpo">
            <article class="papel">
                {chr(10).join("                " + c for c in corpo).strip()}
            </article>
            <aside class="lateral">
                {"".join(lateral)}
            </aside>
        </div>

        <nav class="navegacao" aria-label="Outras resenhas">
            <a href="./{ant["url"]}"><small>← Anterior</small><strong>{esc(ant["titulo"])}</strong></a>
            <a href="./{prox["url"]}" class="prox"><small>Próxima →</small><strong>{esc(prox["titulo"])}</strong></a>
        </nav>
        {emb}
    </main>
'''
    pagina(r['url'], './', f'{r["titulo"]} | Resenha | Café Pipoca & Chocolate',
           f'Resenha de {r["titulo"]}' + (f', de {r["autor"]}' if r['autor'] else '') + ' no Café Pipoca & Chocolate.',
           'resenhas', html_, EMBED_JS if r['post'] else '')

# a resenha 14 era cópia da 11: vira um atalho para ela
escrever('resenha-livro14.html', '''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><meta http-equiv="refresh" content="0; url=./resenha-livro11.html">
<link rel="canonical" href="./resenha-livro11.html"><title>Corte de Asas e Ruína</title></head>
<body><a href="./resenha-livro11.html">Ir para a resenha de Corte de Asas e Ruína</a></body></html>
''')

# ------------------------------------------------------------------ lista de resenhas
chips = '<button class="chip" data-cat="todas">✨ Todas</button>' + ''.join(
    f'<button class="chip" data-cat="{s}">{e} {n}</button>' for s, n, e in CATS)
tag_nomes = ''.join(f'<span hidden data-tag-nome="{slug(t)}" data-tag-label="{esc(t)}"></span>' for t in contagem)
pagina('resenhas.html', './', 'Resenhas | Café Pipoca & Chocolate',
       'Todas as resenhas do Café Pipoca & Chocolate: romance, fantasia, clássicos, nacionais e muito mais.', 'resenhas', f'''
    <main id="conteudo">
        <section class="cabecalho-pagina">
            <div class="container">
                <span class="sobretitulo">programação completa</span>
                <h1>Tudo que está <em>em cartaz</em></h1>
                <p>{len(resenhas)} histórias resenhadas com café, pipoca e chocolate.</p>
            </div>
        </section>
        <div class="container">
            <div class="filtros">
                <div class="busca" role="search">
                    <span aria-hidden="true">🔎</span>
                    <label for="busca" class="sr">Buscar resenhas</label>
                    <input type="search" id="busca" placeholder="Busque por título, autor, clima… (ex.: enemies to lovers)" autocomplete="off">
                </div>
                <div class="nuvem" role="group" aria-label="Categorias">{chips}</div>
                <div class="filtro-tag" id="filtro-tag"><span></span><button type="button">limpar filtro ✕</button></div>
            </div>
            {tag_nomes}
            <p class="contador" id="contador" aria-live="polite"></p>
            <div class="ingressos" id="lista-resenhas">
            {"".join(ingresso(r) for r in resenhas)}
            </div>
            <p class="vazio" id="vazio" hidden>Nenhuma sessão encontrada 😢 Tenta outra busca!</p>
        </div>
    </main>
''')

# ------------------------------------------------------------------ index
dest = novas[0]
grade = ''.join(ingresso(r) for r in novas[1:7])
nuvem = ''.join(f'<a class="chip" href="./resenhas.html?tag={slug(t)}">🤎 {esc(t)}</a>' for t in TAGS_NUVEM)
acervo = ''.join(f'''<a class="capa-card" href="./{r["url"]}">
                    {livro3d(f'<img src="./images/{r["capa"]}" alt="" loading="lazy">')}
                    <h3>{esc(r["titulo"])}</h3>
                    {xicaras(r["nota"])}
                </a>''' for r in reversed(velhas))
embeds = ''.join(f'<div>{embed(r["post"])}</div>' for r in novas[:3])

pagina('index.html', './', 'Café, Pipoca & Chocolate | Histórias em Cartaz',
       'Resenhas de livros e filmes da Giu, direto de Tietê/SP. Transformando histórias em experiências, com post novo todo dia.',
       'inicio', f'''
    <main id="conteudo">
        <section class="hero">
            <div class="container">
                <div class="letreiro">
                    <span class="selo">📍 Tietê/SP · post novo todo dia</span>
                    <h1>Histórias <em>em cartaz</em></h1>
                    <p class="lead">Transformando histórias em experiências. Resenhas de livros e filmes servidas com café meio frio, pipoca e chocolate quente.</p>
                    <div class="acoes">
                        <a href="./resenhas.html" class="btn">🎟️ Ver a programação</a>
                        <a href="{LINKS["instagram"]}" class="btn btn-amarelo" target="_blank" rel="noopener">Seguir no Instagram</a>
                    </div>
                </div>
                <div class="hero-foto">
                    <svg class="selo-giratorio" viewBox="0 0 300 300" aria-hidden="true">
                        <defs><path id="circulo" d="M150,150 m-132,0 a132,132 0 1,1 264,0 a132,132 0 1,1 -264,0"/></defs>
                        <text><textPath href="#circulo">☕ café · 🍿 pipoca · 🍫 chocolate · histórias em cartaz ·</textPath></text>
                    </svg>
                    <img src="./images/resenhista.jpg" alt="Giulianna, a resenhista do Café Pipoca & Chocolate">
                    <span class="flutuante f1" aria-hidden="true">🍿</span>
                    <span class="flutuante f2" aria-hidden="true">☕</span>
                    <span class="flutuante f3" aria-hidden="true">🍫</span>
                </div>
            </div>
        </section>

        <div class="faixa" aria-hidden="true">
            <div class="faixa-trilho">
                {("<span>☕ Livros 🇧🇷</span><span>🍿 Livros 🌎</span><span>🍫 Filmes</span><span>☕ Leituras coletivas</span><span>🍿 Parcerias</span><span>🍫 Post novo todo dia</span>" * 4)}
            </div>
        </div>

        <section class="secao">
            <div class="container">
                <div class="cabeca-secao">
                    <div>
                        <span class="sobretitulo">estreias da semana</span>
                        <h2>Em cartaz agora</h2>
                    </div>
                    <p>As resenhas mais fresquinhas, direto do Instagram para cá. Pega a pipoca e escolhe a sua sessão.</p>
                </div>

                <a class="destaque revelar" href="./{dest["url"]}">
                    <div class="destaque-arte">
                        <span class="carimbo">Estreia</span>
                        {(f'<img class="destaque-foto" src="./{dest["imagem"]}" alt="">' if dest.get("imagem") else f'<span class="emoji-gigante" aria-hidden="true">{dest["emoji"]}</span>')}
                    </div>
                    <div class="destaque-texto">
                        <div class="etiquetas"><span class="etiqueta tipo">{dest["tipo"]}</span>{"".join(f'<span class="etiqueta">{c}</span>' for c in dest["cats"])}</div>
                        <h3>{esc(dest["titulo"])}</h3>
                        <p class="por">por {esc(dest["autor"])}</p>
                        <blockquote>{esc(dest["gancho"])}</blockquote>
                        <span class="btn" style="align-self:flex-start">Ler agora →</span>
                    </div>
                </a>

                <div class="ingressos">
                    {grade}
                </div>
                <p class="centro mt"><a href="./resenhas.html" class="btn btn-amarelo">Ver toda a programação 🎟️</a></p>
            </div>
        </section>

        <section class="secao secao-clara">
            <div class="container">
                <div class="numeros">
                    <div class="numero revelar"><strong>{mil(SITE["seguidores"])}</strong><span>leitores no Instagram</span></div>
                    <div class="numero revelar"><strong>{SITE["posts"]}+</strong><span>posts publicados</span></div>
                    <div class="numero revelar"><strong>1 por dia</strong><span>post novo, sempre</span></div>
                    <div class="numero revelar"><strong>{len(resenhas)}</strong><span>resenhas aqui no site</span></div>
                </div>
            </div>
        </section>

        <section class="secao secao-rosa">
            <div class="container centro">
                <span class="sobretitulo">escolha pelo clima</span>
                <h2 class="titulo-grande" style="margin-bottom:34px">Um livro para quem gosta de…</h2>
                <div class="nuvem">{nuvem}</div>
            </div>
        </section>

        <section class="secao secao-escura" data-trilho>
            <div class="container">
                <div class="cabeca-secao">
                    <div>
                        <span class="sobretitulo">sessões clássicas</span>
                        <h2>Do acervo</h2>
                    </div>
                    <div class="setas">
                        <button class="seta" data-dir="ant" aria-label="Voltar">←</button>
                        <button class="seta" data-dir="prox" aria-label="Avançar">→</button>
                    </div>
                </div>
                <div class="trilho">{acervo}</div>
                <div class="cabeca-secao" style="margin:50px 0 24px">
                    <div><span class="sobretitulo">autoras da casa</span></div>
                </div>
                <div class="redes">
                    <a class="rede" href="./AutoresNacionais/SilvanaBarosa/SilvanaBarbosa.html"><img src="./images/SilvanaBarbosa.jpg" alt="" style="width:34px;height:34px;border-radius:50%;object-fit:cover">Silvana Barbosa 🇧🇷</a>
                    <a class="rede" href="./AutoresInternacionais/SarahJMaas/SarahJMaas.html"><img src="./images/SarahJMaas.jpg" alt="" style="width:34px;height:34px;border-radius:50%;object-fit:cover">Sarah J. Maas 🌎</a>
                </div>
            </div>
        </section>

        <section class="secao">
            <div class="container sobre-grid">
                <figure class="polaroid revelar">
                    <img src="./images/resenhista.jpg" alt="Foto da Giu">
                    <figcaption>a Giu 🖤</figcaption>
                </figure>
                <div class="sobre-texto revelar">
                    <span class="sobretitulo">quem está por trás</span>
                    <h2 class="titulo-grande" style="margin-bottom:18px">Prazer, Giu!</h2>
                    <p class="grande">“{SOBRE[1]}”</p>
                    <p>{SOBRE[2]} {SOBRE[3]}</p>
                    <ul class="fatos">
                        <li class="chip">📍 Tietê/SP</li><li class="chip">📖 Livros 🇧🇷 e 🌎</li>
                        <li class="chip">🎬 Filmes</li><li class="chip">💅 Unhas literárias</li><li class="chip">👭 Leituras coletivas</li>
                    </ul>
                    <a href="./sobre.html" class="btn">Conhecer mais →</a>
                </div>
            </div>
        </section>

        <section class="secao secao-escura">
            <div class="container">
                <div class="parceria revelar">
                    <div>
                        <span class="sobretitulo">para autores, editoras e marcas</span>
                        <h2>Vamos colocar a sua história em cartaz?</h2>
                        <p>Leitura, resenha, divulgação e publis com o carinho (e a sinceridade) de sempre. Confira o Mídia Kit e vamos conversar.</p>
                        <div style="display:flex;gap:14px;flex-wrap:wrap">
                            <a href="{LINKS["midiakit"]}" class="btn" target="_blank" rel="noopener">📊 Ver Mídia Kit</a>
                            <a href="./contato.html" class="btn btn-escuro">Propor parceria</a>
                        </div>
                    </div>
                    <ul>
                        <li><span>📚</span>Resenhas completas no feed</li>
                        <li><span>🎬</span>Reels e vídeos de primeiras impressões</li>
                        <li><span>👭</span>Leituras coletivas e livro viajante</li>
                        <li><span>📦</span>Recebidos e divulgação de lançamentos</li>
                    </ul>
                </div>
            </div>
        </section>

        <section class="secao">
            <div class="container">
                <div class="cabeca-secao">
                    <div>
                        <span class="sobretitulo">direto do feed</span>
                        <h2>No Instagram</h2>
                    </div>
                    <a href="{LINKS["instagram"]}" class="btn" target="_blank" rel="noopener">@cafepipocaechocolate ↗</a>
                </div>
                <div class="insta-grid">{embeds}</div>
            </div>
        </section>
    </main>
''', EMBED_JS)

# ------------------------------------------------------------------ sobre
destaques = ['Livros 🇧🇷', 'Livros 🌎', 'Lidos', 'Filmes', 'Parcerias', 'Reels', 'Unhas', 'Bastidores', 'Tags']
pagina('sobre.html', './', 'Sobre a Giu | Café Pipoca & Chocolate',
       'Conheça a Giu, a leitora por trás do Café Pipoca & Chocolate, e saiba como fazer parcerias.', 'sobre', f'''
    <main id="conteudo">
        <section class="cabecalho-pagina">
            <div class="container">
                <span class="sobretitulo">os bastidores</span>
                <h1>Prazer, <em>Giu</em> 🖤</h1>
                <p>Leitora, resenhista e criadora do Café Pipoca &amp; Chocolate.</p>
            </div>
        </section>

        <section class="secao">
            <div class="container sobre-grid">
                <figure class="polaroid">
                    <img src="./images/resenhista.jpg" alt="Foto da Giu">
                    <figcaption>Giulianna Sucigan</figcaption>
                </figure>
                <div class="sobre-texto">
                    <p>{SOBRE[0]}</p>
                    <p class="grande">“{SOBRE[1]}”</p>
                    <p>{SOBRE[2]}</p>
                    <p>{SOBRE[3]}</p>
                    <p>Aqui no CPC eu falo de histórias que despertam sentimentos, provocam reflexões e, às vezes, nos tiram completamente da zona de conforto.</p>
                    <span class="assinatura">Com amor, Giu ☕🍿🍫</span>
                    <ul class="fatos">{"".join(f'<li class="chip">{d}</li>' for d in destaques)}</ul>
                    {redes('./')}
                </div>
            </div>
        </section>

        <section class="secao secao-clara">
            <div class="container">
                <div class="cabeca-secao">
                    <div><span class="sobretitulo">dá o play</span><h2>Resenha em vídeo</h2></div>
                    <a class="btn" href="{LINKS["youtube"]}" target="_blank" rel="noopener">Canal no YouTube ↗</a>
                </div>
                <video src="./Videos/O paraiso para Dante_UTC.mp4" controls preload="metadata" playsinline
                       style="width:min(340px,100%);aspect-ratio:9/16;object-fit:cover;border:3px solid var(--marrom);border-radius:22px;box-shadow:var(--sombra-dura);background:var(--marrom)"></video>
            </div>
        </section>

        <section class="secao secao-escura" id="parcerias">
            <div class="container">
                <div class="parceria">
                    <div>
                        <span class="sobretitulo">parcerias e publis</span>
                        <h2>Sua história merece uma sessão especial</h2>
                        <p>Trabalho com autores independentes, editoras e marcas que combinam com o universo do café, da pipoca e do chocolate. Tudo com leitura de verdade e opinião sincera.</p>
                        <div style="display:flex;gap:14px;flex-wrap:wrap">
                            <a href="{LINKS["midiakit"]}" class="btn" target="_blank" rel="noopener">📊 Mídia Kit</a>
                            <a href="./contato.html" class="btn btn-escuro">Fale comigo</a>
                        </div>
                    </div>
                    <ul>
                        <li><span>📸</span>Resenha no feed com carrossel</li>
                        <li><span>🎬</span>Reels, primeiras impressões e unboxing</li>
                        <li><span>👭</span>Leituras coletivas e livro viajante</li>
                        <li><span>🎯</span>Público apaixonado por romance, fantasia e nacionais</li>
                    </ul>
                </div>
            </div>
        </section>
    </main>
''')

# ------------------------------------------------------------------ contato
contato_js = '\n    <script src="https://cdn.emailjs.com/dist/email.min.js"></script>'
pagina('contato.html', './', 'Contato | Café Pipoca & Chocolate',
       'Fale com a Giu: parcerias, indicações de leitura, leituras coletivas ou só um oi.', 'contato', f'''
    <main id="conteudo">
        <section class="cabecalho-pagina">
            <div class="container">
                <span class="sobretitulo">bilheteria</span>
                <h1>Fale <em>comigo</em></h1>
                <p>Parcerias, indicações, leituras coletivas ou só um oi: adoro receber mensagens!</p>
            </div>
        </section>
        <div class="container contato-grid">
            <div class="contato-info">
                <div class="caixa"><h2>📬 Parcerias e publis</h2><p style="margin-bottom:14px">Dá uma olhada no Mídia Kit antes. Lá tem números, público e formatos.</p><a class="btn" href="{LINKS["midiakit"]}" target="_blank" rel="noopener">Abrir Mídia Kit</a></div>
                <div class="caixa"><h2>💬 Respondo mais rápido no direct</h2>{redes('./', False)}</div>
                <div class="caixa nota">📍 Tietê/SP · post novo todo dia no Instagram</div>
            </div>
            <form id="contact-form">
                <div class="campo"><label for="nome">Seu nome</label><input type="text" id="nome" name="nome" autocomplete="name" required></div>
                <div class="campo"><label for="email">E-mail</label><input type="email" id="email" name="email" autocomplete="email" required></div>
                <div class="campo"><label for="assunto">Assunto</label>
                    <select id="assunto" name="assunto">
                        <option>Parceria ou publi</option><option>Indicação de leitura</option>
                        <option>Leitura coletiva</option><option>Só passei para dar um oi</option>
                    </select></div>
                <div class="campo"><label for="mensagem">Mensagem</label><textarea id="mensagem" name="mensagem" required></textarea></div>
                <button type="submit" class="btn">Enviar mensagem ✉️</button>
                <p id="status" class="status" role="status" aria-live="polite"></p>
            </form>
        </div>
    </main>
''', contato_js)


# ------------------------------------------------------------------ autoras
# ------------------------------------------------------------------ autoras
def pagina_autor(a):
    root = '../../'
    cards = ''.join(f'''<a class="capa-card" href="{o['url']}" target="_blank" rel="noopener noreferrer">
                    {livro3d(f'<img src="{root}images/{o["imagem"]}" alt="" loading="lazy">')}<h3>{o['titulo']}</h3><small>Ver na Amazon ↗</small></a>''' for o in a['obras'])
    rs = [r for r in resenhas if r['autor'] and a['filtro'] in r['autor']]
    resenhas_html = ''
    if rs:
        resenhas_html = f'''<section class="secao secao-clara"><div class="container">
            <div class="cabeca-secao"><div><span class="sobretitulo">já passou por aqui</span><h2>Resenhas no blog</h2></div></div>
            <div class="ingressos">{"".join(ingresso(r, root) for r in rs)}</div></div></section>'''
    nome = a['nome']
    pagina(a['caminho'], root, f'{nome} | Café Pipoca & Chocolate', f'Conheça {nome} e suas obras.', '', f'''
    <main id="conteudo">
        <section class="cabecalho-pagina" style="text-align:left">
            <div class="container autor-grid">
                <img src="{root}images/{a['foto']}" alt="Foto de {nome}">
                <div><span class="sobretitulo">{a['origem']}</span><h1>{nome}</h1><p>{a['bio']}</p></div>
            </div>
        </section>
        <section class="secao"><div class="container">
            <div class="cabeca-secao"><div><span class="sobretitulo">para colocar na lista</span><h2>Obras</h2></div></div>
            <div class="obras">{cards}</div>
        </div></section>
        {resenhas_html}
    </main>
''')


for a in carregar('autoras.json'):
    pagina_autor(a)

# ------------------------------------------------------------------ páginas antigas de gênero → filtros
for arq, cat in [('Romance', 'romance'), ('Ficcao', 'fantasia'), ('Aventura', 'fantasia')]:
    escrever(f'SubMenu/Livros/{arq}.html', f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><meta http-equiv="refresh" content="0; url=../../resenhas.html?cat={cat}">
<title>Resenhas | Café Pipoca & Chocolate</title></head>
<body><a href="../../resenhas.html?cat={cat}">Ver resenhas</a></body></html>
''')

# ------------------------------------------------------------------ 404
pagina('404.html', '/', 'Página não encontrada | Café Pipoca & Chocolate',
       'Essa página saiu de cartaz.', '', '''
    <main id="conteudo">
        <section class="cabecalho-pagina">
            <div class="container">
                <span class="sobretitulo">erro 404</span>
                <h1>Essa sessão <em>saiu de cartaz</em></h1>
                <p>A página que você procurou não existe (ou mudou de lugar). Que tal escolher outra história?</p>
                <p style="margin-top:28px"><a class="btn" href="/resenhas.html">🎟️ Ver a programação</a></p>
            </div>
        </section>
    </main>
''')

print('Site gerado:', len(resenhas), 'resenhas')
