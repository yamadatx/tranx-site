import json, os, sys, html
OUT = sys.argv[1]
SITE = "https://tranx.com.br"
BRAND = 'TRAN<span>X</span>'

CALCS = [
  ("salario-liquido", "💰", "Salário líquido", "Descubra quanto cai na conta depois do INSS e do Imposto de Renda."),
  ("rescisao", "📄", "Rescisão trabalhista", "Simule as verbas de demissão sem justa causa, pedido de demissão ou acordo."),
  ("ferias", "🏖️", "Férias", "Calcule férias com 1/3 constitucional e a venda de 10 dias (abono)."),
  ("decimo-terceiro", "🎁", "13º salário", "Veja o valor da 1ª e da 2ª parcela do décimo terceiro."),
  ("clt-x-pj", "⚖️", "CLT x PJ", "Compare o que rende mais: carteira assinada ou contrato como PJ."),
  ("juros-compostos", "📈", "Juros compostos", "Simule seus investimentos com aportes mensais ao longo do tempo."),
  ("doacao-imposto-de-renda", "🤝", "Doação do Imposto de Renda", "Veja quanto do seu IR você pode destinar a projetos sociais sem pagar nada a mais."),
]

def head(title, desc, path, extra=""):
    url = SITE + path
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="pt_BR">
<meta name="theme-color" content="#0a7c6b">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='20' fill='%230a7c6b'/><text x='50' y='70' font-size='60' text-anchor='middle' fill='white' font-family='Arial' font-weight='bold'>T</text></svg>">
<link rel="stylesheet" href="/assets/style.css">
<!-- GOOGLE ANALYTICS: cole aqui o código gtag.js (G-XXXXXXX) -->
<!-- GOOGLE ADSENSE: cole aqui o script do AdSense depois da aprovação -->
{extra}
</head>
<body>
<header class="site"><div class="container">
<a class="brand" href="/">{BRAND}</a>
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
<div><a href="/calculadoras/">Calculadoras</a><a href="/osc/">Tranx Social</a><a href="/sobre/">Sobre e contato</a><a href="/privacidade/">Privacidade</a></div>
</div></footer>
<script src="/assets/calc.js"></script>
</body>
</html>
"""

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"

def write(path, content):
    full = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith(".html") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(content)

def related(slug):
    cards = "".join(f'<a class="card" href="/calculadoras/{s}/"><div class="icon">{i}</div><h3>{n}</h3><p>{d}</p></a>' for s, i, n, d in CALCS if s != slug)
    return f'<section class="related"><h2>Outras calculadoras</h2><div class="grid" style="padding:0">{cards}</div></section>'

def calc_page(slug, title, h1, desc, intro, form, article, faq):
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
</article>
{related(slug)}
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
<p>A empresa tem até 10 dias corridos após o fim do contrato para pagar a rescisão. Se atrasar, deve pagar uma multa de um salário ao trabalhador (art. 477 da CLT).</p>""",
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
  "Calculadora de 13º Salário 2026 – 1ª e 2ª parcela",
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
<p>Muitas atividades de serviço (como TI e consultoria) podem pagar 6% no Simples Nacional pelo Anexo III, desde que a folha de pagamento, incluindo o pró-labore, seja de pelo menos 28% do faturamento (fator R). Caso contrário, a alíquota inicial é de 15,5% (Anexo V). Confirme com um contador.</p>""",
  [("Quanto a mais o PJ precisa ganhar para valer a pena?", "Como regra geral, de 40% a 60% a mais que o salário CLT bruto. A calculadora mostra o valor exato que empata com a sua proposta CLT."),
   ("PJ tem direito a férias e 13º?", "Não por lei. Alguns contratos PJ incluem um recesso remunerado, mas isso é negociado."),
   ("Qual o imposto de um PJ no Simples Nacional?", "Depende da atividade e do faturamento. Serviços no Anexo III começam em 6%. No Anexo V, começam em 15,5%."),
   ("MEI pode prestar serviço como PJ?", "Só em atividades permitidas ao MEI e com faturamento de até R$ 81 mil por ano. Muitas profissões intelectuais, como programador, não podem ser MEI.")])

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
<h3>Atenção ao Imposto de Renda</h3>
<p>Em investimentos como CDB e Tesouro Direto, o IR incide sobre o rendimento no resgate, de 22,5% a 15% conforme o prazo. LCI, LCA e poupança são isentas para pessoa física. A simulação mostra o valor bruto.</p>""",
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
<h3>Como escolher uma causa</h3>
<p>Os fundos municipais e estaduais são administrados pelos conselhos de direitos, que aprovam projetos de organizações da sociedade civil (OSCs) da sua cidade. Muitas OSCs têm projetos aprovados e aceitam doação direcionada: pergunte a uma organização que você conhece.</p>""",
  [("Doar parte do IR custa alguma coisa?", "Não, se você respeitar o limite e fizer a declaração completa. O valor doado é abatido do imposto devido, então você paga menos imposto ou recebe uma restituição maior."),
   ("Quem faz a declaração simplificada pode doar?", "Pode doar, mas não consegue abater o valor do imposto. O benefício vale só para o modelo completo."),
   ("Qual o prazo para doar?", "Para doações aos fundos e à cultura, até 31 de dezembro do ano. Na própria declaração, até o fim do prazo de entrega, com até 3% para crianças e 3% para idosos."),
   ("Posso doar para uma OSC específica?", "Pode, se ela tiver um projeto aprovado pelo conselho de direitos do fundo. Nesse caso, a doação é feita ao fundo, indicando o projeto.")])

# ---------------- OSCs ----------------
write("/osc/", head("Consultoria voluntária para OSCs – Tranx Social",
  "Orientação gratuita para organizações da sociedade civil: gestão, captação de recursos, MROSC, parcerias com o poder público e prestação de contas.", "/osc/") +
"""<main class="container">
<section class="hero"><h1>Tranx Social: consultoria voluntária para OSCs</h1>
<p>Apoio gratuito para associações, institutos e fundações que transformam suas comunidades. Fale com a gente e conte o que sua organização precisa.</p></section>
<div class="grid">
<div class="card"><div class="icon">📋</div><h3>Gestão e planejamento</h3><p>Organização interna, planejamento estratégico, estatuto e governança.</p></div>
<div class="card"><div class="icon">💡</div><h3>Captação de recursos</h3><p>Editais, leis de incentivo, fundos da criança e do idoso, doações de pessoas e empresas.</p></div>
<div class="card"><div class="icon">🏛️</div><h3>Parcerias com o poder público</h3><p>Termos de fomento e de colaboração conforme o MROSC (Lei 13.019/2014).</p></div>
<div class="card"><div class="icon">🧾</div><h3>Prestação de contas</h3><p>Relatórios, controles financeiros e preparação para fiscalizações.</p></div>
<div class="card"><div class="icon">🤖</div><h3>Ferramentas digitais e IA</h3><p>Como usar ferramentas gratuitas e inteligência artificial para ganhar tempo.</p></div>
<div class="card"><div class="icon">🔗</div><h3>Rede de contatos</h3><p>Conexão com outras organizações, conselhos e parceiros.</p></div>
</div>
<div class="calc">
<form class="panel" id="osc-form">
<h2>Peça orientação</h2>
<input type="hidden" name="access_key" value="a7aaf812-f14f-46cc-8686-889bc65b10d2">
<input type="hidden" name="subject" value="Novo pedido de OSC pelo site Tranx">
<input type="hidden" name="from_name" value="Tranx Social">
<input type="checkbox" name="botcheck" style="display:none">
<div class="field"><label for="nome">Seu nome</label><input id="nome" name="nome" required></div>
<div class="field"><label for="organizacao">Organização</label><input id="organizacao" name="organizacao" required></div>
<div class="row2"><div class="field"><label for="cidade">Cidade/UF</label><input id="cidade" name="cidade"></div>
<div class="field"><label for="email">E-mail</label><input id="email" name="email" type="email" required></div></div>
<div class="field"><label for="area">Em que podemos ajudar?</label><select id="area" name="area">
<option>Gestão e planejamento</option><option>Captação de recursos</option><option>Parcerias com o poder público (MROSC)</option><option>Prestação de contas</option><option>Ferramentas digitais e IA</option><option>Outro</option></select></div>
<div class="field"><label for="mensagem">Conte um pouco sobre a organização e a necessidade</label><textarea id="mensagem" name="mensagem" rows="5" style="width:100%;padding:11px 12px;border:1px solid var(--border);border-radius:8px;font:inherit"></textarea></div>
<button class="primary" type="submit" id="osc-btn">Enviar pedido</button>
<div id="osc-status" class="note" style="display:none"></div>
<div id="osc-ia" class="ia-resposta" hidden></div>
</form>
<article class="panel">
<h2>Como funciona</h2>
<ol style="padding-left:20px">
<li style="margin-bottom:10px">Você conta o que sua organização precisa pelo formulário.</li>
<li style="margin-bottom:10px">Respondemos por e-mail em até alguns dias para combinar uma conversa.</li>
<li style="margin-bottom:10px">Fazemos um diagnóstico e indicamos os próximos passos, materiais ou contatos.</li></ol>
<p style="color:var(--muted);font-size:14px">O atendimento é voluntário e sem custo, conforme a disponibilidade da agenda.</p>
<h2 style="margin-top:20px">Para quem quer apoiar uma OSC</h2>
<p>Você sabia que pode destinar até 6% do seu Imposto de Renda a projetos sociais sem pagar nada a mais? <a href="/calculadoras/doacao-imposto-de-renda/">Calcule quanto você pode doar</a>.</p>
</article>
</div>
</main>
<script>
window.addEventListener('DOMContentLoaded', () => document.getElementById('osc-form').addEventListener('submit', async e => {
  e.preventDefault();
  const btn = document.getElementById('osc-btn'), st = document.getElementById('osc-status');
  btn.disabled = true; btn.textContent = 'Enviando...';
  try {
    const r = await fetch('https://api.web3forms.com/submit', {method:'POST', headers:{'Content-Type':'application/json',Accept:'application/json'}, body: JSON.stringify(Object.fromEntries(new FormData(e.target)))});
    const j = await r.json();
    st.textContent = j.success ? 'Pedido enviado! Responderemos em breve por e-mail.' : 'Não foi possível enviar. Escreva para contato@tranx.com.br.';
    if (j.success && IA_URL) {
      const d = Object.fromEntries(new FormData(e.target));
      const box = document.getElementById('osc-ia');
      box.hidden = false; box.textContent = 'Preparando uma primeira orientação...';
      box.textContent = await perguntarIA('osc', `Organização: ${d.organizacao} (${d.cidade})\nÁrea: ${d.area}\nNecessidade: ${d.mensagem}`);
    }
    if (j.success) e.target.reset();
  } catch (err) { st.textContent = 'Não foi possível enviar. Escreva para contato@tranx.com.br.'; }
  st.style.display = 'block'; btn.disabled = false; btn.textContent = 'Enviar pedido';
}));
</script>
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
<a class="card" href="/osc/" style="margin-bottom:24px;border-color:var(--accent);background:var(--accent-soft)"><div class="icon">💚</div><h2>Tranx Social: consultoria voluntária para OSCs</h2><p>Sua organização da sociedade civil precisa de ajuda com gestão, captação de recursos, parcerias com o poder público ou prestação de contas? Oferecemos orientação gratuita.</p></a>
<article class="content">
<h2>Atualizadas com as regras de 2026</h2>
<p>Todas as calculadoras usam a tabela do INSS de 2026 (teto de R$ 8.475,55), a tabela do Imposto de Renda e a redução criada pela Lei 15.270/2025, que zera o imposto de quem recebe até R$ 5.000 por mês.</p>
<p>Os resultados são estimativas para orientação e não substituem o cálculo oficial da empresa, do contador ou de um advogado.</p>
</article>
</main>
""" + FOOT)


# ---------------- Home Tranx (tecnologia) ----------------
org_ld = {"@context": "https://schema.org", "@type": "Organization", "name": "Tranx", "url": SITE + "/", "email": "contato@tranx.com.br"}
write("/", head("Tranx – Tecnologia, IA e impacto social",
  "A Tranx cria ferramentas digitais gratuitas, oferece consultoria em inteligência artificial e processos e apoia organizações da sociedade civil.", "/", ld(org_ld)) +
"""<main class="container">
<section class="hero" style="padding:64px 0 32px">
<p style="color:var(--accent);font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-size:13px;margin-bottom:10px">Tecnologia · IA · Impacto social</p>
<h1>Tecnologia que simplifica a vida de pessoas e organizações</h1>
<p>Criamos ferramentas digitais gratuitas, aplicamos inteligência artificial a processos reais e colocamos esse conhecimento a serviço de quem transforma comunidades.</p>
</section>
<div class="grid">
<a class="card" href="/calculadoras/"><div class="icon">🧮</div><h2>Tranx Calculadoras</h2><p>Salário líquido, rescisão, férias, 13º, CLT x PJ e mais. Grátis e atualizadas com as tabelas de 2026.</p></a>
<a class="card" href="/osc/"><div class="icon">💚</div><h2>Tranx Social</h2><p>Consultoria voluntária para OSCs: gestão, captação de recursos, MROSC e prestação de contas.</p></a>
<a class="card" href="/sobre/"><div class="icon">🤖</div><h2>IA e processos</h2><p>Diagnóstico de automação com inteligência artificial, mapeamento de processos e governança de IA para empresas.</p></a>
</div>
<article class="content">
<h2>Calculadoras mais usadas</h2>
<ul>
<li><a href="/calculadoras/salario-liquido/">Calculadora de salário líquido 2026</a>, já com a isenção do IR até R$ 5 mil</li>
<li><a href="/calculadoras/rescisao/">Calculadora de rescisão trabalhista</a></li>
<li><a href="/calculadoras/clt-x-pj/">CLT x PJ: qual vale mais a pena?</a></li>
<li><a href="/calculadoras/doacao-imposto-de-renda/">Quanto do seu IR você pode doar a projetos sociais</a></li>
</ul>
</article>
</main>
""" + FOOT)

# Redirecionamentos dos endereços antigos (antes de /calculadoras/)
for s_, *_ in CALCS:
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
<p>A Tranx une tecnologia, inteligência artificial e impacto social. Nas Tranx Calculadoras, oferecemos ferramentas gratuitas para ajudar trabalhadores e profissionais autônomos a entender seus direitos e planejar suas finanças. As calculadoras seguem a legislação trabalhista e tributária brasileira e são revisadas sempre que as tabelas oficiais mudam.</p>
<p>Os resultados são estimativas e não substituem a orientação de um contador ou advogado.</p>
<h2>Consultoria em IA e processos</h2>
<p>Para empresas, a Tranx oferece diagnóstico de oportunidades de automação com inteligência artificial, mapeamento e redesenho de processos e orientação em governança de IA e segurança da informação (ISO 42001 e ISO 27001). Escreva para o e-mail abaixo e conte o seu desafio.</p>
<h2>Contato</h2>
<p>Encontrou um erro ou tem uma sugestão de calculadora? Escreva para <a href="mailto:contato@tranx.com.br">contato@tranx.com.br</a>.</p>
</article></main>
""" + FOOT)

write("/privacidade/", head("Política de privacidade – Tranx", "Política de privacidade e de cookies da Tranx Calculadoras.", "/privacidade/") +
"""<main class="container"><section class="hero"><h1>Política de privacidade</h1><p>Última atualização: dezembro de 2026.</p></section>
<article class="content">
<h2>Dados que você digita</h2>
<p>Os valores informados nas calculadoras são processados apenas no seu navegador. Eles não são enviados nem armazenados pelos nossos servidores.</p>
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

# sitemap / robots
urls = ["/", "/calculadoras/"] + [f"/calculadoras/{s}/" for s, *_ in CALCS] + ["/osc/", "/sobre/", "/privacidade/"]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
    f"  <url><loc>{SITE}{u}</loc><lastmod>2026-12-06</lastmod></url>\n" for u in urls) + "</urlset>\n"
open(os.path.join(OUT, "sitemap.xml"), "w").write(sm)
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print("ok")
