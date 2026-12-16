"""Transforma a legenda de um post do Instagram em uma resenha para o site.

A Giu escreve as resenhas sempre no mesmo formato, e este arquivo aproveita isso:

    Olá, queridos leitores! 🖤          -> saudação (sai)
    ...texto da resenha...               -> parágrafos
    Um livro para quem gosta de:         -> lista "para quem gosta de"
    🤎 ...
    Aqui no CPC ...                      -> frase fixa (sai)
    Pergunta para os leitores?           -> caixa "E você?"
    Com amor, Giu ☕🍿🍫                  -> assinatura (sai)
    Livro lido na @...                   -> observação
    #hashtags                            -> usadas só para descobrir a categoria

Para o site saber o NOME do livro e da autora, basta colocar na legenda
(em qualquer lugar) uma linha assim:

    📖 Livro: Nome do Livro
    ✍️ Autora: Nome da Autora

Sem essas linhas, o título vira o gancho da resenha (dá para trocar depois
em dados/resenhas.json).

Para as notas aparecerem no site (de 0 a 5), coloque também:

    ☕ Escrita: 5
    🍿 Diversão: 4
    🍫 Coração: 5
"""
import re
import unicodedata

CATEGORIAS = {
    'Romance': ['romance', 'enemies', 'slow burn', 'slowburn', 'romantic', 'cozy', 'segunda chance',
                'secondchance', 'friends to lovers', 'mocinho', 'romancebooks', 'livroderomance'],
    'Fantasia': ['fantasia', 'fantasy', 'magia', 'reino', 'feérico', 'dragão', 'dragoes'],
    'Clássicos': ['clássico', 'classico', 'classicos', 'clássicos'],
    'Suspense': ['suspense', 'thriller', 'terror', 'horror', 'sombri', 'mistério', 'misterio', 'policial', 'gótic'],
    'Nacionais': ['autoranacional', 'autornacional', 'livronacional', 'ebooknacional', 'romancenacional',
                  'fantasianacional', 'literaturanacional', 'literaturabrasileira', 'ficçãobrasileira',
                  'autora nacional', 'autor nacional', 'livro nacional', 'ebook nacional', 'e-book nacional'],
    'Histórias reais': ['história real', 'historiareal', 'relato real', 'biografia', 'memórias', 'não ficção',
                        'naoficcao'],
}
EMOJI_CATEGORIA = {'Romance': '💕', 'Fantasia': '🐉', 'Clássicos': '🏛️', 'Suspense': '🌑',
                   'Histórias reais': '🕯️', 'Nacionais': '🇧🇷'}

RE_SAUDACAO = re.compile(r'^ol[áa][,!]?\s+querid[oa]s?\s+leitor', re.I)
RE_GOSTA = re.compile(r'para quem gosta de', re.I)
RE_ASSINATURA = re.compile(r'^com amor', re.I)
RE_CPC = re.compile(r'^aqui no cpc', re.I)
RE_LENDO = re.compile(r'leitura atual|lendo agora|sinopse', re.I)
RE_RECEBIDO = re.compile(r'\brecebi\b|recebido', re.I)
RE_NOTA = re.compile(r'^(livro lido|leitura (atual|realizada|coletiva)|lido na|lendo na|dispon[íi]vel|lc\b|@|fotos?\b|parceria|publi)', re.I)
RE_LIVRO = re.compile(r'^\W*(?:livro|t[íi]tulo|obra)\s*:\s*(.+)$', re.I)
RE_NOTA_CPC = re.compile(r'^\W*(escrita|divers[ãa]o|cora[çc][ãa]o)\s*[:=-]\s*([0-5])(?:[.,]\d)?\s*(?:/\s*5)?\s*\W*$', re.I)
CHAVE_NOTA = {'escrita': 'escrita', 'diversão': 'diversao', 'diversao': 'diversao', 'coração': 'coracao', 'coracao': 'coracao'}
RE_AUTOR = re.compile(r'^\W*(?:autor[a]?|autor\(a\)|escritor[a]?)\s*:\s*(.+)$', re.I)
SO_EMOJI = re.compile(r'^[\s☕🍿🍫🖤🤎♥❤️]+$')
MARCADOR = re.compile(r'^[\s🤎♥❤️💛🖤•\-–*✨📌]+')


