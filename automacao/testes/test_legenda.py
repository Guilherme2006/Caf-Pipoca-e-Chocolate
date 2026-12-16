"""Testes do leitor de legendas. Rodar com:  python -m pytest automacao/testes"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from legenda import analisar, e_post_de_unha, resumo_unha

RESENHA = """Olá, queridos leitores! 🖤

Existem histórias que atravessam gerações não apenas pelo que contam, mas por tudo aquilo que nos fazem questionar.

Um daqueles clássicos que vão muito além da fama.
Por trás do horror, encontrei uma história que ensina.

Um livro para quem gosta de:
🤎Clássicos da literatura gótica
🤎 Terror com reflexões filosóficas;

Aqui no CPC, falo de histórias que nos levam a diferentes mundos.

E você, já leu Frankenstein, ou também tem esse clássico esperando na estante?

Com amor, Giu ☕🍿🍫

Leitura coletiva da @classicos_paraler ♥

#frankenstein #livrosclássicos #resenhadelivros"""

COM_TITULO = RESENHA.replace("Existem histórias", "📖 Livro: Frankenstein\n✍️ Autora: Mary Shelley\n\nExistem histórias")

LENDO = """O clima está mudando e os amores, meu bem, acompanham a dança das estações.

Ele viajou o mundo fotografando o outono.

Leitura atual da @fabulosalcde_jacke
Disponível no Kindle+
@escritoralucianafalcao

#livroderomance #cozyromance #autoranacional"""

OUTRO = """Unhas da semana inspiradas em Corte de Espinhos e Rosas 💅

#unhasliterarias #nailart"""


def test_resenha_completa():
    r = analisar(RESENHA)
    assert r['tipo'] == 'Resenha'
    assert r['texto'][0].startswith('Existem histórias')
    assert r['texto'][1] == 'Um daqueles clássicos que vão muito além da fama. Por trás do horror, encontrei uma história que ensina.'
    assert r['gosta'] == ['Clássicos da literatura gótica', 'Terror com reflexões filosóficas']
    assert r['pergunta'].startswith('E você, já leu Frankenstein')
    assert 'Clássicos' in r['cats'] and 'Suspense' in r['cats']
    assert r['nota'].startswith('Leitura coletiva da @classicos_paraler')
    assert not any('Aqui no CPC' in p for p in r['texto'])
    assert r['titulo_automatico'] is True


def test_titulo_e_autora_na_legenda():
    r = analisar(COM_TITULO)
    assert r['titulo'] == 'Frankenstein'
    assert r['autor'] == 'Mary Shelley'
    assert r['titulo_automatico'] is False
    assert r['gancho'].startswith('Existem histórias')


def test_lendo_agora():
    r = analisar(LENDO)
    assert r['tipo'] == 'Lendo agora'
    assert 'Lendo agora' in r['cats'] and 'Romance' in r['cats'] and 'Nacionais' in r['cats']
    assert len(r['texto']) == 2
    assert '@escritoralucianafalcao' in r['nota']


def test_post_que_nao_e_resenha_e_ignorado():
    assert analisar(OUTRO) is None
    assert analisar('') is None


def test_notas_cpc_na_legenda():
    legenda = COM_TITULO.replace("✍️ Autora: Mary Shelley", "✍️ Autora: Mary Shelley\n☕ Escrita: 5\n🍿 Diversão: 3/5\n🍫 Coração: 4")
    r = analisar(legenda)
    assert r['notas'] == {'escrita': 5, 'diversao': 3, 'coracao': 4}
    assert not any('Escrita' in p for p in r['texto'])


def test_sem_notas():
    assert analisar(RESENHA)['notas'] is None


def test_post_de_unha():
    leg = "Olá, queridos leitores! 🖤\nUnhas inspiradas em Corte de Névoa e Fúria, com estrelinhas e tudo ✨\n\n#unhasliterarias #nailart"
    assert e_post_de_unha(leg)
    assert resumo_unha(leg).startswith('Unhas inspiradas em Corte de Névoa e Fúria')
    assert not e_post_de_unha(RESENHA)
