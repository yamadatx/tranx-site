import json, os, sys, html
OUT = sys.argv[1]
SITE = "https://tranx.com.br"
# Páginas por valor (salário/férias/13º de R$ X): ficam fora do Google (noindex) e do sitemap
# enquanto o AdSense revisa o site, porque são quase iguais entre si. Mude para True depois
# da aprovação, quando cada página tiver texto próprio.
INDEXAR_VALORES = False
# Links das tabelas para as páginas por valor. Ficam desligados enquanto o AdSense revisa o site,
# porque a recusa de 21/12/2026 foi por "conteúdo de baixo valor" e essas 69 páginas são quase iguais.
# As tabelas continuam com os valores; só o link some. Ligue junto com INDEXAR_VALORES.
LINKAR_VALORES = False
BRAND = 'TRAN<span>X</span>'
# Versão dos arquivos CSS/JS: muda sozinha quando eles mudam, para o navegador não usar a cópia antiga.
import hashlib as _h, pathlib as _p
_RAIZ = _p.Path(__file__).resolve().parent.parent
VERSAO = _h.md5(b''.join((_RAIZ / f).read_bytes() for f in ('assets/style.css', 'assets/calc.js', 'assets/chat.js'))).hexdigest()[:8]

CALCS = [
  ("salario-liquido", "💰", "Salário líquido", "Descubra quanto cai na conta depois do INSS e do Imposto de Renda."),
  ("rescisao", "📄", "Rescisão trabalhista", "Simule as verbas de demissão sem justa causa, pedido de demissão ou acordo."),
  ("ferias", "🏖️", "Férias", "Calcule férias com 1/3 constitucional e a venda de 10 dias (abono)."),
  ("decimo-terceiro", "🎁", "13º salário", "Veja o valor da 1ª e da 2ª parcela do décimo terceiro."),
  ("clt-x-pj", "⚖️", "CLT x PJ", "Compare o que rende mais: carteira assinada ou contrato como PJ."),
  ("juros-compostos", "📈", "Juros compostos", "Simule seus investimentos com aportes mensais ao longo do tempo."),
  ("doacao-imposto-de-renda", "🤝", "Doação do Imposto de Renda", "Veja quanto do seu IR você pode destinar a projetos sociais sem pagar nada a mais."),
  ("hora-extra", "⏱️", "Hora extra e jornada 5x2", "Veja quanto vale sua hora na jornada de 42 ou 40 horas e calcule as horas extras."),
  ("cashback-cbs", "💸", "Cashback da CBS", "Estime quanto a sua família pode receber de volta a partir de 2027, pelo CadÚnico."),
  ("seguro-desemprego", "🛟", "Seguro-desemprego", "Descubra o valor da parcela e quantas parcelas você vai receber em 2026."),
  ("fgts", "🏦", "FGTS e saque-aniversário", "Estime seu saldo do FGTS, a multa de 40% e quanto sacar no aniversário."),
  ("ipva", "🚗", "IPVA 2027", "Calcule o IPVA do seu carro pelo valor da tabela Fipe, à vista ou parcelado."),
  ("salario-minimo-2027", "📅", "Salário mínimo 2027", "Veja o novo salário mínimo e o que muda no INSS, no MEI e nos benefícios."),
  ("dividendos", "💼", "Imposto sobre dividendos", "Calcule a retenção de 10% e o imposto mínimo sobre altas rendas da Lei 15.270."),
  ("trabalho-voluntario", "🙌", "Trabalho voluntário (OSC)", "Calcule o valor justo do trabalho voluntário para a contabilidade da sua OSC."),
]

GUIAS = [
  ("regularizacao", "🗂️", "Regularização da OSC", "Documentos, certidões e cadastros que toda organização precisa manter em dia."),
  ("mrosc", "🏛️", "Parcerias com o poder público (MROSC)", "Como funcionam os termos de fomento, de colaboração e o chamamento público."),
  ("captacao-de-recursos", "💡", "Captação de recursos", "Onde buscar dinheiro: editais, fundos, leis de incentivo, empresas e doadores."),
  ("prestacao-de-contas", "🧾", "Prestação de contas e transparência", "Como organizar documentos, conta bancária e relatórios sem sustos."),
  ("gestao-e-governanca", "📋", "Gestão e governança", "Planejamento, atas, conselho fiscal, voluntariado e LGPD na prática."),
  ("ferramentas-gratuitas", "🤖", "Ferramentas digitais gratuitas", "Programas para ONGs que dão Google Workspace, anúncios e design de graça."),
  ("plano-de-negocios", "🧭", "Plano de negócios simples", "8 perguntas para montar o plano da sua OSC em uma folha, com exemplo e orçamento fácil."),
]

SALARIOS = [1621, 1800, 2000, 2200, 2500, 2800, 3000, 3200, 3500, 3800, 4000, 4500, 5000, 5500, 6000, 6500, 7000, 7500, 8000, 9000, 10000, 12000, 15000]
import datetime as _dt
HOJE = _dt.date.today().isoformat()
def sal_slug(v): return f"/calculadoras/salario-liquido/{v}/"

def head(title, desc, path, extra="", noindex=False):
    url = SITE + path
    robots = '\n<meta name="robots" content="noindex, follow">' if noindex else ""
    partes = path.strip("/").split("/")
    previa = "osc" if partes[0] == "osc" else "tranx"
    if partes[0] == "calculadoras" and len(partes) > 1 and partes[1] in [c[0] for c in CALCS]:
        previa = partes[1]
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">{robots}
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="pt_BR">
<meta property="og:image" content="{SITE}/assets/og/{previa}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#080c10">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='8' fill='%23080c10'/><polygon points='18,5 31,30 5,30' stroke='%2300e6c8' stroke-width='2' fill='none'/><circle cx='18' cy='20' r='3' fill='%2300e6c8'/></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@600;700;800&family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={VERSAO}">
<!-- Google tag -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-DX09ZYWTSW"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-DX09ZYWTSW');
</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1570047306225957" crossorigin="anonymous"></script>
{extra}
</head>
<body>
<header class="site"><div class="container">
<a class="logo" href="/" aria-label="Tranx, página inicial"><svg viewBox="0 0 36 36" fill="none" aria-hidden="true"><polygon points="18,2 34,32 2,32" stroke="#00e6c8" stroke-width="1.5" fill="none"/><polygon points="18,10 28,28 8,28" fill="#00e6c8" opacity="0.15"/><line x1="18" y1="2" x2="18" y2="32" stroke="#00e6c8" stroke-width="1" opacity="0.5"/><circle cx="18" cy="18" r="3" fill="#00e6c8"/></svg><span class="brand">{BRAND}</span></a>
<nav class="main">
<a href="/calculadoras/">Calculadoras</a>
<a href="/calculadoras/salario-liquido/">Salário líquido</a>
<a href="/calculadoras/rescisao/">Rescisão</a>
<a href="/calculadoras/clt-x-pj/">CLT x PJ</a>
<a href="/osc/">Tranx Social</a>
<a href="/sobre/">Contato</a>
</nav>
</div></header>
"""

FOOT = """<footer class="site"><div class="container">
<div>© 2026 Tranx · Tecnologia, IA e impacto social.</div>
<div><a href="/calculadoras/">Calculadoras</a><a href="/osc/">Tranx Social</a><a href="/sobre/">Sobre e contato</a><a href="/privacidade/">Privacidade</a><a href="/termos/">Termos de uso</a></div>
</div></footer>
<script src="/assets/calc.js?v={VERSAO}"></script>
<script src="/assets/chat.js?v={VERSAO}" defer></script>
</body>
</html>
""".replace("{VERSAO}", VERSAO)

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"

def write(path, content):
    full = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith(".html") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(content)

def related(slug):
    cards = "".join(f'<a class="card" href="/calculadoras/{s}/"><div class="icon">{i}</div><h3>{n}</h3><p>{d}</p></a>' for s, i, n, d in CALCS if s != slug)
    return f'<section class="related"><h2>Outras calculadoras</h2><div class="grid" style="padding:0">{cards}</div></section>'

import math as _m
_INSS = [(1621.00, 0.075), (2902.84, 0.09), (4354.27, 0.12), (8475.55, 0.14)]
_IRRF = [(2428.80, 0, 0), (2826.65, 0.075, 182.16), (3751.05, 0.15, 394.16), (4664.68, 0.225, 675.49), (float("inf"), 0.275, 908.73)]
def _r2(v): return _m.floor(v * 100 + 0.5) / 100
def _inss(b):
    t, ant = 0.0, 0.0
    for lim, a in _INSS:
        if b <= ant: break
        t += (min(b, lim) - ant) * a; ant = lim
    return _r2(t)
def _irrf(b, inss, dep=0):
    legais = inss + dep * 189.59
    ded = max(legais, 607.20)
    base = max(0.0, b - ded)
    imp = 0.0
    for lim, a, d in _IRRF:
        if base <= lim: imp = base * a - d; break
    imp = max(0.0, imp)
    if b <= 5000: red = min(312.89, imp)
    elif b <= 7350: red = min(max(0.0, 978.62 - 0.133145 * b), imp)
    else: red = 0.0
    return _r2(max(0.0, imp - red)), _r2(base), ded > legais
def _brl(v):
    s = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return "R$ " + s
def _brl0(v):
    return "R$ " + f"{v:,.0f}".replace(",", ".") if v == int(v) else _brl(v)

def _ferias_val(b):
    trib = b + b / 3; inss = _inss(trib); ir = _irrf(trib, inss)[0]
    f20 = b / 30 * 20 * 4 / 3; inss20 = _inss(f20); ir20 = _irrf(f20, inss20)[0]
    return trib, trib - inss - ir, f20 + b / 3 * 4 / 3 - inss20 - ir20
def _decimo_val(b):
    inss = _inss(b); ir = _irrf(b, inss)[0]
    return b / 2, b / 2 - inss - ir, b - inss - ir
_SAQUE = [(500, 0.5, 0), (1000, 0.4, 50), (5000, 0.3, 150), (10000, 0.2, 650), (15000, 0.15, 1150), (20000, 0.1, 1900), (float("inf"), 0.05, 2900)]
def _saque_aniv(s):
    for lim, pct, adic in _SAQUE:
        if s <= lim: return s * pct + adic

def _tabela_valores(slug):
    """Tabela com os valores mais buscados, na própria página da calculadora (que é indexada)."""
    def lk(x): return f'<a href="/calculadoras/{slug}/{x}/">{_brl0(float(x))}</a>' if LINKAR_VALORES else _brl0(float(x))
    clique = (lambda t: " " + t) if LINKAR_VALORES else (lambda t: " Use a calculadora acima para o seu caso.")
    if slug == "salario-liquido":
        tit = "Tabela de salário líquido 2026 por valor"
        cab = ["Salário bruto", "INSS", "Imposto de Renda", "Salário líquido"]
        rows = []
        for x in SALARIOS:
            b = float(x); i = _inss(b); r = _irrf(b, i)[0]
            rows.append([lk(x), _brl(i), _brl(r), f"<b>{_brl(b - i - r)}</b>"])
        nota = "Sem dependentes e sem outros descontos." + clique("Clique no salário para ver o cálculo com dependentes.")
    elif slug == "ferias":
        tit = "Tabela de férias 2026 por salário"
        cab = ["Salário", "Férias + 1/3 (bruto)", "Líquido (30 dias)", "Líquido vendendo 10 dias"]
        rows = []
        for x in SALARIOS:
            br, lq, lq20 = _ferias_val(float(x))
            rows.append([lk(x), _brl(br), f"<b>{_brl(lq)}</b>", _brl(lq20)])
        nota = "Sem dependentes e sem médias de horas extras." + clique("Clique no salário para ver o cálculo passo a passo.")
    elif slug == "decimo-terceiro":
        tit = "Tabela do 13º salário 2026 por valor"
        cab = ["Salário", "1ª parcela", "2ª parcela", "13º líquido total"]
        rows = []
        for x in SALARIOS:
            p1, p2, lq = _decimo_val(float(x))
            rows.append([lk(x), _brl(p1), _brl(p2), f"<b>{_brl(lq)}</b>"])
        nota = "Para quem trabalhou os 12 meses, sem dependentes." + clique("Clique no salário para ver o valor proporcional e com dependentes.")
    elif slug == "fgts":
        tit = "Tabela do saque-aniversário do FGTS por saldo"
        cab = ["Saldo no FGTS", "Alíquota", "Parcela adicional", "Valor do saque"]
        rows = []
        for x in (300, 500, 800, 1000, 1500, 2000, 2500, 3000, 4000, 5000, 6000, 8000, 10000, 12000, 15000, 20000, 30000, 50000):
            for lim, pct, adic in _SAQUE:
                if x <= lim: break
            rows.append([_brl0(float(x)), f"{int(pct * 100)}%", _brl(adic), f"<b>{_brl(_saque_aniv(x))}</b>"])
        nota = "O saque-aniversário é a soma da alíquota sobre o saldo com a parcela adicional da faixa. Quem adere perde o direito de sacar o saldo ao ser demitido (a multa de 40% continua)."
    else:
        return ""
    th = "".join(f"<th>{c}</th>" for c in cab)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<section class="related"><h2>{tit}</h2><div class="panel" style="overflow-x:auto"><table class="breakdown"><tr>{th}</tr>{tr}</table><p style="margin-top:12px;color:var(--muted);font-size:14px">{nota}</p></div></section>'

def guias_osc(lista):
    """Bloco "Guias para OSCs" nas calculadoras ligadas ao terceiro setor."""
    if not lista: return ""
    cards = "".join(f'<a class="card" href="/osc/guias/{s}/"><div class="icon">{i}</div><h3>{n}</h3><p>{d}</p></a>' for s, i, n, d in GUIAS if s in lista)
    return f'<section class="related"><h2>Guias para OSCs</h2><div class="grid" style="padding:0">{cards}</div></section>'

# ---------------- Fontes oficiais e data da conferência ----------------
# CONFERIDO é a data da última revisão das regras e dos valores. Só mude depois de revisar de novo.
CONFERIDO = "22/12/2026"
CONFERIDO_PAGINA = {"salario-minimo-2027": "24/12/2026"}  # páginas revisadas depois da data geral
_PL = "https://www.planalto.gov.br/ccivil_03/"
_CLT = ("CLT (Decreto-Lei 5.452/1943)", _PL + "decreto-lei/del5452compilado.htm")
_F_INSS = ("INSS: tabela de contribuição mensal de 2026", "https://www.gov.br/inss/pt-br/direitos-e-deveres/inscricao-e-contribuicao/tabela-de-contribuicao-mensal")
_F_IR = ("Receita Federal: tabelas do Imposto de Renda de 2026", "https://www.gov.br/receitafederal/pt-br/assuntos/meu-imposto-de-renda/tabelas/2026")
_L15270 = ("Lei 15.270/2025 (isenção até R$ 5 mil e imposto mínimo)", _PL + "_ato2023-2026/2025/lei/l15270.htm")
_L8036 = ("Lei 8.036/1990 (FGTS)", _PL + "leis/L8036compilada.htm")
_L7998 = ("Lei 7.998/1990 (seguro-desemprego)", _PL + "leis/L7998compilado.htm")
_MINIMO = ("Decreto 13.219/2026 (salário mínimo de 2027)", _PL + "_ato2023-2026/2026/decreto/d13219.htm")
FONTES = {
  "salario-liquido": [_F_INSS, _F_IR, _L15270],
  "rescisao": [_CLT, ("Lei 12.506/2011 (aviso prévio proporcional)", _PL + "_ato2011-2014/2011/lei/l12506.htm"), _L8036, _F_INSS, _F_IR],
  "ferias": [_CLT, _F_INSS, _F_IR],
  "decimo-terceiro": [("Lei 4.090/1962 (criação do 13º)", _PL + "leis/l4090.htm"), ("Lei 4.749/1965 (prazos das parcelas)", _PL + "leis/l4749.htm"), _F_INSS, _F_IR],
  "clt-x-pj": [("Lei Complementar 123/2006 (Simples Nacional)", _PL + "leis/lcp/lcp123.htm"), ("Lei Complementar 238/2026 (limite do MEI)", _PL + "leis/lcp/lcp238.htm"), _F_INSS, _F_IR],
  "juros-compostos": [("Lei 11.033/2004 (IR sobre aplicações)", _PL + "_ato2004-2006/2004/lei/l11033compilado.htm"), ("Lei 15.588/2026 (LCI e LCA a partir de 2027)", _PL + "_ato2023-2026/2026/lei/l15588.htm")],
  "doacao-imposto-de-renda": [("Ministério dos Direitos Humanos: como destinar até 6% do IR", "https://www.gov.br/mdh/pt-br/assuntos/noticias/2025/abril/contribuinte-pode-reverter-ate-6-do-ir-para-fundos-dos-direitos-das-pessoas-idosas-e-da-crianca-e-do-adolescente-saiba-como-fazer")],
  "hora-extra": [("Emenda Constitucional 141", _PL + "constituicao/emendas/emc/emc141.htm"), _CLT],
  "cashback-cbs": [("Lei Complementar 214/2025", _PL + "leis/lcp/lcp214.htm"), ("Decreto 12.955/2026", _PL + "_ato2023-2026/2026/decreto/d12955.htm"), _MINIMO],
  "seguro-desemprego": [("Ministério do Trabalho: tabela do seguro-desemprego de 2026", "https://www.gov.br/trabalho-e-emprego/pt-br/noticias-e-conteudo/2026/janeiro/mte-reajusta-valores-do-beneficio-seguro-desemprego"), _L7998],
  "fgts": [_L8036],
  "ipva": [("São Paulo: Secretaria da Fazenda", "https://www.sfp.sp.gov.br/sefaz/noticias/tabela_de_valores_dos_veiculos_para_calculo_do_ipva_2027"), ("Minas Gerais: Secretaria de Fazenda", "https://www.fazenda.mg.gov.br/noticias/2026/2026.12.15_IPVA_2027/"), ("Rio de Janeiro: Secretaria de Fazenda", "https://portal.fazenda.rj.gov.br/noticias/governo-do-estado-publica-calendario-de-pagamento-do-ipva-2027/"), ("Rio Grande do Sul: Secretaria da Fazenda", "https://fazenda.rs.gov.br/ipva-2027-pagamento-inicia-nesta-quarta-feira-16-12-com-estreia-do-pix-automatico-e-descontos-de-ate-26-21"), ("Paraná: Secretaria da Fazenda", "https://www.fazenda.pr.gov.br/Noticia/Estado-divulga-calendario-de-vencimentos-do-IPVA-2027-confira-datas"), ("Espírito Santo: Secretaria da Fazenda", "https://sefaz.es.gov.br/ipva-2027-pagamento-comeca-em-abril-com-desconto-de-15-a-vista-e-parcelamento-em-ate-seis-vezes"), ("Santa Catarina: Secretaria da Fazenda", "https://www.sef.sc.gov.br/")],
  "salario-minimo-2027": [_MINIMO, _F_INSS],
  "dividendos": [_L15270],
  "trabalho-voluntario": [("Conselho Federal de Contabilidade: ITG 2002 (R1)", "https://www1.cfc.org.br/sisweb/SRE/docs/ITG2002(R1).pdf"), ("Lei 9.608/1998 (serviço voluntário)", _PL + "leis/l9608.htm")],
}
def fontes_html(slug):
    itens = "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{html.escape(n)}</a></li>' for n, u in FONTES[slug])
    return f'<h2>Fontes oficiais</h2>\n<ul>{itens}</ul>\n<p><small>Página revisada em {CONFERIDO_PAGINA.get(slug, CONFERIDO)}. Achou algo desatualizado? <a href="/sobre/">Avise a Tranx</a>.</small></p>'

def calc_page(slug, title, h1, desc, intro, form, article, faq, guias=None):
    path = f"/calculadoras/{slug}/"
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    app_ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": h1, "url": SITE + path,
              "applicationCategory": "FinanceApplication", "operatingSystem": "Todos", "inLanguage": "pt-BR",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"}}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Tranx", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Calculadoras", "item": SITE + "/calculadoras/"},
        {"@type": "ListItem", "position": 3, "name": h1, "item": SITE + path}]}
    faq_html = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)
    por_valor = _tabela_valores(slug)
    body = f"""<main class="container">
