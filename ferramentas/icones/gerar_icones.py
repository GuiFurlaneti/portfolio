#!/usr/bin/env python3
"""Gera o subconjunto local do Bootstrap Icons usado no portfólio.

Ferramenta de manutenção: o site não depende dela para funcionar.

O que faz:
  1. Procura as classes `bi-*` usadas em index.html e js/*.js.
  2. Obtém o pacote oficial bootstrap-icons (npm) na versão fixada abaixo e confere o
     sha512 publicado pelo registro npm antes de usar qualquer arquivo.
  3. Gera fonts/bootstrap-icons-subset.woff2 só com os glifos usados.
  4. Reescreve, em css/styles.css, o bloco entre os marcadores ICONES:INICIO e ICONES:FIM.
  5. Copia a licença MIT do pacote para fonts/LICENSE-bootstrap-icons.txt.

Uso (na raiz do repositório ou em qualquer pasta; os caminhos partem deste arquivo):
    py -m pip install fonttools==4.55.3 brotli==1.1.0
    py ferramentas/icones/gerar_icones.py               # baixa o pacote do registro npm
    py ferramentas/icones/gerar_icones.py --pacote X.tgz  # usa um .tgz já baixado (mesmo sha512)
    py ferramentas/icones/gerar_icones.py --verificar   # só confere se os arquivos estão em dia

Detalhes em fonts/README.md.
"""
import argparse
import base64
import hashlib
import io
import pathlib
import re
import sys
import tarfile
import urllib.request

VERSAO = "1.10.5"
URL_PACOTE = f"https://registry.npmjs.org/bootstrap-icons/-/bootstrap-icons-{VERSAO}.tgz"
# dist.integrity publicado em https://registry.npmjs.org/bootstrap-icons/1.10.5
SHA512_PACOTE = "oSX26F37V7QV7NCE53PPEL45d7EGXmBgHG3pDpZvcRaKVzWMqIRL9wcqJUyEha1esFtM3NJzvmxFXDxjJYD0jQ=="

RAIZ = pathlib.Path(__file__).resolve().parents[2]
ARQ_HTML = RAIZ / "index.html"
PASTA_JS = RAIZ / "js"
ARQ_CSS = RAIZ / "css" / "styles.css"
ARQ_WOFF2 = RAIZ / "fonts" / "bootstrap-icons-subset.woff2"
ARQ_LICENCA = RAIZ / "fonts" / "LICENSE-bootstrap-icons.txt"
INICIO = "/* ICONES:INICIO"
FIM = "/* ICONES:FIM */"


def ler_pacote(caminho):
    dados = pathlib.Path(caminho).read_bytes() if caminho else urllib.request.urlopen(URL_PACOTE, timeout=60).read()
    calculado = base64.b64encode(hashlib.sha512(dados).digest()).decode()
    if calculado != SHA512_PACOTE:
        sys.exit(f"ERRO: sha512 do pacote não confere (esperado {SHA512_PACOTE}, obtido {calculado}).")
    with tarfile.open(fileobj=io.BytesIO(dados), mode="r:gz") as tar:
        ler = lambda nome: tar.extractfile(f"package/{nome}").read()
        return ler("font/bootstrap-icons.css").decode("utf-8"), ler("font/fonts/bootstrap-icons.woff2"), ler("LICENSE").decode("utf-8")


def icones_usados():
    textos = [ARQ_HTML.read_text(encoding="utf-8")] + [p.read_text(encoding="utf-8") for p in sorted(PASTA_JS.glob("*.js"))]
    return sorted({m for t in textos for m in re.findall(r"\bbi-[a-z0-9-]+", t)})


