"""Coleta semanal dos indicadores pelas APIs do Google (Analytics e Search Console).

O repositório é público: este script nunca imprime números nem dados da credencial.
O resultado vai só para o arquivo indicado, que o workflow cifra antes de guardar.
"""
import datetime as dt
import json
import os
import sys
import urllib.parse

import google.auth
import requests
from google.auth.transport.requests import AuthorizedSession

PROPRIEDADE_GA = "567613392"
SITE_GSC = "https://tranx.com.br/"
STATUS_OSC = "https://tranx-ia.yamadatx.workers.dev/osc/status"
ESCOPOS = [
    "https://www.googleapis.com/auth/analytics.readonly",
    "https://www.googleapis.com/auth/webmasters.readonly",
]
PRIMEIRA_SEMANA = dt.date(2026, 12, 14)
SEMANAS = 6  # refaz as últimas semanas: uma falha não deixa buraco no histórico


class Falha(Exception):
    """Erro com texto que pode aparecer no log público."""


def consultar(sessao, nome, url, corpo):
    try:
        r = sessao.post(url, json=corpo, timeout=60)
    except Exception as e:
        raise Falha(f"{nome}: {type(e).__name__} ao autenticar ou conectar") from None
    if r.status_code != 200:
        dica = " (falta dar acesso de leitura à conta ou ativar a API)" if r.status_code == 403 else ""
        raise Falha(f"{nome}: HTTP {r.status_code}{dica}")
    return r.json()


def analytics(sessao, inicio, fim, metricas, dimensoes=()):
    return consultar(
        sessao,
        "Analytics",
        f"https://analyticsdata.googleapis.com/v1beta/properties/{PROPRIEDADE_GA}:runReport",
        {
            "dateRanges": [{"startDate": str(inicio), "endDate": str(fim)}],
            "metrics": [{"name": m} for m in metricas],
            "dimensions": [{"name": d} for d in dimensoes],
        },
    ).get("rows", [])


def busca(sessao, inicio, fim, dimensao, limite=1000):
    site = urllib.parse.quote(SITE_GSC, safe="")
    return consultar(
        sessao,
        "Search Console",
        f"https://searchconsole.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query",
        {
            "startDate": str(inicio),
            "endDate": str(fim),
            "dimensions": [dimensao],
            "rowLimit": limite,
            "dataState": "all",
        },
    )


def semana(sessao, segunda):
    # Mesmos períodos da coleta manual de 14/12: Analytics de segunda a domingo e
    # busca de domingo a sábado, porque o Search Console demora cerca de 2 dias.
    ga_inicio, ga_fim = segunda - dt.timedelta(7), segunda - dt.timedelta(1)
    sc_inicio, sc_fim = segunda - dt.timedelta(8), segunda - dt.timedelta(2)

    linhas = analytics(sessao, ga_inicio, ga_fim, ["activeUsers", "screenPageViews"])
    usuarios, visualizacoes = (
        [int(v["value"]) for v in linhas[0]["metricValues"]] if linhas else (0, 0)
    )
    origens = analytics(sessao, ga_inicio, ga_fim, ["sessions"], ["sessionSourceMedium"])

    resposta = busca(sessao, sc_inicio, sc_fim, "date")
    dias = resposta.get("rows", [])
    cliques = sum(d["clicks"] for d in dias)
    impressoes = sum(d["impressions"] for d in dias)
    posicao = sum(d["position"] * d["impressions"] for d in dias) / impressoes if impressoes else None
    meta = resposta.get("metadata", {})
    return {
        "semana": str(segunda),
        "periodo_ga": [str(ga_inicio), str(ga_fim)],
        "periodo_busca": [str(sc_inicio), str(sc_fim)],
        "usuarios_ga": usuarios,
        "visualizacoes_ga": visualizacoes,
        "cliques_google": int(cliques),
        "impressoes_google": int(impressoes),
        "posicao_media": round(posicao, 1) if posicao else None,
        "busca_dias_com_dados": len(dias),
        "busca_incompleta_desde": meta.get("firstIncompleteDate") or meta.get("first_incomplete_date"),
        "sessoes_por_origem": {
            o["dimensionValues"][0]["value"]: int(o["metricValues"][0]["value"]) for o in origens
        },
    }


def cadastro_oscs():
    try:
        r = requests.get(STATUS_OSC, timeout=20)
        r.raise_for_status()
        d = r.json()
        return {"pendentes": d.get("pendentes"), "aprovadas": d.get("aprovadas")}
    except Exception:
        return None  # complementar: não impede a coleta


def coletar(hoje):
    texto = os.environ.get("GOOGLE_INDICADORES_JSON", "").strip()
    if not texto:
        raise Falha("falta o segredo GOOGLE_INDICADORES_JSON")
    try:
        credencial, _ = google.auth.load_credentials_from_dict(json.loads(texto), scopes=ESCOPOS)
    except Exception:
        # O erro original pode citar trechos da chave; não o repita no log.
        raise Falha("o segredo GOOGLE_INDICADORES_JSON não é uma credencial válida") from None
    sessao = AuthorizedSession(credencial)

    ultima = hoje - dt.timedelta(hoje.weekday())
    segundas = [ultima - dt.timedelta(7 * i) for i in reversed(range(SEMANAS))]
    inicio, fim = ultima - dt.timedelta(29), ultima - dt.timedelta(2)
    return {
        "gerado_em": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "semanas": [semana(sessao, s) for s in segundas if s >= PRIMEIRA_SEMANA],
        "busca_28_dias": {
            "periodo": [str(inicio), str(fim)],
            "consultas": busca(sessao, inicio, fim, "query").get("rows", []),
            "paginas": busca(sessao, inicio, fim, "page").get("rows", []),
        },
        "oscs": cadastro_oscs(),
    }


def main():
    bahia = dt.timezone(dt.timedelta(hours=-3))
    try:
        dados = coletar(dt.datetime.now(bahia).date())
    except Falha as e:
        sys.exit(f"Coleta não concluída: {e}.")
    except Exception as e:
        # Sem traceback: ele poderia mostrar respostas da API no log público.
        sys.exit(f"Coleta não concluída: erro inesperado ({type(e).__name__}).")
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False)
    print("Coleta concluída.")


if __name__ == "__main__":
    main()