<div class="breadcrumb"><a href="/">Tranx</a> › <a href="/calculadoras/">Calculadoras</a> › {h1}</div>
<section class="hero" style="padding-top:20px"><h1>{h1}</h1><p>{intro}</p></section>
<div class="calc">
<form class="panel" data-calc="{slug if slug != 'clt-x-pj' else 'clt-pj'}">
<h2>Preencha os dados</h2>
{form}
<button class="primary" type="submit">Calcular</button>
</form>
<div class="panel" id="resultado"><div class="empty">Preencha os campos e clique em <b>Calcular</b> para ver o resultado detalhado.</div></div>
</div>
<div class="ad-slot"><!-- ANÚNCIO: bloco AdSense --></div>
<article class="content">
{article}
<h2>Perguntas frequentes</h2>
{faq_html}
{fontes_html(slug)}
</article>
{por_valor}
{guias_osc(guias)}{related(slug)}
</main>
"""
    write(path, head(title, desc, path, ld(app_ld) + "\n" + ld(faq_ld) + "\n" + ld(crumbs)) + body + FOOT)

def f(id, label, ph="", hint="", typ="text", extra=""):
    mode = 'inputmode="decimal"' if typ == "text" else ""
    h = f"<small>{hint}</small>" if hint else ""
    return f'<div class="field"><label for="{id}">{label}</label><input id="{id}" type="{typ}" {mode} placeholder="{ph}" {extra}>{h}</div>'

def sel(id, label, opts, hint=""):
    o = "".join(f'<option value="{v}"{a}>{t}</option>' for v, t, a in opts)
    h = f"<small>{hint}</small>" if hint else ""
    return f'<div class="field"><label for="{id}">{label}</label><select id="{id}">{o}</select>{h}</div>'

DEP = f("dependentes", "Número de dependentes", "0", "Para o Imposto de Renda (filhos, cônjuge etc.)", "number", 'min="0" step="1" value="0"')

TABELAS = """<h2>Tabelas usadas no cálculo (2026)</h2>
<h3>INSS 2026 (empregado CLT)</h3>
<table><tr><th>Salário de contribuição</th><th>Alíquota</th></tr>
<tr><td>Até R$ 1.621,00</td><td>7,5%</td></tr>
<tr><td>De R$ 1.621,01 a R$ 2.902,84</td><td>9%</td></tr>
<tr><td>De R$ 2.902,85 a R$ 4.354,27</td><td>12%</td></tr>
<tr><td>De R$ 4.354,28 a R$ 8.475,55</td><td>14%</td></tr></table>
<p>O cálculo é progressivo: cada alíquota incide só sobre a parte do salário dentro da faixa. O desconto máximo é de R$ 988,09.</p>
<h3>Imposto de Renda 2026</h3>
<table><tr><th>Base de cálculo</th><th>Alíquota</th><th>Parcela a deduzir</th></tr>
<tr><td>Até R$ 2.428,80</td><td>Isento</td><td>–</td></tr>
<tr><td>De R$ 2.428,81 a R$ 2.826,65</td><td>7,5%</td><td>R$ 182,16</td></tr>
<tr><td>De R$ 2.826,66 a R$ 3.751,05</td><td>15%</td><td>R$ 394,16</td></tr>
<tr><td>De R$ 3.751,06 a R$ 4.664,68</td><td>22,5%</td><td>R$ 675,49</td></tr>
<tr><td>Acima de R$ 4.664,68</td><td>27,5%</td><td>R$ 908,73</td></tr></table>
<p>Desde janeiro de 2026, a Lei 15.270/2025 zera o imposto de quem recebe até R$ 5.000 por mês e reduz o imposto de quem recebe até R$ 7.350. A redução é de R$ 978,62 menos 13,3145% do rendimento bruto nessa faixa. Dedução por dependente: R$ 189,59. Desconto simplificado: R$ 607,20 (usamos o que for mais vantajoso para você).</p>"""

# ---------------- Salário líquido ----------------
calc_page("salario-liquido",
  "Calculadora de Salário Líquido 2026 – com nova isenção do IR",
  "Calculadora de salário líquido 2026",
  "Calcule seu salário líquido em 2026 com os descontos de INSS e Imposto de Renda, já com a isenção para quem ganha até R$ 5 mil. Grátis e atualizada.",
  "Informe seu salário bruto e veja quanto sobra depois do INSS e do Imposto de Renda, já com a nova isenção de 2026 para quem ganha até R$ 5 mil.",
  f("bruto", "Salário bruto (R$)", "Ex.: 4.500,00") + DEP +
  f("pensao", "Pensão alimentícia (R$)", "0,00", "Opcional. É deduzida do IR.") +
  f("outros", "Outros descontos (R$)", "0,00", "Opcional: vale-transporte, plano de saúde etc."),
  """<h2>Como calcular o salário líquido</h2>
<p>O salário líquido é o valor que cai na sua conta depois dos descontos obrigatórios. Para quem trabalha com carteira assinada, os dois principais são a contribuição ao INSS e o Imposto de Renda Retido na Fonte (IRRF).</p>
<ol><li><b>Desconte o INSS</b> aplicando a tabela progressiva sobre o salário bruto.</li>
<li><b>Calcule a base do IR</b>: salário bruto menos o INSS e R$ 189,59 por dependente. Se o desconto simplificado de R$ 607,20 for maior, ele é usado no lugar.</li>
<li><b>Aplique a tabela do IR</b> e subtraia a redução da Lei 15.270/2025.</li>
<li><b>Subtraia os outros descontos</b>, como vale-transporte (até 6% do salário) e plano de saúde.</li></ol>
<h3>Exemplo</h3>
<p>Com salário bruto de R$ 5.000 e nenhum dependente, o INSS é de R$ 501,51. O Imposto de Renda calculado pela tabela seria de cerca de R$ 312, mas a redução de 2026 zera esse valor. O líquido fica em R$ 4.498,49.</p>
""" + TABELAS,
  [("Quem ganha até R$ 5 mil paga Imposto de Renda em 2026?", "Não. Desde janeiro de 2026, quem recebe até R$ 5.000 por mês em rendimentos tributáveis tem o imposto zerado pela redução criada na Lei 15.270/2025. Entre R$ 5.000 e R$ 7.350 o imposto é reduzido parcialmente."),
   ("O vale-transporte é descontado do salário?", "Sim, a empresa pode descontar até 6% do salário básico para custear o vale-transporte. Informe esse valor no campo Outros descontos."),
   ("Qual o desconto máximo de INSS em 2026?", "O teto de contribuição é R$ 8.475,55. Quem ganha esse valor ou mais desconta no máximo R$ 988,09 por mês."),
   ("A calculadora serve para servidor público ou PJ?", "Não. Ela segue as regras do trabalhador CLT, que contribui para o INSS. Servidores com regime próprio e PJ têm regras diferentes. Para PJ, use a calculadora CLT x PJ.")])

# ---------------- Hora extra e jornada 5x2 ----------------
EC141 = "https://www.planalto.gov.br/ccivil_03/constituicao/emendas/emc/emc141.htm"
calc_page("hora-extra",
  "Calculadora de Hora Extra 2026 – com a jornada 5x2 de 42 horas",
  "Calculadora de hora extra e jornada 5x2",
  "Fim da escala 6x1: veja quanto vale sua hora na jornada de 42 ou 40 horas semanais e calcule horas extras de 50% e 100%, com descanso semanal.",
  "Informe seu salário e a jornada semanal para saber quanto vale sua hora e quanto receber pelas horas extras, já considerando a Emenda Constitucional 141.",
  f("salario", "Salário bruto mensal (R$)", "Ex.: 3.200,00") +
  sel("jornada", "Jornada semanal", [("42", "42 horas (a partir de dezembro de 2026)", " selected"), ("40", "40 horas", ""), ("44", "44 horas (regra anterior)", ""), ("36", "36 horas", "")]) +
  '<div class="row2">' + f("he50", "Horas extras no mês (dias comuns)", "0") + f("adicional", "Adicional (%)", "50", "Mínimo de 50%; a convenção pode prever mais", "number", 'min="50" step="1" value="50"') + "</div>" +
  f("he100", "Horas extras em domingos e feriados (100%)", "0", "Quando não houver folga compensatória") +
  '<div class="row2">' + f("uteis", "Dias úteis no mês", "Ex.: 22", "Opcional. Não conte os dois dias de folga da semana", "number", 'min="0" max="31" step="1"') + f("descansos", "Folgas e feriados no mês", "Ex.: 8", "Opcional", "number", 'min="0" max="15" step="1"') + "</div>",
  f"""<h2>O que muda com o fim da escala 6x1</h2>
<p>A <a href="{EC141}" rel="noopener" target="_blank">Emenda Constitucional 141</a>, publicada em 16 de outubro de 2026, prevê dois dias de descanso semanal remunerado e reduz a jornada máxima, sem redução de salário (veja também a <a href="https://www12.senado.leg.br/noticias/materias/2026/10/16/congresso-promulga-o-fim-da-escala-6x1-e-aposentadoria-de-agentes-de-saude" rel="noopener" target="_blank">notícia do Senado sobre a promulgação</a>).</p>
<table><tr><th>Quando</th><th>Jornada máxima</th><th>Descanso</th></tr>
<tr><td>Antes da emenda</td><td>44 horas</td><td>1 dia por semana</td></tr>
<tr><td>2 meses após a publicação (meados de dezembro de 2026)</td><td>42 horas</td><td>2 dias por semana</td></tr>
<tr><td>1 ano depois (meados de dezembro de 2027)</td><td>40 horas</td><td>2 dias por semana</td></tr></table>
<p>O limite de 8 horas por dia continua. Até a chegada das 40 horas, convenção ou acordo coletivo pode ampliar a jornada diária para distribuir as 42 horas em cinco dias (8 horas e 24 minutos, se divididas por igual).</p>
<h3>Exceções</h3>
<ul><li>Convenção ou acordo coletivo pode criar um regime de compensação, desde que haja em média 2 dias de descanso por semana dentro do mês e pelo menos 1 em cada semana.</li>
<li>Quem tem diploma superior e recebe pelo menos duas vezes e meia o teto do INSS fica fora das regras de duração e controle da jornada, salvo acordo ou decisão do empregador. Isso não vale para empregados públicos.</li>
<li>Contratos com a administração pública que envolvem mão de obra têm prazo e regras próprios de adaptação.</li></ul>
<h2>Como calculamos a hora e a hora extra</h2>
<p>O salário por hora é o salário mensal dividido pelo divisor da jornada. Pela regra usual (artigo 64 da CLT), o divisor é a jornada semanal dividida por 6 e multiplicada por 30: <b>220</b> para 44 horas, <b>210</b> para 42 e <b>200</b> para 40. Como o salário não pode ser reduzido, a hora passa a valer mais. Sua convenção coletiva pode fixar outro divisor, e a aplicação à jornada de 42 horas é nova: confira com o sindicato ou o RH.</p>
<p>A hora extra vale a hora normal mais o adicional de no mínimo 50%. O trabalho em domingo ou feriado sem folga compensatória é pago em dobro. Para horas extras habituais, o reflexo no descanso semanal remunerado é o total de extras dividido pelos dias úteis e multiplicado pelas folgas semanais e feriados do mês. Como a emenda passou a prever dois dias de descanso remunerado, consideramos os dois como descanso; a contagem pode mudar conforme a convenção coletiva ou a regulamentação.</p>
<h3>Exemplo</h3>
<p>Com salário de R$ 2.200 e jornada de 42 horas, a hora vale R$ 10,48. Dez horas extras a 50% somam R$ 157,14.</p>""",
  [("A escala 6x1 acabou?", "A regra geral passou a prever dois dias de descanso por semana a partir de meados de dezembro de 2026. Convenção ou acordo coletivo ainda pode criar um regime de compensação, com média de 2 descansos por semana no mês e pelo menos 1 em cada semana."),
   ("O salário diminui com a jornada menor?", "Não. A Emenda Constitucional 141 proíbe a redução salarial, inclusive dos pisos."),
   ("Quando a jornada cai para 40 horas?", "Um ano depois do início das 42 horas, ou seja, em meados de dezembro de 2027."),
   ("O resultado já tem os descontos?", "Não. Os valores são brutos, antes de INSS e Imposto de Renda, e não incluem adicional noturno nem outras verbas.")])

# ---------------- Cashback da CBS ----------------
LC214 = "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm"
D12955 = "https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2026/decreto/d12955.htm"
CBS_SENADO = "https://www12.senado.leg.br/noticias/materias/2026/12/09/senado-fixa-em-10-5-a-aliquota-de-referencia-da-cbs-novo-tributo-para-2027"
calc_page("cashback-cbs",
  "Calculadora do Cashback da CBS 2027 – quanto sua família recebe de volta",
  "Calculadora do cashback da CBS",
  "Cashback da reforma tributária: veja quem do CadÚnico tem direito e estime quanto volta da CBS em luz, água, gás, telefone e compras a partir de 2027.",
  "Informe a renda, o número de pessoas e os gastos do mês para saber se a sua família se enquadra e quanto pode receber de volta da CBS a partir de 2027.",
  '<div class="row2">' + f("renda", "Renda da família por mês (R$)", "Ex.: 1.600,00", "Some a renda de todos e os benefícios, como o Bolsa Família") + f("pessoas", "Pessoas na família", "Ex.: 3", "", "number", 'min="1" step="1"') + "</div>" +
  '<div class="row2">' + f("energia", "Conta de luz (R$/mês)", "Ex.: 120,00") + f("agua", "Água e esgoto (R$/mês)", "Ex.: 70,00") + "</div>" +
  '<div class="row2">' + f("gas", "Gás: botijão de até 13 kg ou encanado (R$/mês)", "Ex.: 110,00") + f("telecom", "Telefone e internet (R$/mês)", "Ex.: 100,00") + "</div>" +
  f("compras", "Outras compras com CPF na nota (R$/mês)", "Ex.: 500,00", "Não inclua a cesta básica (CBS zero), bebidas alcoólicas nem cigarros") +
  f("aliquota", "Alíquota da CBS (%)", "10,4", "Estimativa padrão para 2027. Alguns produtos pagam menos", "text", 'value="10,4"'),
  f"""<h2>Quem tem direito ao cashback da CBS</h2>
<p>Pela <a href="{LC214}" rel="noopener" target="_blank">Lei Complementar 214/2025</a>, recebe a família de baixa renda que cumpra todos estes requisitos:</p>
<ul><li>estar no Cadastro Único (CadÚnico);</li>
<li>ter renda mensal por pessoa de até meio salário mínimo;</li>
<li>o responsável pela família morar no Brasil e estar com o CPF regular.</li></ul>
<p>A inclusão é automática, a partir dos dados do CadÚnico. Vale manter o cadastro atualizado e pedir a nota fiscal com o CPF de quem é da família.</p>
<h2>Quanto volta</h2>
<table><tr><th>Gasto</th><th>Devolução da CBS</th><th>Como recebe</th></tr>
<tr><td>Luz, água, esgoto, gás encanado, telefone e internet</td><td>100%</td><td>Desconto na própria conta</td></tr>
<tr><td>Botijão de gás de até 13 kg</td><td>100%</td><td>Depósito ao responsável pela família</td></tr>
<tr><td>Demais compras para a casa</td><td>20%</td><td>Depósito ao responsável pela família</td></tr></table>
<p>Vale para o que for consumido a partir de janeiro de 2027. Produtos sujeitos ao Imposto Seletivo ficam de fora. O desconto nas contas vale para uma conta de cada serviço na casa da família (no celular há exceção). Os detalhes estão no <a href="{D12955}" rel="noopener" target="_blank">Decreto 12.955/2026</a>, e a Receita Federal ainda pode definir limites de acordo com a renda.</p>
<h2>Como fazemos a estimativa</h2>
<p>A CBS já vem dentro do preço. Calculamos a parte dela como <b>valor × alíquota ÷ (100% + alíquota)</b> e aplicamos o percentual de devolução. O Senado fixou em 10,5% a <a href="{CBS_SENADO}" rel="noopener" target="_blank">alíquota de referência de 2027</a>; com a redução de 0,1 ponto prevista para o período, usamos 10,4%.</p>
<p>O resultado é um <b>teto aproximado</b>: ICMS e ISS que estão no preço não entram na base da CBS, e produtos com alíquota reduzida devolvem menos. O valor real aparece no extrato da devolução.</p>
<h3>Exemplo</h3>
<p>Uma família de 3 pessoas com renda de R$ 1.600 gasta por mês R$ 120 de luz, R$ 70 de água, R$ 110 de gás, R$ 100 de telefone e R$ 500 em outras compras. A devolução estimada é de até R$ 47,09 por mês.</p>""",
  [("Preciso fazer algum cadastro para o cashback?", "Não há inscrição separada: quem está no CadÚnico e cumpre os requisitos é incluído automaticamente, e pode pedir para sair."),
   ("Quando começa o cashback?", "A devolução da CBS vale para o consumo a partir de janeiro de 2027. A parte do IBS começa em 2029."),
   ("Quando o dinheiro cai na conta?", "O decreto prevê pagamento até o dia 25 do mês seguinte ao período de apuração, que pode ser mensal ou trimestral. Nas contas de luz, água, gás encanado e telefone, o valor vem como desconto."),
   ("Quem está no Simples ou é MEI também recebe?", "O direito depende da renda familiar e do CadÚnico, não do trabalho. Compras usadas em um negócio não contam.")])

# ---------------- Rescisão ----------------
calc_page("rescisao",
  "Calculadora de Rescisão Trabalhista 2026 – Simule sua demissão",
  "Calculadora de rescisão trabalhista",
  "Simule sua rescisão trabalhista em 2026: saldo de salário, aviso prévio, 13º, férias, multa de 40% do FGTS e descontos. Para demissão sem justa causa, pedido de demissão e acordo.",
  "Simule quanto você vai receber ao sair da empresa: saldo de salário, aviso prévio, 13º e férias proporcionais, multa do FGTS e descontos.",
  f("salario", "Último salário bruto (R$)", "Ex.: 3.200,00") +
  '<div class="row2">' + f("admissao", "Data de admissão", "", "", "date") + f("saida", "Data de saída", "", "Último dia trabalhado", "date") + "</div>" +
  sel("motivo", "Motivo da saída", [("sem_justa", "Demissão sem justa causa", " selected"), ("pedido", "Pedido de demissão", ""), ("acordo", "Acordo entre as partes (Art. 484-A)", ""), ("justa", "Demissão por justa causa", "")]) +
  sel("aviso", "Aviso prévio", [("indenizado", "Indenizado (não trabalhado)", ' data-pedido="0"'), ("trabalhado", "Trabalhado", ""), ("cumprido", "Cumprido", ' data-pedido="1"'), ("nao_cumprido", "Não cumprido (empresa desconta)", ' data-pedido="1"')]) +
  sel("vencidas", "Férias vencidas não tiradas", [("0", "Nenhuma", " selected"), ("1", "1 período", ""), ("2", "2 períodos", "")]) +
  f("fgts", "Saldo do FGTS (R$)", "Opcional", "Veja no app FGTS. Se deixar em branco, estimamos 8% ao mês.") + DEP,
  """<h2>O que entra na rescisão</h2>
