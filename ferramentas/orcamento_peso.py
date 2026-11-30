# -*- coding: utf-8 -*-
"""Orcamento de peso da web: falha (codigo 1) se o pacote passar do limite.

Mede o gzip (nivel 9) de web/dist/assets/*.js e *.css: o total de cada tipo e
o chunk de entrada (o script que o index.html carrega). Compara com os limites
de web/orcamento.json ({"js_kb": ..., "css_kb": ..., "entrada_kb": ...}) e
imprime atual, limite e folga. "entrada_kb" e "fontes_kb" sao opcionais: sem o
primeiro o chunk de entrada so e informado; "fontes_kb" limita a soma dos
.woff2 de web/dist/fontes (sem gzip, que woff2 ja vem comprimido), para trocar
de fonte sem o total crescer. Vale o limite do entrada porque, com as telas em
React.lazy, uma tela que volta a ser importada direto no App pesa na entrada
sem mexer no total. KB e 1000 bytes (o `npm run build` conta igual; o gzip dele
e de outro nivel, entao os numeros diferem um pouco).

    python ferramentas/orcamento_peso.py
    python ferramentas/orcamento_peso.py --limite-js 120 --limite-css 20   # teste

Python stdlib pura. Rode depois de `cd web && npm run build`. No GitHub
Actions tambem escreve o resumo em $GITHUB_STEP_SUMMARY.
"""

import argparse
import glob
import gzip
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(RAIZ, "web", "dist")
ORCAMENTO = os.path.join(RAIZ, "web", "orcamento.json")


def gzip_kb(caminho):
    with open(caminho, "rb") as f:
        return len(gzip.compress(f.read(), 9)) / 1000


def chunk_de_entrada():
    """Nome do .js que o index.html carrega, ou None se nao achar."""
    with open(os.path.join(DIST, "index.html"), encoding="utf-8") as f:
        html = f.read()
    achado = re.search(r'<script[^>]*\ssrc="[^"]*?/?assets/([^"]+\.js)"', html)
    return achado.group(1) if achado else None


def medir():
    """{'js': total, 'css': total, 'entrada': kb do chunk de entrada, 'chunks': n}."""
    assets = os.path.join(DIST, "assets")
    js = sorted(glob.glob(os.path.join(assets, "*.js")))
    css = sorted(glob.glob(os.path.join(assets, "*.css")))
    if not js or not css:
        sys.exit("web/dist/assets sem .js/.css: rode 'cd web && npm run build' antes.")
    entrada = chunk_de_entrada()
    pesos = {os.path.basename(c): gzip_kb(c) for c in js}
    return {
        "js": sum(pesos.values()),
        "css": sum(gzip_kb(c) for c in css),
        "entrada": pesos.get(entrada, 0.0),
        "fontes": sum(os.path.getsize(c) for c in glob.glob(os.path.join(DIST, "fontes", "*.woff2"))) / 1000,
        "entrada_nome": entrada or "?",
        "chunks": len(js),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--limite-js", type=float, help="limite de JS em KB (padrao: web/orcamento.json)")
    ap.add_argument("--limite-css", type=float, help="limite de CSS em KB (padrao: web/orcamento.json)")
    ap.add_argument("--limite-fontes", type=float, help="limite das fontes .woff2 em KB (padrao: web/orcamento.json)")
    ap.add_argument("--limite-entrada", type=float, help="limite do chunk de entrada em KB (padrao: web/orcamento.json)")
    args = ap.parse_args()

    with open(ORCAMENTO, encoding="utf-8") as f:
        orcamento = json.load(f)
    limites = {
        "js": args.limite_js if args.limite_js is not None else float(orcamento["js_kb"]),
        "css": args.limite_css if args.limite_css is not None else float(orcamento["css_kb"]),
        "entrada": args.limite_entrada if args.limite_entrada is not None else orcamento.get("entrada_kb"),
        "fontes": args.limite_fontes if args.limite_fontes is not None else orcamento.get("fontes_kb"),
    }

    m = medir()
    linhas = []
    estourou = False
    for chave, rotulo in (("js", "JS total"), ("css", "CSS total"), ("entrada", "JS entrada"),
                           ("fontes", "Fontes")):
        atual, limite = m[chave], limites[chave]
        if limite is None:
            continue
        limite = float(limite)
        folga = limite - atual
        ok = folga >= 0
        estourou = estourou or not ok
        linhas.append((rotulo, atual, limite, folga, ok))

    print("Orcamento de peso (gzip nivel 9, KB = 1000 bytes; fontes sem gzip)")
    for rotulo, atual, limite, folga, ok in linhas:
        sinal = "ok     " if ok else "ESTOUROU"
        print(f"  {sinal} {rotulo:<10} atual {atual:7.2f}  limite {limite:7.2f}  folga {folga:+7.2f}")
    print(f"  entrada = {m['entrada_nome']}; {m['chunks']} arquivos .js no total")

    resumo = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumo:
        with open(resumo, "a", encoding="utf-8") as f:
            f.write("### Orçamento de peso da web (gzip)\n\n")
            f.write("| | atual (KB) | limite (KB) | folga (KB) | |\n|---|---:|---:|---:|---|\n")
            for rotulo, atual, limite, folga, ok in linhas:
                f.write(f"| {rotulo} | {atual:.2f} | {limite:.2f} | {folga:+.2f} | {'ok' if ok else '**estourou**'} |\n")
            f.write(f"\nChunk de entrada (`{m['entrada_nome']}`): {m['entrada']:.2f} KB, "
                    f"{m['chunks']} arquivos `.js`.\n")

    if estourou:
        print("\nO pacote passou do orcamento. Tire peso (import pesado, tela nova fora do "
              "lazy) ou, se o aumento e deliberado, suba o limite em web/orcamento.json "
              "explicando o porque na PR.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
