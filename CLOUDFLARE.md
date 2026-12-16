# ☁️ Publicar o site no Cloudflare

O site é publicado pelo **Cloudflare Workers** (arquivos estáticos), direto deste repositório.
Cada envio para o `main`, seu ou do robô do Instagram, publica o site sozinho.

O que já está pronto no repositório:

| Arquivo          | Para que serve                                                         |
|------------------|------------------------------------------------------------------------|
| `wrangler.jsonc` | configuração do Cloudflare (nome do projeto e pasta do site)            |
| `_headers`       | cabeçalhos de segurança (CSP, HSTS etc.) e cache das imagens            |
| `.assetsignore`  | esconde do site no ar o que é interno: robô, dados, guias, configuração |
| `404.html`       | página "Essa sessão saiu de cartaz" para endereços que não existem      |

---

## Passo a passo (uns 10 minutos)

### 1. Criar a conta
Entre em <https://dash.cloudflare.com/sign-up> e crie uma conta grátis.

### 2. Conectar o GitHub
1. No menu da esquerda, abra **Workers & Pages** (pode estar dentro de **Compute**).
2. Clique em **Create application** (Criar aplicação).
3. Escolha **GitHub** (às vezes aparece como *Import a repository*) e autorize o Cloudflare no GitHub.
   - Na tela do GitHub, dê acesso **só ao repositório** `Caf-Pipoca-e-Chocolate`.
4. Selecione o repositório **Caf-Pipoca-e-Chocolate**.

### 3. Configurar o projeto
Preencha assim:

| Campo                      | Valor                     |
|----------------------------|---------------------------|
| Project name / Worker name | `cafe-pipoca-e-chocolate` |
| Production branch          | `main`                    |
| Build command              | *(deixe vazio)*           |
| Deploy command             | `npx wrangler deploy`     |
| Root directory / Path      | *(deixe vazio)*           |

> ⚠️ O nome precisa ser exatamente `cafe-pipoca-e-chocolate`, igual ao do `wrangler.jsonc`.
> Se for diferente, a publicação falha.

Clique em **Save and Deploy** e espere um ou dois minutos.

### 4. Conferir
O Cloudflare mostra o endereço do site, algo como
`https://cafe-pipoca-e-chocolate.SEU-USUARIO.workers.dev`. Abra e confira:

- [ ] a página inicial e as resenhas abrem com o visual certo;
- [ ] os **posts do Instagram** aparecem na home e no fim das resenhas;
- [ ] o **formulário de contato** envia (mande uma mensagem de teste);
- [ ] o **vídeo** da página Sobre toca.

Se algo do Instagram ou do formulário não carregar, aperte **F12 → Console** e procure uma
mensagem com "Content Security Policy". Ela diz qual endereço foi bloqueado: é só incluir esse
endereço na linha `Content-Security-Policy` do arquivo `_headers`.

### 4b. Ligar as reações ☕🍿🍫 e a enquete (opcional)
As reações e a enquete precisam de um armazenamento pequeno (grátis) no Cloudflare, o **KV**.
1. No painel, abra **Storage & databases → Workers KV** e clique em **Create** (nome: `cpc-reacoes`).
2. Copie o **ID** que aparece (um código grande).
3. No GitHub, abra `wrangler.jsonc`, apague as barras `//` da linha do `kv_namespaces`
   e troque `COLE_O_ID_AQUI` pelo ID copiado. Salve.
4. Em 1 ou 2 minutos as reações aparecem no fim das resenhas.

Proteções que já estão no código: só aceita pedidos vindos do próprio site, valida tudo o que chega
e permite 1 reação por pessoa por resenha por dia e 1 voto por pessoa por enquete. O IP do visitante
nunca é guardado, só um código embaralhado dele.

### 5. (Opcional) Domínio próprio
Se tiver um domínio (ex.: `cafepipocaechocolate.com.br`): no projeto, abra **Settings → Domains & Routes →
Add → Custom domain** e siga as instruções. Pelo Cloudflare, o certificado HTTPS é automático.

### 6. Desligar o GitHub Pages (quando o Cloudflare estiver ok)
No GitHub: **Settings → Pages → Source → None**. Assim fica só um endereço oficial.
Até lá, os dois funcionam ao mesmo tempo.

---

## Observações
- Os endereços ficam sem `.html`: `/sobre`, `/resenhas`, `/resenha-frankenstein`.
  Links antigos com `.html` continuam funcionando, porque são redirecionados.
- O robô do Instagram continua igual (veja `AUTOMACAO.md`). Ele envia para o `main` e o
  Cloudflare publica. O segredo `GH_PAT` agora só serve para o robô renovar a chave do Instagram.
- O plano grátis do Cloudflare não cobra pelo acesso às páginas estáticas.
