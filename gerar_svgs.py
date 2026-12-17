"""Gera os SVGs do README no estilo 'cards escuros com brilho desfocado'.
Edite as variáveis no topo e rode: python3 gen.py
"""
import os

# Sempre grava em ./assets ao lado deste script, de onde quer que seja executado
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)

# ---------------- CONTEÚDO (edite aqui) ----------------
NOME = "GUSTAVO BOZZO"
TAGLINE = "AI INTEGRATION · CODE · AUTOMATION"
TAGS = ["Software Architecture", "Development", "Full-Stack"]
SOBRE_LABEL = "SOBRE"
SOBRE_L1 = "Infraestrutura que"
SOBRE_L2 = "simplesmente funciona."
SOBRE_TERM = "> aberto a colaborações"
IMG_SOBRE = "images/notebook"   # dentro de assets/ (extensão opcional: .png .jpg .webp .svg)
GITHUB_USER = "Gusbzz"          # seu usuário do GitHub (card de commits)
CONTAGEM = "contribuicoes"      # "contribuicoes" = igual ao gráfico do perfil (12 meses) · "commits" = só commits do ano
CARD2 = "SEGURANÇA PRIMEIRO"   # usado só se a imagem abaixo não existir
IMG_CARD2 = "images/notebook2"    # logo no card de baixo da direita (dentro de assets/)
ZOOM_CARD2 = 1.0                # zoom da imagem nesse card (1 = sem zoom)
FOCO_CARD2 = (0.5, 0.5)         # ponto central do zoom: (0,0)=canto sup. esquerdo, (1,1)=inf. direito
# Stack em grupos: (TÍTULO, [links do readmecodegen.com]). Ícones são baixados 1x para assets/icons/
_I = "https://www.readmecodegen.com/api/social-icon?size=64&shape=circle&bg=%23000000&name="
LOGO_COLORIDO = 44   # tamanho do logo Devicon dentro do círculo de 64 (quanto maior, mais preenche)
_DI = "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/"   # Devicon (cores originais): _DI + "python/python-original.svg"
RAIO_FUNDO = 23      # raio do disco colorido dentro do círculo preto (quando o ícone usa "#cor/fundo")
LOGO_LOBE = 36       # tamanho dos logos da LobeHub dentro do círculo de 64
_LH = "https://unpkg.com/@lobehub/icons-static-svg@latest/icons/"   # LobeHub (marcas de IA): _LH + "codex.svg#3941ff" (logos de 1 cor: + "#hex")
_SI = "https://cdn.simpleicons.org/"   # Simple Icons: _SI + "slug/COR" (o script coloca o círculo preto)
STACK = [
    ("FRONT-END", [_I + "html5&color=%23ef4444", _I + "css3", _I + "javascript", _SI + "typescript/3178C6", _I + "react"]),
    ("BACK-END",  [_DI + "python/python-original.svg", _I + "django&color=%2310b981"]),
    ("TOOLS",     [_I + "git", _I + "github&color=%23ffffff", _I + "dbeaver&color=%23ffffff", _I + "n8n"]),
    ("AI",        [_LH + "hermesagent.svg#ffffff*2a2aff", _LH + "claudecode-color.svg", _LH + "codex.svg#3941ff", _LH + "opencode.svg#ffffff"]),
    ("LEARNING",  [_DI + "java/java-original.svg", _I + "spring"]),
]
W = 840
ESPACO = 16        # espaço entre os cards (header, sobre, stack) no SVG único
GAP_INTERNO = 16   # espaço entre o card Sobre e os dois cards da direita
FONT = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"
# --------------------------------------------------------

import json, time, urllib.request
from datetime import datetime, timezone

PASTA = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(PASTA, ".cache_commits.json")


def ler_token():
    """Token do GitHub: variável de ambiente GITHUB_TOKEN ou arquivo .github_token ao lado do script."""
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    arq = os.path.join(PASTA, ".github_token")
    if not t and os.path.exists(arq):
        t = open(arq, encoding="utf-8").read().strip()
    return t