<table><tr><th>Verba</th><th>Sem justa causa</th><th>Pedido de demissão</th><th>Acordo</th><th>Justa causa</th></tr>
<tr><td>Saldo de salário</td><td>Sim</td><td>Sim</td><td>Sim</td><td>Sim</td></tr>
<tr><td>Aviso prévio indenizado</td><td>Sim</td><td>Não</td><td>Metade</td><td>Não</td></tr>
<tr><td>13º proporcional</td><td>Sim</td><td>Sim</td><td>Sim</td><td>Não</td></tr>
<tr><td>Férias proporcionais + 1/3</td><td>Sim</td><td>Sim</td><td>Sim</td><td>Não</td></tr>
<tr><td>Férias vencidas + 1/3</td><td>Sim</td><td>Sim</td><td>Sim</td><td>Sim</td></tr>
<tr><td>Multa do FGTS</td><td>40%</td><td>Não</td><td>20%</td><td>Não</td></tr>
<tr><td>Saque do FGTS</td><td>100%</td><td>Não</td><td>80%</td><td>Não</td></tr>
<tr><td>Seguro-desemprego</td><td>Sim</td><td>Não</td><td>Não</td><td>Não</td></tr></table>
<h3>Aviso prévio proporcional</h3>
<p>O aviso prévio é de 30 dias, mais 3 dias por ano completo de empresa, até o limite de 90 dias (Lei 12.506/2011). Quando é indenizado, esse período também conta para o 13º e para as férias proporcionais.</p>
<h3>Quais verbas têm desconto</h3>
<p>INSS e Imposto de Renda incidem sobre o saldo de salário e sobre o 13º. Aviso prévio indenizado e férias indenizadas não têm desconto de INSS nem de IR.</p>
<h3>Prazo de pagamento</h3>
<p>A empresa tem até 10 dias corridos após o fim do contrato para pagar a rescisão. Se atrasar, deve pagar uma multa de um salário ao trabalhador (art. 477 da CLT).</p>
<h3>Exemplo</h3>
<p>Salário de R$ 3.000, contrato de 1º de março de 2024 a 31 de agosto de 2026, demissão sem justa causa e aviso indenizado. O aviso é de 36 dias (30 + 3 por ano completo) e vale R$ 3.600. Somam-se R$ 3.000 de saldo de salário, R$ 2.250 de 13º (9/12) e R$ 2.333,33 de férias proporcionais com 1/3 (7/12). O INSS desconta R$ 426,79. A rescisão líquida fica em R$ 10.756,54, sem contar o FGTS e a multa de 40%.</p>""",
  [("Quanto recebo se pedir demissão?", "Você recebe saldo de salário, 13º proporcional, férias proporcionais e vencidas com 1/3. Não tem multa do FGTS, saque do FGTS nem seguro-desemprego. Se não cumprir o aviso prévio, a empresa pode descontar um salário."),
   ("Como funciona o acordo de demissão?", "No acordo previsto no art. 484-A da CLT, o trabalhador recebe metade do aviso prévio indenizado, multa de 20% do FGTS e pode sacar 80% do saldo. Não tem direito ao seguro-desemprego."),
   ("A multa de 40% do FGTS vem na rescisão?", "Não. A multa é depositada pela empresa na conta do FGTS, e você saca pelo app FGTS ou pela Caixa junto com o saldo."),
   ("Quanto tempo a empresa tem para pagar a rescisão?", "Até 10 dias corridos depois do término do contrato, seja o aviso trabalhado ou indenizado.")])

# ---------------- Férias ----------------
calc_page("ferias",
  "Calculadora de Férias 2026 – com 1/3 e venda de 10 dias",
  "Calculadora de férias",
  "Calcule o valor das suas férias em 2026 com o adicional de 1/3, a venda de 10 dias (abono pecuniário) e os descontos de INSS e IR.",
  "Descubra quanto você vai receber de férias, com o adicional de 1/3, a opção de vender 10 dias e os descontos de INSS e Imposto de Renda.",
  f("salario", "Salário bruto (R$)", "Ex.: 3.000,00") +
  f("medias", "Média de horas extras e adicionais (R$)", "0,00", "Opcional: média mensal dos últimos 12 meses.") +
  f("dias", "Dias de férias", "30", "Pode dividir em até 3 períodos (um com 14 dias ou mais).", "number", 'min="5" max="30" value="30"') +
  '<label class="check"><input type="checkbox" id="abono"> Vender 10 dias (abono pecuniário)</label>' + DEP,
  """<h2>Como é calculado o valor das férias</h2>
<p>Todo trabalhador CLT tem direito a 30 dias de férias a cada 12 meses de trabalho, pagos com um adicional de 1/3 do salário (art. 7º da Constituição).</p>
<ol><li><b>Valor das férias</b>: salário ÷ 30 × dias de descanso.</li>
<li><b>1/3 constitucional</b>: um terço do valor das férias.</li>
<li><b>Abono pecuniário</b>: se vender 10 dias, recebe esses dias + 1/3, sem desconto de INSS e IR.</li>
<li><b>Descontos</b>: INSS e IR incidem sobre férias + 1/3.</li></ol>
<h3>Exemplo</h3>
<p>Com salário de R$ 3.000 e 30 dias de férias, o valor bruto é R$ 3.000 + R$ 1.000 (1/3) = R$ 4.000. Depois do INSS, o IR fica zerado pela isenção de 2026.</p>
<h3>Faltas reduzem as férias</h3>
<table><tr><th>Faltas injustificadas no período</th><th>Dias de férias</th></tr>
<tr><td>Até 5</td><td>30</td></tr><tr><td>6 a 14</td><td>24</td></tr><tr><td>15 a 23</td><td>18</td></tr><tr><td>24 a 32</td><td>12</td></tr><tr><td>Mais de 32</td><td>Perde o direito</td></tr></table>""",
  [("Quando as férias devem ser pagas?", "Até 2 dias antes do início das férias, junto com o 1/3 constitucional."),
   ("Posso vender as férias inteiras?", "Não. O trabalhador pode vender no máximo 1/3 das férias, ou seja, 10 dias, e deve pedir até 15 dias antes do fim do período aquisitivo."),
   ("Posso dividir as férias?", "Sim, em até três períodos, desde que a empresa concorde. Um deles deve ter pelo menos 14 dias, e os outros pelo menos 5 dias cada."),
   ("O abono pecuniário tem desconto?", "Não. Os 10 dias vendidos e o 1/3 sobre eles não têm desconto de INSS nem de Imposto de Renda.")])

# ---------------- 13º ----------------
calc_page("decimo-terceiro",
  "Calculadora de 13º Salário (Décimo Terceiro) 2026 – 1ª e 2ª parcela",
  "Calculadora de 13º salário",
  "Calcule seu 13º salário em 2026: valor da 1ª e da 2ª parcela, proporcional aos meses trabalhados, com descontos de INSS e IR.",
  "Veja quanto você vai receber de décimo terceiro, na 1ª e na 2ª parcela, proporcional aos meses trabalhados no ano.",
  f("salario", "Salário bruto (R$)", "Ex.: 2.800,00") +
  f("meses", "Meses trabalhados no ano", "12", "Conta o mês em que trabalhou 15 dias ou mais.", "number", 'min="1" max="12" value="12"') +
  f("medias", "Média de horas extras e adicionais (R$)", "0,00", "Opcional.") + DEP,
  """<h2>Como funciona o 13º salário</h2>
<p>O 13º é pago a todo trabalhador CLT, aposentados e pensionistas do INSS. O valor corresponde a 1/12 do salário por mês trabalhado no ano. Conta como mês inteiro aquele em que você trabalhou 15 dias ou mais.</p>
<h3>As duas parcelas</h3>
<ul><li><b>1ª parcela</b>: até 30 de novembro. É metade do valor bruto, sem nenhum desconto.</li>
<li><b>2ª parcela</b>: até 20 de dezembro. É o restante, já com os descontos de INSS e IR sobre o valor total.</li></ul>
<p>Por isso a 2ª parcela costuma ser menor que a primeira.</p>
<p><b>Em 2026, o dia 20 de dezembro cai num domingo.</b> Quando o prazo cai em fim de semana, o pagamento deve ser antecipado para o último dia útil antes dele, ou seja, a 2ª parcela sai até sexta-feira, 18 de dezembro.</p>
<h3>Exemplo</h3>
<p>Com salário de R$ 2.800 e 12 meses trabalhados, a 1ª parcela é de R$ 1.400. Na 2ª, são descontados R$ 227,69 de INSS, e o IR fica zerado pela isenção de 2026.</p>""",
  [("Quem trabalhou menos de um ano recebe 13º?", "Sim, proporcional. Cada mês com 15 dias ou mais trabalhados vale 1/12 do salário."),
   ("O 13º tem desconto de Imposto de Renda?", "Tem tributação exclusiva, calculada separadamente do salário do mês. Em 2026, a isenção para quem ganha até R$ 5.000 também vale para o 13º."),
   ("Posso receber a 1ª parcela nas férias?", "Sim, se pedir à empresa em janeiro. Nesse caso, a 1ª parcela vem junto com o pagamento das férias."),
   ("Quem é demitido por justa causa recebe 13º?", "Não recebe o 13º proporcional do ano da demissão.")])

# ---------------- CLT x PJ ----------------
calc_page("clt-x-pj",
  "Calculadora CLT x PJ 2026 – Qual vale mais a pena?",
  "Calculadora CLT x PJ",
  "Compare CLT e PJ em 2026: veja quanto você ganha por ano em cada modelo, com 13º, férias, FGTS, impostos do Simples Nacional e contador.",
  "Compare uma proposta CLT com uma PJ considerando 13º, férias, FGTS, benefícios, impostos e contador, e descubra qual rende mais por ano.",
  f("clt", "Salário bruto CLT (R$/mês)", "Ex.: 6.000,00") +
  f("beneficios", "Benefícios CLT (R$/mês)", "0,00", "Vale-refeição, plano de saúde pago pela empresa etc.") +
  f("pj", "Valor PJ (R$/mês)", "Ex.: 9.000,00") +
  '<div class="row2">' + f("aliquota", "Imposto PJ (%)", "6", "Simples Anexo III: 6%", "text", 'value="6"') + f("contador", "Contador (R$/mês)", "200", "", "text", 'value="200"') + "</div>" + DEP,
  """<h2>O que considerar na comparação</h2>
<p>Comparar só o salário mensal engana. Na CLT você recebe 13 salários, mais 1/3 de férias e 8% de FGTS. No PJ você recebe só o que fatura, paga os impostos da empresa e o contador.</p>
<h3>O que a calculadora considera</h3>
<ul><li><b>CLT</b>: 12 salários líquidos, 13º, 1/3 de férias, FGTS de 8% sobre salário, 13º e férias, e benefícios.</li>
<li><b>PJ</b>: faturamento menos imposto do Simples Nacional, INSS de 11% sobre um pró-labore de um salário mínimo e contador.</li></ul>
<h3>Regra prática</h3>
<p>Em geral, uma proposta PJ só compensa se for de 40% a 60% maior que o salário CLT, dependendo dos benefícios. Lembre também do que não entra na conta: seguro-desemprego, estabilidade e aposentadoria pelo salário cheio.</p>
<h3>Fator R e Anexo III</h3>
<p>Muitas atividades de serviço (como TI e consultoria) podem pagar 6% no Simples Nacional pelo Anexo III, desde que a folha de pagamento, incluindo o pró-labore, seja de pelo menos 28% do faturamento (fator R). Caso contrário, a alíquota inicial é de 15,5% (Anexo V). Confirme com um contador.</p>
<h3>Exemplo</h3>
<p>Salário CLT de R$ 6.000 com R$ 800 de benefícios, contra uma proposta PJ de R$ 9.000 com imposto de 6% e contador de R$ 200. A CLT soma R$ 81.721,16 no ano e o PJ, R$ 96.980,28. A proposta PJ só empataria com a CLT em R$ 7.647,24 por mês.</p>""",
  [("Quanto a mais o PJ precisa ganhar para valer a pena?", "Como regra geral, de 40% a 60% a mais que o salário CLT bruto. A calculadora mostra o valor exato que empata com a sua proposta CLT."),
   ("PJ tem direito a férias e 13º?", "Não por lei. Alguns contratos PJ incluem um recesso remunerado, mas isso é negociado."),
   ("Qual o imposto de um PJ no Simples Nacional?", "Depende da atividade e do faturamento. Serviços no Anexo III começam em 6%. No Anexo V, começam em 15,5%."),
   ("MEI pode prestar serviço como PJ?", "Só em atividades permitidas ao MEI e com faturamento de até R$ 81 mil em 2026. O limite sobe para R$ 110 mil em 2027 e R$ 140 mil a partir de 2028, pela Lei Complementar 238/2026. Muitas profissões intelectuais, como programador, não podem ser MEI.")])

# ---------------- Juros compostos ----------------
calc_page("juros-compostos",
  "Calculadora de Juros Compostos – Simule seus investimentos",
  "Calculadora de juros compostos",
  "Simule investimentos com juros compostos e aportes mensais. Veja quanto seu dinheiro rende ano a ano. Grátis e simples.",
  "Simule quanto seu dinheiro rende com juros compostos e aportes mensais, e acompanhe a evolução ano a ano.",
  f("inicial", "Valor inicial (R$)", "Ex.: 1.000,00") +
  f("aporte", "Aporte mensal (R$)", "Ex.: 300,00") +
  '<div class="row2">' + f("taxa", "Taxa de juros (%)", "Ex.: 10") + sel("tipoTaxa", "Período da taxa", [("ano", "Ao ano", " selected"), ("mes", "Ao mês", "")]) + "</div>" +
  '<div class="row2">' + f("periodo", "Período", "Ex.: 10") + sel("tipoPeriodo", "Unidade", [("anos", "Anos", " selected"), ("meses", "Meses", "")]) + "</div>",
  """<h2>O que são juros compostos</h2>
<p>Nos juros compostos, os juros de cada mês são somados ao saldo e passam a render juros também. É o famoso "juros sobre juros", que faz o dinheiro crescer cada vez mais rápido com o tempo.</p>
<h3>Fórmula</h3>
<p>Montante = Capital × (1 + taxa)<sup>tempo</sup>. Com aportes mensais, cada aporte também passa a render a partir do mês em que é feito.</p>
<h3>Taxa anual ou mensal</h3>
<p>Uma taxa de 12% ao ano não equivale a 1% ao mês. A taxa mensal equivalente é (1 + 0,12)<sup>1/12</sup> − 1 ≈ 0,949%. A calculadora faz essa conversão automaticamente.</p>
<h3>Exemplo</h3>
<p>Com R$ 1.000 iniciais e R$ 300 por mês, a 10% ao ano, o saldo depois de 10 anos é de R$ 62.552,90, sendo R$ 37.000 investidos.</p>
<h3>Atenção ao Imposto de Renda</h3>
<p>Em investimentos como CDB e Tesouro Direto, o IR incide sobre o rendimento no resgate, de 22,5% a 15% conforme o prazo. A poupança é isenta para pessoa física. LCI e LCA emitidas e pagas até 31 de dezembro de 2026 também continuam isentas; as emitidas a partir de 2027 pagam 5% de IR na fonte sobre o rendimento, pela <a href="https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2026/lei/l15588.htm" rel="noopener" target="_blank">Lei 15.588/2026</a>. A simulação mostra o valor bruto.</p>""",
  [("Qual a diferença entre juros simples e compostos?", "Nos juros simples, os juros incidem só sobre o valor inicial. Nos compostos, incidem sobre o saldo acumulado, incluindo os juros anteriores."),
   ("Quanto rende R$ 1.000 por mês em 10 anos?", "Com taxa de 10% ao ano, aportes de R$ 1.000 por mês acumulam cerca de R$ 200 mil em 10 anos, sendo R$ 120 mil investidos e cerca de R$ 80 mil de juros. Use a calculadora para simular com a sua taxa."),
   ("A simulação desconta o Imposto de Renda?", "Não. O resultado é bruto. Para investimentos tributados, desconte o IR sobre o rendimento no resgate.")])

# ---------------- Doação IR ----------------
calc_page("doacao-imposto-de-renda",
  "Calculadora de Doação do Imposto de Renda – Destine até 6% do seu IR",
  "Calculadora de doação do Imposto de Renda",
  "Descubra quanto do seu Imposto de Renda você pode destinar a fundos da criança, do idoso e projetos sociais, sem pagar nada a mais. Prazos e passo a passo.",
  "Descubra quanto do seu Imposto de Renda você pode destinar a projetos sociais. O valor sai do imposto que você já pagaria, sem custo extra.",
  f("imposto", "Imposto devido no ano (R$)", "Ex.: 8.000,00", "Na declaração do ano passado, é a linha Imposto devido no resumo. Não é o valor a pagar nem a restituição.") +
  f("jadoado", "Doações incentivadas já feitas neste ano (R$)", "0,00", "Opcional."),
  """<h2>Como funciona a doação do Imposto de Renda</h2>
<p>Quem faz a declaração no modelo completo pode destinar parte do imposto devido a fundos e projetos sociais. O valor doado é abatido do imposto a pagar ou somado à restituição. Na prática, você escolhe para onde vai uma parte do imposto, sem gastar a mais.</p>
<h3>Duas formas de doar</h3>
<ul><li><b>Até 31 de dezembro</b>: doações aos Fundos dos Direitos da Criança e do Adolescente, aos Fundos da Pessoa Idosa e a projetos culturais aprovados (Lei Rouanet), somando até 6% do imposto devido. Guarde o recibo para informar na declaração do ano seguinte.</li>
<li><b>Na própria declaração</b>: até 3% para Fundos da Criança e do Adolescente e até 3% para Fundos da Pessoa Idosa, pela ficha Doações Diretamente na Declaração. O DARF deve ser pago até o prazo final de entrega.</li></ul>
<p>O limite de 6% vale para a soma das duas formas. Doar até 31 de dezembro tem uma vantagem: você escolhe a organização ou o fundo do seu município e pode doar os 6% para uma só causa.</p>
<h3>Quem pode doar</h3>
<p>Qualquer pessoa que faça a declaração no modelo completo. Quem usa o desconto simplificado não pode abater doações.</p>
<h3>Exemplo</h3>
<p>Quem tem R$ 8.000 de imposto devido no ano pode destinar até R$ 480 (6%). Na declaração, seriam até R$ 240 para a criança e o adolescente e até R$ 240 para a pessoa idosa.</p>
<h2>OSCs com projetos para receber sua doação</h2>
<p>Organizações cadastradas e conferidas pela Tranx, com projeto aprovado no conselho de direitos. A doação é feita ao fundo indicado, citando o projeto. Confirme os dados com a OSC antes de doar.</p>
<div id="lista-oscs" class="osc-lista"><p class="osc-vazio">Carregando a lista…</p></div>
<p><a href="/osc/cadastro-doacao/">Sua OSC tem projeto aprovado? Cadastre-se na lista →</a></p>
<h3>Como escolher uma causa</h3>
<p>Os fundos municipais e estaduais são administrados pelos conselhos de direitos, que aprovam projetos de organizações da sociedade civil (OSCs) da sua cidade. Muitas OSCs têm projetos aprovados e aceitam doação direcionada: pergunte a uma organização que você conhece.</p>""",
  [("Doar parte do IR custa alguma coisa?", "Não, se você respeitar o limite e fizer a declaração completa. O valor doado é abatido do imposto devido, então você paga menos imposto ou recebe uma restituição maior."),
   ("Quem faz a declaração simplificada pode doar?", "Pode doar, mas não consegue abater o valor do imposto. O benefício vale só para o modelo completo."),
   ("Qual o prazo para doar?", "Para doações aos fundos e à cultura, até 31 de dezembro do ano. Na própria declaração, até o fim do prazo de entrega, com até 3% para crianças e 3% para idosos."),
   ("Posso doar para uma OSC específica?", "Pode, se ela tiver um projeto aprovado pelo conselho de direitos do fundo. Nesse caso, a doação é feita ao fundo, indicando o projeto.")],
  guias=["captacao-de-recursos", "regularizacao"])


# ---------------- Seguro-desemprego ----------------
calc_page("seguro-desemprego",
  "Calculadora de Seguro-Desemprego 2026 – valor e número de parcelas",
  "Calculadora de seguro-desemprego",
  "Calcule o seguro-desemprego em 2026: valor da parcela pela tabela oficial, quantas parcelas você recebe e o total. Mínimo de R$ 1.621 e teto de R$ 2.518,65.",
  "Informe seus últimos salários e o tempo de trabalho para ver o valor de cada parcela do seguro-desemprego e quantas parcelas você vai receber.",
  f("sal1", "Último salário bruto (R$)", "Ex.: 2.800,00") +
  '<div class="row2">' + f("sal2", "Penúltimo salário (R$)", "Opcional") + f("sal3", "Antepenúltimo salário (R$)", "Opcional") + "</div>" +
  f("meses", "Meses trabalhados com carteira", "Ex.: 18", "Nos últimos 36 meses, somando todos os empregos.", "number", 'min="0" step="1"') +
  sel("pedido", "Esta é a sua", [("1", "1ª solicitação", " selected"), ("2", "2ª solicitação", ""), ("3", "3ª solicitação ou mais", "")]),
  """<h2>Como é calculado o seguro-desemprego</h2>
