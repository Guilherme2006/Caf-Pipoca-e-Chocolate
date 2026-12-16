# ✍️ Como preencher o conteúdo do site

Tudo fica na pasta `dados/`. Dá para editar pelo próprio GitHub (abra o arquivo e clique no lápis ✏️).
Ao salvar no `main`, o robô gera as páginas e o Cloudflare publica sozinho em 1 ou 2 minutos.

> Dica: o JSON é chato com vírgulas e aspas. Se o robô falhar depois de uma edição, confira se não
> faltou uma vírgula entre itens ou se sobrou uma vírgula depois do último.

---

## Nas resenhas (`dados/resenhas.json` e `dados/acervo.json`)

| Campo        | O que é                                                    | Exemplo |
|--------------|------------------------------------------------------------|---------|
| `notas`      | As três notas da Giu, de 0 a 5                             | `{"escrita": 5, "diversao": 4, "coracao": 5}` |
| `harmoniza`  | "Harmoniza com…" (café, pipoca e chocolate)                | `{"cafe": "Espresso duplo", "pipoca": "Salgada", "chocolate": "70%"}` |
| `playlist`   | Link de playlist ou álbum do Spotify                       | `"https://open.spotify.com/playlist/..."` |

⚠️ **As harmonizações atuais são rascunhos** escritos para dar a ideia (estão com `"rascunho": true`).
A Giu deve revisar e trocar pelo jeito dela.

## Estante (`dados/estante.json`)
- `meta_do_ano`: número da meta de leitura (ex.: `60`). Mostra a barra de progresso.
- `quero_ler`: lista de livros, ex.: `[{"titulo": "Orgulho e Preconceito", "autor": "Jane Austen"}]`.
- "Lendo agora" e "Lidos" saem sozinhos das resenhas.

## Trilhas de leitura (`dados/trilhas.json`)
Cada trilha tem `titulo`, `emoji`, `descricao` e a lista `resenhas` (os endereços, ex.: `"resenha-frankenstein.html"`).

## Dicionário de tropes (`dados/tropes.json`)
Cada trope tem `nome`, `emoji`, `explicacao` e `chaves`: palavras que, se aparecerem no "Um livro para
quem gosta de…" da resenha, colocam aquela resenha no trope.

## Sagas (`dados/sagas.json`)
Lista de livros na ordem; quando sair resenha de um volume, coloque o endereço em `resenha`.

## Grifos (`dados/grifos.json`)
Trechos favoritos: `texto`, `livro`, `autor` e `resenha` (opcional). Prefira trechos curtos.

## Unhas literárias (`dados/unhas.json`)
O robô do Instagram preenche sozinho com os posts de unhas. Dá para completar o campo `livro`.

## Clube do livro (`dados/clube.json`)
Para mostrar a leitura do mês, preencha `leitura_do_mes`:
```json
{"titulo": "Orgulho e Preconceito", "autor": "Jane Austen", "inicio": "05/01", "fim": "31/01",
 "link_grupo": "https://chat.whatsapp.com/..."}
```

## Newsletter, apoio e enquete (`dados/site.json`)
- **Newsletter:** crie uma conta grátis no [Buttondown](https://buttondown.com) e coloque o nome de
  usuário em `newsletter_buttondown`. A seção "Café da semana" aparece na página inicial.
- **Apoio:** preencha `apoio.pix` (chave Pix), `apoio.apoiase` e/ou `apoio.kofi` (links que comecem com
  `https://`). Os botões aparecem no rodapé. Vazio = escondido.
- **Enquete:** coloque de 2 a 4 `opcoes`, `"ativa": true` e um `id` novo a cada enquete
  (ex.: `"proxima-leitura-2"`). Precisa do armazenamento do Cloudflare ligado (veja `CLOUDFLARE.md`).

## Reações ☕🍿🍫
Aparecem no fim de cada resenha assim que o armazenamento do Cloudflare for ligado (veja `CLOUDFLARE.md`).

## Imprimíveis (`downloads/`)
Os marcadores e wallpapers já estão prontos. Para trocar, substitua os arquivos mantendo os nomes.

## Temas da estação e easter egg
- Neve de pipoca: de 1º de dezembro a 6 de janeiro. Morcegos: de 24 de outubro a 2 de novembro.
  O visitante pode desligar no botão do canto da tela.
- Easter egg: digite **pipoca** em qualquer página. 🍿