def buscar_commits():
    """Retorna {'total', 'semanas', 'rotulo'} via API GraphQL do GitHub. Usa cache de 15 min.
    CONTAGEM = "contribuicoes": mesmo número do gráfico do perfil (todas as contribuições, últimos 12 meses).
    CONTAGEM = "commits": só commits desde 1º de janeiro."""
    if os.path.exists(CACHE) and time.time() - os.path.getmtime(CACHE) < 900:
        c = json.load(open(CACHE, encoding="utf-8"))
        if c.get("user") == GITHUB_USER and c.get("contagem") == CONTAGEM:
            return c
    token = ler_token()
    if not token:
        print("AVISO: sem token do GitHub -> card de commits mostra '—' (veja .github_token)")
        return None
    ano = datetime.now(timezone.utc).year
    if CONTAGEM == "commits":
        args, var_de = "(from:$de)", f"{ano}-01-01T00:00:00Z"
        q = """query($u:String!,$de:DateTime!){ user(login:$u){ contributionsCollection(from:$de){
              totalCommitContributions
              contributionCalendar{ totalContributions weeks{ contributionDays{ contributionCount } } } } } }"""
        variaveis = {"u": GITHUB_USER, "de": var_de}
    else:  # sem "from" = últimos 12 meses, exatamente o período do gráfico do perfil
        q = """query($u:String!){ user(login:$u){ contributionsCollection{
              totalCommitContributions
              contributionCalendar{ totalContributions weeks{ contributionDays{ contributionCount } } } } } }"""
        variaveis = {"u": GITHUB_USER}
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": q, "variables": variaveis}).encode(),
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "readme-svg"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=15))
        if r.get("errors"):
            raise RuntimeError(r["errors"][0].get("message"))
        cc = r["data"]["user"]["contributionsCollection"]
    except Exception as e:
        print("AVISO: não consegui buscar os commits:", e)
        return None
    cal = cc["contributionCalendar"]
    semanas = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    if CONTAGEM == "commits":
        total, rotulo, sub = cc["totalCommitContributions"], f"COMMITS EM {ano}", ""
    else:
        total, rotulo, sub = cal["totalContributions"], "CONTRIBUIÇÕES", "últimos 12 meses"
    dados = {"user": GITHUB_USER, "contagem": CONTAGEM, "ano": ano, "total": total,
             "rotulo": rotulo, "sub": sub, "semanas": semanas[-26:]}
    json.dump(dados, open(CACHE, "w", encoding="utf-8"))
    return dados


def imagem_embutida(caminho, max_px=480):
    """Lê a imagem e devolve um data URI (base64) para embutir no SVG.
    SVG usado como <img> no GitHub não carrega arquivos externos, por isso embutimos."""
    import base64, glob, io
    alvo = os.path.join(OUT, caminho)
    achados = [alvo] if os.path.splitext(alvo)[1] else sorted(glob.glob(alvo + ".*"))
    achados = [a for a in achados if os.path.isfile(a)]
    if not achados:
        print(f"AVISO: imagem '{caminho}' não encontrada em assets/")
        return None
    arq = achados[0]
    ext = os.path.splitext(arq)[1].lower().lstrip(".")
    dados = open(arq, "rb").read()
    mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp", "gif": "gif", "svg": "svg+xml"}.get(ext, "png")
    if ext != "svg":
        try:  # reduz a imagem se o Pillow estiver instalado (pip install pillow)
            from PIL import Image, ImageOps
            im = Image.open(io.BytesIO(dados))
            im = ImageOps.exif_transpose(im)   # respeita a orientação EXIF (fotos "deitadas")
            im.thumbnail((max_px, max_px))
            buf = io.BytesIO()
            if im.mode in ("RGBA", "LA", "P"):
                im.save(buf, "PNG", optimize=True); mime = "png"
            else:
                im.convert("RGB").save(buf, "JPEG", quality=85); mime = "jpeg"
            dados = buf.getvalue()
        except ImportError:
            if len(dados) > 400_000:
                print(f"AVISO: {os.path.basename(arq)} tem {len(dados)//1024} KB; rode 'pip install pillow' para o script reduzir")
    return f"data:image/{mime};base64," + base64.b64encode(dados).decode()


def _circulo(svg_txt, cor):
    """Coloca um logo do Simple Icons (viewBox 24x24) dentro de um círculo preto, igual aos do readmecodegen."""
    import re
    paths = "".join(f'<path d="{d}"/>' for d in re.findall(r'<path[^>]*\sd="([^"]+)"', svg_txt))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            f'<circle cx="32" cy="32" r="32" fill="#000000"/>'
            f'<g transform="translate(18 18) scale(1.1667)" fill="#{cor}">{paths}</g></svg>')