<p>O valor da parcela parte da média dos salários dos 3 meses anteriores à demissão. Sobre essa média aplica-se a tabela do Ministério do Trabalho, reajustada todo mês de janeiro.</p>
<h3>Tabela do seguro-desemprego 2026</h3>
<table><tr><th>Média salarial</th><th>Valor da parcela</th></tr>
<tr><td>Até R$ 2.222,17</td><td>Média × 0,8</td></tr>
<tr><td>De R$ 2.222,18 a R$ 3.703,99</td><td>R$ 1.777,74 + 50% do que passar de R$ 2.222,17</td></tr>
<tr><td>Acima de R$ 3.703,99</td><td>R$ 2.518,65 (teto)</td></tr></table>
<p>Nenhuma parcela pode ser menor que o salário mínimo, de R$ 1.621 em 2026. A tabela vale desde 11 de janeiro de 2026 e deve ser reajustada de novo em janeiro de 2027.</p>
<h3>Exemplo</h3>
<p>Quem tinha média de R$ 2.800 recebe R$ 1.777,74 mais metade do que passa de R$ 2.222,17, ou seja, R$ 2.066,66 por parcela. Com 18 meses de carteira, na 1ª solicitação, são 4 parcelas, no total de R$ 8.266,64.</p>
<h3>Quantas parcelas você recebe</h3>
<table><tr><th>Solicitação</th><th>Carência mínima</th><th>3 parcelas</th><th>4 parcelas</th><th>5 parcelas</th></tr>
<tr><td>1ª</td><td>12 meses nos últimos 18</td><td>–</td><td>12 a 23 meses</td><td>24 meses ou mais</td></tr>
<tr><td>2ª</td><td>9 meses nos últimos 12</td><td>9 a 11 meses</td><td>12 a 23 meses</td><td>24 meses ou mais</td></tr>
<tr><td>3ª em diante</td><td>6 meses seguidos antes da demissão</td><td>6 a 11 meses</td><td>12 a 23 meses</td><td>24 meses ou mais</td></tr></table>
<p>O número de parcelas conta os meses trabalhados nos últimos 36 meses. A calculadora não confere a carência dentro de 18 ou 12 meses: se você ficou muito tempo sem trabalhar, confira as datas.</p>
<h3>Como pedir</h3>
<p>O pedido é feito pela Carteira de Trabalho Digital ou pelo portal gov.br, de 7 a 120 dias depois da demissão. O primeiro pagamento sai cerca de 30 dias depois do pedido.</p>""",
  [("Quem tem direito ao seguro-desemprego?", "Quem foi demitido sem justa causa, cumpre a carência de meses trabalhados e não tem outra renda própria suficiente, como aposentadoria. Pedido de demissão, acordo e justa causa não dão direito."),
   ("Qual o valor máximo do seguro-desemprego em 2026?", "O teto é de R$ 2.518,65 por parcela, para quem tinha média salarial acima de R$ 3.703,99."),
   ("Qual o valor mínimo do seguro-desemprego?", "Nenhuma parcela pode ser menor que o salário mínimo: R$ 1.621 em 2026."),
   ("Qual o prazo para pedir o seguro-desemprego?", "De 7 a 120 dias corridos depois da data da demissão, pela Carteira de Trabalho Digital ou pelo gov.br.")])

# ---------------- FGTS ----------------
calc_page("fgts",
  "Calculadora de FGTS 2026: saldo, multa de 40% e saque-aniversário",
  "Calculadora de FGTS e saque-aniversário",
  "Calcule o saldo do seu FGTS pelo salário e tempo de empresa, a multa de 40% na demissão e quanto sacar no saque-aniversário em 2026. Resultado na hora.",
  "Estime quanto você tem no FGTS, quanto receberia de multa se fosse demitido e quanto pode sacar todo ano no saque-aniversário.",
  f("salario", "Salário bruto (R$)", "Ex.: 3.000,00") +
  f("meses", "Tempo de empresa (meses)", "Ex.: 36", "", "number", 'min="1" step="1"') +
  f("saldo", "Saldo atual do FGTS (R$)", "Opcional", "Veja no app FGTS. Se deixar em branco, estimamos pelos depósitos."),
  """<h2>Como funciona o FGTS</h2>
<p>Todo mês a empresa deposita 8% do seu salário bruto em uma conta do FGTS na Caixa, sem desconto no seu salário. Também há depósito sobre o 13º e sobre as férias com 1/3. O saldo rende 3% ao ano mais a TR, além da distribuição de parte do lucro do fundo.</p>
<h3>Quando dá para sacar</h3>
<ul><li><b>Demissão sem justa causa</b>: saque de todo o saldo mais a multa de 40% paga pela empresa (para quem está no saque-rescisão).</li>
<li><b>Acordo</b>: saque de 80% do saldo e multa de 20%.</li>
<li><b>Saque-aniversário</b>: uma parte do saldo todo ano, no mês do aniversário.</li>
<li>Outros casos: compra da casa própria, aposentadoria, doenças graves e calamidades.</li></ul>
<h3>Tabela do saque-aniversário</h3>
<table><tr><th>Saldo</th><th>Percentual</th><th>Parcela adicional</th></tr>
<tr><td>Até R$ 500</td><td>50%</td><td>–</td></tr>
<tr><td>R$ 500,01 a R$ 1.000</td><td>40%</td><td>R$ 50</td></tr>
<tr><td>R$ 1.000,01 a R$ 5.000</td><td>30%</td><td>R$ 150</td></tr>
<tr><td>R$ 5.000,01 a R$ 10.000</td><td>20%</td><td>R$ 650</td></tr>
<tr><td>R$ 10.000,01 a R$ 15.000</td><td>15%</td><td>R$ 1.150</td></tr>
<tr><td>R$ 15.000,01 a R$ 20.000</td><td>10%</td><td>R$ 1.900</td></tr>
<tr><td>Acima de R$ 20.000</td><td>5%</td><td>R$ 2.900</td></tr></table>
<h3>Exemplo</h3>
<p>Com saldo de R$ 8.000, o saque-aniversário é de 20% (R$ 1.600) mais a parcela adicional de R$ 650, no total de R$ 2.250. Na demissão sem justa causa, a multa de 40% sobre R$ 8.000 seria de R$ 3.200.</p>
<h3>Atenção antes de aderir ao saque-aniversário</h3>
<p>Quem adere e é demitido recebe só a multa de 40%: o saldo fica preso na conta. Para voltar ao saque-rescisão é preciso pedir e esperar 25 meses.</p>""",
  [("Quanto a empresa deposita de FGTS?", "8% do salário bruto todo mês, mais 8% sobre o 13º e sobre as férias com 1/3. Para jovem aprendiz, o depósito é de 2%."),
   ("Como é calculada a multa de 40% do FGTS?", "A multa é de 40% sobre tudo o que a empresa depositou durante o contrato, com a correção. Ela é depositada na sua conta do FGTS na rescisão."),
   ("Vale a pena aderir ao saque-aniversário?", "Só se você precisa do dinheiro todo ano e tem emprego estável. Se for demitido, não saca o saldo, só a multa."),
   ("Quanto rende o FGTS?", "3% ao ano mais a TR, além da distribuição de parte do lucro do fundo, que é anunciada todo ano. A calculadora usa só os 3% ao ano.")])

# ---------------- IPVA ----------------
calc_page("ipva",
  "IPVA 2027: calculadora pela tabela Fipe – à vista ou parcelado",
  "Calculadora de IPVA 2027",
  "Calcule o IPVA 2027 pelo valor Fipe e pela alíquota do seu estado. Exemplo: carro de R$ 65.000 em São Paulo paga R$ 2.600 (4%), ou R$ 2.522 à vista com 3% de desconto.",
  "Informe o valor do carro na tabela Fipe e o seu estado para estimar o IPVA 2027, à vista com desconto ou parcelado.",
  f("valor", "Valor do veículo na tabela Fipe (R$)", "Ex.: 65.000,00", "O estado usa o valor venal, que costuma seguir a Fipe de setembro a novembro.") +
  sel("uf", "Estado", [("4", "São Paulo (4%)", " selected"), ("4", "Minas Gerais (4%)", ""), ("4", "Rio de Janeiro (4%, gasolina ou flex)", ""), ("3", "Rio Grande do Sul (3%)", ""), ("2", "Santa Catarina (2%)", ""), ("2", "Espírito Santo (2%)", ""), ("1.9", "Paraná (1,9%)", ""), ("0", "Outro estado (informe a alíquota)", "")], "Alíquotas de carros de passeio em 2027.") +
  f("aliquota", "Alíquota (%)", "Opcional", "Preencha se o seu estado não está na lista ou se a alíquota mudou.") +
  '<div class="row2">' + f("desconto", "Desconto à vista (%)", "Ex.: 3", "Veja no site da Sefaz.") + f("parcelas", "Número de parcelas", "Ex.: 5", "", "number", 'min="1" max="12" step="1"') + "</div>",
  """<h2>Como é calculado o IPVA</h2>
<p>O IPVA é um imposto estadual. A conta é simples: valor venal do veículo × alíquota do estado. O valor venal é definido pela Secretaria da Fazenda, em geral com base na tabela Fipe.</p>
<h3>IPVA 2027 por estado (carros de passeio)</h3>
<div style="overflow-x:auto"><table><tr><th>Estado</th><th>Alíquota</th><th>Desconto à vista</th><th>Parcelas</th><th>Começa em</th></tr>
<tr><td>São Paulo</td><td>4%</td><td>3% em janeiro</td><td>até 5</td><td>11 de janeiro</td></tr>
<tr><td>Minas Gerais</td><td>4%</td><td>3%, mais 3% para bom pagador</td><td>3</td><td>15 de fevereiro</td></tr>
<tr><td>Rio de Janeiro</td><td>4% (flex)</td><td>3%</td><td>3</td><td>19 de janeiro</td></tr>
<tr><td>Rio Grande do Sul</td><td>3%</td><td>3% até 29 de janeiro, 2% em fevereiro e 1% em março</td><td>6</td><td>16 de dezembro de 2026</td></tr>
<tr><td>Paraná</td><td>1,9%</td><td>6%</td><td>até 5</td><td>12 de janeiro</td></tr>
<tr><td>Santa Catarina</td><td>2%</td><td>Confira na Secretaria da Fazenda</td><td>3</td><td>10 de janeiro (domingo)</td></tr>
<tr><td>Espírito Santo</td><td>2%</td><td>15%</td><td>até 6</td><td>1º de abril</td></tr></table></div>
<p>A data de cada carro depende do final da placa. Os dados do Rio de Janeiro e de Santa Catarina são os divulgados pela imprensa em dezembro de 2026: confirme na secretaria antes de pagar. Nos outros estados, a alíquota fica em geral entre 2% e 4% e pode variar com o combustível, a potência ou o valor do carro, segundo o <a href="https://www.fazenda.pr.gov.br/Noticia/Com-19-Parana-tera-IPVA-mais-barato-do-Brasil-veja-tabela-dos-outros-estados" rel="noopener" target="_blank">levantamento do governo do Paraná</a> de agosto de 2025. Confirme no site da Secretaria da Fazenda do seu estado.</p>
<h3>Exemplo</h3>
<p>Um carro de R$ 65.000 em São Paulo paga R$ 2.600 de IPVA (4%). À vista em janeiro, com 3% de desconto, são R$ 2.522. Em 5 parcelas, R$ 520 cada.</p>
<h3>Isenções</h3>
<p>Carros antigos (em muitos estados, com mais de 20 anos), veículos de pessoas com deficiência e táxis podem ser isentos. As regras variam por estado.</p>""",
  [("Quando o IPVA 2027 começa a ser pago?", "Na maioria dos estados, em janeiro de 2027. No Rio Grande do Sul, o pagamento abriu em 16 de dezembro de 2026. Em Minas Gerais começa em 15 de fevereiro, e no Espírito Santo, em abril. As datas dependem do final da placa."),
   ("Por que o IPVA de 2027 pode ser menor?", "Porque o valor venal acompanha a tabela Fipe, e a maioria dos carros usados perde valor de um ano para o outro."),
   ("O IPVA de carro elétrico é cobrado?", "Depende do estado. Alguns isentam ou reduzem a alíquota de elétricos e híbridos, outros cobram como qualquer carro."),
   ("O que acontece se eu não pagar o IPVA?", "Há multa e juros, o licenciamento fica bloqueado e o carro pode ser apreendido numa fiscalização.")])

# ---------------- Salário mínimo 2027 ----------------
calc_page("salario-minimo-2027",
  "Salário mínimo 2027: R$ 1.743 – veja o que muda",
  "Salário mínimo 2027",
  "O salário mínimo de 2027 será de R$ 1.743, alta de R$ 122. Veja quanto vale o seu salário em mínimos e o que muda no INSS, no MEI e no seguro-desemprego.",
  "O salário mínimo de 2027 é de R$ 1.743, R$ 122 a mais que os R$ 1.621 de 2026. Veja quanto isso muda para você.",
  f("qtd", "Quantos salários mínimos você recebe", "1", "Ex.: 1, 1,5 ou 2.", "text", 'value="1"'),
  """<h2>Quanto será o salário mínimo em 2027</h2>
<p>O salário mínimo será de <b>R$ 1.743</b> a partir de 1º de janeiro de 2027. É um aumento de R$ 122, cerca de 7,5% sobre os R$ 1.621 de 2026. O valor foi oficializado pelo <a href="https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2026/decreto/d13219.htm" rel="noopener" target="_blank">Decreto 13.219</a>, publicado em 23 de dezembro de 2026 em edição extra do Diário Oficial.</p>
<p>O projeto de orçamento, enviado em agosto, previa R$ 1.741. A diferença vem da inflação (INPC) medida até novembro.</p>
<p>O decreto também fixa o valor por dia, R$ 58,10, e por hora, R$ 8,30. A partir de 16 de dezembro de 2027, a hora passa a R$ 8,72, porque a conta deixa de dividir o mês por 210 horas e passa a dividir por 200.</p>
<h3>O que muda com o novo mínimo</h3>
<table><tr><th>Item</th><th>2026</th><th>2027</th></tr>
<tr><td>Salário mínimo</td><td>R$ 1.621,00</td><td>R$ 1.743,00</td></tr>
<tr><td>Aposentadoria e pensão mínima do INSS</td><td>R$ 1.621,00</td><td>R$ 1.743,00</td></tr>
<tr><td>BPC/Loas</td><td>R$ 1.621,00</td><td>R$ 1.743,00</td></tr>
<tr><td>Parcela mínima do seguro-desemprego</td><td>R$ 1.621,00</td><td>R$ 1.743,00</td></tr>
<tr><td>DAS do MEI (5% do mínimo, sem ICMS/ISS)</td><td>R$ 81,05</td><td>R$ 87,15</td></tr>
<tr><td>INSS do autônomo, plano simplificado (11%)</td><td>R$ 178,31</td><td>R$ 191,73</td></tr>
<tr><td>INSS do autônomo, plano normal (20% do mínimo)</td><td>R$ 324,20</td><td>R$ 348,60</td></tr></table>
<p>O abono salarial do PIS/Pasep também acompanha o salário mínimo: quem tem direito ao valor integral recebe um salário mínimo do ano do pagamento.</p>
<h3>Exemplo</h3>
<p>Quem recebe 1,5 salário mínimo passa de R$ 2.431,50 para R$ 2.614,50, um aumento de R$ 183 por mês.</p>
<h3>Como o reajuste é calculado</h3>
<p>A regra soma a inflação de 12 meses até novembro (INPC de 4,89% em 2026) ao crescimento do PIB de dois anos antes, com o ganho real limitado pelo arcabouço fiscal a 2,5%. A conta é R$ 1.621 × 1,0489 × 1,025, o que dá cerca de R$ 1.743.</p>""",
  [("Qual será o salário mínimo em 2027?", "R$ 1.743 por mês, valor fixado pelo Decreto 13.219, de 23 de dezembro de 2026. Ele passa a valer em 1º de janeiro de 2027."),
   ("Quando o novo salário mínimo começa a valer?", "Em 1º de janeiro de 2027. Quem recebe por mês vê o novo valor no salário de janeiro, pago no começo de fevereiro."),
   ("Quanto vai ficar o DAS do MEI em 2027?", "Com o mínimo de R$ 1.743, a contribuição ao INSS do MEI passa para R$ 87,15, mais R$ 1 de ICMS ou R$ 5 de ISS, conforme a atividade."),
   ("A aposentadoria acima do mínimo também sobe R$ 122?", "Não. Benefícios acima do mínimo são corrigidos só pela inflação (INPC) do ano anterior.")])


# ---------------- Dividendos ----------------
calc_page("dividendos",
  "Calculadora de Imposto sobre Dividendos 2026 – retenção de 10% e imposto mínimo",
  "Calculadora de imposto sobre dividendos",
  "Calcule o IR sobre lucros e dividendos pela Lei 15.270/2025: retenção de 10% acima de R$ 50 mil por mês e imposto mínimo de até 10% para quem recebe mais de R$ 600 mil por ano.",
  "Veja quanto é retido na fonte sobre seus dividendos e quanto de imposto mínimo você pode ter de pagar na declaração de 2027, pelas regras da Lei 15.270/2025.",
  f("div", "Dividendos por mês da mesma empresa (R$)", "Ex.: 80.000,00") +
  f("meses", "Meses do ano com esse valor", "12", "", "number", 'min="1" max="12" step="1" value="12"') +
  f("outros", "Outros rendimentos no ano (R$)", "0,00", "Salário, pró-labore, aluguéis, juros de aplicações tributadas etc. Ficam de fora poupança, LCI, LCA e ganho de capital.") +
  f("irpago", "IR já pago sobre esses outros rendimentos (R$)", "0,00", "IR retido no salário e imposto da declaração sobre esses rendimentos."),
  """<h2>O que mudou com a Lei 15.270/2025</h2>
