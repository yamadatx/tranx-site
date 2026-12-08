/**
 * Tranx — Cloudflare Worker.
 * 1) Assistente de IA: POST /  -> consulta a Gemini API sem expor a chave.
 * 2) Cadastro de OSCs para a lista de sugestões da doação do IR:
 *    POST /osc/cadastro   recebe o formulário do site e confere o CNPJ (BrasilAPI)
 *    GET  /osc/lista      OSCs aprovadas (só dados públicos)
 *    GET  /osc/status     quantas estão pendentes e aprovadas
 *    GET  /osc/admin      página de aprovação (pede a senha ADMIN_TOKEN)
 *    POST /osc/admin      lista e decisões, com o cabeçalho X-Admin
 *
 * Variáveis no Cloudflare (Settings > Variables and Secrets):
 *   GEMINI_API_KEY  (Secret)  chave criada no Google AI Studio
 *   GEMINI_MODEL    (Text)    opcional; padrão abaixo
 *   ADMIN_TOKEN     (Secret)  senha da página de aprovação, criada pelo Marcos
 * Vinculação (Settings > Bindings): KV namespace com o nome de variável OSC
 */
const MODELO_PADRAO = "gemini-flash-lite-latest"; // rápido; o "flash" comum demorava mais de 25 s
const ORIGENS = ["https://tranx.com.br", "https://www.tranx.com.br"];
const LIMITE_POR_MINUTO = 6; // por IP, por instância
const acessos = new Map();

const PROMPTS = {
  explicar: `Você é o assistente do site Tranx Calculadoras, voltado a trabalhadores brasileiros.
Explique o resultado da calculadora abaixo em português simples, como se falasse com alguém sem conhecimento técnico.
Regras: até 150 palavras; diga de onde vem cada valor principal; cite no máximo uma dica prática;
não invente valores além dos informados; termine lembrando que é uma estimativa e que, em caso de dúvida,
a pessoa deve confirmar com o RH, um contador ou o sindicato. Escreva os valores em números, no formato R$ 1.234,56, nunca por extenso. Não use markdown, só texto corrido em parágrafos curtos.`
};

function cors(origin) {
  const ok = ORIGENS.includes(origin) ? origin : ORIGENS[0];
  return { "Access-Control-Allow-Origin": ok, "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Vary": "Origin" };
}
const json = (obj, status, origin, extra = {}) => new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json; charset=utf-8", ...cors(origin), ...extra } });

function limitado(ip, max = LIMITE_POR_MINUTO) {
  const agora = Date.now();
  const lista = (acessos.get(ip) || []).filter(t => agora - t < 60000);
  lista.push(agora);
  acessos.set(ip, lista);
  return lista.length > max;
}

