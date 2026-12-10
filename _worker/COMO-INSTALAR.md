# Como ligar o assistente de IA

O assistente usa a Gemini API (nível gratuito) por meio de um Cloudflare Worker. O Worker guarda a chave em segredo e o site só conhece o endereço dele.

## 1. Criar a chave da Gemini API

1. Acesse https://aistudio.google.com e entre com sua conta Google.
2. Clique em **Get API key** e depois em **Create API key**.
3. Copie a chave. **Não envie a chave por chat ou e-mail.** Ela só vai ser colada no Cloudflare.
4. Na tela de limites do AI Studio, confira qual modelo "Flash" está disponível no nível gratuito.

## 2. Criar o Worker no Cloudflare

1. Crie uma conta gratuita em https://dash.cloudflare.com/sign-up.
2. No menu, vá em **Workers & Pages** > **Create** > **Create Worker**.
3. Dê o nome `tranx-ia` e clique em **Deploy**.
4. Clique em **Edit code**, apague o conteúdo e cole o arquivo `_worker/worker.js` inteiro. Clique em **Deploy**.

## 3. Guardar a chave no Worker

1. No Worker, vá em **Settings** > **Variables and Secrets** > **Add**.
2. Tipo **Secret**, nome `GEMINI_API_KEY`, valor: a chave do passo 1. Salve.
3. O modelo padrão é `gemini-flash-lite-latest`, que responde em poucos segundos. Para trocar, adicione uma variável do tipo **Text** chamada `GEMINI_MODEL` com o nome do modelo (no Worker atual ela já está com `gemini-flash-lite-latest`). Evite `gemini-flash-latest`: no teste ele passou de 25 segundos.

## 4. Ligar no site

Copie o endereço do Worker (algo como `https://tranx-ia.SEU-USUARIO.workers.dev`). Esse endereço não é secreto: pode mandar no chat.

No arquivo `assets/calc.js`, preencha:

```js
const IA_URL = "https://tranx-ia.SEU-USUARIO.workers.dev";
```

Pronto: as calculadoras ganham o botão "Explique meu resultado".

## Segurança e custos

- O Worker só aceita pedidos vindos de tranx.com.br e limita cada visitante a 6 pedidos por minuto.
- O plano gratuito do Cloudflare permite 100 mil pedidos por dia.
- No nível gratuito da Gemini API, o Google pode usar o conteúdo para melhorar os produtos dele. Por isso o assistente só recebe o resultado da calculadora.
- Se o limite gratuito acabar, o assistente mostra uma mensagem pedindo para tentar mais tarde. O resto do site continua funcionando.

## Cadastro de OSCs (lista de doação do IR)

O mesmo Worker recebe o cadastro de OSCs do site (`/osc/cadastro-doacao/`) e publica a lista na calculadora de doação. Para ativar:

1. No Cloudflare, abra **Armazenamento e bancos de dados > Workers KV** e crie um namespace chamado `tranx-osc`.
2. No Worker `tranx-ia`, abra **Configurações > Vinculações**, adicione um **Namespace do KV** com o nome de variável `OSC` e escolha `tranx-osc`.
3. Em **Configurações > Variáveis e segredos**, crie o segredo `ADMIN_TOKEN` com uma senha forte, criada por você. Não envie essa senha a ninguém.
4. Publique o código de `worker.js`.

Para aprovar cadastros, abra `https://tranx-ia.yamadatx.workers.dev/osc/admin` e entre com a senha. A página mostra a conferência do CNPJ na Receita (BrasilAPI) e os alertas. Antes de aprovar, confira no site do conselho que o projeto está aprovado. Endereço público de controle: `/osc/status` (número de pendentes e aprovadas).

## Chat de atendimento

O mesmo Worker atende o chat flutuante do site (`assets/chat.js`, botão **Dúvidas?**), usando a mesma chave da Gemini. Não precisa de nenhuma configuração nova: basta publicar o `worker.js`.

- **Prévia sem mexer no site:** `https://tranx-ia.yamadatx.workers.dev/chat/previa` mostra a página inicial com o chat. Para outra página, use `?p=`, por exemplo `/chat/previa?p=/calculadoras/ferias/`.
- **Ligar no site:** colocar `<script src="/assets/chat.js" defer></script>` antes de `</body>` no `index.html` da raiz e no gerador (`_gerador/gerar.py`, função `head`/rodapé), e gerar as páginas de novo.
- **O que o chat sabe:** está em `PROMPT_CHAT` no `worker.js` (lista de calculadoras, guias do Tranx Social e regras). Ao criar uma calculadora ou guia novo, acrescente a página lá.
- A conversa não é guardada no servidor; fica só na aba do visitante. Cada pergunta conta no mesmo limite de 6 pedidos por minuto por visitante.