def _circulo_colorido(svg_bytes, tamanho=None, cor="ffffff", fundo="000000", brilho=None, zoom=False):
    """Coloca um logo (Devicon/LobeHub) dentro de um círculo preto, mantendo as cores originais.
    Logos de uma cor só (fill=currentColor) recebem a cor indicada.
    fundo  = disco colorido dentro do círculo preto (opcional)
    brilho = cor de um brilho suave em volta do logo (opcional)
    zoom   = logo ampliado preenchendo o círculo (cortado na borda)"""
    import base64
    def b64(c):
        return base64.b64encode(svg_bytes.decode("utf-8").replace("currentColor", f"#{c}").encode("utf-8")).decode()
    t = tamanho or LOGO_COLORIDO
    if fundo != "000000":
        t = min(t, RAIO_FUNDO * 2 * 0.72)
    o = (64 - t) / 2
    ox, oy = o, o
    if zoom:
        t, ox, oy = 56, 4, 6
    defs = disco = halo = ""
    if fundo != "000000":
        disco = f'<circle cx="32" cy="32" r="{RAIO_FUNDO}" fill="#{fundo}"/>'
    if brilho:
        defs = '<defs><filter id="gl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter></defs>'
        halo = f'<g filter="url(#gl)" opacity=".9"><image href="data:image/svg+xml;base64,{b64(brilho)}" x="{ox}" y="{oy}" width="{t}" height="{t}"/></g>'
    clip = '<clipPath id="k"><circle cx="32" cy="32" r="32"/></clipPath>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">{defs}<defs>{clip}</defs>'
            f'<circle cx="32" cy="32" r="32" fill="#000000"/>{disco}<g clip-path="url(#k)">{halo}'
            f'<image href="data:image/svg+xml;base64,{b64(cor)}" x="{ox}" y="{oy}" width="{t}" height="{t}"/></g></svg>')


def icone(url):
    """Ícone local: "local:images/arquivo.png" (dentro de assets/, já no formato redondo).
Baixa o ícone (1x) para assets/icons/ e devolve como data URI para embutir no SVG.
    Aceita links do readmecodegen.com, do cdn.simpleicons.org, do Devicon e da LobeHub."""
    import base64, hashlib, re
    if url.startswith("local:"):
        return imagem_embutida(url[len("local:"):], max_px=128)
    lobe = "@lobehub/" in url
    colorido = "devicons/devicon" in url or lobe
    cor_logo, fundo, brilho, zoom = "ffffff", "000000", None, False
    if lobe:
        url_baixar, _, extra = url.partition("#")          # "#cor", "#cor/fundo" ou "#cor*brilho"
        zoom = extra.endswith("!")                      # "!" no fim = logo ampliado (preenche o círculo)
        extra = extra.rstrip("!")
        extra, _, brilho = extra.partition("*")
        cor_logo, _, fundo = extra.partition("/")
        cor_logo, fundo, brilho = cor_logo or "ffffff", fundo or "000000", brilho or None
        nome, cor = url_baixar.rsplit("/", 1)[-1].replace(".svg", "").replace("-color", ""), None
    elif colorido:
        nome, cor, url_baixar = url.rstrip("/").split("/")[-2], None, url
    elif "simpleicons.org" in url:
        partes = url.split("simpleicons.org/")[1].strip("/").split("/")
        nome, cor = partes[0], (partes[1] if len(partes) > 1 else "ffffff")
        url_baixar = f"https://cdn.simpleicons.org/{nome}"
    else:
        nome = (re.search(r"name=([\w.+-]+)", url) or [None, "icone"])[1]
        cor, url_baixar = None, url
    pasta = os.path.join(OUT, "icons")
    os.makedirs(pasta, exist_ok=True)
    arq = os.path.join(pasta, f"{nome}-{hashlib.md5(url.encode()).hexdigest()[:6]}{'-raw' if colorido else ''}.svg")
    if not os.path.exists(arq):
        try:
            req = urllib.request.Request(url_baixar, headers={"User-Agent": "Mozilla/5.0 readme-svg"})
            dados = urllib.request.urlopen(req, timeout=15).read()
            if b"<svg" not in dados[:2000]:
                raise ValueError("resposta não é SVG")
            if cor:
                dados = _circulo(dados.decode("utf-8"), cor).encode("utf-8")
            open(arq, "wb").write(dados)
            print(f"Ícone baixado: {nome}")
        except Exception as e:
            print(f"AVISO: não consegui baixar o ícone '{nome}': {e}")
            return None
    conteudo = open(arq, "rb").read()
    if colorido:   # monta o círculo agora, para o tamanho do logo poder ser ajustado sem baixar de novo
        conteudo = _circulo_colorido(conteudo, LOGO_LOBE if lobe else LOGO_COLORIDO, cor_logo, fundo, brilho, zoom).encode("utf-8")
    return "data:image/svg+xml;base64," + base64.b64encode(conteudo).decode()