<p>A mesma lei que isentou do IR quem ganha até R$ 5 mil por mês passou a tributar parte dos lucros e dividendos, que eram isentos desde 1996. São duas regras, que valem desde janeiro de 2026.</p>
<h3>1. Retenção de 10% na fonte</h3>
<p>Quando uma mesma empresa paga a uma mesma pessoa física mais de R$ 50.000 em dividendos no mês, ela retém 10% sobre o total pago no mês, e não só sobre o que passar de R$ 50 mil. Abaixo desse valor não há retenção.</p>
<h3>2. Imposto mínimo sobre altas rendas</h3>
<p>Quem recebe mais de R$ 600.000 no ano, somando quase todos os rendimentos (inclusive os isentos e os dividendos), passa a ter uma alíquota mínima de imposto:</p>
<table><tr><th>Renda no ano</th><th>Alíquota mínima</th></tr>
<tr><td>Até R$ 600 mil</td><td>Não se aplica</td></tr>
<tr><td>De R$ 600 mil a R$ 1,2 milhão</td><td>Renda ÷ 60.000 − 10 (de 0% a 10%)</td></tr>
<tr><td>R$ 1,2 milhão ou mais</td><td>10%</td></tr></table>
<p>Do imposto mínimo se descontam o IR já pago na declaração, o retido na fonte e a retenção de 10% sobre os dividendos. Só a diferença é paga, na declaração de 2027 (ano-base 2026).</p>
<h3>Exemplo</h3>
<p>Quem recebe R$ 80.000 por mês em dividendos de uma única empresa, sem outra renda, tem R$ 8.000 retidos por mês (R$ 96.000 no ano). A renda anual é de R$ 960.000, e a alíquota mínima é de 6%, ou R$ 57.600. A diferença de R$ 38.400 é compensada ou restituída na declaração.</p>
<h3>O que fica de fora</h3>
<p>Não entram na conta do imposto mínimo, entre outros: poupança, LCI, LCA, CRI, CRA, fundos imobiliários com 100 cotistas ou mais, ganho de capital, heranças e doações. Dividendos de lucros apurados até 2025, com distribuição aprovada até 31/12/2025, também ficam fora, se pagos nos termos aprovados.</p>
<h3>O redutor</h3>
<p>Se a empresa já pagou muito IRPJ e CSLL, a lei prevê um redutor para que a soma da tributação da empresa e do sócio não passe de 34% (40% ou 45% para bancos e seguradoras). A calculadora não aplica o redutor: para empresas do lucro real que pagam perto de 34%, o imposto mínimo real pode ser bem menor ou zero. Confirme com seu contador.</p>""",
  [("Dividendos ainda são isentos em 2026?", "Até R$ 50 mil por mês de uma mesma empresa não há retenção. Mas os dividendos entram na soma da renda anual, e quem passa de R$ 600 mil no ano pode pagar o imposto mínimo na declaração."),
   ("A retenção de 10% é sobre o que passar de R$ 50 mil?", "Não. Se o total do mês passar de R$ 50 mil, os 10% incidem sobre todo o valor pago no mês pela mesma empresa."),
   ("A retenção de 10% é definitiva?", "Não. Ela é descontada do imposto mínimo na declaração anual. Se o imposto mínimo for menor que o retido, a diferença pode ser compensada ou restituída."),
   ("Quando começa a cobrança do imposto mínimo?", "Sobre os rendimentos de 2026, na declaração entregue em 2027.")])

# ---------------- Trabalho voluntário (OSC) ----------------
_ativ = lambda n, ex_h, ex_v: '<div class="row2">' + f(f"h{n}", f"Atividade {n}: horas por mês", ex_h, "Somando todos os voluntários dessa atividade." if n == 1 else "") + f(f"v{n}", f"Atividade {n}: valor da hora (R$)", ex_v, "Quanto a OSC pagaria no mercado." if n == 1 else "") + "</div>"
calc_page("trabalho-voluntario",
  "Calculadora do Trabalho Voluntário para OSCs – valor justo (ITG 2002)",
  "Calculadora do trabalho voluntário",
  "Calcule o valor justo do trabalho voluntário da sua OSC para registrar na contabilidade, como exige a ITG 2002 (R1): horas, valor de mercado, encargos e lançamento contábil.",
  "Informe as horas doadas pelos voluntários e o valor de mercado de cada atividade para chegar ao valor que a OSC deve registrar na contabilidade.",
  _ativ(1, "Ex.: 40", "Ex.: 25,00") + _ativ(2, "Opcional", "Opcional") + _ativ(3, "Opcional", "Opcional") +
  '<div class="row2">' + f("encargos", "Encargos sobre o valor (%)", "0", "Opcional. Use se o valor da hora for o salário de um empregado CLT.") + f("meses", "Meses no período", "12", "", "number", 'min="1" max="12" step="1" value="12"') + "</div>",
  """<h2>Por que registrar o trabalho voluntário</h2>
<p>A norma contábil das entidades sem fins lucrativos, a ITG 2002 (R1) do Conselho Federal de Contabilidade, determina que o trabalho voluntário seja reconhecido pelo valor justo do serviço, como se a OSC tivesse pago por ele. A regra vale também para diretores e conselheiros voluntários no exercício das suas funções.</p>
<p>Registrar esse valor mostra o tamanho real do trabalho da organização, valoriza os voluntários e fortalece a OSC na prestação de contas, em editais e diante de financiadores, que muitas vezes pedem contrapartida.</p>
<h3>Como achar o valor justo</h3>
<ul><li><b>Pelo valor de mercado</b>: quanto a OSC pagaria a um profissional autônomo pela mesma atividade (por exemplo, a hora de um contador, professor ou psicólogo).</li>
<li><b>Pelo salário</b>: salário de mercado da função ÷ o divisor da jornada semanal (pela conta usual, 220 para 44 horas, 210 para 42 horas e 200 para 40 horas). Nesse caso, pode-se somar os encargos que a OSC teria (13º, férias com 1/3, FGTS e, se não tiver imunidade, INSS patronal).</li></ul>
<p>Use fontes que possam ser comprovadas, como tabelas de conselhos profissionais, pesquisas salariais ou orçamentos, e guarde-as junto com o controle de horas.</p>
<h3>Exemplo</h3>
<p>Voluntários que doam 40 horas por mês numa atividade que custaria R$ 25 a hora geram R$ 1.000 por mês, ou R$ 12.000 em um ano.</p>
<h3>Como contabilizar</h3>
<table><tr><th>Lançamento</th><th>Conta</th></tr>
<tr><td>Débito</td><td>Despesa com trabalho voluntário (por atividade ou projeto)</td></tr>
<tr><td>Crédito</td><td>Receita de trabalho voluntário</td></tr></table>
<p>A receita e a despesa têm o mesmo valor, então o resultado da OSC não muda, mas o volume de atividades aparece na demonstração do resultado. É boa prática explicar nas notas explicativas o critério usado para calcular o valor.</p>
<h3>Documentos que sustentam o registro</h3>
<ul><li>Termo de adesão de cada voluntário, como pede a Lei 9.608/1998.</li>
<li>Controle mensal de horas por voluntário e atividade, assinado.</li>
<li>Fonte do valor da hora usada no cálculo.</li></ul>""",
  [("A OSC é obrigada a contabilizar o trabalho voluntário?", "Sim. A ITG 2002 (R1) determina o reconhecimento do trabalho voluntário pelo valor justo, inclusive o de membros da diretoria e dos conselhos no exercício das funções."),
   ("O registro do trabalho voluntário gera imposto ou vínculo?", "Não. É um registro contábil, sem pagamento. O vínculo empregatício é afastado pelo termo de adesão previsto na Lei 9.608/1998."),
   ("Como provar as horas dos voluntários?", "Com um controle mensal de horas por pessoa e atividade, assinado pelo voluntário e pelo responsável da OSC, guardado junto com o termo de adesão."),
   ("O valor do trabalho voluntário pode servir de contrapartida em editais?", "Muitos editais aceitam contrapartida em bens e serviços, incluindo trabalho voluntário. Confira as regras de cada edital e use o valor calculado com documentação.")],
  guias=["gestao-e-governanca", "prestacao-de-contas", "captacao-de-recursos", "plano-de-negocios"])


# ---------------- Cadastro de OSCs para a lista de doação ----------------
_UFS = "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()
write("/osc/cadastro-doacao/", head("Cadastre sua OSC na lista de doação do Imposto de Renda – Tranx Social",
  "OSCs com projeto aprovado no conselho da criança e do adolescente ou da pessoa idosa podem se cadastrar grátis para aparecer como sugestão a quem doa parte do Imposto de Renda.", "/osc/cadastro-doacao/") +
"""<main class="container">
<div class="breadcrumb"><a href="/">Tranx</a> › <a href="/osc/">Tranx Social</a> › Cadastro na lista de doação</div>
<section class="hero"><h1>Cadastre sua OSC na lista de doação do IR</h1><p>Quem usa a <a href="/calculadoras/doacao-imposto-de-renda/" style="color:#00e6c8">calculadora de doação do Imposto de Renda</a> vê uma lista de OSCs com projetos aprovados. O cadastro é gratuito.</p></section>
<div class="calc">
<form class="panel" id="form-osc" novalidate>
<h2>Dados da OSC</h2>
""" + f("cnpj", "CNPJ *", "00.000.000/0000-00") + f("nome", "Nome da OSC *", "Como é conhecida") +
'<div class="row2">' + f("cidade", "Cidade *", "") + sel("uf", "Estado *", [("", "Escolha", " selected")] + [(u, u, "") for u in _UFS]) + "</div>" +
sel("causa", "Causa do projeto *", [("", "Escolha", " selected"), ("crianca", "Criança e adolescente", ""), ("idoso", "Pessoa idosa", ""), ("ambas", "As duas", "")]) +
f("conselho", "Conselho que aprovou o projeto *", "Ex.: CMDCA de Salvador") +
f("projeto", "Nome do projeto aprovado *", "") +
f("aprovacao", "Resolução ou registro da aprovação", "Ex.: Resolução 12/2026", "Ajuda na conferência.") +
f("site", "Site ou rede social", "https://") +
'<div class="field"><label for="descricao">O que o projeto faz</label><textarea id="descricao" maxlength="300" rows="3" placeholder="Até 300 caracteres"></textarea></div>' +
"<h2>Responsável pelo cadastro</h2><p style='color:var(--muted);font-size:14px;margin-top:-6px'>Não é publicado. Serve só para falarmos sobre o cadastro.</p>" +
f("responsavel", "Nome *", "") + f("email", "E-mail *", "", "", "email") +
'<input type="text" id="website" name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">' +
'<label class="check"><input type="checkbox" id="aceite"> <span>Autorizo a publicação dos dados da OSC na lista e o uso do contato do responsável conforme a <a href="/privacidade/">política de privacidade</a>. *</span></label>' +
"""<button class="primary" type="submit">Enviar cadastro</button>
</form>
<div class="panel" id="resultado"><h2>Como funciona</h2>
<ol style="padding-left:20px;line-height:1.7"><li>Você envia o cadastro.</li><li>Conferimos o CNPJ na Receita Federal e a aprovação do projeto no conselho.</li><li>Em até 7 dias a OSC aparece na lista da calculadora de doação.</li></ol>
<h3 style="margin-top:18px">Quem pode participar</h3>
<p style="color:var(--muted)">Associações, fundações e organizações religiosas sem fins lucrativos, com CNPJ ativo e projeto aprovado no Conselho dos Direitos da Criança e do Adolescente ou no Conselho da Pessoa Idosa, municipal, estadual ou nacional. Só esses projetos podem receber doações dedutíveis do Imposto de Renda pelos fundos.</p>
<p style="color:var(--muted)">Para alterar dados ou sair da lista, escreva para <a href="mailto:contato@tranx.com.br">contato@tranx.com.br</a>.</p></div>
</div>
</main>
""" + FOOT)

# ---------------- Guias Tranx Social ----------------

# Calculadoras indicadas em cada guia, com o motivo (links internos guia -> calculadora).
CALC_GUIA = {
  "regularizacao": [("doacao-imposto-de-renda", "Com registro no CMDCA ou no conselho do idoso, a OSC pode receber doações do IR pelos fundos. Mostre aos apoiadores quanto eles podem doar."),
                    ("trabalho-voluntario", "Calcule o valor das horas voluntárias para a contabilidade, como pede a ITG 2002.")],
  "mrosc": [("salario-liquido", "Veja o salário líquido de cada pessoa da equipe para montar a planilha de pessoal do plano de trabalho."),
            ("ferias", "Calcule as férias com 1/3 para prever a provisão no orçamento da parceria."),
            ("decimo-terceiro", "Calcule o 13º da equipe, outro custo que precisa estar previsto no plano de trabalho."),
            ("rescisao", "Estime as verbas rescisórias da equipe ao fim da parceria.")],
  "captacao-de-recursos": [("doacao-imposto-de-renda", "Use nas campanhas: mostre a cada doador quanto do IR ele pode destinar sem pagar a mais."),
                           ("trabalho-voluntario", "Calcule o valor do trabalho voluntário para usar como contrapartida em editais.")],
  "prestacao-de-contas": [("trabalho-voluntario", "Registre o trabalho voluntário pelo valor justo nas demonstrações contábeis (ITG 2002)."),
                          ("rescisao", "Confira as verbas rescisórias da equipe paga com recursos da parceria antes de encerrar o projeto.")],
  "gestao-e-governanca": [("trabalho-voluntario", "Calcule o valor das horas dos voluntários, inclusive de diretores e conselheiros."),
                          ("salario-liquido", "Se a OSC remunera dirigentes ou equipe, veja o líquido depois do INSS e do IR.")],
  "plano-de-negocios": [("salario-liquido", "Veja o salário líquido de cada função para montar a planilha de pessoal do plano."),
                        ("ferias", "Calcule férias com 1/3 para incluir a provisão no orçamento anual."),
                        ("decimo-terceiro", "Calcule o 13º da equipe, um custo que muita OSC esquece de prever."),
                        ("trabalho-voluntario", "Dê valor às horas voluntárias e mostre no plano o tamanho real da operação."),
                        ("juros-compostos", "Simule quanto a reserva da OSC rende se guardar um pouco todo mês."),
                        ("doacao-imposto-de-renda", "Use na estratégia de doadores: mostre quanto do IR cada pessoa pode destinar.")],
  "ferramentas-gratuitas": [("doacao-imposto-de-renda", "Divulgue a doação do IR nas redes e no site da OSC com um cálculo pronto para o doador."),
                            ("trabalho-voluntario", "Calcule o valor do trabalho voluntário da sua OSC em poucos minutos.")],
}

def calcs_guia(slug):
    itens = CALC_GUIA.get(slug, [])
    if not itens: return ""
    info = {s: (i, n) for s, i, n, d in CALCS}
    cards = "".join(f'<a class="card" href="/calculadoras/{c}/"><div class="icon">{info[c][0]}</div><h3>{info[c][1]}</h3><p>{m}</p></a>' for c, m in itens)
    return f'<section class="related"><h2>Calculadoras úteis para a sua OSC</h2><div class="grid" style="padding:0">{cards}</div></section>'

def guia_page(slug, title, desc, intro, body, faq):
    path = f"/osc/guias/{slug}/"
    nome = next(n for s, i, n, d in GUIAS if s == slug)
    art = {"@context": "https://schema.org", "@type": "Article", "headline": nome, "inLanguage": "pt-BR",
           "author": {"@type": "Organization", "name": "Tranx Social"}, "url": SITE + path}
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    faq_html = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)
    outros = "".join(f'<a class="card" href="/osc/guias/{s}/"><div class="icon">{i}</div><h3>{n}</h3><p>{d}</p></a>' for s, i, n, d in GUIAS if s != slug)
    write(path, head(title, desc, path, ld(art) + "\n" + ld(faq_ld)) + f"""<main class="container">
<div class="breadcrumb"><a href="/">Tranx</a> › <a href="/osc/">Tranx Social</a> › {nome}</div>
<section class="hero" style="padding-top:20px"><h1>{nome}</h1><p>{intro}</p></section>
<article class="content">
{body}
<h2>Perguntas frequentes</h2>
{faq_html}
<div class="note">Este guia traz orientações gerais e não substitui a análise de um contador ou advogado. A legislação muda: confira sempre a norma atual e as regras do seu município ou estado.</div>
</article>
<div class="panel" style="margin-bottom:32px"><h2>Onde buscar apoio especializado</h2><p style="color:var(--muted)">A Tranx Social é um espaço informativo. Para orientação sobre o caso da sua organização, procure um contador ou advogado com experiência no terceiro setor, o conselho municipal da sua área de atuação ou institutos especializados em apoio a OSCs da sua região.</p></div>
{calcs_guia(slug)}<section class="related"><h2>Outros guias</h2><div class="grid" style="padding:0">{outros}</div></section>
</main>
""" + FOOT)

guia_page("regularizacao",
  "Como regularizar uma OSC: documentos, certidões e cadastros – Tranx Social",
  "Checklist de regularização para associações e ONGs: estatuto, atas, CNPJ, certidões negativas, inscrição em conselhos e títulos como OSCIP e CEBAS.",
  "Organização em dia é o primeiro passo para acessar editais, parcerias e doações. Use este checklist para conferir a situação da sua OSC.",
  """<h2>Documentos básicos</h2>
<ul>
<li><b>Estatuto social</b> registrado em cartório de registro civil de pessoas jurídicas, com todas as alterações averbadas.</li>
<li><b>Ata de fundação</b> e <b>ata de eleição da diretoria atual</b>, também registradas. Mandato vencido é um dos problemas mais comuns e impede assinar convênios.</li>
<li><b>CNPJ</b> ativo, com endereço e atividade (CNAE) atualizados na Receita Federal.</li>
<li><b>Inscrição municipal</b> e, se houver venda de produtos, inscrição estadual.</li>
<li>Documentos pessoais (RG, CPF, comprovante de endereço) do presidente e do tesoureiro.</li>
</ul>
<h2>Certidões que os financiadores pedem</h2>
<table><tr><th>Certidão</th><th>Onde emitir</th></tr>
<tr><td>Certidão de débitos federais e dívida ativa da União</td><td>Site da Receita Federal</td></tr>
<tr><td>Certificado de Regularidade do FGTS (CRF)</td><td>Site da Caixa</td></tr>
<tr><td>Certidão Negativa de Débitos Trabalhistas (CNDT)</td><td>Site do TST</td></tr>
<tr><td>Certidões estadual e municipal</td><td>Secretarias da Fazenda do estado e do município</td></tr></table>
<p>Dica: crie uma pasta (física e digital) com todas as certidões e anote a data de validade de cada uma. Muitas valem só 30 a 180 dias.</p>
<h2>Cadastros e títulos que abrem portas</h2>
<ul>
<li><b>Conselhos municipais</b>: o registro no Conselho dos Direitos da Criança e do Adolescente (CMDCA) ou no Conselho de Assistência Social (CMAS) é exigido para muitos editais e para receber recursos dos fundos, inclusive as <a href="/calculadoras/doacao-imposto-de-renda/">doações do Imposto de Renda</a>.</li>
<li><b>Mapa das OSCs</b> (Ipea): cadastro público e gratuito que dá visibilidade à organização.</li>
<li><b>OSCIP</b> (Lei 9.790/1999): qualificação concedida pelo Ministério da Justiça que permite firmar termos de parceria.</li>
<li><b>CEBAS</b>: certificação para entidades de assistência social, saúde ou educação, que permite a isenção de contribuições previdenciárias.</li>
<li><b>Utilidade pública</b> municipal ou estadual, conforme a lei local. O título federal foi extinto em 2015.</li>
</ul>""",
  [("Minha associação está com a diretoria vencida. O que fazer?", "Convoque uma assembleia conforme o estatuto, eleja a nova diretoria e registre a ata em cartório. Até isso ser feito, a OSC pode ter dificuldade para abrir conta, assinar convênios e receber recursos."),
   ("Quanto tempo de existência preciso para firmar parceria com a prefeitura?", "Pelo MROSC, a OSC precisa ter pelo menos 1 ano de CNPJ para parcerias com municípios, 2 anos com estados e 3 anos com a União. O edital pode reduzir esse prazo se nenhuma organização cumprir o requisito."),
   ("Preciso ser OSCIP para receber recursos públicos?", "Não. Desde o MROSC, qualquer OSC que cumpra os requisitos do edital pode firmar termos de fomento ou de colaboração. A qualificação de OSCIP é necessária apenas para os termos de parceria da Lei 9.790/1999.")])

guia_page("mrosc",
  "MROSC: guia simples sobre parcerias entre OSCs e o poder público – Tranx Social",
  "Entenda o Marco Regulatório das Organizações da Sociedade Civil (Lei 13.019/2014): termo de fomento, termo de colaboração, acordo de cooperação, chamamento público e prestação de contas.",
  "O Marco Regulatório das Organizações da Sociedade Civil (Lei 13.019/2014) define as regras para OSCs firmarem parcerias com prefeituras, estados e a União.",
  """<h2>Os três tipos de parceria</h2>
