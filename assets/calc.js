/* Calculadoras Tranx — tabelas vigentes em 2026.
   INSS: Portaria Interministerial MPS/MF nº 13/2026.
   IRRF: tabela progressiva mensal + redução da Lei 15.270/2025.
   Atualize o objeto TAB quando as tabelas mudarem. */
const TAB = {
  ano: 2026,
  salarioMinimo: 1621.00,
  salarioMinimo2027: 1743.00, // confirmado pelo governo em 18/12/2026; decreto ainda não publicado
  seguro: { faixa1: 2222.17, faixa2: 3703.99, fixo2: 1777.74, teto: 2518.65 }, // vigente desde 11/01/2026
  inss: [ // [limite superior da faixa, alíquota]
    [1621.00, 0.075],
    [2902.84, 0.09],
    [4354.27, 0.12],
    [8475.55, 0.14]
  ],
  irrf: [ // [limite superior da base, alíquota, parcela a deduzir]
    [2428.80, 0, 0],
    [2826.65, 0.075, 182.16],
    [3751.05, 0.15, 394.16],
    [4664.68, 0.225, 675.49],
    [Infinity, 0.275, 908.73]
  ],
  dependente: 189.59,
  descontoSimplificado: 607.20,
  reducao: { isencaoAte: 5000.00, reducaoMax: 312.89, faixaAte: 7350.00, a: 978.62, b: 0.133145 }
};

/* Endereço do assistente de IA (Cloudflare Worker). Vazio = assistente desligado. */
const IA_URL = "https://tranx-ia.yamadatx.workers.dev";

async function perguntarIA(tipo, texto) {
  try {
    const r = await fetch(IA_URL, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ tipo, texto }), signal: AbortSignal.timeout(35000) });
    const j = await r.json().catch(() => ({}));
    return j.resposta || j.erro || "O assistente está indisponível no momento.";
  } catch (e) {
    return "O assistente demorou para responder. Tente de novo em instantes.";
  }
}

/* Compartilhar o resultado. Usa botões (e não links) para o valor calculado não ir para o Analytics;
   o link enviado não leva os dados preenchidos. */
function botaoCompartilhar(el, destaque) {
  const nome = ((document.querySelector("h1") || {}).textContent || "Tranx").trim();
  const canon = document.querySelector('link[rel="canonical"]');
  const url = (canon ? canon.href : location.origin + location.pathname) + "?utm_source=compartilhar&utm_medium=resultado";
  const texto = `${nome}\n${destaque[0]}: ${brl(destaque[1])}\nFaça o seu cálculo grátis: ${url}`;
  const box = document.createElement("div");
  box.className = "share-box";
  box.innerHTML = '<span>Compartilhar resultado</span><button type="button" data-m="whatsapp">WhatsApp</button><button type="button" data-m="copiar">Copiar</button>';
  el.appendChild(box);
  const medir = metodo => { if (window.gtag) gtag("event", "share", { method: metodo, content_type: "resultado", item_id: location.pathname }); };
  box.querySelector('[data-m="whatsapp"]').addEventListener("click", () => {
    medir("whatsapp");
    window.open("https://wa.me/?text=" + encodeURIComponent(texto), "_blank", "noopener");
  });
  const copiar = box.querySelector('[data-m="copiar"]');
  copiar.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(texto); copiar.textContent = "Copiado ✓"; medir("copiar"); }
    catch (e) { copiar.textContent = "Não foi possível copiar"; }
    setTimeout(() => { copiar.textContent = "Copiar"; }, 2500);
  });
}

function botaoIA(el) {
  if (!IA_URL) return;
  const nome = (document.querySelector("h1") || {}).textContent || "";
  const box = document.createElement("div");
  box.innerHTML = '<button type="button" class="ia-btn">🤖 Explique meu resultado</button><div class="ia-resposta" hidden></div>';
  el.appendChild(box);
  const btn = box.querySelector("button"), out = box.querySelector(".ia-resposta");
  btn.addEventListener("click", async () => {
    btn.disabled = true; btn.textContent = "Pensando...";
    const texto = nome + "\n" + el.innerText.replace("🤖 Explique meu resultado", "").replace("Pensando...", "").replace((el.querySelector(".share-box") || {}).innerText || "", "");
    const resp = await perguntarIA("explicar", texto);
    out.textContent = resp; out.hidden = false; btn.remove();
  });
}

const brl = v => (v < 0 ? "-" : "") + "R$ " + Math.abs(v).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const r2 = v => Math.round(v * 100) / 100;
const num = id => {
  const el = document.getElementById(id);
  if (!el) return 0;
  const s = String(el.value).trim().replace(/\s/g, "");
  if (!s) return 0;
  // aceita "3.500,50", "3500,50" e "3500.50"
  const n = s.includes(",") ? s.replace(/\./g, "").replace(",", ".") : s;
  const v = parseFloat(n);
  return isNaN(v) ? 0 : v;
};
const val = id => (document.getElementById(id) || {}).value;
const checked = id => !!(document.getElementById(id) || {}).checked;

