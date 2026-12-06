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