def gerar(css_original, woff2_original, nomes):
    regras = []
    for nome in nomes:
        m = re.search(r"\." + re.escape(nome) + r'::before \{ content: "\\([0-9a-f]+)"; \}', css_original)
        if not m:
            sys.exit(f"ERRO: o ícone {nome} não existe no Bootstrap Icons {VERSAO}.")
        regras.append((nome, m.group(1)))

    from fontTools import subset, ttLib  # importado aqui para --help funcionar sem fonttools

    opcoes = subset.Options()
    opcoes.flavor = "woff2"
    opcoes.layout_features = []
    opcoes.hinting = False
    # recalcBBoxes=False: o woff2 oficial guarda xMin=0 e lsb=0 em glifos cujo contorno começa depois de x=0.
    # Recalcular as caixas (padrão do fontTools) mantém lsb=0 com xMin>0, e o rasterizador desloca o
    # glifo para a esquerda. Preservar as caixas originais reproduz a renderização oficial pixel a pixel.
    fonte = ttLib.TTFont(io.BytesIO(woff2_original), recalcTimestamp=False, recalcBBoxes=False)
    sub = subset.Subsetter(options=opcoes)
    sub.populate(unicodes=[int(cp, 16) for _, cp in regras])
    sub.subset(fonte)
    saida = io.BytesIO()
    fonte.flavor = "woff2"
    fonte.save(saida)
    woff2 = saida.getvalue()

    # Todos os code points precisam estar no subconjunto gerado
    cmap = ttLib.TTFont(io.BytesIO(woff2)).getBestCmap()
    faltando = [n for n, cp in regras if int(cp, 16) not in cmap]
    if faltando:
        sys.exit(f"ERRO: glifos ausentes no subconjunto: {faltando}")

    base = re.search(r"\.bi::before,[\s\S]*?\}\n", css_original).group(0)
    bloco = (
        f"{INICIO} — gerado por ferramentas/icones/gerar_icones.py; não editar à mão.\n"
        f"   Bootstrap Icons {VERSAO} (MIT, fonts/LICENSE-bootstrap-icons.txt): {len(regras)} ícones usados no site. */\n"
        "@font-face {\n"
        "  font-display: block;\n"
        '  font-family: "bootstrap-icons";\n'
        '  src: url("../fonts/bootstrap-icons-subset.woff2") format("woff2");\n'
        "}\n"
        f"{base}"
        + "".join(f'.{n}::before {{ content: "\\{cp}"; }}\n' for n, cp in regras)
        + f"{FIM}"
    )
    return woff2, bloco


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pacote", help="arquivo bootstrap-icons-1.10.5.tgz já baixado")
    p.add_argument("--verificar", action="store_true", help="não grava; falha se os arquivos não estiverem em dia")
    a = p.parse_args()

    css_original, woff2_original, licenca = ler_pacote(a.pacote)
    nomes = icones_usados()
    woff2, bloco = gerar(css_original, woff2_original, nomes)

    css = ARQ_CSS.read_text(encoding="utf-8")
    i, f = css.find(INICIO), css.find(FIM)
    if i < 0 or f < i:
        sys.exit("ERRO: marcadores ICONES:INICIO/ICONES:FIM não encontrados em css/styles.css.")
    css_novo = css[:i] + bloco + css[f + len(FIM):]

    if a.verificar:
        ok = (ARQ_WOFF2.exists() and ARQ_WOFF2.read_bytes() == woff2) and css_novo == css
        print(f"{len(nomes)} ícones; subconjunto {'em dia' if ok else 'DESATUALIZADO'}.")
        sys.exit(0 if ok else 1)

    ARQ_WOFF2.parent.mkdir(exist_ok=True)
    ARQ_WOFF2.write_bytes(woff2)
    ARQ_LICENCA.write_text(licenca, encoding="utf-8")
    ARQ_CSS.write_text(css_novo, encoding="utf-8", newline="")
    sha = hashlib.sha256(woff2).hexdigest()
    print(f"{len(nomes)} ícones; {ARQ_WOFF2.relative_to(RAIZ)} = {len(woff2)} bytes, sha256 {sha}")


if __name__ == "__main__":
    main()
