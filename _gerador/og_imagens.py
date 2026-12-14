"""Gera as imagens de prévia dos links (assets/og/*.jpg), mostradas no WhatsApp e nas redes.
Uso, na raiz do site: python _gerador/og_imagens.py   (precisa do Pillow)
A ilustração (og_ilustracao.jpg) foi criada por IA (Gemini); os textos são escritos por este script."""
import ast, pathlib
from PIL import Image, ImageDraw, ImageFont

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FONTES = {True: ["C:/Windows/Fonts/segoeuib.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
          False: ["C:/Windows/Fonts/segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]}

def fonte(tam, negrito):
    return ImageFont.truetype(next(f for f in FONTES[negrito] if pathlib.Path(f).exists()), tam)

def linhas(d, texto, f, largura):
    out, atual = [], ""
    for palavra in texto.split():
        t = (atual + " " + palavra).strip()
        if atual and d.textlength(t, font=f) > largura:
            out.append(atual)
            atual = palavra
        else:
            atual = t
    return out + [atual]

def calculadoras():
    arvore = ast.parse((RAIZ / "_gerador/gerar.py").read_text(encoding="utf-8"))
    for no in arvore.body:
        if isinstance(no, ast.Assign) and getattr(no.targets[0], "id", "") == "CALCS":
            return [(s, n, d) for s, _, n, d in ast.literal_eval(no.value)]
    raise SystemExit("CALCS não encontrado em gerar.py")

def imagem(slug, titulo, texto):
    im = Image.new("RGB", (1200, 630), "#080c10")
    d = ImageDraw.Draw(im)
    arte = Image.open(RAIZ / "_gerador/og_ilustracao.jpg").resize((440, 440), Image.LANCZOS)
    mascara = Image.new("L", arte.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, 439, 439), 36, fill=255)
    im.paste(arte, (700, 95), mascara)
    d.polygon([(90, 62), (112, 106), (68, 106)], outline="#00e6c8", width=3)
    d.text((128, 62), "TRANX", font=fonte(36, True), fill="#ffffff")
    for tam in (66, 58, 50):
        ft = fonte(tam, True)
        tit = linhas(d, titulo, ft, 580)
        if len(tit) <= 3 and all(d.textlength(x, font=ft) <= 580 for x in tit):
            break
    y = 165
    for x in tit:
        d.text((68, y), x, font=ft, fill="#ffffff")
        y += int(tam * 1.18)
    fd = fonte(30, False)
    y += 18
    for x in linhas(d, texto, fd, 580)[:3]:
        d.text((68, y), x, font=fd, fill="#9fb0c2")
        y += 42
    d.rounded_rectangle((68, 522, 470, 582), 30, fill="#00e6c8")
    d.text((269, 551), "Grátis em tranx.com.br", font=fonte(28, True), fill="#06231f", anchor="mm")
    saida = RAIZ / "assets/og" / f"{slug}.jpg"
    saida.parent.mkdir(exist_ok=True)
    im.save(saida, quality=88, optimize=True)

itens = calculadoras() + [
    ("tranx", "Calculadoras trabalhistas e financeiras", "Salário líquido, rescisão, férias, 13º, FGTS e muito mais."),
    ("osc", "Tranx Social", "Guias gratuitos para organizações da sociedade civil."),
]
for item in itens:
    imagem(*item)
print(len(itens), "imagens")
