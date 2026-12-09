"""Busca os posts do @cafepipocaechocolate e adiciona as resenhas novas em dados/resenhas.json.

Funciona com UMA destas fontes (variáveis de ambiente):
  BEHOLD_FEED  endereço do feed JSON do behold.so  (mais fácil, recomendado)
  IG_TOKEN     chave da API oficial do Instagram    (alternativa, exige app na Meta)
Uso:  BEHOLD_FEED=https://feeds.behold.so/... python automacao/buscar_instagram.py

O que ele faz:
  1. atualiza seguidores e número de posts em dados/site.json;
  2. lê os posts mais recentes (até MAX_POSTS, padrão 50);
  3. post que já está no site: só baixa a foto se ainda não tiver;
  4. post novo que é resenha / leitura atual / recebido: vira uma resenha nova;
  5. o resto (unhas, bastidores...) é ignorado.
Posts listados em dados/ignorar.json nunca entram no site.
"""
import datetime as dt
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from legenda import analisar, slug  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS = os.path.join(RAIZ, 'dados')
PASTA_FOTOS = os.path.join(RAIZ, 'images', 'ig')
API = 'https://graph.instagram.com'
CAMPOS = 'id,caption,media_type,media_url,thumbnail_url,permalink,timestamp'
FUSO = dt.timezone(dt.timedelta(hours=-3))  # horário de Brasília


def ler(nome, padrao):
    caminho = os.path.join(DADOS, nome)
    if not os.path.exists(caminho):
        return padrao
    with open(caminho, encoding='utf-8') as f:
        return json.load(f)