<table><tr><th>Instrumento</th><th>Quem propõe</th><th>Tem repasse de recursos?</th></tr>
<tr><td>Termo de colaboração</td><td>A administração pública</td><td>Sim</td></tr>
<tr><td>Termo de fomento</td><td>A OSC</td><td>Sim</td></tr>
<tr><td>Acordo de cooperação</td><td>Qualquer um dos dois</td><td>Não (pode haver cessão de bens ou espaço)</td></tr></table>
<h2>Chamamento público</h2>
<p>Em regra, a escolha da OSC é feita por chamamento público, um edital com critérios objetivos. Há exceções previstas na lei, como emendas parlamentares e situações de urgência, que dispensam o chamamento.</p>
<p>Fique atento aos sites da prefeitura e do governo do estado, ao Transferegov (plataforma federal) e aos diários oficiais.</p>
<h2>Requisitos mais comuns</h2>
<ul>
<li>Tempo mínimo de CNPJ: 1 ano (municípios), 2 anos (estados) ou 3 anos (União).</li>
<li>Experiência prévia na atividade proposta, comprovada por relatórios, fotos, declarações de parceiros e notícias.</li>
<li>Capacidade técnica e operacional para executar o projeto.</li>
<li>Estatuto com objetivos de relevância pública e social e previsão de destinação do patrimônio em caso de extinção.</li>
<li>Certidões de regularidade e diretoria com mandato válido.</li>
</ul>
<h2>O plano de trabalho</h2>
<p>É o coração da parceria. Ele deve trazer o diagnóstico da realidade, as metas, as atividades, os indicadores para medir resultados, o cronograma e o orçamento detalhado. Metas claras facilitam muito a prestação de contas.</p>
<h2>Procedimento de Manifestação de Interesse Social (PMIS)</h2>
<p>A OSC pode sugerir ao poder público a abertura de um chamamento sobre um tema que ela conhece. É uma forma de pautar a política pública da sua região.</p>""",
  [("Qual a diferença entre termo de fomento e de colaboração?", "No termo de colaboração, a ideia do projeto vem da administração pública. No termo de fomento, a proposta vem da própria OSC. As regras de execução e prestação de contas são parecidas."),
   ("A OSC pode pagar a equipe com recursos da parceria?", "Sim. O MROSC permite pagar a equipe de trabalho, inclusive encargos, desde que os custos estejam previstos no plano de trabalho e sejam compatíveis com os valores de mercado. Inclua no orçamento as provisões de <a href=\"/calculadoras/ferias/\">férias</a>, <a href=\"/calculadoras/decimo-terceiro/\">13º</a> e <a href=\"/calculadoras/rescisao/\">verbas rescisórias</a>."),
   ("Emenda parlamentar precisa de chamamento público?", "Não. Parcerias com recursos de emendas parlamentares dispensam o chamamento, mas a OSC continua tendo que cumprir os demais requisitos e prestar contas.")])

guia_page("captacao-de-recursos",
  "Captação de recursos para ONGs: onde buscar dinheiro – Tranx Social",
  "Guia prático de captação de recursos para OSCs: editais públicos e privados, fundos da criança e do idoso, leis de incentivo, empresas, doações recorrentes e eventos.",
  "Depender de uma única fonte de recursos é o maior risco de uma OSC. Veja as principais fontes e como se preparar para cada uma.",
  """<h2>Principais fontes</h2>
<table><tr><th>Fonte</th><th>Como funciona</th></tr>
<tr><td>Editais públicos</td><td>Prefeituras, estados e União abrem chamamentos pelo MROSC. Veja o <a href="/osc/guias/mrosc/">guia do MROSC</a>.</td></tr>
<tr><td>Fundos da criança e do idoso</td><td>Conselhos municipais e estaduais aprovam projetos e captam doações de pessoas e empresas, que deduzem do Imposto de Renda.</td></tr>
<tr><td>Leis de incentivo</td><td>Cultura (Lei Rouanet), esporte, saúde (Pronon e Pronas/PCD): o projeto é aprovado no ministério e depois capta com empresas e pessoas.</td></tr>
<tr><td>Editais privados</td><td>Institutos e fundações empresariais publicam editais anuais. Acompanhe os sites e as redes dessas organizações.</td></tr>
<tr><td>Emendas parlamentares</td><td>Vereadores, deputados e senadores podem indicar recursos para OSCs. Relacionamento e projeto pronto fazem diferença.</td></tr>
<tr><td>Doações de pessoas</td><td>Doação recorrente mensal (Pix ou cartão) dá previsibilidade. Campanhas de fim de ano costumam render mais.</td></tr>
<tr><td>Geração de renda própria</td><td>Bazar, eventos, venda de produtos e serviços, desde que previstos no estatuto.</td></tr></table>
<h2>Como se preparar</h2>
<ol>
<li><b>Tenha um banco de projetos</b> com 2 ou 3 propostas prontas: problema, público, metas, orçamento e cronograma. Assim você responde rápido quando um edital abre.</li>
<li><b>Monte um calendário</b> dos editais que costumam abrir todo ano.</li>
<li><b>Publique um relatório anual</b> simples, com números, fotos e depoimentos. É o que os financiadores procuram.</li>
<li><b>Mantenha a regularização em dia</b> (veja o <a href="/osc/guias/regularizacao/">checklist</a>), porque certidão vencida elimina a OSC na primeira fase.</li>
<li><b>Divulgue a doação do IR</b>: pessoas físicas podem destinar até 6% do imposto aos fundos. Use a nossa <a href="/calculadoras/doacao-imposto-de-renda/">calculadora</a> nas suas campanhas.</li>
</ol>""",
  [("Por onde começar a captar recursos?", "Comece pelas fontes mais próximas: editais da prefeitura, o fundo municipal da criança (se a OSC for registrada no CMDCA) e doadores da própria comunidade. Com histórico e relatórios, fica mais fácil acessar editais maiores."),
   ("Uma OSC pode cobrar pelos serviços?", "Pode, se o estatuto permitir e se o resultado for reinvestido nas finalidades da organização. O que a OSC não pode é distribuir lucro entre diretores ou associados."),
   ("Como empresas podem apoiar uma OSC?", "Com patrocínio direto, doações, voluntariado dos funcionários ou por meio das leis de incentivo e dos fundos da criança e do idoso, quando a empresa é tributada pelo lucro real.")])

guia_page("prestacao-de-contas",
  "Prestação de contas de OSC: guia prático – Tranx Social",
  "Como organizar a prestação de contas de uma OSC: conta bancária específica, notas fiscais, relatórios de execução, contabilidade e transparência.",
  "Uma boa prestação de contas protege a diretoria e abre portas para novos financiamentos. O segredo é organizar desde o primeiro dia do projeto.",
  """<h2>Durante o projeto</h2>
<ul>
<li><b>Conta bancária específica</b> para cada parceria com recursos públicos. Pelo MROSC, ela deve ser aberta em banco público e ser isenta de tarifa.</li>
<li><b>Pague tudo por transferência</b> identificada, nunca em dinheiro vivo, salvo exceções previstas.</li>
<li><b>Notas fiscais em nome da OSC</b>, com o CNPJ, descrição clara e, de preferência, o nome do projeto.</li>
<li><b>Registre as atividades</b>: listas de presença, fotos com data, relatórios mensais e depoimentos.</li>
<li><b>Compare preços</b> antes de compras relevantes e guarde os orçamentos.</li>
</ul>
<h2>No fim do projeto</h2>
<p>Pelo MROSC, a prestação de contas tem foco nos resultados. Em geral, ela é feita em duas partes:</p>
<ol>
<li><b>Relatório de execução do objeto</b>: o que foi feito, as metas alcançadas e as provas (fotos, listas, materiais).</li>
<li><b>Relatório de execução financeira</b>: exigido principalmente quando as metas não são cumpridas, com extratos, notas e a relação de pagamentos.</li>
</ol>
<p>Guarde todos os documentos originais por, no mínimo, 10 anos após a prestação de contas.</p>
<h2>Contabilidade e transparência</h2>
<ul>
<li>A contabilidade deve seguir a norma específica para entidades sem fins lucrativos (ITG 2002), que inclui registrar o trabalho voluntário pelo valor justo (veja a <a href="/calculadoras/trabalho-voluntario/">calculadora do trabalho voluntário</a>). Um contador com experiência no terceiro setor faz diferença.</li>
<li>Divulgue no site e na sede as parcerias com o poder público: objeto, valor e situação da prestação de contas.</li>
<li>Publique o balanço anual. Transparência atrai doadores.</li>
</ul>""",
  [("Posso usar a conta da OSC para os recursos da parceria?", "Não. Recursos de parcerias com o poder público devem ficar em uma conta específica para aquela parceria, para que os gastos possam ser rastreados."),
   ("O que acontece se uma meta não for cumprida?", "A OSC precisa justificar e apresentar o relatório financeiro detalhado. Se houver dano ao erário, pode ser cobrada a devolução dos recursos. Por isso, comunique problemas ao gestor da parceria o quanto antes."),
   ("Por quanto tempo guardar os documentos?", "Pelo MROSC, por 10 anos contados da apresentação da prestação de contas.")])

guia_page("gestao-e-governanca",
  "Gestão e governança para OSCs – Tranx Social",
  "Boas práticas de gestão para associações e ONGs: planejamento, assembleias e atas, conselho fiscal, voluntariado (Lei 9.608/1998) e LGPD.",
  "Boa governança dá segurança à diretoria e confiança a quem apoia a organização. Veja as práticas mais importantes, sem burocracia desnecessária.",
  """<h2>Planejamento simples</h2>
<p>Uma vez por ano, reúna a diretoria e responda: qual problema a OSC resolve, para quem, quais resultados queremos neste ano e de quanto dinheiro precisamos. Uma página bem feita vale mais que um plano longo que ninguém lê.</p>
<h2>Assembleias e atas</h2>
<ul>
<li>Siga os prazos e a forma de convocação previstos no estatuto.</li>
<li>Registre em ata as decisões importantes: eleição, aprovação de contas, mudanças no estatuto.</li>
<li>Leve ao cartório as atas que alteram o estatuto ou a diretoria.</li>
</ul>
<h2>Conselho fiscal</h2>
<p>Se o estatuto prevê um conselho fiscal, ele deve analisar as contas e emitir parecer antes da assembleia. É uma proteção para a diretoria.</p>
<h2>Voluntariado</h2>
<p>A Lei 9.608/1998 exige um <b>termo de adesão</b> assinado por cada voluntário, descrevendo a atividade. Isso evita que o trabalho voluntário seja confundido com vínculo de emprego. Despesas do voluntário podem ser reembolsadas, desde que comprovadas. As horas doadas também devem ser registradas na contabilidade pelo valor justo: use a <a href="/calculadoras/trabalho-voluntario/">calculadora do trabalho voluntário</a>.</p>
<h2>Proteção de dados (LGPD)</h2>
<ul>
<li>Colete só os dados necessários dos beneficiários e doadores.</li>
<li>Guarde fichas em local seguro e limite quem tem acesso.</li>
<li>Peça autorização por escrito para uso de imagem, principalmente de crianças e adolescentes, com a assinatura do responsável.</li>
</ul>""",
  [("Diretor de OSC pode receber salário?", "Pode, desde que o estatuto permita e a remuneração seja compatível com o mercado. Algumas certificações e qualificações têm regras próprias sobre isso, então confira antes."),
   ("Voluntário precisa assinar algum documento?", "Sim, o termo de adesão previsto na Lei 9.608/1998, com a descrição da atividade e a declaração de que não há vínculo empregatício."),
   ("Com que frequência fazer assembleia?", "Pelo menos uma vez por ano, para aprovar as contas, e sempre que o estatuto exigir, como nas eleições.")])

guia_page("ferramentas-gratuitas",
  "Ferramentas digitais gratuitas para ONGs – Tranx Social",
  "Programas que oferecem tecnologia gratuita para OSCs: Google para Organizações sem Fins Lucrativos (Workspace e Ad Grants), Microsoft, Canva e TechSoup, e como usar IA no dia a dia.",
  "Várias empresas de tecnologia oferecem ferramentas gratuitas ou com grande desconto para organizações sem fins lucrativos. Veja as principais e como aproveitá-las.",
  """<h2>Programas para organizações sem fins lucrativos</h2>
<table><tr><th>Programa</th><th>O que oferece</th></tr>
<tr><td>Google para Organizações sem Fins Lucrativos</td><td>Google Workspace gratuito (e-mail com o domínio da OSC, Drive, Meet) e o Google Ad Grants, com crédito mensal para anúncios na busca do Google.</td></tr>
<tr><td>Microsoft para Organizações sem Fins Lucrativos</td><td>Doações e descontos em Microsoft 365 e créditos de nuvem.</td></tr>
<tr><td>Canva para Organizações sem Fins Lucrativos</td><td>Canva Pro gratuito para criar posts, relatórios e apresentações.</td></tr>
<tr><td>TechSoup Brasil</td><td>Faz a validação da OSC para vários desses programas e oferece softwares com desconto.</td></tr></table>
<p>Em geral, é preciso ter CNPJ ativo e comprovar a natureza sem fins lucrativos. A validação costuma levar alguns dias.</p>
<h2>Como a inteligência artificial pode ajudar</h2>
<ul>
<li><b>Escrever projetos</b>: use a IA para organizar ideias, revisar o texto e adaptar uma proposta a editais diferentes. Sempre revise e confira os dados.</li>
<li><b>Relatórios</b>: transforme anotações e números em relatórios claros para financiadores.</li>
<li><b>Comunicação</b>: crie legendas para redes sociais, e-mails para doadores e roteiros de vídeo.</li>
<li><b>Planilhas</b>: peça fórmulas para controlar doações, estoque de doações e frequência.</li>
</ul>
<p>Cuidado: não coloque dados pessoais de beneficiários em ferramentas de IA públicas.</p>""",
  [("ONG pode ter e-mail profissional de graça?", "Sim. Pelo Google para Organizações sem Fins Lucrativos, a OSC validada recebe o Google Workspace gratuito, com e-mail no próprio domínio."),
   ("O que é o Google Ad Grants?", "É um programa do Google que oferece crédito mensal para anúncios na busca às organizações sem fins lucrativos aprovadas. É uma boa forma de atrair voluntários e doadores."),
   ("É seguro usar IA para escrever projetos?", "Sim, como apoio. A IA ajuda a estruturar e revisar, mas os dados, as metas e o orçamento devem ser conferidos por quem conhece a realidade da OSC.")])

guia_page("plano-de-negocios",
  "Plano de negócios simples para OSCs e projetos sociais: modelo prático – Tranx Social",
  "Modelo simples de plano de negócios para OSCs e projetos sociais: 8 perguntas, exemplo preenchido, orçamento fácil e como mostrar a credibilidade da OSC a empresas e ao poder público.",
  "Plano de negócios parece coisa de empresa grande, mas uma OSC pequena consegue fazer o seu em uma tarde. Basta responder 8 perguntas, em linguagem simples, numa folha só.",
  """<h2>Para que serve</h2>