def slug(texto):
    t = unicodedata.normalize('NFD', texto.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def primeira_frase(texto, limite=140):
    m = re.match(r'(.+?[.!?…])(\s|$)', texto)
    frase = m.group(1) if m else texto
    if len(frase) > limite:
        frase = frase[:limite].rsplit(' ', 1)[0].rstrip(',;:') + '…'
    return frase


def analisar(legenda):
    """Devolve um dicionário com a resenha, ou None se o post não for resenha/leitura."""
    if not legenda:
        return None
    texto = legenda.replace('\r', '')
    hashtags = ' '.join(re.findall(r'#\w+', texto, re.U)).lower()

    # tira linhas que são só hashtags
    linhas = [l for l in texto.split('\n') if not re.fullmatch(r'\s*(#\w+\s*)+', l, re.U)]
    texto = '\n'.join(linhas)
    blocos = [b.strip() for b in re.split(r'\n\s*\n', texto) if b.strip()]

    e_resenha = any(RE_GOSTA.search(b) for b in blocos)
    e_lendo = bool(RE_LENDO.search(texto))
    e_recebido = any(RE_RECEBIDO.search(b) for b in blocos[:3])
    if not (e_resenha or e_lendo or e_recebido):
        return None

    titulo = autor = None
    notas = {}
    gosta, observacoes, corpo = [], [], []
    depois_assinatura = False

    for b in blocos:
        linhas = [l.strip() for l in b.split('\n') if l.strip()]
        # título / autora escritos na legenda
        sobra = []
        for l in linhas:
            if RE_LIVRO.match(l) and not titulo:
                titulo = RE_LIVRO.match(l).group(1).strip()
            elif RE_AUTOR.match(l) and not autor:
                autor = RE_AUTOR.match(l).group(1).strip()
            elif RE_NOTA_CPC.match(l):
                m = RE_NOTA_CPC.match(l)
                notas[CHAVE_NOTA[m.group(1).lower()]] = int(m.group(2))
            else:
                sobra.append(l)
        linhas = sobra
        if not linhas:
            continue
        primeira = linhas[0]

        if RE_SAUDACAO.match(primeira):
            linhas = linhas[1:]
            if not linhas:
                continue
            primeira = linhas[0]
        if SO_EMOJI.match(' '.join(linhas)):
            continue
        if RE_ASSINATURA.match(primeira):
            depois_assinatura = True
            observacoes += linhas[1:]
            continue
        if depois_assinatura:
            observacoes += linhas
            continue
        if RE_GOSTA.search(primeira):
            for l in linhas[1:]:
                item = MARCADOR.sub('', l).strip().rstrip(';.').strip()
                if item:
                    gosta.append(item[0].upper() + item[1:])
            continue
        if RE_CPC.match(primeira):
            continue
        if all(RE_NOTA.match(l) for l in linhas):
            observacoes += linhas
            continue
        corpo.append(' '.join(linhas))

    if not corpo:
        return None

    pergunta = None
    if e_resenha and corpo[-1].endswith('?') and len(corpo) > 2:
        pergunta = corpo.pop()

    titulo_automatico = False
    if not titulo:
        titulo = primeira_frase(corpo[0], 90)
        titulo_automatico = True
    gancho = primeira_frase(corpo[1] if titulo_automatico and len(corpo) > 1 else corpo[0])

    base = (texto + ' ' + hashtags).lower()
    cats = [c for c, chaves in CATEGORIAS.items() if any(k in base for k in chaves)]
    if e_lendo and not e_resenha:
        cats.append('Lendo agora')
    if not cats:
        cats = ['Romance'] if 'amor' in base else ['Fantasia'] if 'mundo' in base else ['Nacionais']

    tipo = 'Resenha' if e_resenha else 'Recebido' if e_recebido and not e_lendo else 'Lendo agora'
    principal = next((c for c in cats if c in EMOJI_CATEGORIA), 'Nacionais')

    return dict(
        titulo=titulo, autor=autor, titulo_automatico=titulo_automatico, tipo=tipo, cats=cats,
        emoji=EMOJI_CATEGORIA[principal], gancho=gancho, texto=corpo, gosta=gosta,
        pergunta=pergunta, nota=' · '.join(observacoes) or None, notas=notas or None,
    )


RE_UNHA = re.compile(r'\bunhas?\b|#unhas\w*|#nail\w*|nail ?art|esmalta[çc][ãa]o', re.I)


def e_post_de_unha(legenda):
    """Post de unha literária (vai para a galeria de unhas, não para as resenhas)."""
    return bool(legenda and RE_UNHA.search(legenda))


def resumo_unha(legenda):
    """Primeira frase útil da legenda, sem saudação e sem hashtags."""
    linhas = [l.strip() for l in legenda.replace('\r', '').split('\n') if l.strip()]
    linhas = [l for l in linhas if not RE_SAUDACAO.match(l) and not re.fullmatch(r'(#\w+\s*)+', l, re.U)]
    if not linhas:
        return ''
    return primeira_frase(re.sub(r'#\w+', '', linhas[0], flags=re.U).strip(), 140)