def text_w(s, size, k=0.56):
    return len(s) * size * k


def base(w, h, body, defs="", topo=0):
    """topo = margem transparente acima do conteúdo (afasta este card do anterior no README)."""
    if topo:
        body = f'<g transform="translate(0 {topo})">{body}</g>'
        h += topo
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="45"/></filter>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>
  <style>
    .f{{font-family:{FONT}}} .m{{font-family:{MONO}}}
    @keyframes drift{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(18px,-12px)}}}}
    @keyframes drift2{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(-22px,10px)}}}}
    @keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
    .d1{{animation:drift 9s ease-in-out infinite}} .d2{{animation:drift2 11s ease-in-out infinite}}
    .cur{{animation:blink 1.1s steps(1) infinite}}
  </style>
  {defs}
</defs>
{body}
</svg>'''


def card(x, y, w, h, cid, blobs, r=16):
    """Retângulo arredondado escuro com 'blobs' coloridos desfocados por dentro."""
    b = "\n".join(
        f'<circle class="{c}" cx="{cx}" cy="{cy}" r="{rr}" fill="{col}" opacity="{op}" filter="url(#{flt})"/>'
        for cx, cy, rr, col, op, c, flt in blobs
    )
    return f'''<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>
<g clip-path="url(#{cid})">
  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0c0e13"/>
  {b}