function calcINSS(base) {
  let total = 0, anterior = 0;
  for (const [lim, aliq] of TAB.inss) {
    if (base <= anterior) break;
    total += (Math.min(base, lim) - anterior) * aliq;
    anterior = lim;
  }
  return r2(total);
}

/* IRRF mensal (também usado no 13º, com tributação exclusiva).
   bruto = rendimentos tributáveis; inss = contribuição descontada. */
function calcIRRF(bruto, inss, dependentes = 0, outrasDeducoes = 0) {
  const legais = inss + dependentes * TAB.dependente + outrasDeducoes;
  const deducao = Math.max(legais, TAB.descontoSimplificado);
  const base = Math.max(0, bruto - deducao);
  let imposto = 0;
  for (const [lim, aliq, ded] of TAB.irrf) {
    if (base <= lim) { imposto = base * aliq - ded; break; }
  }
  imposto = Math.max(0, imposto);
  const R = TAB.reducao;
  let reducao = 0;
  if (bruto <= R.isencaoAte) reducao = Math.min(R.reducaoMax, imposto);
  else if (bruto <= R.faixaAte) reducao = Math.min(Math.max(0, R.a - R.b * bruto), imposto);
  return { imposto: r2(Math.max(0, imposto - reducao)), base: r2(base), deducao: r2(deducao), usouSimplificado: deducao > legais };
}

function render(target, destaque, linhas, nota) {
  const el = document.getElementById(target);
  let html = `<div class="result-big"><div class="label">${destaque[0]}</div><div class="value">${brl(destaque[1])}</div></div><table class="breakdown">`;
  for (const l of linhas) {
    const [rot, v, tipo] = l;
    html += `<tr class="${tipo || ""}"><td>${rot}</td><td>${typeof v === "number" ? (tipo === "neg" ? "- " + brl(v) : brl(v)) : v}</td></tr>`;
  }
  html += "</table>";
  if (nota) html += `<div class="note">${nota}</div>`;
  el.innerHTML = html;
  botaoCompartilhar(el, destaque);
  botaoIA(el);
  if (window.innerWidth < 820) el.scrollIntoView({ behavior: "smooth", block: "start" });
}

/* ---------- Datas ---------- */
const parseDate = s => { if (!s) return null; const [y, m, d] = s.split("-").map(Number); return new Date(Date.UTC(y, m - 1, d)); };
const addDays = (d, n) => new Date(d.getTime() + n * 86400000);
const daysInMonth = (y, m) => new Date(Date.UTC(y, m + 1, 0)).getUTCDate();
function anosCompletos(ini, fim) {
  let a = fim.getUTCFullYear() - ini.getUTCFullYear();
  if (fim.getUTCMonth() < ini.getUTCMonth() || (fim.getUTCMonth() === ini.getUTCMonth() && fim.getUTCDate() < ini.getUTCDate())) a--;
  return Math.max(0, a);
}
// meses do ano de "fim" com 15 dias ou mais trabalhados (avos de 13º)
function avos13(ini, fim) {
  const ano = fim.getUTCFullYear();
  let avos = 0;
  for (let m = 0; m <= fim.getUTCMonth(); m++) {
    const iniMes = new Date(Date.UTC(ano, m, 1));
    const fimMes = new Date(Date.UTC(ano, m, daysInMonth(ano, m)));
    const a = ini > iniMes ? ini : iniMes;
    const b = fim < fimMes ? fim : fimMes;
    if (b >= a && (b - a) / 86400000 + 1 >= 15) avos++;
  }
  return avos;
}
// avos de férias proporcionais desde o último aniversário de admissão
function avosFerias(ini, fim) {
  const anos = anosCompletos(ini, fim);
  const aniv = new Date(Date.UTC(ini.getUTCFullYear() + anos, ini.getUTCMonth(), ini.getUTCDate()));
  let meses = (fim.getUTCFullYear() - aniv.getUTCFullYear()) * 12 + fim.getUTCMonth() - aniv.getUTCMonth();
  let ref = new Date(Date.UTC(aniv.getUTCFullYear(), aniv.getUTCMonth() + meses, aniv.getUTCDate()));
  if (ref > fim) { meses--; ref = new Date(Date.UTC(aniv.getUTCFullYear(), aniv.getUTCMonth() + meses, aniv.getUTCDate())); }
  const resto = (fim - ref) / 86400000 + 1;
  if (resto >= 15) meses++;
  return Math.min(12, Math.max(0, meses));
}