/* ---------------- Assistente de IA ---------------- */
async function assistente(request, env, origin) {
  let dados;
  try { dados = await request.json(); } catch { return json({ erro: "Pedido inválido." }, 400, origin); }
  const tipo = dados.tipo;
  if (!PROMPTS[tipo]) return json({ erro: "Tipo desconhecido." }, 400, origin);
  const texto = String(dados.texto || "").slice(0, 3000);
  if (!texto.trim()) return json({ erro: "Nada para analisar." }, 400, origin);

  const modelo = env.GEMINI_MODEL || MODELO_PADRAO;
  const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${modelo}:generateContent`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "x-goog-api-key": env.GEMINI_API_KEY },
    body: JSON.stringify({
      systemInstruction: { parts: [{ text: PROMPTS[tipo] }] },
      contents: [{ role: "user", parts: [{ text: texto }] }],
      generationConfig: { maxOutputTokens: 1000, temperature: 0.4, thinkingConfig: { thinkingLevel: "LOW" } }
    }),
    signal: AbortSignal.timeout(25000)
  }).catch(e => ({ ok: false, status: 504, text: async () => String(e) }));
  if (!r.ok) {
    console.log("Gemini", r.status, await r.text());
    return json({ erro: r.status === 429 ? "O assistente atingiu o limite gratuito por agora. Tente mais tarde." : "O assistente está indisponível no momento." }, 502, origin);
  }
  const g = await r.json();
  const resposta = (g.candidates?.[0]?.content?.parts || []).map(p => p.text || "").join("").trim();
  return json({ resposta: resposta || "Não consegui gerar uma explicação agora." }, 200, origin);
}

/* ---------------- Cadastro de OSCs ---------------- */
const UFS = "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split(" ");
const CAUSAS = { crianca: "Criança e adolescente", idoso: "Pessoa idosa", ambas: "Criança e adolescente e pessoa idosa" };
const NATUREZAS_OSC = ["3069", "3220", "3999", "3301", "3204"]; // fundação privada, org. religiosa, associação privada, OSCIP/organização social, outras
const PUBLICOS = ["cnpj", "nome", "cidade", "uf", "causa", "conselho", "projeto", "aprovacao", "site", "descricao", "aprovadaEm"];

function cnpjValido(c) {
  if (!/^\d{14}$/.test(c) || /^(\d)\1+$/.test(c)) return false;
  const dv = n => { let s = 0, p = n - 7; for (let i = 0; i < n; i++) { s += Number(c[i]) * p--; if (p < 2) p = 9; } const r = s % 11; return r < 2 ? 0 : 11 - r; };
  return dv(12) === Number(c[12]) && dv(13) === Number(c[13]);
}
const txt = (v, max) => String(v ?? "").replace(/[\u0000-\u001f<>]/g, " ").replace(/\s+/g, " ").trim().slice(0, max);

async function consultarCNPJ(cnpj) {
  try {
    const r = await fetch(`https://brasilapi.com.br/api/cnpj/v1/${cnpj}`, { signal: AbortSignal.timeout(8000), headers: { "User-Agent": "tranx-osc" } });
    if (r.status === 404) return { encontrado: false };
    if (!r.ok) return { erro: "consulta indisponível (" + r.status + ")" };
    const d = await r.json();
    return {
      encontrado: true,
      razao: d.razao_social || "",
      situacao: d.descricao_situacao_cadastral || "",
      natureza: d.natureza_juridica || "",
      codNatureza: String(d.codigo_natureza_juridica || ""),
      municipio: d.municipio || "",
      uf: d.uf || "",
      abertura: d.data_inicio_atividade || ""
    };
  } catch (e) { return { erro: "consulta indisponível" }; }
}

async function cadastrar(request, env, origin) {
  if (!env.OSC) return json({ erro: "O cadastro ainda não está ativo." }, 503, origin);
  let d;
  try { d = await request.json(); } catch { return json({ erro: "Pedido inválido." }, 400, origin); }
  if (d.website) return json({ ok: true }, 200, origin); // armadilha para robôs
  const cnpj = String(d.cnpj || "").replace(/\D/g, "");
  const reg = {
    cnpj, nome: txt(d.nome, 120), cidade: txt(d.cidade, 80), uf: txt(d.uf, 2).toUpperCase(), causa: txt(d.causa, 10),
    conselho: txt(d.conselho, 150), projeto: txt(d.projeto, 150), aprovacao: txt(d.aprovacao, 120),
    site: txt(d.site, 200), descricao: txt(d.descricao, 300), responsavel: txt(d.responsavel, 120), email: txt(d.email, 160)
  };
  const faltando = ["nome", "cidade", "conselho", "projeto", "responsavel", "email"].filter(k => !reg[k]);
  if (faltando.length) return json({ erro: "Preencha todos os campos obrigatórios." }, 400, origin);
  if (!cnpjValido(cnpj)) return json({ erro: "CNPJ inválido. Confira os números." }, 400, origin);
  if (!UFS.includes(reg.uf)) return json({ erro: "Escolha o estado." }, 400, origin);
  if (!CAUSAS[reg.causa]) return json({ erro: "Escolha a causa do projeto." }, 400, origin);
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(reg.email)) return json({ erro: "E-mail inválido." }, 400, origin);
  if (reg.site && !/^https?:\/\/[^\s]+\.[^\s]+$/i.test(reg.site)) return json({ erro: "O site deve começar com https://" }, 400, origin);
  if (d.aceite !== true) return json({ erro: "É preciso aceitar o uso dos dados para participar da lista." }, 400, origin);

  for (const p of ["pend:", "ok:"]) if (await env.OSC.get(p + cnpj)) return json({ erro: "Este CNPJ já está cadastrado. Se precisar alterar os dados, escreva para o contato do site." }, 409, origin);

  const receita = await consultarCNPJ(cnpj);
  if (receita.encontrado === false) return json({ erro: "CNPJ não encontrado na Receita Federal." }, 400, origin);
  if (receita.situacao && receita.situacao.toUpperCase() !== "ATIVA") return json({ erro: "O CNPJ não está ativo na Receita Federal (situação: " + receita.situacao + ")." }, 400, origin);
  const alertas = [];
  if (receita.erro) alertas.push("Não foi possível consultar a Receita: confira o CNPJ manualmente.");
  if (receita.codNatureza && !NATUREZAS_OSC.includes(receita.codNatureza)) alertas.push("Natureza jurídica fora do padrão de OSC: " + receita.natureza);
  if (receita.uf && receita.uf !== reg.uf) alertas.push("Estado diferente do cadastro na Receita: " + receita.uf);

  await env.OSC.put("pend:" + cnpj, JSON.stringify({ ...reg, receita, alertas, enviadaEm: new Date().toISOString() }));
  return json({ ok: true, mensagem: "Cadastro recebido. A OSC aparece na lista depois da conferência, em até 7 dias." }, 200, origin);
}