</g>
<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="{r}" fill="none" stroke="#ffffff" stroke-opacity=".07"/>'''


def pill(cx, cy, label, size=13, pad=14, h=28):
    w = text_w(label, size) + pad * 2
    x = cx - w / 2
    return (f'<rect x="{x:.1f}" y="{cy-h/2}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="#ffffff" fill-opacity=".07" stroke="#ffffff" stroke-opacity=".16"/>'
            f'<text class="f" x="{cx:.1f}" y="{cy+size*0.36:.1f}" font-size="{size}" fill="#dbe0e8" text-anchor="middle" letter-spacing=".3">{label}</text>'), w


def pill_row(labels, cy, size=13, gap=10, pad=14):
    widths = [text_w(l, size) + pad * 2 for l in labels]
    total = sum(widths) + gap * (len(labels) - 1)
    x = (W - total) / 2
    out = []
    for l, w in zip(labels, widths):
        p, _ = pill(x + w / 2, cy, l, size, pad)
        out.append(p)
        x += w + gap
    return "\n".join(out)


PARTES = []   # (altura, conteúdo) de cada card, para montar o profile.svg

# ---------- 1. HEADER ----------
H = 162
body = card(0, 0, W, H, "c0", [
    (90, 140, 115, "#1f7a4f", .55, "d1", "blur"),
    (770, 30, 130, "#8a2240", .55, "d2", "blur"),
    (620, 160, 115, "#3d2d8c", .55, "d1", "blur"),
    (330, -10, 90, "#1d4f7a", .35, "d2", "blur"),
])
body += f'''
<circle cx="{W/2}" cy="47" r="44" fill="none" stroke="#ffffff" stroke-opacity=".05"/>
<text class="f" x="{W/2}" y="62" font-size="40" font-weight="700" fill="#f4f5f7" text-anchor="middle" letter-spacing="-0.5">{NOME}</text>
<text class="f" x="{W/2}" y="90" font-size="13" fill="#cdd3de" text-anchor="middle" letter-spacing="5">{TAGLINE}</text>
{pill_row(TAGS, 126)}'''
PARTES.append((H, body))

# ---------- 2. SOBRE + cards laterais ----------
H = 200
LW = 556
RW = W - LW - GAP_INTERNO
CH = (H - GAP_INTERNO) / 2
body = card(0, 0, LW, H, "c1", [
    (160, 40, 130, "#9b1f45", .6, "d1", "blur"),
    (430, 160, 120, "#4a1f6b", .55, "d2", "blur"),
    (520, 20, 80, "#a33a2a", .35, "d1", "soft"),
])
# linhas finas tipo "circuito" no topo
body += '<path d="M0 46 C120 20 200 70 300 40 S470 30 556 58" fill="none" stroke="#ff6b8b" stroke-opacity=".18"/>'
body += f'''
<text class="f" x="26" y="60" font-size="12.5" fill="#eec2cd" letter-spacing="3">{SOBRE_LABEL}</text>
<text class="f" x="26" y="96" font-size="24" font-weight="650" fill="#f4f5f7">{SOBRE_L1}</text>
<text class="f" x="26" y="126" font-size="24" font-weight="650" fill="#f4f5f7">{SOBRE_L2}</text>
<text class="m" x="26" y="164" font-size="13.5" fill="#dde2ea">{SOBRE_TERM}<tspan class="cur">_</tspan></text>'''
# imagem à direita do texto principal
img = imagem_embutida(IMG_SOBRE) if IMG_SOBRE else None
if img:
    body += f'<image href="{img}" x="310" y="20" width="226" height="160" preserveAspectRatio="xMidYMid meet"/>'

x0 = LW + GAP_INTERNO
body += card(x0, 0, RW, CH, "c2", [
    (x0 + 40, 70, 80, "#2a3f9a", .6, "d1", "soft"),
    (x0 + 230, 10, 70, "#6b2a8a", .5, "d2", "soft"),
], r=14)
# commits do ano + mini gráfico de atividade semanal
cm = buscar_commits()
total_card = f"{cm['total']:,}".replace(",", ".") if cm else "—"
ano = cm["ano"] if cm else datetime.now().year
rotulo = cm.get("rotulo", f"COMMITS EM {ano}") if cm else ("CONTRIBUIÇÕES" if CONTAGEM != "commits" else f"COMMITS EM {ano}")
sub = cm.get("sub", "") if cm else ("últimos 12 meses" if CONTAGEM != "commits" else "")
body += f'''<text class="f" x="{x0+22}" y="{44 if sub else 46}" font-size="30" font-weight="700" fill="#f4f5f7" letter-spacing="-0.5">{total_card}</text>
<text class="f" x="{x0+22}" y="{62 if sub else 68}" font-size="11.5" fill="#c9cfe9" letter-spacing="1.6">{rotulo}</text>'''
if sub:
    body += f'<text class="f" x="{x0+22}" y="77" font-size="10.5" fill="#aeb6d2">{sub}</text>'
sem = cm["semanas"][-20:] if cm else [0] * 20
mx = max(sem) or 1
bx, bw_, gap, base_y, alt = x0 + 152, 3.2, 1.6, 70, 32
for i, v in enumerate(sem):
    h = max(2, v / mx * alt)
    op = .35 + .65 * (v / mx)
    body += f'<rect x="{bx + i*(bw_+gap):.1f}" y="{base_y-h:.1f}" width="{bw_}" height="{h:.1f}" rx="1" fill="#7aa2ff" opacity="{op:.2f}"/>'

y1 = CH + GAP_INTERNO
body += card(x0, y1, RW, CH, "c3", [
    (x0 + 200, y1 + 70, 80, "#1f6b5a", .55, "d2", "soft"),
    (x0 + 30, y1 + 10, 60, "#2a2f8a", .5, "d1", "soft"),
], r=14)
# logo no card de baixo (se não houver imagem, mostra o escudo + texto)
logo = imagem_embutida(IMG_CARD2, max_px=900) if IMG_CARD2 else None
if logo:
    # preenche o card inteiro (slice = cobre tudo, cortando o excesso) e respeita os cantos arredondados
    zw, zh = RW * ZOOM_CARD2, CH * ZOOM_CARD2
    zx = x0 - (zw - RW) * FOCO_CARD2[0]
    zy = y1 - (zh - CH) * FOCO_CARD2[1]
    body += f'<g clip-path="url(#c3)"><image href="{logo}" x="{zx:.1f}" y="{zy:.1f}" width="{zw:.1f}" height="{zh:.1f}" preserveAspectRatio="xMidYMid slice"/></g>'
    body += f'<rect x="{x0+.5}" y="{y1+.5}" width="{RW-1}" height="{CH-1}" rx="14" fill="none" stroke="#ffffff" stroke-opacity=".07"/>'
else:
    # ícone: escudo com check
    sx, sy = x0 + RW / 2, y1 + 34
    body += f'''<path d="M{sx} {sy-15} L{sx+12} {sy-10} L{sx+12} {sy} C{sx+12} {sy+9} {sx+6} {sy+14} {sx} {sy+17} C{sx-6} {sy+14} {sx-12} {sy+9} {sx-12} {sy} L{sx-12} {sy-10} Z" fill="#f2b84b"/>
    <path d="M{sx-5} {sy+1} L{sx-1} {sy+5} L{sx+6} {sy-4}" fill="none" stroke="#2a1f0c" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    <text class="f" x="{sx}" y="{y1+CH-17}" font-size="11.5" fill="#cfe0d6" text-anchor="middle" letter-spacing="2.5">{CARD2}</text>'''
PARTES.append((H, body))

# ---------- 3. STACK ----------
ICON, GAP_I, PAD_G = 64, 10, 22          # tamanho do ícone, espaço entre ícones, respiro de cada lado da divisória
LINHAS = [2, 3]                          # quantos grupos em cada linha (soma = nº de grupos)
MARGEM = 24                              # espaço mínimo nas bordas do card


def larguras(grupos, icon):
    lg = [max(len(ic) * icon + (len(ic) - 1) * GAP_I, text_w(t, 12.5, 0.75)) for t, ic in grupos]
    return lg, sum(lg) + PAD_G * 2 * (len(grupos) - 1)


linhas, i = [], 0
for n in LINHAS:
    linhas.append(STACK[i:i + n]); i += n
if i < len(STACK):
    linhas.append(STACK[i:])                 # grupos que sobraram vão numa linha extra

while max(larguras(l, ICON)[1] for l in linhas) > W - 2 * MARGEM and ICON > 24:
    ICON -= 1                                # se não couber, reduz o ícone sozinho

ALT_LINHA = 20 + ICON + 28                   # título + ícones + respiro
TOPO = 20
H = TOPO + ALT_LINHA * len(linhas) + 6
body = card(0, 0, W, H, "c4", [
    (60, H, 140, "#1f6b45", .45, "d1", "blur"),
    (790, 20, 140, "#7a2240", .4, "d2", "blur"),
    (700, H, 120, "#3a2a7a", .4, "d1", "blur"),
])

for li, grupos in enumerate(linhas):
    y_tit = TOPO + li * ALT_LINHA + 16
    y_ic = y_tit + 18
    if li > 0:   # divisória horizontal entre linhas
        yl = TOPO + li * ALT_LINHA - 10
        body += f'<line x1="{MARGEM+40}" y1="{yl}" x2="{W-MARGEM-40}" y2="{yl}" stroke="#ffffff" stroke-opacity=".08"/>'
    larg, total = larguras(grupos, ICON)
    x = (W - total) / 2
    for g, ((titulo, icones), lw) in enumerate(zip(grupos, larg)):
        cx = x + lw / 2
        body += f'<text class="f" x="{cx:.1f}" y="{y_tit}" font-size="12.5" fill="#c6cdd9" text-anchor="middle" letter-spacing="2.2">{titulo}</text>'
        w_ic = len(icones) * ICON + (len(icones) - 1) * GAP_I
        ix = cx - w_ic / 2
        for url in icones:
            d = icone(url)
            if d:
                body += f'<image href="{d}" x="{ix:.1f}" y="{y_ic}" width="{ICON}" height="{ICON}"/>'
            else:  # marcador se o download falhar
                body += f'<circle cx="{ix+ICON/2:.1f}" cy="{y_ic+ICON/2}" r="{ICON/2}" fill="#000" stroke="#ffffff" stroke-opacity=".15"/>'
            ix += ICON + GAP_I
        x += lw
        if g < len(grupos) - 1:  # divisória vertical
            dx = x + PAD_G
            body += f'<line x1="{dx:.1f}" y1="{y_tit-14}" x2="{dx:.1f}" y2="{y_ic+ICON+4}" stroke="#ffffff" stroke-opacity=".10"/>'
            x += PAD_G * 2
print(f"Stack: ícones de {ICON}px em {len(linhas)} linha(s)")
PARTES.append((H, body))

# ---------- 3b. SVG ÚNICO (header + sobre + stack) ----------
# Um arquivo só = espaçamento exato entre os cards, igual no preview e no GitHub.
y, juntos = 0, []
for h_, b_ in PARTES:
    juntos.append(f'<g transform="translate(0 {y})">{b_}</g>')
    y += h_ + ESPACO
open(f"{OUT}/profile.svg", "w", encoding="utf-8").write(base(W, y - ESPACO, "\n".join(juntos)))
for antigo in ("header.svg", "about.svg", "stack.svg"):   # limpa os arquivos separados antigos
    p = os.path.join(OUT, antigo)
    if os.path.exists(p):
        os.remove(p)

# ---------- 4. BOTÕES ----------
ICONS = {
    # ícones genéricos desenhados à mão (sem logotipos de marca)
    "code": '<path d="M-4 -6 L-10 0 L-4 6 M4 -6 L10 0 L4 6" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "brief": '<rect x="-8" y="-4" width="16" height="11" rx="2" fill="none" stroke="#fff" stroke-width="1.8"/><path d="M-3 -4 V-7 H3 V-4" fill="none" stroke="#fff" stroke-width="1.8"/>',
    "chat": '<path d="M-8 -6 H8 A2 2 0 0 1 10 -4 V4 A2 2 0 0 1 8 6 H-2 L-7 10 V6 H-8 A2 2 0 0 1 -10 4 V-4 A2 2 0 0 1 -8 -6 Z" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/>',
    "globe": '<circle cx="0" cy="0" r="9" fill="none" stroke="#fff" stroke-width="1.8"/><ellipse cx="0" cy="0" rx="4" ry="9" fill="none" stroke="#fff" stroke-width="1.6"/><path d="M-9 0 H9 M-7.5 -4.5 H7.5 M-7.5 4.5 H7.5" fill="none" stroke="#fff" stroke-width="1.4"/>',
    "mail": '<rect x="-8" y="-6" width="16" height="12" rx="2" fill="none" stroke="#fff" stroke-width="1.8"/><path d="M-8 -5 L0 1 L8 -5" fill="none" stroke="#fff" stroke-width="1.8"/>',
}
BTNS = [("whatsapp", "WhatsApp", "chat", "#25d366"),
        ("linkedin", "LinkedIn", "brief", "#3b82f6"),
        ("email", "Email", "mail", "#e5484d"),
        ("site", "Meu Site", "globe", "#a78bfa")]
for slug, label, icon, col in BTNS:
    bw, bh = 140, 42
    # texto centralizado no botão (text-anchor=middle); o ícone fica logo à esquerda dele
    tw = text_w(label, 14.5, 0.64)
    tx = bw / 2 + 10                             # centro do texto (desloca um pouco p/ dar lugar ao ícone)
    ix = tx - tw / 2 - 15                        # centro do ícone
    s = f'''<rect x="1" y="1" width="{bw-2}" height="{bh-2}" rx="{bh/2-1}" fill="#111318" stroke="{col}" stroke-opacity=".55" stroke-width="1.5"/>
<rect x="1" y="1" width="{bw-2}" height="{bh-2}" rx="{bh/2-1}" fill="{col}" fill-opacity=".06"/>
<g transform="translate({ix:.1f} {bh/2}) scale(.9)">{ICONS[icon]}</g>
<text class="f" x="{tx:.1f}" y="{bh/2+5}" font-size="14.5" font-weight="600" fill="#f5f6f8" text-anchor="middle">{label}</text>'''
    open(f"{OUT}/btn-{slug}.svg", "w", encoding="utf-8").write(base(bw, bh, s))

print("SVGs gerados em:", OUT)
for f in sorted(os.listdir(OUT)):
    print("  -", f)
print("Nome no header:", NOME)
print("Card:", total_card, rotulo, sub)