<p>O plano ajuda a OSC a saber <b>o que faz, para quem, quanto custa e de onde vem o dinheiro</b>. Com ele em mãos, fica mais fácil conversar com a prefeitura, com empresas e com doadores, e escrever projetos para editais, porque as perguntas são quase sempre as mesmas.</p>
<p>Não precisa de consultor nem de palavras difíceis. Reúna duas ou três pessoas da diretoria e da equipe, pegue papel e caneta e responda as perguntas abaixo.</p>
<h2>As 8 perguntas</h2>
<table><tr><th>Pergunta</th><th>Dica para responder</th></tr>
<tr><td>1. Qual problema a gente quer resolver?</td><td>Em uma ou duas frases. Se tiver um número, melhor (ex.: quantas crianças do bairro estão fora da escola).</td></tr>
<tr><td>2. Quem a gente atende?</td><td>Idade, bairro e quantas pessoas por mês ou por ano.</td></tr>
<tr><td>3. O que a gente faz?</td><td>As atividades, com frequência e local (ex.: aulas de reforço, 3 vezes por semana, na sede).</td></tr>
<tr><td>4. O que muda na vida das pessoas?</td><td>O resultado que se espera ver (ex.: melhorar as notas, conseguir emprego).</td></tr>
<tr><td>5. Como a gente sabe que deu certo?</td><td>2 ou 3 números fáceis de anotar todo mês (ex.: presença, notas no boletim).</td></tr>
<tr><td>6. Quem faz o trabalho?</td><td>Equipe paga, voluntários e parceiros (escola, igreja, comércio do bairro).</td></tr>
<tr><td>7. Quanto custa por ano?</td><td>Some os gastos de um ano (veja a conta abaixo).</td></tr>
<tr><td>8. De onde vem o dinheiro?</td><td>As fontes de hoje e as que a OSC quer buscar, com o valor de cada uma.</td></tr></table>
<h2>Exemplo preenchido</h2>
<p>Uma associação de bairro (exemplo fictício) que oferece reforço escolar:</p>
<ol>
<li><b>Problema</b>: muitas crianças do bairro terminam o 5º ano sem saber ler bem.</li>
<li><b>Quem atende</b>: 40 crianças de 7 a 11 anos, da escola municipal do bairro.</li>
<li><b>O que faz</b>: reforço de leitura e matemática, 3 tardes por semana, na sede da associação.</li>
<li><b>O que muda</b>: as crianças leem melhor e passam de ano.</li>
<li><b>Como saber</b>: presença nas aulas, nota de leitura no começo e no fim do ano e quantas passaram de ano.</li>
<li><b>Quem faz</b>: 1 educadora contratada, 6 voluntários e a escola, que indica as crianças.</li>
<li><b>Quanto custa</b>: cerca de R$ 60 mil por ano (R$ 1.500 por criança).</li>
<li><b>De onde vem</b>: edital da prefeitura (50%), doações do IR pelo fundo da criança (30%) e bazar e doações mensais (20%).</li>
</ol>
<h2>Quatro complementos que fortalecem o plano</h2>
<p>Com as 8 respostas prontas, vale acrescentar estas quatro partes. Cada uma cabe em poucas linhas.</p>
<h3>1. A frase da missão</h3>
<p>Junte as respostas 2, 3 e o lugar onde a OSC atua em uma frase só, fácil de lembrar. Um jeito simples: <i>"Nós [fazemos o quê] para [quem], por meio de [como], em [onde]."</i> No exemplo: "Ajudamos crianças de 7 a 11 anos a ler e calcular bem, com reforço escolar gratuito, no bairro onde vivem." Se quiser, escreva também os valores da OSC, um por linha, com uma frase explicando cada um.</p>
<h3>2. O que ajuda e o que atrapalha</h3>
<p>Desenhe quatro quadros numa folha:</p>
<table><tr><th></th><th>Ajuda</th><th>Atrapalha</th></tr>
<tr><td><b>Dentro da OSC</b></td><td>Pontos fortes (ex.: voluntários fiéis, boa fama no bairro)</td><td>Pontos fracos (ex.: depende de uma pessoa só, sem sede própria)</td></tr>
<tr><td><b>Fora da OSC</b></td><td>Oportunidades (ex.: edital novo, empresa chegando ao bairro)</td><td>Ameaças (ex.: corte de verba, troca de gestão na prefeitura)</td></tr></table>
<p>Esse quadro ajuda a decidir o que fazer primeiro e mostra ao financiador que a OSC conhece a própria realidade. Em livros de gestão ele aparece com o nome de análise FOFA ou SWOT.</p>
<h3>3. Metas com número e prazo</h3>
<p>Troque "melhorar a leitura" por "até dezembro, 30 das 40 crianças lendo um texto simples sem ajuda". Uma boa meta diz <b>o quê</b>, <b>quanto</b> e <b>até quando</b>, e é possível de alcançar. Depois, faça um calendário simples: as principais atividades nas linhas, os meses nas colunas, e marque com um X quando cada uma acontece. Anote também o que vai provar que foi feita (lista de presença, fotos, boletim).</p>
<h3>4. E quando o dinheiro do projeto acabar?</h3>
<p>Financiadores sempre perguntam isso. Diga o que continua depois do fim do apoio e quem vai pagar: outra fonte já em conversa, renda própria, parceria com a escola ou a prefeitura. Liste também os principais riscos e o que a OSC fará se cada um acontecer.</p>
<h2>A conta do orçamento, sem complicação</h2>
<p>Faça uma lista com tudo o que a OSC gasta em um ano, em três grupos:</p>
<ul>
<li><b>Pessoas</b>: salários da equipe. Para quem é CLT, some também <a href="/calculadoras/ferias/">férias com 1/3</a>, <a href="/calculadoras/decimo-terceiro/">13º</a> e FGTS: juntos, dão perto de 30% a mais sobre os salários do ano. Se a OSC não tiver isenção do INSS patronal, o custo é maior; confirme com o contador.</li>
<li><b>Atividades</b>: material, lanche, transporte, tudo o que é usado com o público.</li>
<li><b>Casa</b>: aluguel, água, luz, internet, contador, tarifas.</li>
</ul>
<p>Depois, divida o total pelo número de pessoas atendidas. Esse é o <b>custo por pessoa</b>, um número que doadores e financiadores gostam de ver.</p>
<p>Não esqueça o trabalho dos voluntários: ele não custa dinheiro, mas tem valor. Use a <a href="/calculadoras/trabalho-voluntario/">calculadora do trabalho voluntário</a> para mostrar quanto a OSC gastaria se pagasse por ele.</p>
<h2>Três cuidados com o dinheiro</h2>
<ol>
<li><b>Não depender de uma fonte só.</b> Se mais da metade do dinheiro vem de um único lugar, procure outras fontes (veja o <a href="/osc/guias/captacao-de-recursos/">guia de captação</a>).</li>
<li><b>Contar com atrasos.</b> Repasses de editais e da prefeitura costumam atrasar. Anote mês a mês quanto entra e quanto sai para ver quando vai faltar.</li>
<li><b>Guardar um pouco.</b> Aos poucos, tente juntar o equivalente a 3 meses de gastos fixos para passar pelos meses difíceis.</li>
</ol>
<h2>Como mostrar que a OSC é séria</h2>
<p>O plano é para dentro e para fora da OSC. Empresas e órgãos públicos só apoiam quando confiam que o dinheiro será bem usado. Cada um olha para coisas diferentes:</p>
<table><tr><th>Quem</th><th>O que quer ver</th></tr>
<tr><td>Empresas e institutos</td><td>Resultados com números e histórias reais, relação com a causa ou com a comunidade onde a empresa atua, uso correto do dinheiro e como a marca da empresa vai aparecer.</td></tr>
<tr><td>Prefeitura, estado e União</td><td>Documentos e certidões em dia, tempo de existência, experiência comprovada na atividade, metas claras e capacidade de prestar contas (veja o <a href="/osc/guias/mrosc/">guia do MROSC</a>).</td></tr>
<tr><td>Doadores pessoas físicas</td><td>O que a OSC faz, quem ela atende, fotos e depoimentos, e como acompanhar o uso da doação.</td></tr></table>
<h3>O que comprova a seriedade</h3>
<ul>
<li>CNPJ ativo, estatuto e ata da diretoria atual registrados, com mandato em dia (veja o <a href="/osc/guias/regularizacao/">checklist de regularização</a>).</li>
<li>Certidões negativas válidas: federal, FGTS, trabalhista, estadual e municipal.</li>
<li>Conta bancária em nome da OSC e balanço anual assinado por contador.</li>
<li>Relatório do último ano, mesmo simples: quantas pessoas atendeu, o que foi feito, quanto gastou, fotos e depoimentos.</li>
<li>Registro no conselho municipal da área (como o CMDCA ou o CMAS) e cadastro no Mapa das OSCs, do Ipea.</li>
<li>Cartas ou declarações de parceiros, como a escola, o posto de saúde ou empresas que já apoiaram.</li>
<li>Prestações de contas anteriores aprovadas, se a OSC já teve parcerias.</li>
<li>Um site ou página nas redes com as informações básicas, contatos e os relatórios publicados.</li>
</ul>
<h3>Como apresentar</h3>
<ol>
<li>Monte uma <b>apresentação curta</b> a partir das 8 respostas: uma página ou até 10 slides. Uma ordem que funciona: a história da OSC numa linha do tempo, o bairro ou a região onde atua, a missão, o que faz, quem faz parte (equipe, voluntários, parceiros), de onde vem e para onde vai o dinheiro (dois gráficos de pizza, em %), as metas, o custo, o que está pedindo e os contatos. Use as cores e o logo da OSC.</li>
<li><b>Peça algo concreto</b>: "R$ 12 mil para o material e o lanche das 40 crianças por um ano", e não só "precisamos de ajuda".</li>
<li><b>Mostre números e uma história</b>: um dado (ex.: 32 das 40 crianças passaram de ano) e o relato de uma pessoa atendida, com autorização.</li>
<li><b>Tenha uma pasta pronta</b>, física e digital, com os documentos e certidões acima, para enviar no mesmo dia em que pedirem.</li>
<li><b>Depois do apoio, preste contas</b> ao financiador, mesmo quando ele não exigir: um relatório simples com fotos faz ele voltar a apoiar.</li>
</ol>
<h2>Depois de pronto</h2>
<ul>
<li>Leia o plano com a diretoria e aprove em reunião (pode ficar registrado em ata).</li>
<li>Revise uma vez por ano, quando fizer o planejamento e a prestação de contas (veja o <a href="/osc/guias/gestao-e-governanca/">guia de gestão</a>).</li>
<li>Use as respostas para escrever projetos: problema, público, atividades, resultados e orçamento aparecem em quase todo edital.</li>
</ul>""",
  [("Como convencer uma empresa a apoiar a OSC?", "Mostre resultados com números e histórias reais, peça um valor concreto para algo específico, tenha os documentos e certidões prontos para enviar e, depois do apoio, preste contas mesmo que a empresa não peça."),
   ("OSC precisa ter plano de negócios?", "Não é obrigatório por lei, mas ajuda muito. Editais e doadores pedem quase sempre as mesmas informações que estão no plano."),
   ("Precisa de um consultor para fazer?", "Não. Com as 8 perguntas deste guia, a própria diretoria consegue montar uma primeira versão. Se a OSC crescer, um contador com experiência no terceiro setor pode ajudar a detalhar o orçamento."),
   ("Qual a diferença entre plano de negócios e plano de trabalho?", "O plano de trabalho é de um projeto específico de uma parceria, com prazo e orçamento próprios. O plano de negócios é da OSC inteira e mostra como ela se mantém ao longo dos anos."),
   ("OSC pode ter lucro?", "A OSC pode terminar o ano com sobra de dinheiro, mas não pode dividir essa sobra entre associados ou diretores. Ela deve ser usada nas atividades da própria OSC.")])


# ---------------- OSCs ----------------
write("/osc/", head("Tranx Social – Guias e informações para OSCs",
  "Guias gratuitos para organizações da sociedade civil: plano de negócios, regularização, captação de recursos, MROSC, prestação de contas, gestão e ferramentas digitais.", "/osc/") +
"""<main class="container">
<section class="hero"><h1>Tranx Social: informação para quem transforma comunidades</h1>
<p>Guias gratuitos e em linguagem simples para associações, institutos e fundações organizarem a gestão, captarem recursos e firmarem parcerias.</p></section>
<h2 style="font-size:22px;margin:8px 0 4px">Guias práticos</h2>
<p style="color:var(--muted);margin-bottom:8px">Orientações gratuitas para resolver os desafios mais comuns das OSCs.</p>
<div class="grid">""" + "".join(f'<a class="card" href="/osc/guias/{s_}/"><div class="icon">{i}</div><h3>{n}</h3><p>{d}</p></a>' for s_, i, n, d in GUIAS) + """</div>
<h2 style="font-size:22px;margin:24px 0 4px">Ferramentas</h2>
<div class="grid"><a class="card" href="/calculadoras/trabalho-voluntario/"><div class="icon">🙌</div><h3>Calculadora do trabalho voluntário</h3><p>Calcule o valor justo das horas voluntárias para registrar na contabilidade, como pede a ITG 2002.</p></a>
<a class="card" href="/calculadoras/doacao-imposto-de-renda/"><div class="icon">🤝</div><h3>Doação do Imposto de Renda</h3><p>Mostre aos apoiadores quanto do IR eles podem destinar à sua OSC sem custo extra.</p></a>
<a class="card" href="/calculadoras/rescisao/"><div class="icon">📄</div><h3>Custos da equipe do projeto</h3><p>Férias, 13º e rescisão da equipe CLT precisam estar previstos no orçamento das parcerias. Calcule cada verba.</p></a>
<a class="card" href="/osc/cadastro-doacao/"><div class="icon">📝</div><h3>Cadastre sua OSC na lista de doação</h3><p>OSCs com projeto aprovado no conselho da criança ou do idoso podem aparecer como sugestão para quem doa parte do IR.</p></a></div>
<article class="content">
<h2>Checklist rápido: sua OSC está pronta para captar recursos?</h2>
<ul>
<li>☐ Estatuto e ata da diretoria atual registrados em cartório, com mandato válido</li>
<li>☐ CNPJ ativo e com dados atualizados</li>
<li>☐ Certidões federal, FGTS, trabalhista, estadual e municipal em dia</li>
<li>☐ Registro nos conselhos municipais da sua área de atuação (CMDCA, CMAS etc.)</li>
<li>☐ Conta bancária em nome da OSC e contador que conhece o terceiro setor</li>
<li>☐ Relatório anual com números, fotos e depoimentos</li>
<li>☐ Pelo menos um projeto pronto, com metas, orçamento e cronograma</li>
</ul>
<p>Faltou algum item? Os guias acima explicam cada um.</p>
<h2>Para quem quer apoiar uma OSC</h2>
<p>Você pode destinar até 6% do seu Imposto de Renda a projetos sociais sem pagar nada a mais. <a href="/calculadoras/doacao-imposto-de-renda/">Calcule quanto você pode doar</a>.</p>
<h2>Onde buscar apoio especializado</h2>
<p>Este espaço é informativo e não presta consultoria. Para orientação sobre o caso da sua organização, procure um contador ou advogado com experiência no terceiro setor, o conselho municipal da sua área de atuação ou institutos especializados em apoio a OSCs da sua região.</p>
<p style="color:var(--muted);font-size:14px">As informações destes guias são gerais e podem mudar com a legislação. Confira sempre as normas atuais.</p>
</article>
</main>
""" + FOOT)

# ---------------- Home ----------------
cards = "".join(f'<a class="card" href="/calculadoras/{s}/"><div class="icon">{i}</div><h2>{n}</h2><p>{d}</p></a>' for s, i, n, d in CALCS)
site_ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Tranx Calculadoras", "url": SITE + "/calculadoras/", "inLanguage": "pt-BR"}
write("/calculadoras/", head("Calculadoras Trabalhistas e Financeiras 2026 – Tranx",
  "Calculadoras grátis e atualizadas para 2026: salário líquido, rescisão, férias, 13º salário, CLT x PJ e juros compostos. Com a nova isenção do IR.", "/calculadoras/", ld(site_ld)) +
f"""<main class="container">
<div class="breadcrumb"><a href="/">Tranx</a> › Calculadoras</div>
<section class="hero" style="padding-top:20px"><h1>Calculadoras trabalhistas e financeiras</h1>
<p>Simule salário líquido, rescisão, férias, 13º e mais, grátis e já com as tabelas de 2026 e a nova isenção do Imposto de Renda para quem ganha até R$ 5 mil.</p></section>
<div class="grid">{cards}</div>
<a class="card" href="/osc/" style="margin-bottom:28px;border-color:rgba(0,137,122,.35);background:linear-gradient(135deg,#ecfaf7,#eef4ff)"><div class="icon">💚</div><h2>Tranx Social: guias para OSCs</h2><p>Informações gratuitas para organizações da sociedade civil sobre regularização, captação de recursos, parcerias com o poder público e prestação de contas.</p></a>
<article class="content">
<h2>Atualizadas com as regras de 2026</h2>
<p>Todas as calculadoras usam a tabela do INSS de 2026 (teto de R$ 8.475,55), a tabela do Imposto de Renda e a redução criada pela Lei 15.270/2025, que zera o imposto de quem recebe até R$ 5.000 por mês.</p>
<p>Os resultados são estimativas para orientação e não substituem o cálculo oficial da empresa, do contador ou de um advogado.</p>
</article>
</main>
""" + FOOT)


# A página inicial (index.html na raiz) é mantida à mão, com o visual original da Tranx.
# Este gerador não a sobrescreve.

# Redirecionamentos dos endereços antigos (antes de /calculadoras/)
for s_, *_ in CALCS[:7]:  # só os endereços antigos
    novo = f"/calculadoras/{s_}/"
    d = os.path.join(OUT, s_)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><title>Página movida</title>
<link rel="canonical" href="{SITE}{novo}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={novo}">
<script>location.replace("{novo}")</script></head><body><p>Esta página mudou para <a href="{novo}">{SITE}{novo}</a>.</p></body></html>""")

# ---------------- Sobre / Privacidade / 404 ----------------
write("/sobre/", head("Sobre e contato – Tranx", "Conheça a Tranx e fale conosco.", "/sobre/") +
"""<main class="container"><section class="hero"><h1>Sobre a Tranx</h1></section>
<article class="content">
<p>A Tranx une tecnologia, inteligência artificial e impacto social. O site reúne três frentes: calculadoras trabalhistas e financeiras gratuitas, guias para organizações da sociedade civil (a Tranx Social) e a consultoria da Tranx para empresas.</p>
<h2>Tranx Calculadoras</h2>
<p>São """ + str(len(CALCS)) + """ calculadoras gratuitas para trabalhadores, profissionais autônomos e famílias: salário líquido, rescisão, férias, 13º salário, CLT x PJ, hora extra, seguro-desemprego, FGTS, IPVA, imposto sobre dividendos, doação do Imposto de Renda e outras. Cada calculadora traz, além da conta, a explicação da regra e as perguntas mais comuns sobre o tema.</p>
<p>Os cálculos são feitos no seu navegador e os valores que você digita não são guardados. Veja os detalhes na <a href="/privacidade/">política de privacidade</a>.</p>
<h2>Quem é responsável pelo conteúdo</h2>
<p>A Tranx é responsável pelos textos, pelas calculadoras e pelas correções deste site. Usamos inteligência artificial para escrever, programar e revisar as páginas. Dúvidas e correções chegam pelo e-mail <a href="mailto:contato@tranx.com.br">contato@tranx.com.br</a>.</p>
<h2>De onde vêm os números</h2>
<p>As contas seguem a legislação trabalhista e tributária brasileira e as tabelas oficiais em vigor: a tabela do INSS publicada pelo Ministério da Previdência e pelo Ministério da Fazenda, a tabela do Imposto de Renda da Receita Federal (com a redução da Lei 15.270/2025), a CLT e as regras do FGTS e do seguro-desemprego. Cada calculadora traz, no fim da página, os links para as fontes oficiais e a data da última revisão.</p>
<h2>Como conferimos os valores</h2>
<ul>
<li><b>Leitura da fonte:</b> comparamos os valores das calculadoras com o que está publicado pelo governo, como leis, decretos e tabelas. Quando um dado vem da imprensa, como no IPVA de alguns estados, a página avisa.</li>
<li><b>Frequência:</b> uma rotina automática procura mudanças toda semana. Em dezembro e janeiro, quando sai a maioria das tabelas novas, ela roda nos dias úteis.</li>
<li><b>Contas:</b> cada mudança de valor tem os cálculos refeitos e passa por uma segunda revisão, feita por outra inteligência artificial, antes de ir ao ar.</li>
</ul>
<p>Os resultados são estimativas e podem ser diferentes do holerite ou da rescisão por causa de acordos coletivos, médias, faltas e benefícios. Eles não substituem a orientação de um contador, advogado ou do órgão responsável.</p>
<h2>Tranx Social</h2>
<p>A <a href="/osc/">Tranx Social</a> publica guias gratuitos para associações, fundações e outras organizações da sociedade civil: regularização, captação de recursos, parcerias pelo MROSC, prestação de contas, gestão e governança e ferramentas digitais gratuitas. A Tranx também mantém uma lista de OSCs com projetos aprovados nos conselhos de direitos, para quem quer destinar parte do Imposto de Renda.</p>
<h2>Consultoria em IA e processos</h2>
<p>Para empresas, a Tranx oferece diagnóstico de oportunidades de automação com inteligência artificial, mapeamento e redesenho de processos e orientação em governança de IA e segurança da informação (ISO 42001 e ISO 27001). Escreva para o e-mail abaixo e conte o seu desafio.</p>
<h2>Anúncios</h2>
<p>O site é gratuito e se mantém com anúncios do Google AdSense. Os anúncios são escolhidos pelo Google e não influenciam os cálculos nem os textos.</p>
<h2>Correções</h2>
<p>Se você encontrar um valor errado ou uma regra desatualizada, escreva para o e-mail abaixo com a página e o exemplo. Conferimos a regra na fonte oficial e corrigimos a página.</p>
<h2>Contato</h2>
<p>Dúvidas, sugestões de calculadora, correções ou consultoria: escreva para <a href="mailto:contato@tranx.com.br">contato@tranx.com.br</a>.</p>
</article></main>
""" + FOOT)

write("/termos/", head("Termos de uso – Tranx", "Condições de uso das calculadoras e dos conteúdos da Tranx.", "/termos/") +
"""<main class="container"><section class="hero"><h1>Termos de uso</h1><p>Última atualização: dezembro de 2026.</p></section>
<article class="content">
<h2>O que é a Tranx</h2>
<p>A Tranx oferece, de graça, calculadoras trabalhistas e financeiras e guias informativos para organizações da sociedade civil. Ao usar o site, você concorda com estes termos.</p>
<h2>Resultados são estimativas</h2>
<p>As calculadoras seguem a legislação brasileira e as tabelas oficiais em vigor na data da última atualização. Os resultados são estimativas e podem ser diferentes do valor do holerite, da rescisão ou da declaração, por causa de acordos coletivos, médias, faltas, benefícios ou mudanças na lei. Eles não substituem a orientação de um contador, advogado ou do órgão responsável.</p>
<h2>Assistente de IA</h2>
<p>A explicação e as respostas do chat geradas por inteligência artificial são um apoio para entender os resultados e as regras e podem conter erros. Confira sempre os números com a calculadora e com as fontes oficiais.</p>
<h2>Conteúdo para OSCs</h2>
<p>Os guias da Tranx Social são informativos e não constituem consultoria. A lista de OSCs para doação do Imposto de Renda traz dados informados pelas próprias organizações. A Tranx confere o CNPJ, mas não garante a atuação de cada entidade: verifique antes de doar.</p>
<h2>Anúncios e links de parceiros</h2>
<p>O site é mantido por anúncios do Google AdSense e pode ter links de parceiros. Os anúncios são escolhidos pelo Google e não representam recomendação da Tranx.</p>
<h2>Uso do conteúdo</h2>
<p>Você pode usar os resultados para fins pessoais e compartilhar links das páginas. A cópia integral dos textos ou das calculadoras para outros sites não é permitida sem autorização.</p>
<h2>Responsabilidade</h2>
<p>A Tranx não se responsabiliza por decisões tomadas apenas com base nos resultados do site. Se encontrar um erro, avise pelo e-mail <a href="mailto:contato@tranx.com.br">contato@tranx.com.br</a> para que possamos corrigir.</p>
<h2>Privacidade</h2>
<p>O tratamento de dados e o uso de cookies estão descritos na <a href="/privacidade/">política de privacidade</a>.</p>
</article></main>
""" + FOOT)

