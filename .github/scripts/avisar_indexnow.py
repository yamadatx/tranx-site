"""Avisa o Bing e os outros buscadores do IndexNow sobre as páginas que mudaram.

Uso: python3 .github/scripts/avisar_indexnow.py [commit anterior]
Sem o commit anterior, avisa todas as páginas do sitemap.

Só entram páginas que estão no sitemap e não têm noindex. O aviso sai depois que a
versão nova está no ar, para o buscador não ler a página antiga.
"""
import json, os, pathlib, re, subprocess, sys, time
import urllib.error, urllib.request

SITE = os.environ.get("INDEXNOW_SITE", "https://tranx.com.br")
API = os.environ.get("INDEXNOW_API", "https://api.indexnow.org/indexnow")
HOST = "tranx.com.br"
# A chave é pública: o buscador confere se ela está no arquivo de mesmo nome na raiz do site.
CHAVE = "88937cb24438efb7b69d636608284290"
ESPERA_MAX = int(os.environ.get("INDEXNOW_ESPERA", "900"))  # segundos até a publicação terminar
INTERVALO = int(os.environ.get("INDEXNOW_INTERVALO", "20"))


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def sem_versao(conteudo):
    """Ignora o ?v= do CSS e do JS, que muda em todas as páginas sem mudar o texto."""
    return re.sub(rb"\?v=[0-9a-f]+", b"", conteudo)


def tem_noindex(conteudo):
    return re.search(rb'<meta name="robots"[^>]*noindex', conteudo, re.I) is not None


def paginas_do_sitemap():
    """Caminho no site -> arquivo no repositório."""
    paginas = {}
    for caminho in re.findall(rf"<loc>https://{re.escape(HOST)}(/[^<]*)</loc>", pathlib.Path("sitemap.xml").read_text()):
        arquivo = caminho.lstrip("/")
        paginas[caminho] = arquivo + "index.html" if caminho.endswith("/") else arquivo
    return paginas


def paginas_para_avisar(antes):
    # Na primeira vez (arquivo da chave ainda não existia) ou sem histórico, avisa todas.
    todas = not antes or git("cat-file", "-e", f"{antes}:{CHAVE}.txt") is None
    escolhidas = {}
    for caminho, arquivo in paginas_do_sitemap().items():
        novo = pathlib.Path(arquivo).read_bytes()
        if tem_noindex(novo):
            continue
        velho = None if todas else git("show", f"{antes}:{arquivo}")
        if velho is None or sem_versao(velho) != sem_versao(novo):
            escolhidas[caminho] = arquivo
    return escolhidas


def no_ar(caminho, arquivo):
    pedido = urllib.request.Request(f"{SITE}{caminho}?indexnow={int(time.time())}",
                                    headers={"Cache-Control": "no-cache", "User-Agent": "tranx-indexnow"})
    try:
        with urllib.request.urlopen(pedido, timeout=30) as r:
            return r.read() == pathlib.Path(arquivo).read_bytes()
    except OSError:
        return False


def esperar_publicacao(paginas):
    """Devolve as páginas que ainda não estão no ar quando o prazo acaba."""
    faltam = {f"/{CHAVE}.txt": f"{CHAVE}.txt", **paginas}
    limite = time.monotonic() + ESPERA_MAX
    while True:
        faltam = {c: a for c, a in faltam.items() if not no_ar(c, a)}
        if not faltam or time.monotonic() >= limite:
            return faltam
        print(f"Esperando a publicação de {len(faltam)} arquivo(s)...", flush=True)
        time.sleep(INTERVALO)


def houve_push_mais_novo():
    remoto = git("ls-remote", "origin", "refs/heads/main")
    return bool(remoto) and remoto.split()[0] != git("rev-parse", "HEAD").strip()


def enviar(urls):
    corpo = json.dumps({"host": HOST, "key": CHAVE, "keyLocation": f"https://{HOST}/{CHAVE}.txt",
                        "urlList": urls}).encode()
    for tentativa in range(3):
        if tentativa:
            time.sleep(INTERVALO * 3 * tentativa)
        pedido = urllib.request.Request(API, data=corpo, headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(pedido, timeout=60) as r:
                print(f"Aviso aceito (HTTP {r.status}).")
                return True
        except urllib.error.HTTPError as e:
            print(f"O IndexNow respondeu HTTP {e.code}: {e.read()[:300].decode(errors='replace')}")
            if e.code != 429 and e.code < 500:
                return False
        except OSError as e:
            print(f"Falha de conexão: {e}")
    return False


def main():
    paginas = paginas_para_avisar(sys.argv[1] if len(sys.argv) > 1 else "")
    if not paginas:
        print("Nenhuma página do sitemap mudou. Nada a avisar.")
        return 0
    faltam = esperar_publicacao(paginas)
    if faltam:
        print("Não estão no ar com o conteúdo deste commit:", *sorted(faltam), sep="\n  ")
    urls = [f"https://{HOST}{c}" for c in paginas if c not in faltam]
    # Sem a chave no ar, o buscador recusaria o aviso.
    if f"/{CHAVE}.txt" in faltam:
        return 1
    if urls:
        print(f"Avisando {len(urls)} página(s):", *urls, sep="\n  ")
        if not enviar(urls):
            return 1
    # Se um push mais novo trocou a página de novo, a execução dele avisa. Senão, a publicação falhou.
    return 1 if faltam and not houve_push_mais_novo() else 0


if __name__ == "__main__":
    sys.exit(main())
