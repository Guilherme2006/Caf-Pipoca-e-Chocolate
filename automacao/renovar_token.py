"""Renova a chave do Instagram (IG_TOKEN) por mais 60 dias.

Escreve a chave nova no arquivo indicado em TOKEN_SAIDA e nunca a mostra no log.
"""
import json
import os
import urllib.parse
import urllib.request

token = os.environ['IG_TOKEN'].strip()
url = 'https://graph.instagram.com/refresh_access_token?' + urllib.parse.urlencode(
    {'grant_type': 'ig_refresh_token', 'access_token': token})

with urllib.request.urlopen(url, timeout=40) as r:
    novo = json.load(r)['access_token']

print(f'::add-mask::{novo}')
with open(os.environ['TOKEN_SAIDA'], 'w') as f:
    f.write(novo)
print('Chave renovada por mais 60 dias.')
