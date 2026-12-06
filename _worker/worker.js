/**
 * Assistente de IA da Tranx — Cloudflare Worker.
 * Recebe pedidos do site e consulta a Gemini API sem expor a chave.
 *
 * Variáveis no Cloudflare (Settings > Variables and Secrets):
 *   GEMINI_API_KEY  (Secret)  chave criada no Google AI Studio
 *   GEMINI_MODEL    (Text)    opcional; padrão abaixo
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
  return { "Access-Control-Allow-Origin": ok, "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Vary": "Origin" };
}
const json = (obj, status, origin) => new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json; charset=utf-8", ...cors(origin) } });

function limitado(ip) {
  const agora = Date.now();
  const lista = (acessos.get(ip) || []).filter(t => agora - t < 60000);
  lista.push(agora);
  acessos.set(ip, lista);
  return lista.length > LIMITE_POR_MINUTO;
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    if (request.method === "OPTIONS") return new Response(null, { headers: cors(origin) });
    if (request.method !== "POST") return json({ erro: "Use POST." }, 405, origin);
    if (!ORIGENS.includes(origin)) return json({ erro: "Origem não autorizada." }, 403, origin);
    if (limitado(request.headers.get("CF-Connecting-IP") || "?")) return json({ erro: "Muitos pedidos. Tente de novo em um minuto." }, 429, origin);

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
};
