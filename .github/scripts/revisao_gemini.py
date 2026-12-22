"""Revisão automática de PR pelo Gemini (só biblioteca padrão do Python).

Monta o diff do PR, envia ao Gemini com instruções de auditoria
(código + matemática das calculadoras) e publica um comentário no PR.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

MARCA = "<!-- revisao-gemini -->"
MODELOS_PADRAO = ["gemini-flash-latest", "gemini-flash-lite-latest"]
LIMITE_FONTE = 400_000    # caracteres de diff de código-fonte
LIMITE_GERADO = 60_000    # caracteres de diff de HTML gerado (amostra)

REPO = os.environ["REPO"]
PR = os.environ["PR_NUMBER"]
TOKEN = os.environ["GITHUB_TOKEN"]
CHAVE = os.environ.get("GEMINI_API_KEY", "").strip()


def gh(metodo, caminho, dados=None):
    req = urllib.request.Request(
        f"https://api.github.com/{caminho}",
        method=metodo,
        data=json.dumps(dados).encode() if dados is not None else None,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        corpo = r.read()
        return json.loads(corpo) if corpo else None


def comentar(texto):
    gh("POST", f"repos/{REPO}/issues/{PR}/comments", {"body": f"{MARCA}\n{texto}"})


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def montar_diff(base, cabeca):
    arquivos = git("diff", "--name-only", f"{base}...{cabeca}").split()
    fonte, gerado = [], []
    for arq in arquivos:
        trecho = git("diff", f"{base}...{cabeca}", "--", arq)
        (gerado if arq.endswith(".html") or arq == "sitemap.xml" else fonte).append(trecho)
    txt_fonte = "".join(fonte)
    txt_gerado = "".join(gerado)
    avisos = []
    if len(txt_fonte) > LIMITE_FONTE:
        txt_fonte = txt_fonte[:LIMITE_FONTE]
        avisos.append("o diff de código-fonte foi cortado por tamanho")
    if len(txt_gerado) > LIMITE_GERADO:
        txt_gerado = txt_gerado[:LIMITE_GERADO]
        avisos.append("o diff de HTML gerado entrou só como amostra")
    return arquivos, txt_fonte, txt_gerado, avisos


def ler(caminho):
    try:
        with open(caminho, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return "(arquivo não existe nesta versão)"


INSTRUCOES = """Você é o Gemini, auditor independente do site tranx.com.br (portal de calculadoras
trabalhistas e financeiras do Brasil + guias para OSCs). Outro assistente de IA (Claude) escreveu
este Pull Request; seu papel é revisar com olhar crítico, como um segundo par de olhos, antes que
o dono do site (Marcos, não programador) faça o merge.

Verifique, em ordem de prioridade:
1. MATEMÁTICA E LEGISLAÇÃO: tabelas no objeto TAB de assets/calc.js (INSS, IRRF, redução da
   Lei 15.270/2025, salário mínimo, seguro-desemprego, dependente, desconto simplificado) e as
   fórmulas (salário líquido, férias, 13º, rescisão, CLT x PJ, juros compostos, doação no IR,
   dividendos, trabalho voluntário etc.). Confira faixas, alíquotas, parcelas a deduzir, tetos,
   arredondamentos e casos de borda (valor zero, exatamente no limite da faixa, acima do teto).
   Compare com o que você sabe da legislação vigente e diga claramente quando não tiver certeza
   de um valor oficial, em vez de afirmar.
2. BUGS: erros de lógica em JavaScript/Python, quebras de página, links ou redirecionamentos
   quebrados, HTML inválido, problemas que o gerador _gerador/gerar.py causaria nas páginas.
3. SEO, AdSense e conteúdo: textos com erros de português ou de informação, páginas duplicadas,
   metadados errados, algo que possa violar políticas do AdSense.
4. SEGURANÇA: chaves ou segredos expostos, XSS, dados pessoais.

Regras da resposta (em português do Brasil, Markdown, direta e curta):
- Comece com uma linha de veredito: "✅ Aprovado", "⚠️ Aprovado com ressalvas" ou "❌ Precisa de correção".
- Depois liste só os problemas reais, cada um com: gravidade (alta/média/baixa), arquivo e
  trecho/linha, o que está errado e a correção sugerida. Para contas, mostre um exemplo numérico.
