# 🤖 Robô do Instagram — Café Pipoca & Chocolate

Todo dia às **20h17** (horário de Brasília), um robô do GitHub:

1. olha os posts mais recentes do **@cafepipocaechocolate**;
2. transforma em página do site cada post que é **resenha**, **leitura atual/sinopse** ou **recebido**;
3. baixa a foto do post para usar no card;
4. atualiza o número de seguidores e de posts;
5. envia para o GitHub, e o Cloudflare publica o site atualizado (veja CLOUDFLARE.md).

Posts de unhas, bastidores, memes etc. são ignorados automaticamente.

---

## Configuração (uma vez só, uns 20–30 minutos)

### 1. Gerar a chave do Instagram (precisa do login da Giu)

1. Entre em <https://developers.facebook.com/apps> e clique em **Criar app**.
2. Escolha o tipo **Empresa (Business)**.
3. No painel do app, abra no menu da esquerda **Instagram → Configuração da API com login comercial do Instagram**
   (*Instagram → API setup with Instagram business login*).
4. Clique em **Gerar token** ao lado da conta **@cafepipocaechocolate** e faça o login no Instagram.
   - Se a conta não aparecer, adicione-a no botão **Adicionar conta**. Se o Instagram pedir para aceitar um convite
     de testador, aceite em *Instagram → Configurações → Apps e sites → Convites de testador*.
5. Copie a chave (um texto grande). Ela vale **60 dias**, mas o robô renova sozinha (passo 2).

> ⚠️ Essa chave é como uma senha: não cole em lugar nenhum além do GitHub.

### 2. Criar a chave do GitHub (para o robô renovar a chave do Instagram sozinho)

1. Abra <https://github.com/settings/personal-access-tokens/new>.
2. Nome: `robo-cafe-pipoca` · Validade: a maior possível.
3. **Repository access → Only select repositories →** `Caf-Pipoca-e-Chocolate`.
4. Em **Permissions → Repository permissions**, marque:
   - **Contents:** Read and write
   - **Secrets:** Read and write
5. Clique em **Generate token** e copie.

### 3. Guardar as duas chaves no repositório

No repositório, vá em **Settings → Secrets and variables → Actions → New repository secret** e crie:

| Nome        | Valor                              |
|-------------|------------------------------------|
| `IG_TOKEN`  | a chave do Instagram (passo 1)     |
| `GH_PAT`    | a chave do GitHub (passo 2)        |

### 4. Ligar e testar

1. Aba **Actions** → se aparecer um aviso, clique em **I understand… enable them**.
2. Clique em **Buscar resenhas no Instagram → Run workflow**.
   - Para trazer resenhas mais antigas na primeira vez, troque o número para `100`.
3. Em ~1 minuto o robô termina. Se tiver resenha nova, ele faz um commit
   "Resenhas novas do Instagram" e o site atualiza em seguida.

---

## Dicas para a Giu 🖤

**Para o site saber o nome do livro**, coloque em qualquer parte da legenda:

```
📖 Livro: Nome do Livro
✍️ Autora: Nome da Autora
```

Sem isso, o robô usa a primeira frase da resenha como título.

**Para aparecerem as notas ☕🍿🍫** (de 0 a 5), coloque também:

```
☕ Escrita: 5
🍿 Diversão: 4
🍫 Coração: 5
```

Elas viram o quadro "As notas da Giu" na resenha e as notinhas nos cards.
Para dar nota a uma resenha que já está no site, edite `dados/resenhas.json` e acrescente no item dela:
`"notas": {"escrita": 5, "diversao": 4, "coracao": 5}`. Fica bonito, mas o nome do livro é melhor para quem busca no site.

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

Depois de editar, rode o robô de novo (Actions → Run workflow) para o site ser gerado.

## Unhas literárias

Posts de unha (com "unha", #unhasliterarias ou #nailart na legenda) que não são resenha vão sozinhos para a
galeria de Unhas literárias, com a foto do post.

## Para quem mexe no código

```
dados/                  ← conteúdo do site (resenhas, acervo, autoras, números)
automacao/
  buscar_instagram.py   ← lê a API do Instagram e atualiza dados/
  legenda.py            ← entende o formato das legendas da Giu
  gerar_site.py         ← gera todas as páginas .html a partir de dados/
  renovar_token.py      ← renova a chave do Instagram
  testes/               ← python -m pytest automacao/testes
.github/workflows/instagram.yml  ← agenda do robô
```

Gerar o site localmente: `python automacao/gerar_site.py`.
Não edite os arquivos `.html` à mão: eles são recriados a cada execução. Mude o gerador ou os dados.
