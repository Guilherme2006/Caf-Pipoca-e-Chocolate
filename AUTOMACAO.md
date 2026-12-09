# 🤖 Robô do Instagram — Café Pipoca & Chocolate

Todo dia às **20h17** (horário de Brasília), um robô do GitHub:

1. olha os posts mais recentes do **@cafepipocaechocolate**;
2. transforma em página do site cada post que é **resenha**, **leitura atual/sinopse** ou **recebido**;
3. baixa a foto do post para usar no card;
4. atualiza o número de seguidores e de posts;
5. envia para o GitHub, e o Cloudflare publica o site atualizado (veja CLOUDFLARE.md).

Posts de unhas, bastidores, memes etc. são ignorados automaticamente.

---

## Configuração (uma vez só, uns 10 minutos)

### Caminho fácil: Behold (recomendado)

O [Behold](https://behold.so) conecta no Instagram com o login normal da Giu e entrega os posts num
endereço. Não precisa criar app na Meta nem renovar chave: ele cuida disso.

1. Crie uma conta grátis em <https://behold.so>.
2. Clique em **Connect Instagram** (ou *Add source*) e entre com a conta **@cafepipocaechocolate**.
3. Clique em **+ Add Feed**, escolha **JSON**, dê um nome (ex.: `site`) e clique em **Create feed**.
4. Abra o feed e, nas configurações, deixe **Number of posts** no máximo do plano (6 no grátis)
   e todos os tipos de post marcados.
5. Copie o **endereço do feed** (algo como `https://feeds.behold.so/AbCdEf123`).
6. No GitHub, abra o repositório e vá em **Settings → Secrets and variables → Actions →
   New repository secret**:
   - Name: `BEHOLD_FEED`
   - Secret: o endereço copiado
7. Aba **Actions** → **Buscar resenhas no Instagram** → **Run workflow**.
   Em ~1 minuto as resenhas novas entram e o Cloudflare publica.

**Limites do plano grátis do Behold:** 6 posts por feed, atualização 1 vez por dia e 1.200 visualizações por mês.
O robô lê o feed só 1 vez por dia, então fica bem abaixo do limite. Se a Giu publicar mais de 6 posts num
mesmo dia, os mais antigos daquele dia podem ficar de fora.

**Se a Giu trocar a senha do Instagram**, entre no Behold e reconecte a conta (*reauthorize*).

### Caminho alternativo: API oficial da Meta

Só use se não quiser o Behold. Dá mais trabalho e precisa de duas chaves.

1. Em <https://developers.facebook.com/apps>, crie um app do tipo **Empresa (Business)**.
2. No painel do app: **Instagram → Configuração da API com login comercial do Instagram** →
   **Gerar token** ao lado da conta **@cafepipocaechocolate** (login no Instagram).
   Se pedir, aceite o convite de testador em *Instagram → Configurações → Apps e sites*.
3. Crie uma chave do GitHub em <https://github.com/settings/personal-access-tokens/new>:
   só este repositório, permissões **Contents: Read and write** e **Secrets: Read and write**.
4. Salve os segredos `IG_TOKEN` (chave do Instagram) e `GH_PAT` (chave do GitHub).
   A chave do Instagram vale 60 dias e o robô a renova sozinho a cada execução.

Se `BEHOLD_FEED` existir, o robô usa o Behold e ignora a API oficial.

---

## Editar o site pelo GitHub

Mudou algo em `dados/` (por exemplo, o título de uma resenha) direto no GitHub? O robô percebe a mudança,
gera as páginas de novo e o Cloudflare publica. Não precisa de terminal.

---

## Dicas para a Giu 🖤

**Para o site saber o nome do livro**, coloque em qualquer parte da legenda:

```
📖 Livro: Nome do Livro
✍️ Autora: Nome da Autora
```

Sem isso, o robô usa a primeira frase da resenha como título. Fica bonito, mas o nome do livro é melhor para quem busca no site.

O robô reconhece sozinho:

- **Resenha:** a legenda tem "Um livro para quem gosta de:" (vira a caixinha com 🤎).
- **Lendo agora:** a legenda fala "Leitura atual" ou "Sinopse".
- **Recebido:** a legenda fala "recebi".
- A pergunta para os leitores no final vira a caixa **"E você?"**.
- "Livro lido na @…", "Disponível no Kindle+" e afins viram a observação 📌.
- A categoria (Romance, Fantasia, Clássicos, Suspense, Nacionais, Histórias reais) sai do texto e das hashtags.

## Corrigir ou esconder algo

Tudo fica em **`dados/resenhas.json`** e dá para editar pelo próprio site do GitHub (ícone de lápis ✏️):

- trocar `titulo`, `autor`, `cats` (categorias) ou `emoji`;
- **esconder um post**: coloque o código dele (ex.: `"p/DgYSxeXGxwK"`) em `dados/ignorar.json`
  e apague o item correspondente de `dados/resenhas.json`.

Depois de salvar, o site é gerado e publicado sozinho em 1 ou 2 minutos.

## Para quem mexe no código

```
dados/                  ← conteúdo do site (resenhas, acervo, autoras, números)
automacao/
  buscar_instagram.py   ← lê o Behold (ou a API oficial) e atualiza dados/
  legenda.py            ← entende o formato das legendas da Giu
  gerar_site.py         ← gera todas as páginas .html a partir de dados/
  renovar_token.py      ← renova a chave da API oficial (não usado com o Behold)
  testes/               ← python -m pytest automacao/testes
.github/workflows/instagram.yml  ← agenda do robô
```

Gerar o site localmente: `python automacao/gerar_site.py`.
Não edite os arquivos `.html` à mão: eles são recriados a cada execução. Mude o gerador ou os dados.