/* ---------- Calculadoras ---------- */
const CALC = {
  "cashback-cbs"() {
    const renda = num("renda"), pessoas = Math.floor(num("pessoas"));
    if (!String(val("renda") || "").trim() || pessoas < 1) return alert("Informe a renda da família e o número de pessoas.");
    const a = (num("aliquota") || 10.4) / 100, porPessoa = renda / pessoas, limite = TAB.salarioMinimo2027 / 2;
    const cbs = v => Math.max(0, v) * a / (1 + a);
    const itens = [["Luz", "energia", 1], ["Água e esgoto", "agua", 1], ["Gás", "gas", 1], ["Telefone e internet", "telecom", 1], ["Outras compras (20%)", "compras", 0.2]]
      .map(([rot, id, p]) => [rot, r2(cbs(num(id)) * p), num(id)]).filter(i => i[2] > 0);
    const temDireito = porPessoa <= limite, mes = temDireito ? r2(itens.reduce((s, i) => s + i[1], 0)) : 0;
    const linhas = [["Renda por pessoa", porPessoa], ["Limite (meio salário mínimo de 2027)", limite], ["Se enquadra pela renda?", temDireito ? "Sim" : "Não"]];
    if (temDireito) { for (const [rot, v] of itens) linhas.push([rot, v]); linhas.push(["Estimativa em 12 meses", mes * 12, "total"]); }
    render("resultado", ["Devolução estimada por mês (até)", mes], linhas, temDireito
      ? "Estimativa: o valor real tende a ser menor. É preciso estar no CadÚnico e com o CPF regular."
      : "A renda por pessoa passa do limite de meio salário mínimo, então a família não entra no cashback.");
  },
  "hora-extra"() {
    const salario = num("salario"), jornada = num("jornada") || 42;
    if (salario <= 0) return alert("Informe o salário bruto.");
    const divisor = jornada * 5, hora = salario / divisor; // jornada ÷ 6 × 30
    const adic = Math.max(50, num("adicional") || 50), h50 = Math.max(0, num("he50")), h100 = Math.max(0, num("he100"));
    const v50 = r2(hora * (1 + adic / 100) * h50), v100 = r2(hora * 2 * h100), extras = r2(v50 + v100);
    const uteis = num("uteis"), descansos = num("descansos");
    const dsr = uteis > 0 && descansos > 0 ? r2(extras / uteis * descansos) : 0;
    const linhas = [
      ["Valor da hora normal", hora],
      ["Divisor mensal", String(divisor)],
      [`Valor da hora extra (+${adic}%)`, hora * (1 + adic / 100)],
      ["Valor da hora em domingo ou feriado (100%)", hora * 2]
    ];
    if (jornada < 44) linhas.push(["Hora na regra anterior (44 h)", salario / 220], ["Ganho no valor da hora", ((220 / divisor - 1) * 100).toFixed(1).replace(".", ",") + "%"]);
    if (h50) linhas.push([`Extras em dias comuns (${String(h50).replace(".", ",")} h)`, v50]);
    if (h100) linhas.push([`Extras a 100% (${String(h100).replace(".", ",")} h)`, v100]);
    if (dsr) linhas.push(["Reflexo no descanso semanal", dsr]);
    if (extras) linhas.push(["Salário + extras (bruto)", salario + extras + dsr, "total"]);
    render("resultado", extras ? ["Horas extras a receber (bruto)", extras + dsr] : ["Valor da sua hora", hora], linhas,
      "Valores brutos, antes de INSS e IR. Confira o divisor e o adicional na sua convenção coletiva." +
      (jornada < 44 ? " Para horas trabalhadas antes da nova regra entrar em vigor (meados de dezembro de 2026), escolha 44 horas." : "") +
      (extras && !dsr ? " O reflexo no descanso semanal não foi somado: informe os dias úteis e as folgas e feriados do mês." : ""));
  },
  "salario-liquido"() {
    const bruto = num("bruto"), dep = num("dependentes"), outros = num("outros"), pensao = num("pensao");
    if (bruto <= 0) return alert("Informe o salário bruto.");
    const inss = calcINSS(bruto);
    const ir = calcIRRF(bruto, inss, dep, pensao);
    const liquido = bruto - inss - ir.imposto - outros - pensao;
    render("resultado", ["Salário líquido", liquido], [
      ["Salário bruto", bruto],
      ["INSS", inss, "neg"],
      ["Imposto de Renda (IRRF)", ir.imposto, "neg"],
      ...(pensao ? [["Pensão alimentícia", pensao, "neg"]] : []),
      ...(outros ? [["Outros descontos", outros, "neg"]] : []),
      ["Salário líquido", liquido, "total"],
      ["Base de cálculo do IR", ir.base],
      ["Dedução usada", ir.usouSimplificado ? "Desconto simplificado" : "Deduções legais"],
      ["Alíquota efetiva total", ((inss + ir.imposto) / bruto * 100).toFixed(1).replace(".", ",") + "%"]
    ]);
  },

  "decimo-terceiro"() {
    const sal = num("salario"), meses = Math.min(12, Math.max(0, num("meses"))), dep = num("dependentes"), medias = num("medias");
    if (sal <= 0 || meses <= 0) return alert("Informe o salário e os meses trabalhados.");
    const total = (sal + medias) / 12 * meses;
    const p1 = total / 2;
    const inss = calcINSS(total);
    const ir = calcIRRF(total, inss, dep);
    const p2 = total - p1 - inss - ir.imposto;
    render("resultado", ["13º líquido total", p1 + p2], [
      ["13º bruto (" + meses + "/12 avos)", total],
      ["1ª parcela (até 30/11)", p1],
      ["INSS (descontado na 2ª parcela)", inss, "neg"],
      ["IRRF (descontado na 2ª parcela)", ir.imposto, "neg"],
      ["2ª parcela (até 20/12)", p2],
      ["Total líquido", p1 + p2, "total"]
    ]);
  },

  "ferias"() {
    const sal = num("salario"), dias = Math.min(30, Math.max(1, num("dias") || 30)), dep = num("dependentes"), medias = num("medias");
    const vender = checked("abono");
    if (sal <= 0) return alert("Informe o salário.");
    const diasGozo = vender ? Math.min(dias, 20) : dias;
    const base = sal + medias;
    const ferias = base / 30 * diasGozo;
    const terco = ferias / 3;
    const abono = vender ? base / 30 * 10 : 0;
    const abonoTerco = abono / 3;
    const tributavel = ferias + terco;
    const inss = calcINSS(tributavel);
    const ir = calcIRRF(tributavel, inss, dep);
    const liquido = tributavel + abono + abonoTerco - inss - ir.imposto;
    render("resultado", ["Férias líquidas", liquido], [
      ["Férias (" + diasGozo + " dias)", ferias],
      ["1/3 constitucional", terco],
      ...(vender ? [["Abono pecuniário (10 dias vendidos)", abono], ["1/3 sobre o abono", abonoTerco]] : []),
      ["INSS", inss, "neg"],
      ["IRRF", ir.imposto, "neg"],
      ["Total líquido", liquido, "total"]
    ], "O abono pecuniário não tem desconto de INSS nem de IR. As férias são pagas até 2 dias antes do início do descanso.");
  },

  "rescisao"() {
    const sal = num("salario"), ini = parseDate(val("admissao")), fim = parseDate(val("saida"));
    const motivo = val("motivo"), aviso = val("aviso"), vencidas = num("vencidas"), dep = num("dependentes");
    if (sal <= 0 || !ini || !fim || fim < ini) return alert("Confira o salário e as datas de admissão e saída.");
    const anos = anosCompletos(ini, fim);
    const diasAviso = Math.min(90, 30 + 3 * anos);
    const indenizado = aviso === "indenizado" && (motivo === "sem_justa" || motivo === "acordo");
    const projFim = indenizado ? addDays(fim, diasAviso) : fim;

    const linhas = [];
    let bruto = 0, descontos = 0;
    const add = (rot, v) => { if (v > 0) { linhas.push([rot, v]); bruto += v; } };

    const diasMes = Math.min(30, fim.getUTCDate());
    const saldo = sal / 30 * diasMes;
    add("Saldo de salário (" + diasMes + " dias)", saldo);

    let avisoValor = 0;
    if (indenizado) {
      avisoValor = sal / 30 * diasAviso * (motivo === "acordo" ? 0.5 : 1);
      add("Aviso prévio indenizado (" + diasAviso + " dias" + (motivo === "acordo" ? ", metade por acordo" : "") + ")", avisoValor);
    }

    let decimo = 0;
    if (motivo !== "justa") {
      // 13º proporcional: só conta o período do ano da saída a partir da admissão
      // (se o aviso indenizado passar para o ano seguinte, soma os avos dos dois anos)
      let a13 = 0;
      for (let ano = fim.getUTCFullYear(); ano <= projFim.getUTCFullYear(); ano++) {
        const jan1 = new Date(Date.UTC(ano, 0, 1)), dez31 = new Date(Date.UTC(ano, 11, 31));
        a13 += avos13(ini > jan1 ? ini : jan1, projFim < dez31 ? projFim : dez31);
      }
      decimo = sal / 12 * a13;
      add("13º salário proporcional (" + a13 + "/12)", decimo);

      const af = avosFerias(ini, projFim);
      const fp = sal / 12 * af;
      add("Férias proporcionais (" + af + "/12)", fp);
      add("1/3 sobre férias proporcionais", fp / 3);
    }
    if (vencidas > 0) {
      add("Férias vencidas (" + vencidas + " período" + (vencidas > 1 ? "s" : "") + ")", sal * vencidas);
      add("1/3 sobre férias vencidas", sal * vencidas / 3);
    }

    // Descontos: INSS e IR incidem sobre saldo de salário e 13º (separados). Verbas indenizatórias são isentas.
    const inssSaldo = calcINSS(saldo);
    const irSaldo = calcIRRF(saldo, inssSaldo, dep).imposto;
    const inss13 = calcINSS(decimo);
    const ir13 = calcIRRF(decimo, inss13, dep).imposto;
    const neg = (rot, v) => { if (v > 0) { linhas.push([rot, v, "neg"]); descontos += v; } };
    neg("INSS sobre saldo de salário", inssSaldo);
    neg("IRRF sobre saldo de salário", irSaldo);
    neg("INSS sobre 13º", inss13);
    neg("IRRF sobre 13º", ir13);
    if (motivo === "pedido" && aviso === "nao_cumprido") neg("Aviso prévio não cumprido", sal);

    const liquido = bruto - descontos;
    linhas.push(["Total líquido a receber", liquido, "total"]);

    // FGTS
    let fgts = num("fgts");
    let estimado = false;
    if (!fgts) {
      const meses = Math.max(1, Math.round((fim - ini) / 86400000 / 30.44));
      fgts = sal * 0.08 * meses;
      estimado = true;
    }
    const multa = motivo === "sem_justa" ? 0.4 : motivo === "acordo" ? 0.2 : 0;
    const saque = motivo === "sem_justa" ? "100% do saldo" : motivo === "acordo" ? "80% do saldo" : "Não pode sacar";
    linhas.push(["Saldo do FGTS" + (estimado ? " (estimado)" : ""), fgts]);
    linhas.push(["Multa do FGTS (" + multa * 100 + "%)", fgts * multa]);
    linhas.push(["Saque do FGTS", saque]);
    linhas.push(["Seguro-desemprego", motivo === "sem_justa" ? "Tem direito (se cumprir a carência)" : "Não tem direito"]);

    render("resultado", ["Rescisão líquida", liquido], linhas,
      "Estimativa para contrato CLT por prazo indeterminado. Médias de horas extras, adicionais e descontos específicos não estão incluídos. Se a 1ª parcela do 13º já foi paga, ela é abatida do valor. Confira o valor final no termo de rescisão (TRCT).");
  },

  "clt-pj"() {
    const sal = num("clt"), vr = num("beneficios"), pj = num("pj"), aliq = num("aliquota") / 100, contador = num("contador"), dep = num("dependentes");
    if (sal <= 0 || pj <= 0) return alert("Informe o salário CLT e o valor mensal PJ.");
    // CLT anual: 12 salários + 13º + 1/3 de férias + FGTS + benefícios
    const inss = calcINSS(sal), ir = calcIRRF(sal, inss, dep).imposto;
    const liqMes = sal - inss - ir;
    const inss13 = calcINSS(sal), ir13 = calcIRRF(sal, inss13, dep).imposto;
    const liq13 = sal - inss13 - ir13;
    const terco = sal / 3, inssF = calcINSS(sal + terco), irF = calcIRRF(sal + terco, inssF, dep).imposto;
    const extraFerias = (sal + terco - inssF - irF) - liqMes; // ganho extra no mês de férias
    const fgts = sal * 0.08 * 13.333;
    const cltAnual = liqMes * 12 + liq13 + extraFerias + fgts + vr * 12;

    // PJ: imposto sobre faturamento + pró-labore de 1 salário mínimo com INSS de 11% + contador
    const proLaboreInss = TAB.salarioMinimo * 0.11;
    const pjMes = pj - pj * aliq - proLaboreInss - contador;
    const pjAnual = pjMes * 12;
    const equivalente = cltAnual / 12;
    const diff = pjAnual - cltAnual;
    render("resultado", [diff >= 0 ? "PJ rende mais por ano" : "CLT rende mais por ano", Math.abs(diff)], [
      ["CLT: líquido mensal", liqMes],
      ["CLT: 13º + férias + FGTS + benefícios (ano)", cltAnual - liqMes * 12],
      ["CLT: total anual", cltAnual, "total"],
      ["PJ: imposto sobre o faturamento (mês)", pj * aliq, "neg"],
      ["PJ: INSS do pró-labore (mês)", proLaboreInss, "neg"],
      ["PJ: contador (mês)", contador, "neg"],
      ["PJ: líquido mensal", pjMes],
      ["PJ: total anual", pjAnual, "total"],
      ["Valor PJ que empata com a CLT", brl((equivalente + proLaboreInss + contador) / (1 - aliq)) + "/mês"]
    ], "No PJ não há férias remuneradas, 13º, FGTS nem seguro-desemprego. Guarde uma reserva. A alíquota padrão de 6% é a faixa inicial do Simples Nacional (Anexo III); confirme a sua com um contador.");
  },

  "doacao-imposto-de-renda"() {
    const imposto = num("imposto"), ja = num("jadoado");
    if (imposto <= 0) return alert("Informe o imposto devido no ano.");
    const limite = imposto * 0.06;
    const disponivel = Math.max(0, limite - ja);
    const naDeclaracao = Math.min(disponivel, imposto * 0.06);
    render("resultado", ["Você ainda pode destinar", disponivel], [
      ["Imposto devido no ano", imposto],
      ["Limite total (6%)", limite],
      ...(ja ? [["Doações já feitas", ja, "neg"]] : []),
      ["Até 31/12: fundos da criança, do idoso e cultura", brl(disponivel)],
      ["Na declaração: fundos da criança (até 3%)", brl(Math.min(imposto * 0.03, naDeclaracao))],
      ["Na declaração: fundos da pessoa idosa (até 3%)", brl(Math.min(imposto * 0.03, Math.max(0, naDeclaracao - imposto * 0.03)))],
      ["Custo extra para você", brl(0)]
    ], "O benefício vale só para quem faz a declaração no modelo completo. O limite de 6% é a soma de todas as doações incentivadas do ano.");
  },

  "seguro-desemprego"() {
    const sals = [num("sal1"), num("sal2"), num("sal3")].filter(v => v > 0);
    const meses = num("meses"), pedido = Number(val("pedido"));
    if (!sals.length || meses <= 0) return alert("Informe o último salário e os meses trabalhados.");
    const media = sals.reduce((a, b) => a + b, 0) / sals.length, S = TAB.seguro;
    let parcela = media <= S.faixa1 ? media * 0.8 : media <= S.faixa2 ? S.fixo2 + (media - S.faixa1) * 0.5 : S.teto;
    parcela = Math.round(Math.max(parcela, TAB.salarioMinimo) * 100 + 1e-6) / 100;
    const carencia = [12, 9, 6][pedido - 1];
    if (meses < carencia) {
      document.getElementById("resultado").innerHTML = `<div class="result-big"><div class="label">Sem direito ao seguro nesta solicitação</div><div class="value">${meses} meses</div></div><div class="note">Na ${pedido}ª solicitação são exigidos pelo menos ${carencia} meses trabalhados. Se continuar trabalhando, você passa a ter direito ao completar a carência.</div>`;
      return;
    }
    const n = meses >= 24 ? 5 : meses >= 12 ? 4 : 3;
    render("resultado", ["Valor de cada parcela", parcela], [
      ["Média dos últimos salários", media],
      ["Número de parcelas", String(n)],
      ["Total a receber", parcela * n, "total"]
    ], "Tabela do seguro-desemprego vigente desde 11/01/2026. O valor mínimo é o salário mínimo e o teto é de R$ 2.518,65.");
  },

  fgts() {
    const salario = num("salario"), meses = num("meses"), informado = num("saldo");
    if (salario <= 0 || meses <= 0) return alert("Informe o salário e o tempo de empresa.");
    const im = Math.pow(1.03, 1 / 12) - 1, dep = salario * 0.08;
    let saldo = 0;
    for (let m = 1; m <= meses; m++) {
      saldo = saldo * (1 + im) + dep;
      if (m % 12 === 0) saldo += dep + dep / 3; // 13º e 1/3 de férias
    }
    saldo = informado > 0 ? informado : saldo;
    const tab = [[500, 0.5, 0], [1000, 0.4, 50], [5000, 0.3, 150], [10000, 0.2, 650], [15000, 0.15, 1150], [20000, 0.1, 1900], [Infinity, 0.05, 2900]];
    const [, pct, adic] = tab.find(([lim]) => saldo <= lim);
    const aniversario = saldo * pct + adic;
    render("resultado", [informado > 0 ? "Saldo do FGTS" : "Saldo estimado do FGTS", saldo], [
      ["Depósito mensal (8%)", dep],
      ["Multa de 40% na demissão sem justa causa", saldo * 0.4],
      ["Total na demissão sem justa causa", saldo * 1.4, "total"],
      ["Saque-aniversário por ano", aniversario],
      ["Multa de 20% no acordo", saldo * 0.2]
    ], informado > 0 ? "A multa considera o saldo informado. Se você já fez saques, a multa real é maior, porque incide sobre todos os depósitos do contrato." : "Estimativa com depósitos de 8% sobre salário, 13º e 1/3 de férias e rendimento de 3% ao ano, sem TR nem distribuição de lucros.");
  },

  ipva() {
    const valor = num("valor"), aliq = num("aliquota") || Number(val("uf")), desc = num("desconto"), parcelas = Math.max(1, Math.round(num("parcelas")) || 1);
    if (valor <= 0) return alert("Informe o valor do veículo.");
    if (!aliq) return alert("Informe a alíquota do seu estado.");
    const ipva = valor * aliq / 100, avista = ipva * (1 - desc / 100);
    render("resultado", ["IPVA 2027 estimado", ipva], [
      ["Alíquota usada", String(aliq).replace(".", ",") + "%"],
      ...(desc ? [["À vista com " + String(desc).replace(".", ",") + "% de desconto", avista, "total"]] : []),
      ...(parcelas > 1 ? [[parcelas + " parcelas de", ipva / parcelas]] : [])
    ], "Estimativa pelo valor informado. O valor oficial usa o valor venal publicado pela Secretaria da Fazenda do seu estado.");
  },

  "salario-minimo-2027"() {
    const q = num("qtd") || 1, a = TAB.salarioMinimo * q, b = TAB.salarioMinimo2027 * q;
    render("resultado", ["Valor em 2027", b], [
      ["Valor em 2026", a],
      ["Aumento por mês", b - a, "total"],
      ["Aumento no ano (13 salários)", (b - a) * 13]
    ], "Valor de R$ 1.743 confirmado pelo governo em 18/12/2026. Falta a publicação do decreto.");
  },

  dividendos() {
    const div = num("div"), meses = Math.min(12, Math.max(1, Math.round(num("meses")) || 12)), outros = num("outros"), irpago = num("irpago");
    if (div <= 0) return alert("Informe o valor dos dividendos por mês.");
    const retMes = div > 50000 ? div * 0.1 : 0, retAno = retMes * meses;
    const renda = div * meses + outros;
    const aliq = renda >= 1200000 ? 0.10 : renda > 600000 ? (renda / 60000 - 10) / 100 : 0;
    const minimo = Math.max(0, renda * aliq - irpago);
    const saldo = minimo - retAno;
    render("resultado", ["Imposto mínimo do ano (além do IR já pago)", minimo], [
      ["Retenção na fonte por mês", retMes],
      ["Retenção no ano", retAno],
      ["Renda total no ano", renda],
      ["Alíquota mínima", (aliq * 100).toFixed(2).replace(".", ",") + "%"],
      ["Imposto mínimo devido (já descontado o IR pago)", minimo],
      [saldo >= 0 ? "A pagar na declaração de 2027" : "A compensar ou restituir na declaração", Math.abs(saldo), "total"]
    ], (renda <= 600000 ? "Com renda de até R$ 600 mil no ano não há imposto mínimo. " : "") + "Não considera o redutor para empresas que já pagam IRPJ e CSLL perto de 34%, nem dividendos de lucros até 2025 aprovados até 31/12/2025. Confirme com seu contador.");
  },

  "trabalho-voluntario"() {
    let horas = 0, mensal = 0;
    for (const n of [1, 2, 3]) { const h = num("h" + n), v = num("v" + n); if (h > 0 && v > 0) { horas += h; mensal += h * v; } }
    if (!mensal) return alert("Informe as horas e o valor da hora de pelo menos uma atividade.");
    const enc = num("encargos") / 100, meses = Math.min(12, Math.max(1, Math.round(num("meses")) || 12));
    const comEnc = mensal * (1 + enc), periodo = comEnc * meses;
    render("resultado", ["Valor do trabalho voluntário no período", periodo], [
      ["Horas voluntárias por mês", String(horas)],
      ["Valor por mês", mensal],
      ...(enc ? [["Encargos (" + String(num("encargos")).replace(".", ",") + "%)", comEnc - mensal]] : []),
      ["Meses", String(meses)],
      ["Débito: despesa com trabalho voluntário", periodo],
      ["Crédito: receita de trabalho voluntário", periodo, "total"]
    ], "Registre mês a mês, pelo regime de competência, com o controle de horas e o termo de adesão de cada voluntário.");
  },

  "juros-compostos"() {
    const inicial = num("inicial"), aporte = num("aporte"), taxa = num("taxa") / 100, periodo = num("periodo");
    const tipoTaxa = val("tipoTaxa"), tipoPeriodo = val("tipoPeriodo");
    const meses = Math.round(tipoPeriodo === "anos" ? periodo * 12 : periodo);
    if (meses <= 0 || (inicial <= 0 && aporte <= 0)) return alert("Informe o valor, o período e a taxa.");
    const im = tipoTaxa === "ano" ? Math.pow(1 + taxa, 1 / 12) - 1 : taxa;
    let saldo = inicial, investido = inicial;
    const anos = [];
    for (let m = 1; m <= meses; m++) {
      saldo = saldo * (1 + im) + aporte;
      investido += aporte;
      if (m % 12 === 0 || m === meses) anos.push([m, saldo, investido]);
    }
    const juros = saldo - investido;
    render("resultado", ["Valor final", saldo], [
      ["Total investido", investido],
      ["Total em juros", juros],
      ["Taxa mensal equivalente", (im * 100).toFixed(4).replace(".", ",") + "%"],
      ["Valor final", saldo, "total"]
    ]);
    let t = '<table class="year-table"><tr><th>Período</th><th>Investido</th><th>Juros</th><th>Saldo</th></tr>';
    for (const [m, s, i] of anos) t += `<tr><td>${m % 12 === 0 ? m / 12 + "º ano" : m + " meses"}</td><td>${brl(i)}</td><td>${brl(s - i)}</td><td>${brl(s)}</td></tr>`;
    document.getElementById("resultado").insertAdjacentHTML("beforeend", t + "</table>");
  }
};