- Não elogie, não repita o diff, não liste coisas que estão certas. Se não houver problemas, diga
  isso em uma frase.
- Termine com "Pontos para o Claude responder:" numerados, se houver algo a corrigir ou esclarecer.
"""


def chamar_gemini(modelo, prompt):
    corpo = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "systemInstruction": {"parts": [{"text": INSTRUCOES}]},
        # O raciocínio do modelo também gasta deste limite; com 8192 a revisão saía cortada.
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 32768},
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
        method="POST",
        data=json.dumps(corpo).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": CHAVE},
    )
    with urllib.request.urlopen(req, timeout=240) as r:
        j = json.loads(r.read())
    partes = j.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    texto = "".join(p.get("text", "") for p in partes if not p.get("thought"))
    if not texto.strip():
        raise RuntimeError(f"resposta vazia: {json.dumps(j)[:500]}")
    return texto


def main():
    if not CHAVE:
        print("GEMINI_API_KEY não configurada; pulando a revisão.")
        comentar("🤖 **Revisão Gemini** não rodou: falta o segredo `GEMINI_API_KEY` no repositório.")
        return

    pr = gh("GET", f"repos/{REPO}/pulls/{PR}")
    base, cabeca = pr["base"]["sha"], pr["head"]["sha"]
    subprocess.run(["git", "fetch", "--no-tags", "origin", base], capture_output=True)
    arquivos, fonte, gerado, avisos = montar_diff(base, cabeca)

    prompt = (
        f"PR #{PR}: {pr['title']}\n\nDescrição do PR:\n{pr.get('body') or '(sem descrição)'}\n\n"
        f"Arquivos alterados ({len(arquivos)}):\n" + "\n".join(arquivos) + "\n\n"
        f"=== DIFF DO CÓDIGO-FONTE ===\n{fonte or '(nenhum)'}\n\n"
        f"=== DIFF DO HTML GERADO (amostra) ===\n{gerado or '(nenhum)'}\n\n"
        "=== assets/calc.js COMPLETO (versão do PR, para conferir as contas) ===\n"
        f"{ler('assets/calc.js')}\n"
    )
    if "_gerador/gerar.py" in arquivos:
        prompt += f"\n=== _gerador/gerar.py COMPLETO (versão do PR) ===\n{ler('_gerador/gerar.py')}\n"

    modelos = [m for m in [os.environ.get("GEMINI_MODEL", "").strip()] if m] or MODELOS_PADRAO
    if modelos != MODELOS_PADRAO:
        modelos += [m for m in MODELOS_PADRAO if m not in modelos]
    erros = []
    for modelo in modelos:
        for tentativa in range(2):
            try:
                texto = chamar_gemini(modelo, prompt)
                rodape = f"\n\n---\n_Revisão automática do Gemini (`{modelo}`) no commit `{cabeca[:7]}`."
                if avisos:
                    rodape += " Atenção: " + "; ".join(avisos) + "."
                rodape += " Os comentários são sugestões; o Claude deve responder cada ponto antes do merge._"
                comentar(f"## 🤖 Revisão Gemini\n\n{texto.strip()}{rodape}")
                print(f"Comentário publicado ({modelo}).")
                return
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors="replace")[:300]
                erros.append(f"{modelo}: HTTP {e.code} {msg}")
                if e.code in (429, 500, 503) and tentativa == 0:
                    time.sleep(20)
                    continue
                break
            except Exception as e:  # rede, tempo esgotado, resposta vazia
                erros.append(f"{modelo}: {e}")
                break
    print("\n".join(erros), file=sys.stderr)
    comentar("🤖 **Revisão Gemini** falhou nesta rodada (provável limite do plano gratuito ou "
             "instabilidade). Rode de novo em Actions > Revisão Gemini > Run workflow.\n\n"
             "<details><summary>Detalhes</summary>\n\n```\n" + "\n".join(erros)[:1500] + "\n```\n</details>")
    sys.exit(1)


if __name__ == "__main__":
    main()