write("/privacidade/", head("Política de privacidade – Tranx", "Política de privacidade e de cookies da Tranx Calculadoras.", "/privacidade/") +
"""<main class="container"><section class="hero"><h1>Política de privacidade</h1><p>Última atualização: dezembro de 2026.</p></section>
<article class="content">
<h2>Dados que você digita</h2>
<p>Os valores informados nas calculadoras são processados apenas no seu navegador e não são armazenados. Se você pedir a explicação do assistente de IA, o resultado exibido é enviado ao serviço Gemini, do Google, só para gerar a resposta.</p>
<p>No chat de dúvidas (botão "Dúvidas?"), as perguntas que você escreve e a página em que você está são enviadas ao serviço Gemini, do Google, só para gerar a resposta. A Tranx não guarda as conversas: elas ficam apenas na aba do seu navegador até você fechá-la. No nível gratuito da Gemini, o Google pode usar esse conteúdo para melhorar os próprios serviços, por isso não escreva CPF, documentos ou outros dados pessoais no chat.</p>
<h2>Cadastro de OSCs</h2>
<p>As organizações que se cadastram na lista de sugestões da doação do Imposto de Renda informam dados da entidade e de um responsável. O nome da OSC, a cidade, a causa, o conselho, o projeto, o site e a descrição são publicados na lista. O nome e o e-mail do responsável não são publicados e servem só para contato sobre o cadastro. O CNPJ é conferido em base pública da Receita Federal. Os dados ficam armazenados na Cloudflare e podem ser removidos a qualquer momento a pedido da OSC. Cadastros que não forem aprovados nem rejeitados são apagados automaticamente, em regra 90 dias após o envio.</p>
<h2>Cookies e publicidade</h2>
<p>Este site pode usar o Google Analytics para medir o número de visitas e o Google AdSense para exibir anúncios. Esses serviços podem usar cookies para mostrar anúncios com base em visitas anteriores a este e a outros sites.</p>
<p>O Google usa cookies de publicidade que permitem a ele e a seus parceiros veicular anúncios com base nas suas visitas. Você pode desativar a publicidade personalizada nas <a href="https://adssettings.google.com" rel="nofollow">configurações de anúncios do Google</a>. Saiba mais sobre como o Google usa dados em <a href="https://policies.google.com/technologies/partner-sites" rel="nofollow">policies.google.com/technologies/partner-sites</a>.</p>
<h2>Seus direitos (LGPD)</h2>
<p>Você pode pedir informações sobre seus dados ou a exclusão deles pelo e-mail <a href="mailto:contato@tranx.com.br">contato@tranx.com.br</a>.</p>
<h2>Links externos</h2>
<p>Algumas páginas podem ter links de parceiros. Se você contratar um serviço por esses links, podemos receber uma comissão, sem custo extra para você.</p>
</article></main>
""" + FOOT)

open(os.path.join(OUT, "404.html"), "w").write(head("Página não encontrada – Tranx", "Página não encontrada.", "/404.html") +
f"""<main class="container"><section class="hero"><h1>Página não encontrada</h1><p>Escolha uma das nossas calculadoras:</p></section><div class="grid">{cards}</div></main>""" + FOOT)


# ---------------- Salário líquido por valor (páginas de casos específicos) ----------------


for i, v in enumerate(SALARIOS):
    b = float(v)
    inss = _inss(b)
    linhas = []
    for dep in (0, 1, 2):
        ir, base, simpl = _irrf(b, inss, dep)
        linhas.append((dep, ir, b - inss - ir, base, simpl))
    ir0, liq0, base0, simpl0 = linhas[0][1], linhas[0][2], linhas[0][3], linhas[0][4]
    aliq = (inss + ir0) / b * 100
    nome = _brl0(b)
    minimo = " (salário mínimo de 2026)" if v == 1621 else ""
    if b <= 5000:
        frase_ir = "Como o salário é de até R$ 5.000, a redução criada pela Lei 15.270/2025 zera o Imposto de Renda." if ir0 == 0 else ""
    elif b <= 7350:
        frase_ir = "Como o salário fica entre R$ 5.000 e R$ 7.350, a Lei 15.270/2025 dá uma redução parcial no Imposto de Renda."
    else:
        frase_ir = "Acima de R$ 7.350 não há redução da Lei 15.270/2025, e o imposto segue a tabela normal."
    teto = " Como o salário passa do teto de R$ 8.475,55, o INSS fica no valor máximo." if b > 8475.55 else ""
    tabela = "".join(f"<tr><td>{'Sem dependentes' if d == 0 else str(d) + ' dependente' + ('s' if d > 1 else '')}</td><td>{_brl(irv)}</td><td><b>{_brl(lq)}</b></td></tr>" for d, irv, lq, _, _ in linhas)
    viz = [x for x in SALARIOS if x != v]
    viz = sorted(viz, key=lambda x: abs(x - v))[:6]
    viz_html = "".join(f'<a class="card" href="{sal_slug(x)}"><h3>Salário de {_brl0(float(x))}</h3><p>Líquido: {_brl(float(x) - _inss(float(x)) - _irrf(float(x), _inss(float(x)))[0])}</p></a>' for x in sorted(viz))
    title = f"Salário de {nome} em 2026: líquido de {_brl(liq0)} na conta"
    desc = f"Quem ganha {nome} brutos em 2026 recebe cerca de {_brl(liq0)} líquidos. Veja o desconto de INSS ({_brl(inss)}) e de Imposto de Renda, com e sem dependentes."
    faq = [(f"Quanto é o líquido de um salário de {nome} em 2026?", f"Sem dependentes e sem outros descontos, o salário líquido é de {_brl(liq0)}. O INSS desconta {_brl(inss)} e o Imposto de Renda, {_brl(ir0)}."),
           (f"Quem ganha {nome} paga Imposto de Renda em 2026?", f"{'Não. ' if ir0 == 0 else 'Sim. '}Sem dependentes, o imposto retido é de {_brl(ir0)} por mês. {frase_ir}".strip()),
           ("O vale-transporte entra nessa conta?", "Não. A empresa pode descontar até 6% do salário básico para o vale-transporte. Use a calculadora completa e informe esse valor em Outros descontos.")]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Tranx", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Salário líquido", "item": SITE + "/calculadoras/salario-liquido/"},
        {"@type": "ListItem", "position": 3, "name": nome, "item": SITE + sal_slug(v)}]}
    body = f"""<main class="container">
<div class="breadcrumb"><a href="/">Tranx</a> › <a href="/calculadoras/salario-liquido/">Salário líquido</a> › {nome}</div>
<section class="hero"><h1>Salário líquido de {nome} em 2026</h1><p>Quem tem carteira assinada e ganha {nome} brutos{minimo} recebe cerca de <b style="color:#00e6c8;white-space:nowrap">{_brl(liq0)}</b> por mês, depois do INSS e do Imposto de Renda.</p></section>
<div class="calc">
<div class="panel">
<div class="result-big"><div class="label">Salário líquido (sem dependentes)</div><div class="value">{_brl(liq0)}</div></div>
<table class="breakdown">
<tr><td>Salário bruto</td><td>{_brl(b)}</td></tr>
<tr class="neg"><td>INSS</td><td>- {_brl(inss)}</td></tr>
<tr class="neg"><td>Imposto de Renda (IRRF)</td><td>- {_brl(ir0)}</td></tr>
<tr class="total"><td>Salário líquido</td><td>{_brl(liq0)}</td></tr>
<tr><td>Alíquota efetiva total</td><td>{f"{aliq:.1f}".replace(".", ",")}%</td></tr>
</table>
</div>
<div class="panel">
<h2>Com dependentes</h2>
<table class="breakdown"><tr><td><b>Dependentes</b></td><td><b>IR</b></td><td><b>Líquido</b></td></tr>{tabela}</table>
<p style="margin-top:18px;color:var(--muted);font-size:14px">Tem pensão, vale-transporte ou plano de saúde? Faça a conta completa:</p>
<a class="card" href="/calculadoras/salario-liquido/?bruto={v}" style="margin-top:10px;padding:16px 20px"><h3>Abrir a calculadora com {nome} →</h3><p>Inclua outros descontos e peça a explicação da IA.</p></a>
</div>
</div>
<div class="ad-slot"><!-- ANÚNCIO: bloco AdSense --></div>
<article class="content">
<h2>Como chegamos a {_brl(liq0)}</h2>
<ol>
<li><b>INSS de {_brl(inss)}</b>: a tabela de 2026 é progressiva, com 7,5%, 9%, 12% e 14%, cada faixa aplicada só sobre a parte do salário dentro dela.{teto}</li>
<li><b>Base do Imposto de Renda de {_brl(base0)}</b>: salário menos {'o desconto simplificado de R$ 607,20, que é maior que o INSS' if simpl0 else 'o INSS'}.</li>
<li><b>Imposto de Renda de {_brl(ir0)}</b>: aplicamos a tabela mensal de 2026. {frase_ir}</li>
</ol>
<p>Os valores são estimativas para o trabalhador CLT sem outros descontos. O holerite pode mudar por horas extras, faltas, benefícios ou acordos coletivos.</p>
<h2>Perguntas frequentes</h2>
{"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)}
</article>
<section class="related"><h2>Outros salários</h2><div class="grid" style="padding:0">{viz_html}</div></section>
</main>
"""
    write(sal_slug(v), head(title, desc, sal_slug(v), ld(faq_ld) + "\n" + ld(crumbs), noindex=not INDEXAR_VALORES) + body + FOOT)



# ---------------- Férias e 13º por valor ----------------
def _pagina_valor(kind, v):
    b = float(v); nome = _brl0(b)
    if kind == "ferias":
        ferias = b; terco = b / 3; trib = ferias + terco
        inss = _inss(trib); ir = _irrf(trib, inss)[0]; liq = trib - inss - ir
        f20 = b / 30 * 20; t20 = f20 / 3; trib20 = f20 + t20; ab = b / 30 * 10; abt = ab / 3
        inss20 = _inss(trib20); ir20 = _irrf(trib20, inss20)[0]; liq20 = trib20 + ab + abt - inss20 - ir20
        deps = [(d, trib - inss - _irrf(trib, inss, d)[0]) for d in (0, 1, 2)]
        path = f"/calculadoras/ferias/{v}/"; calc = f"/calculadoras/ferias/?salario={v}"
        h1 = f"Férias de quem ganha {nome} em 2026"
        title = f"Férias com salário de {nome} em 2026: líquido de {_brl(liq)} com 1/3"
        desc = f"Com salário de {nome}, as férias de 30 dias somam {_brl(trib)} brutos com o 1/3 e cerca de {_brl(liq)} líquidos. Veja também quanto recebe vendendo 10 dias."
        intro = f"Com salário de {nome}, 30 dias de férias rendem cerca de <b style=\"color:#00e6c8;white-space:nowrap\">{_brl(liq)}</b> líquidos, já com o 1/3 constitucional."
        big = ("Férias líquidas (30 dias)", liq)
        linhas = [("Férias (30 dias)", ferias, ""), ("1/3 constitucional", terco, ""), ("INSS", inss, "neg"), ("Imposto de Renda (IRRF)", ir, "neg"), ("Total líquido", liq, "total")]
        lado_titulo = "Vendendo 10 dias (abono)"
        lado = f"""<table class="breakdown"><tr><td>Férias (20 dias) + 1/3</td><td>{_brl(trib20)}</td></tr><tr><td>Abono (10 dias) + 1/3</td><td>{_brl(ab + abt)}</td></tr><tr class="neg"><td>INSS + IR</td><td>- {_brl(inss20 + ir20)}</td></tr><tr class="total"><td>Total líquido</td><td>{_brl(liq20)}</td></tr></table><p style="margin-top:12px;color:var(--muted);font-size:14px">O abono não tem desconto de INSS nem de IR, por isso vender 10 dias rende {_brl(liq20 - liq)} a mais.</p>"""
        passos = f"""<li><b>Férias de {_brl(ferias)} + 1/3 de {_brl(terco)}</b>: 30 dias equivalem a um salário, e a Constituição garante um terço a mais.</li>
<li><b>INSS de {_brl(inss)}</b>: aplicado sobre {_brl(trib)}, pela tabela progressiva de 2026.</li>
<li><b>IR de {_brl(ir)}</b>: tabela mensal de 2026 com a redução da Lei 15.270/2025 para rendimentos de até R$ 7.350.</li>"""
        faq = [(f"Quanto recebo de férias ganhando {nome}?", f"Em 30 dias de férias, sem dependentes, o valor líquido é de cerca de {_brl(liq)}: {_brl(trib)} brutos menos {_brl(inss)} de INSS e {_brl(ir)} de IR."),
               ("Vale a pena vender 10 dias de férias?", f"Financeiramente, sim: com salário de {nome} o total líquido passa para {_brl(liq20)}, porque o abono é isento de INSS e IR. Em troca, você descansa só 20 dias."),
               ("Quando as férias são pagas?", "Até 2 dias antes do início do descanso. Atrasar o pagamento obriga a empresa a pagar em dobro.")]
        outros = "Férias com outros salários"
    else:
        total = b; p1 = total / 2; inss = _inss(total); ir = _irrf(total, inss)[0]; p2 = total - p1 - inss - ir; liq = p1 + p2
        deps = [(d, total - inss - _irrf(total, inss, d)[0]) for d in (0, 1, 2)]
        path = f"/calculadoras/decimo-terceiro/{v}/"; calc = f"/calculadoras/decimo-terceiro/?salario={v}&meses=12"
        h1 = f"13º salário de quem ganha {nome} em 2026"
        title = f"13º de {nome} em 2026: líquido de {_brl(liq)} (1ª e 2ª parcela)"
        desc = f"Com salário de {nome}, a 1ª parcela do 13º é de {_brl(p1)} e a 2ª é de cerca de {_brl(p2)}, já com INSS e IR. Total líquido de {_brl(liq)}."
        intro = f"Quem trabalhou o ano todo com salário de {nome} recebe cerca de <b style=\"color:#00e6c8;white-space:nowrap\">{_brl(liq)}</b> líquidos de 13º, divididos em duas parcelas."
        big = ("13º líquido total (12 meses)", liq)
        linhas = [("13º bruto", total, ""), ("1ª parcela (até 30/11)", p1, ""), ("INSS (na 2ª parcela)", inss, "neg"), ("IRRF (na 2ª parcela)", ir, "neg"), ("2ª parcela (até 20/12)", p2, ""), ("Total líquido", liq, "total")]
        lado_titulo = "Trabalhou menos de 12 meses?"
        meses_rows = "".join(f"<tr><td>{m} meses</td><td>{_brl(b / 12 * m - _inss(b / 12 * m) - _irrf(b / 12 * m, _inss(b / 12 * m))[0])}</td></tr>" for m in (3, 6, 9))
        lado = f"""<table class="breakdown"><tr><td><b>Meses trabalhados</b></td><td><b>Líquido</b></td></tr>{meses_rows}</table><p style="margin-top:12px;color:var(--muted);font-size:14px">Cada mês com 15 dias ou mais trabalhados vale 1/12 do salário.</p>"""
        passos = f"""<li><b>1ª parcela de {_brl(p1)}</b>: metade do salário, sem nenhum desconto, paga até 30 de novembro.</li>
<li><b>INSS de {_brl(inss)} e IR de {_brl(ir)}</b>: calculados sobre o 13º inteiro e descontados todos na 2ª parcela. O IR do 13º é separado do salário do mês.</li>
<li><b>2ª parcela de {_brl(p2)}</b>: o restante, pago até 20 de dezembro.</li>"""
        faq = [(f"Quanto é a 2ª parcela do 13º de quem ganha {nome}?", f"Sem dependentes, a 2ª parcela é de cerca de {_brl(p2)}, porque o INSS ({_brl(inss)}) e o IR ({_brl(ir)}) são descontados todos nela."),
               ("Por que a 2ª parcela é menor que a 1ª?", "Porque a 1ª parcela é paga sem descontos. O INSS e o Imposto de Renda do 13º inteiro saem da 2ª parcela."),
               ("Quem ganha até R$ 5 mil paga IR no 13º?", "Em 2026, a redução da Lei 15.270/2025 vale também para o 13º, então quem recebe até R$ 5.000 fica isento.")]
        outros = "13º com outros salários"
    tabela = "".join(f"<tr><td>{'Sem dependentes' if d == 0 else str(d) + ' dependente' + ('s' if d > 1 else '')}</td><td><b>{_brl(x)}</b></td></tr>" for d, x in deps)
    rows = "".join(f'<tr class="{t}"><td>{r}</td><td>{"- " if t == "neg" else ""}{_brl(x)}</td></tr>' for r, x, t in linhas)
    base_path = path.rsplit("/", 2)[0] + "/"
    viz = sorted(sorted([x for x in SALARIOS if x != v], key=lambda x: abs(x - v))[:6])
    viz_html = "".join(f'<a class="card" href="{base_path}{x}/"><h3>Salário de {_brl0(float(x))}</h3><p>Ver o cálculo</p></a>' for x in viz)
    secao = "Férias" if kind == "ferias" else "13º salário"
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Tranx", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": secao, "item": SITE + base_path},
        {"@type": "ListItem", "position": 3, "name": nome, "item": SITE + path}]}
    body = f"""<main class="container">
<div class="breadcrumb"><a href="/">Tranx</a> › <a href="{base_path}">{secao}</a> › {nome}</div>
<section class="hero"><h1>{h1}</h1><p>{intro}</p></section>
<div class="calc">
<div class="panel"><div class="result-big"><div class="label">{big[0]}</div><div class="value">{_brl(big[1])}</div></div><table class="breakdown">{rows}</table></div>
<div class="panel"><h2>{lado_titulo}</h2>{lado}
<h2 style="margin-top:22px">Com dependentes</h2><table class="breakdown">{tabela}</table>
<a class="card" href="{calc}" style="margin-top:16px;padding:16px 20px"><h3>Abrir a calculadora com {nome} →</h3><p>Ajuste dias, médias e dependentes e peça a explicação da IA.</p></a></div>
</div>
<div class="ad-slot"><!-- ANÚNCIO: bloco AdSense --></div>
<article class="content">
<h2>Como chegamos a esse valor</h2>
<ol>{passos}</ol>
<p>Valores estimados para trabalhador CLT, sem médias de horas extras ou adicionais. O valor exato depende do holerite.</p>
<h2>Perguntas frequentes</h2>
{"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)}
</article>
<section class="related"><h2>{outros}</h2><div class="grid" style="padding:0">{viz_html}</div></section>
</main>
"""
    write(path, head(title, desc, path, ld(faq_ld) + "\n" + ld(crumbs), noindex=not INDEXAR_VALORES) + body + FOOT)
    return path

PAGINAS_VALOR = [_pagina_valor(k, v) for k in ("ferias", "decimo-terceiro") for v in SALARIOS]

# sitemap / robots
urls = ["/", "/calculadoras/"] + [f"/calculadoras/{s}/" for s, *_ in CALCS] + ["/osc/"] + [f"/osc/guias/{s}/" for s, *_ in GUIAS] + ["/osc/cadastro-doacao/", "/sobre/", "/privacidade/", "/termos/"] + (([sal_slug(x) for x in SALARIOS] + PAGINAS_VALOR) if INDEXAR_VALORES else [])
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
    f"  <url><loc>{SITE}{u}</loc><lastmod>{HOJE}</lastmod></url>\n" for u in urls) + "</urlset>\n"
open(os.path.join(OUT, "sitemap.xml"), "w").write(sm)
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print("ok")