/* ---------- Lista e cadastro de OSCs (doação do IR) ---------- */
function oscLista() {
  const box = document.getElementById("lista-oscs");
  if (!box || !IA_URL) return;
  fetch(IA_URL + "/osc/lista").then(r => r.json()).then(({ oscs }) => {
    box.replaceChildren();
    if (!oscs || !oscs.length) { const p = document.createElement("p"); p.className = "osc-vazio"; p.textContent = "A lista está começando. Seja a primeira OSC cadastrada."; box.append(p); return; }
    const ufs = [...new Set(oscs.map(o => o.uf))].sort();
    const filtro = document.createElement("select"); filtro.setAttribute("aria-label", "Filtrar por estado");
    filtro.append(new Option("Todos os estados", ""), ...ufs.map(u => new Option(u, u)));
    const grade = document.createElement("div"); grade.className = "osc-grade";
    const desenhar = () => {
      grade.replaceChildren();
      for (const o of oscs.filter(o => !filtro.value || o.uf === filtro.value)) {
        const c = document.createElement("div"); c.className = "osc-card";
        const h = document.createElement("h3"); h.textContent = o.nome;
        const m = document.createElement("p"); m.className = "osc-meta"; m.textContent = `${o.cidade}/${o.uf} · ${o.causa}`;
        const pj = document.createElement("p"); pj.textContent = `Projeto: ${o.projeto}${o.aprovacao ? " (" + o.aprovacao + ")" : ""} · Conselho: ${o.conselho}`;
        c.append(h, m, pj);
        if (o.descricao) { const d = document.createElement("p"); d.textContent = o.descricao; c.append(d); }
        if (/^https?:\/\//i.test(o.site)) { const a = document.createElement("a"); a.href = o.site; a.rel = "nofollow noopener"; a.target = "_blank"; a.textContent = "Conhecer a OSC →"; c.append(a); }
        grade.append(c);
      }
    };
    filtro.addEventListener("change", desenhar);
    if (ufs.length > 1) box.append(filtro);
    box.append(grade); desenhar();
  }).catch(() => { box.innerHTML = '<p class="osc-vazio">Não foi possível carregar a lista agora.</p>'; });
}

function oscCadastro() {
  const form = document.getElementById("form-osc");
  if (!form) return;
  form.addEventListener("submit", async e => {
    e.preventDefault();
    const out = document.getElementById("resultado"), btn = form.querySelector("button[type=submit]");
    const dados = Object.fromEntries(["cnpj", "nome", "cidade", "uf", "causa", "conselho", "projeto", "aprovacao", "site", "descricao", "responsavel", "email", "website"].map(k => [k, (document.getElementById(k) || {}).value || ""]));
    dados.aceite = checked("aceite");
    btn.disabled = true; btn.textContent = "Enviando...";
    let j = {};
    try { const r = await fetch(IA_URL + "/osc/cadastro", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(dados), signal: AbortSignal.timeout(20000) }); j = await r.json(); }
    catch (err) { j = { erro: "Não foi possível enviar agora. Tente de novo em instantes." }; }
    btn.disabled = false; btn.textContent = "Enviar cadastro";
    const div = document.createElement("div"); div.className = j.ok ? "result-big" : "note";
    if (j.ok) { div.innerHTML = '<div class="label">Cadastro recebido</div>'; const p = document.createElement("p"); p.style.color = "#cfe"; p.textContent = j.mensagem; div.append(p); form.reset(); }
    else div.textContent = j.erro || "Não foi possível enviar.";
    out.replaceChildren(div);
    if (window.innerWidth < 820) out.scrollIntoView({ behavior: "smooth", block: "start" });
  });
}

document.addEventListener("DOMContentLoaded", () => { oscLista(); oscCadastro(); });

document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("form[data-calc]");
  if (!form) return;
  form.addEventListener("submit", e => { e.preventDefault(); CALC[form.dataset.calc](); });
  // Preenche pelo link (ex.: ?bruto=3000) e já calcula
  const qs = new URLSearchParams(location.search);
  let preenchido = false;
  qs.forEach((v, k) => { const el = form.querySelector("#" + CSS.escape(k)); if (el && /^[\d.,]+$/.test(v)) { el.value = v; preenchido = true; } });
  if (preenchido) CALC[form.dataset.calc]();
  const motivo = document.getElementById("motivo");
  if (motivo) {
    const sync = () => {
      const aviso = document.getElementById("aviso");
      const pedido = motivo.value === "pedido";
      aviso.querySelectorAll("option").forEach(o => { o.hidden = o.dataset.pedido === "1" ? !pedido : (o.dataset.pedido === "0" ? pedido : false); });
      if (aviso.selectedOptions[0].hidden) aviso.value = pedido ? "cumprido" : "indenizado";
      aviso.disabled = motivo.value === "justa";
    };
    motivo.addEventListener("change", sync); sync();
  }
});
