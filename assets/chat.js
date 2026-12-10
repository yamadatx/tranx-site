/* Tranx — assistente de atendimento (chat flutuante).
 * Uso: <script src="/assets/chat.js" defer></script> no fim da página.
 * Responde dúvidas sobre as calculadoras e o Tranx Social pelo Worker tranx-ia (rota /chat, Gemini).
 * Não guarda nada no servidor: a conversa fica só na aba do visitante (sessionStorage). */
(() => {
  if (window.__tranxChat) return;
  window.__tranxChat = true;

  const API = (document.currentScript && document.currentScript.dataset.api) || "https://tranx-ia.yamadatx.workers.dev";
  const CHAVE = "tranx-chat";
  const MAX_MSGS = 12; // mensagens enviadas como contexto
  const SAUDACAO = "Olá! Sou o assistente automático da Tranx. Posso ajudar a encontrar a calculadora certa, explicar termos como férias, 13º, rescisão e FGTS, ou indicar os guias do Tranx Social para OSCs. Como posso ajudar?";
  const SUGESTOES = ["Como calculo minha rescisão?", "Quanto recebo de férias?", "Quem ganha até R$ 5 mil paga IR?", "O que é o Tranx Social?"];

  let estado = { aberto: false, msgs: [] };
  try { estado = { ...estado, ...JSON.parse(sessionStorage.getItem(CHAVE) || "{}") }; } catch { }
  const salvar = () => { try { sessionStorage.setItem(CHAVE, JSON.stringify({ aberto: estado.aberto, msgs: estado.msgs.slice(-30) })); } catch { } };

  const css = `
.tx-chat-btn{position:fixed;right:18px;bottom:18px;z-index:2147483000;display:flex;align-items:center;gap:8px;border:0;border-radius:999px;padding:12px 18px 12px 14px;
  background:linear-gradient(135deg,#00a891 0%,#0066ff 100%);color:#fff;font:600 15px "DM Sans",system-ui,sans-serif;cursor:pointer;box-shadow:0 10px 30px -8px rgba(0,60,140,.55)}
.tx-chat-btn svg{width:22px;height:22px}
.tx-chat-btn:focus-visible,.tx-chat button:focus-visible,.tx-chat textarea:focus-visible{outline:3px solid #00e6c8;outline-offset:2px}
.tx-chat{position:fixed;right:18px;bottom:18px;z-index:2147483001;width:min(380px,calc(100vw - 24px));height:min(560px,calc(100vh - 36px));display:flex;flex-direction:column;
  background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 2px 4px rgba(15,27,40,.08),0 24px 60px -12px rgba(15,27,40,.35);font:15px/1.5 "DM Sans",system-ui,sans-serif;color:#0f1b28}
.tx-chat[hidden],.tx-chat-btn[hidden]{display:none}
.tx-chat-top{background:#080c10;color:#e8edf2;padding:14px 16px;display:flex;align-items:center;gap:10px;border-bottom:1px solid rgba(0,230,200,.2)}
.tx-chat-top b{font:700 16px "Syne","DM Sans",system-ui,sans-serif;letter-spacing:.02em}
.tx-chat-top small{display:block;color:#8fa0b2;font-size:12px}
.tx-chat-top .tx-x{margin-left:auto;background:none;border:0;color:#9aa8b8;font-size:24px;line-height:1;cursor:pointer;padding:4px 8px;border-radius:8px}
.tx-chat-top .tx-x:hover{color:#fff;background:rgba(255,255,255,.08)}
.tx-dot{width:10px;height:10px;border-radius:50%;background:#00e6c8;box-shadow:0 0 0 4px rgba(0,230,200,.18);flex-shrink:0}
.tx-chat-msgs{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:10px;background:#f3f6fa}
.tx-m{max-width:88%;padding:10px 13px;border-radius:14px;white-space:normal;word-wrap:break-word}
.tx-m a{color:#00897a;font-weight:600}
.tx-bot{background:#fff;border:1px solid #e3e9f1;align-self:flex-start;border-bottom-left-radius:4px}
.tx-eu{background:#0066ff;color:#fff;align-self:flex-end;border-bottom-right-radius:4px}
.tx-erro{background:#fff4e0;color:#8a5300;border:1px solid #f3d9a8;align-self:flex-start}
.tx-sug{display:flex;flex-wrap:wrap;gap:6px}
.tx-sug button{border:1px solid #bfe9e1;background:#e2f7f3;color:#006b5f;border-radius:999px;padding:6px 11px;font:500 13px "DM Sans",system-ui,sans-serif;cursor:pointer}
.tx-sug button:hover{background:#cdf0e9}
.tx-digitando span{display:inline-block;width:7px;height:7px;margin:0 2px;border-radius:50%;background:#9aa8b8;animation:txp 1s infinite}
.tx-digitando span:nth-child(2){animation-delay:.15s}.tx-digitando span:nth-child(3){animation-delay:.3s}
@keyframes txp{0%,80%,100%{opacity:.3}40%{opacity:1}}
.tx-chat form{display:flex;gap:8px;padding:10px;border-top:1px solid #e3e9f1;background:#fff}
.tx-chat textarea{flex:1;resize:none;border:1px solid #cfd8e3;border-radius:12px;padding:9px 11px;font:15px/1.4 "DM Sans",system-ui,sans-serif;max-height:110px;color:#0f1b28}
.tx-chat form button{border:0;border-radius:12px;padding:0 14px;background:#0066ff;color:#fff;font-weight:600;cursor:pointer}
.tx-chat form button:disabled{opacity:.5;cursor:default}
.tx-aviso{font-size:11.5px;color:#5d6c7d;text-align:center;padding:0 12px 8px;background:#fff}
@media(max-width:480px){.tx-chat{right:0;bottom:0;width:100vw;height:100dvh;border-radius:0}.tx-chat-btn{right:12px;bottom:12px}}`;

  const el = (tag, attrs = {}, texto) => {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    if (texto != null) e.textContent = texto;
    return e;
  };

  // Texto do bot -> parágrafos com links clicáveis (sem HTML vindo da IA).
  function formatar(texto, alvo) {
    const re = /(https?:\/\/[^\s<>()]+[^\s<>().,;:!?]|[\w.+-]+@[\w-]+\.[\w.-]*\w)/g;
    texto.trim().replace(/\n{3,}/g, "\n\n").split("\n").forEach((par, i) => {
      if (i) alvo.append(el("br"));
      let ult = 0;
      for (const m of par.matchAll(re)) {
        alvo.append(document.createTextNode(par.slice(ult, m.index)));
        const v = m[0], email = !v.startsWith("http");
        const a = el("a", { href: email ? "mailto:" + v : v }, v);
        if (!email && !/^https:\/\/(www\.)?tranx\.com\.br/.test(v)) { a.target = "_blank"; a.rel = "noopener"; }
        alvo.append(a);
        ult = m.index + v.length;
      }
      alvo.append(document.createTextNode(par.slice(ult)));
    });
  }

  function montar() {
    const style = el("style"); style.textContent = css; document.head.append(style);

    const btn = el("button", { class: "tx-chat-btn", type: "button", "aria-label": "Abrir o assistente de dúvidas" });
    btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>';
    btn.append(document.createTextNode("Dúvidas?"));

    const box = el("section", { class: "tx-chat", role: "dialog", "aria-label": "Assistente Tranx" });
    const top = el("div", { class: "tx-chat-top" });
    const tit = el("div"); tit.append(el("b", {}, "Assistente Tranx"), el("small", {}, "Resposta automática por IA"));
    const fechar = el("button", { class: "tx-x", type: "button", "aria-label": "Fechar" }, "×");
    top.append(el("span", { class: "tx-dot" }), tit, fechar);
    const lista = el("div", { class: "tx-chat-msgs", "aria-live": "polite" });
    const form = el("form");
    const campo = el("textarea", { rows: "1", maxlength: "600", placeholder: "Escreva sua dúvida…", "aria-label": "Sua dúvida" });
    const enviar = el("button", { type: "submit" }, "Enviar");
    form.append(campo, enviar);
    const aviso = el("div", { class: "tx-aviso" }, "Respostas automáticas podem conter erros. Não informe CPF ou dados pessoais.");
    box.append(top, lista, form, aviso);
    document.body.append(btn, box);

    let ocupado = false;
    const rolar = () => { lista.scrollTop = lista.scrollHeight; };

    function bolha(de, texto) {
      const b = el("div", { class: "tx-m " + (de === "eu" ? "tx-eu" : de === "erro" ? "tx-erro" : "tx-bot") });
      if (de === "eu") b.textContent = texto; else formatar(texto, b);
      lista.append(b); rolar();
      return b;
    }

    function desenhar() {
      lista.replaceChildren();
      bolha("bot", SAUDACAO);
      for (const m of estado.msgs) bolha(m.de === "usuario" ? "eu" : "bot", m.texto);
      if (!estado.msgs.length) {
        const s = el("div", { class: "tx-sug" });
        for (const t of SUGESTOES) { const b = el("button", { type: "button" }, t); b.onclick = () => perguntar(t); s.append(b); }
        lista.append(s);
      }
    }

    function abrir(sim) {
      estado.aberto = sim; salvar();
      box.hidden = !sim; btn.hidden = sim;
      if (sim) { desenhar(); setTimeout(() => campo.focus(), 50); } else btn.focus();
    }

    async function perguntar(texto) {
      texto = texto.trim().slice(0, 600);
      if (!texto || ocupado) return;
      ocupado = true; enviar.disabled = true;
      lista.querySelector(".tx-sug")?.remove();
      estado.msgs.push({ de: "usuario", texto }); salvar();
      bolha("eu", texto);
      campo.value = ""; campo.style.height = "";
      const dig = el("div", { class: "tx-m tx-bot tx-digitando", "aria-label": "Digitando" });
      dig.innerHTML = "<span></span><span></span><span></span>";
      lista.append(dig); rolar();
      if (typeof window.gtag === "function") window.gtag("event", "chat_pergunta");
      const pedir = () => fetch(API + "/chat", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mensagens: estado.msgs.slice(-MAX_MSGS), pagina: location.pathname }),
        signal: AbortSignal.timeout(35000)
      });
      try {
        let r = await pedir();
        if (r.status === 502) { await new Promise(ok => setTimeout(ok, 2500)); r = await pedir(); } // IA gratuita sobrecarregada: tenta mais uma vez
        const j = await r.json().catch(() => ({}));
        dig.remove();
        if (!r.ok || !j.resposta) throw new Error(j.erro || "falha");
        estado.msgs.push({ de: "bot", texto: j.resposta }); salvar();
        bolha("bot", j.resposta);
      } catch (e) {
        dig.remove();
        estado.msgs.pop(); salvar(); // a pergunta pode ser reenviada
        const msg = e && e.message && e.message !== "falha" && !/abort|timeout|fetch/i.test(e.message) ? e.message : "O serviço de IA está muito ocupado agora.";
        bolha("erro", msg + " Tente de novo em instantes ou escreva para contato@tranx.com.br");
      } finally {
        ocupado = false; enviar.disabled = false; campo.focus();
      }
    }

    btn.onclick = () => abrir(true);
    fechar.onclick = () => abrir(false);
    box.addEventListener("keydown", e => { if (e.key === "Escape") abrir(false); });
    form.onsubmit = e => { e.preventDefault(); perguntar(campo.value); };
    campo.addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); perguntar(campo.value); } });
    campo.addEventListener("input", () => { campo.style.height = ""; campo.style.height = Math.min(campo.scrollHeight, 110) + "px"; });

    box.hidden = !estado.aberto; btn.hidden = estado.aberto;
    if (estado.aberto) desenhar();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", montar); else montar();
})();