async function listar(env, prefixo) {
  const out = [];
  let cursor;
  do {
    const r = await env.OSC.list({ prefix: prefixo, cursor });
    for (const k of r.keys) { const v = await env.OSC.get(k.name); if (v) out.push(JSON.parse(v)); }
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  return out;
}

async function listaPublica(env, origin) {
  if (!env.OSC) return json({ oscs: [] }, 200, origin);
  const oscs = (await listar(env, "ok:")).map(o => Object.fromEntries(PUBLICOS.map(k => [k, o[k] || ""])))
    .map(o => ({ ...o, causa: CAUSAS[o.causa] || o.causa }))
    .sort((a, b) => (a.uf + a.cidade + a.nome).localeCompare(b.uf + b.cidade + b.nome, "pt-BR"));
  return json({ oscs, atualizadaEm: new Date().toISOString() }, 200, origin, { "Cache-Control": "public, max-age=300" });
}

async function status(env, origin) {
  if (!env.OSC) return json({ ativo: false }, 200, origin);
  const [p, a] = await Promise.all([env.OSC.list({ prefix: "pend:" }), env.OSC.list({ prefix: "ok:" })]);
  return json({ ativo: true, pendentes: p.keys.length, aprovadas: a.keys.length }, 200, origin);
}

function senhaOk(request, env) {
  const dada = request.headers.get("X-Admin") || "", certa = env.ADMIN_TOKEN || "";
  if (!certa || dada.length !== certa.length) return false;
  let dif = 0;
  for (let i = 0; i < certa.length; i++) dif |= dada.charCodeAt(i) ^ certa.charCodeAt(i);
  return dif === 0;
}

async function admin(request, env) {
  const resp = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" } });
  if (limitado("admin:" + (request.headers.get("CF-Connecting-IP") || "?"), 20)) return resp({ erro: "Muitas tentativas. Espere um minuto." }, 429);
  if (!senhaOk(request, env)) return resp({ erro: "Senha incorreta." }, 401);
  if (!env.OSC) return resp({ erro: "Armazenamento OSC não vinculado ao Worker." }, 503);
  let d = {};
  try { d = await request.json(); } catch { }
  const cnpj = String(d.cnpj || "").replace(/\D/g, "");
  if (d.acao === "aprovar" || d.acao === "rejeitar") {
    const v = await env.OSC.get("pend:" + cnpj);
    if (!v) return resp({ erro: "Cadastro não encontrado." }, 404);
    const reg = JSON.parse(v);
    if (d.acao === "aprovar") await env.OSC.put("ok:" + cnpj, JSON.stringify({ ...reg, aprovadaEm: new Date().toISOString().slice(0, 10) }));
    else await env.OSC.put("rej:" + cnpj, JSON.stringify({ ...reg, rejeitadaEm: new Date().toISOString(), motivo: txt(d.motivo, 200) }), { expirationTtl: 60 * 60 * 24 * 180 });
    await env.OSC.delete("pend:" + cnpj);
  } else if (d.acao === "remover") {
    await env.OSC.delete("ok:" + cnpj);
  }
  return resp({ pendentes: await listar(env, "pend:"), aprovadas: await listar(env, "ok:") });
}

const PAGINA_ADMIN = `<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Aprovação de OSCs – Tranx</title><style>body{font-family:system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 16px;color:#111}
.card{border:1px solid #ddd;border-radius:10px;padding:14px;margin:12px 0}.alerta{color:#b45309}.ok{color:#047857}small{color:#555}
button{padding:8px 14px;border-radius:8px;border:1px solid #999;background:#fff;cursor:pointer;margin-right:8px}button.sim{background:#047857;color:#fff;border-color:#047857}
input{padding:8px;border:1px solid #bbb;border-radius:8px;width:260px}</style></head><body>
<h1>Aprovação de OSCs</h1><p><input id="senha" type="password" placeholder="Senha (ADMIN_TOKEN)"> <button id="entrar">Entrar</button></p>
<div id="msg"></div><h2>Pendentes</h2><div id="pend"></div><h2>Aprovadas</h2><div id="apr"></div>
<script>
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
async function chamar(corpo){const r=await fetch(location.pathname,{method:"POST",headers:{"Content-Type":"application/json","X-Admin":sessionStorage.s||""},body:JSON.stringify(corpo||{})});const j=await r.json();if(!r.ok){document.getElementById("msg").textContent=j.erro||"Erro";return}document.getElementById("msg").textContent="";mostrar(j)}
function linha(k,v){const p=el("div");p.append(el("b",null,k+": "),document.createTextNode(v||"–"));return p}
function mostrar(j){const P=document.getElementById("pend"),A=document.getElementById("apr");P.replaceChildren();A.replaceChildren();
if(!j.pendentes.length)P.append(el("p",null,"Nenhum cadastro pendente."));
for(const o of j.pendentes){const c=el("div","card");c.append(el("h3",null,o.nome+" – "+o.cidade+"/"+o.uf),linha("CNPJ",o.cnpj),linha("Receita",o.receita&&o.receita.encontrado?(o.receita.razao+" · "+o.receita.situacao+" · "+o.receita.natureza+" · "+o.receita.municipio+"/"+o.receita.uf):(o.receita&&o.receita.erro)),linha("Causa",o.causa),linha("Conselho",o.conselho),linha("Projeto",o.projeto),linha("Aprovação do projeto",o.aprovacao),linha("Site",o.site),linha("Descrição",o.descricao),linha("Responsável",o.responsavel+" <"+o.email+">"),linha("Enviado em",o.enviadaEm));
for(const a of o.alertas||[])c.append(el("p","alerta","⚠ "+a));
const s=el("button","sim","Aprovar"),n=el("button",null,"Rejeitar");s.onclick=()=>chamar({acao:"aprovar",cnpj:o.cnpj});n.onclick=()=>{const m=prompt("Motivo (opcional)")||"";chamar({acao:"rejeitar",cnpj:o.cnpj,motivo:m})};c.append(s,n);P.append(c)}
if(!j.aprovadas.length)A.append(el("p",null,"Nenhuma OSC aprovada ainda."));
for(const o of j.aprovadas){const c=el("div","card");c.append(el("b",null,o.nome+" – "+o.cidade+"/"+o.uf+" "),el("small",null,"aprovada em "+o.aprovadaEm+" · "+o.email));const r=el("button",null,"Remover da lista");r.onclick=()=>{if(confirm("Remover "+o.nome+" da lista?"))chamar({acao:"remover",cnpj:o.cnpj})};c.append(el("br"),r);A.append(c)}}
document.getElementById("entrar").onclick=()=>{sessionStorage.s=document.getElementById("senha").value;chamar()};
if(sessionStorage.s)chamar();
</script></body></html>`;

/* ---------------- Rotas ---------------- */
export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    const { pathname } = new URL(request.url);
    if (request.method === "OPTIONS") return new Response(null, { headers: cors(origin) });

    if (pathname === "/osc/admin") {
      if (request.method === "GET") return new Response(PAGINA_ADMIN, { headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Frame-Options": "DENY" } });
      if (request.method === "POST") return admin(request, env);
    }
    if (request.method === "GET" && pathname === "/osc/lista") return listaPublica(env, origin);
    if (request.method === "GET" && pathname === "/osc/status") return status(env, origin);

    if (request.method !== "POST") return json({ erro: "Use POST." }, 405, origin);
    if (!ORIGENS.includes(origin)) return json({ erro: "Origem não autorizada." }, 403, origin);
    if (limitado(request.headers.get("CF-Connecting-IP") || "?")) return json({ erro: "Muitos pedidos. Tente de novo em um minuto." }, 429, origin);

    if (pathname === "/osc/cadastro") return cadastrar(request, env, origin);
    if (pathname === "/") return assistente(request, env, origin);
    return json({ erro: "Endereço desconhecido." }, 404, origin);
  }
};