def salvar(nome, dados):
    with open(os.path.join(DADOS, nome), 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
        f.write('\n')


def pedir(url, params=None):
    if params:
        url += ('&' if '?' in url else '?') + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': 'cafepipocaechocolate-site'})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        corpo = e.read().decode('utf-8', 'replace')
        raise SystemExit(f'Erro ao ler o Instagram ({e.code}): {corpo[:500]}\n'
                         'Behold: confira se o endereço do feed (BEHOLD_FEED) está certo e se a conta não foi pausada. '
                         'API oficial: a chave IG_TOKEN pode ter vencido. Veja AUTOMACAO.md.')


def codigo_do_post(permalink):
    m = re.search(r'instagram\.com/(?:[^/]+/)?(p|reel|tv)/([^/?#]+)', permalink or '')
    return f'{m.group(1)}/{m.group(2)}' if m else None


def baixar_foto(midia, codigo):
    url = midia.get('thumbnail_url') if midia.get('media_type') == 'VIDEO' else midia.get('media_url')
    if not url:
        return None
    os.makedirs(PASTA_FOTOS, exist_ok=True)
    nome = codigo.split('/')[-1] + '.jpg'
    destino = os.path.join(PASTA_FOTOS, nome)
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            dados = r.read()
    except Exception as e:  # foto é opcional: sem ela o card usa o emoji
        print(f'  ! não consegui baixar a foto de {codigo}: {e}')
        return None
    try:
        from PIL import Image
        img = Image.open(io.BytesIO(dados)).convert('RGB')
        img.thumbnail((900, 1125))
        img.save(destino, 'JPEG', quality=82, optimize=True, progressive=True)
    except ImportError:
        with open(destino, 'wb') as f:
            f.write(dados)
    return f'images/ig/{nome}'


def do_behold(url):
    """Lê o feed JSON do Behold e devolve (perfil, posts) no formato da API do Instagram."""
    feed = pedir(url)
    perfil = {'username': feed.get('username'), 'followers_count': feed.get('followersCount')}
    midias = []
    for p in feed.get('posts', []):
        tamanhos = p.get('sizes') or {}
        foto = (tamanhos.get('large') or tamanhos.get('medium') or {}).get('mediaUrl')
        if not foto:
            foto = p.get('thumbnailUrl') if p.get('mediaType') == 'VIDEO' else p.get('mediaUrl')
        midias.append({
            'caption': p.get('caption'), 'permalink': p.get('permalink'), 'timestamp': p.get('timestamp'),
            'media_type': 'IMAGE', 'media_url': foto,
        })
    return perfil, midias


def da_api_oficial(token, maximo):
    perfil = pedir(f'{API}/me', {'fields': 'username,followers_count,media_count', 'access_token': token})
    midias, url = [], f'{API}/me/media'
    params = {'fields': CAMPOS, 'limit': 25, 'access_token': token}
    while url and len(midias) < maximo:
        pagina = pedir(url, params)
        midias += pagina.get('data', [])
        url, params = pagina.get('paging', {}).get('next'), None
    return perfil, midias[:maximo]


def main():
    feed = os.environ.get('BEHOLD_FEED', '').strip()
    token = os.environ.get('IG_TOKEN', '').strip()
    maximo = int(os.environ.get('MAX_POSTS', '50'))

    if feed:
        print('Fonte: Behold')
        perfil, midias = do_behold(feed)
    elif token:
        print('Fonte: API oficial do Instagram')
        perfil, midias = da_api_oficial(token, maximo)
    else:
        print('::warning::Nenhuma fonte do Instagram configurada (BEHOLD_FEED ou IG_TOKEN). '
              'Pulei a busca; veja AUTOMACAO.md.')
        return

    # números do perfil
    site = ler('site.json', {})
    site['seguidores'] = perfil.get('followers_count') or site.get('seguidores')
    site['posts'] = perfil.get('media_count') or site.get('posts')
    site['atualizado_em'] = dt.datetime.now(FUSO).strftime('%Y-%m-%d')
    salvar('site.json', site)
    print(f"@{perfil.get('username')}: {site['seguidores']} seguidores, {site['posts']} posts")

    resenhas = ler('resenhas.json', [])
    ignorar = set(ler('ignorar.json', []))
    por_post = {r.get('post'): r for r in resenhas}
    slugs = {r['slug'] for r in resenhas}
    novas = fotos = 0

    for m in sorted(midias, key=lambda x: x['timestamp']):
        codigo = codigo_do_post(m.get('permalink'))
        if not codigo or codigo in ignorar or codigo.split('/')[-1] in ignorar:
            continue

        if codigo in por_post:
            r = por_post[codigo]
            if not r.get('imagem'):
                r['imagem'] = baixar_foto(m, codigo)
                fotos += bool(r['imagem'])
            continue

        info = analisar(m.get('caption'))
        if not info:
            continue

        data = dt.datetime.strptime(m['timestamp'], '%Y-%m-%dT%H:%M:%S%z').astimezone(FUSO)
        s = slug(info['titulo'])[:60].strip('-') or codigo.split('/')[-1].lower()
        if s in slugs:
            s = f"{s}-{codigo.split('/')[-1].lower()}"
        slugs.add(s)

        nova = dict(
            slug=s, data=data.strftime('%Y-%m-%d'), post=codigo,
            titulo=info['titulo'], autor=info['autor'], tipo=info['tipo'], cats=info['cats'],
            emoji=info['emoji'], gancho=info['gancho'], texto=info['texto'], gosta=info['gosta'],
            pergunta=info['pergunta'], nota=info['nota'], primeiras_impressoes=None,
            imagem=baixar_foto(m, codigo), origem='instagram',
            titulo_automatico=info['titulo_automatico'],
        )
        resenhas.append(nova)
        por_post[codigo] = nova
        novas += 1
        aviso = ' (título automático: dá para trocar em dados/resenhas.json)' if info['titulo_automatico'] else ''
        print(f"  + {nova['data']} · {nova['tipo']} · {nova['titulo']}{aviso}")

    resenhas.sort(key=lambda r: r['data'], reverse=True)
    salvar('resenhas.json', resenhas)
    print(f'Pronto: {novas} resenha(s) nova(s), {fotos} foto(s) baixada(s).')

    saida = os.environ.get('GITHUB_OUTPUT')
    if saida:
        with open(saida, 'a') as f:
            f.write(f'novas={novas}\n')


if __name__ == '__main__':
    main()
