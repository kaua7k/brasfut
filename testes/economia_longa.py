# -*- coding: utf-8 -*-
"""Recorte longo da economia (E4): o clube do jogador, a folha BR x Europa e as compras da IA.

Nao e teste da suite (nao comeca com test_): leva ~40 s por temporada. Responde tres perguntas
de docs/proxima-onda.md secao 4:
  (a) o clube do JOGADOR fica rico demais cedo? (caixa, receita e gasto do ano, posicao no caixa
      da serie e contra a mediana da Serie A; o jogador aqui nao compra nem vende nada: e o teto
      do que o orcamento dele da)
  (b) a IA brasileira passa a pagar mais salario que a europeia? (por liga: salario medio do
      elenco, p90 de salario, folha semanal, folha / receita)
  (c) a IA compra demais? (por temporada e liga compradora: compras pagas, valor, salario medio
      das contratadas, livres, e quanto do dinheiro vai para fora do pais)

    cd testes
    python economia_longa.py --anos 12 --seed 77 --saida longa_77.json
    python economia_longa.py --anos 12 --seed 77 --div A     # o jogador comeca num clube da Serie A
    python economia_longa.py --resumir longa_77.json longa_1127.json   # reimprime os relatorios (um apos o outro)

Usa um save proprio em testes/_tmp; uma carreira por vez.
"""

import argparse
import json
import os
import statistics as st
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
os.chdir(AQUI)
import apoio  # noqa: E402

eng = apoio.eng
apoio.SAVE_TESTE = os.path.join(apoio.TMP, "economia_longa_save.json")
eng.SAVE = apoio.SAVE_TESTE

LIGAS = ["A", "B", "C", "D", "ENG", "ESP", "POR", "USA", "ARG", "COL", "BOL"]
BRASIL = ("A", "B", "C", "D")

COMPRAS = {}                 # temporada -> liga compradora -> contadores
_transferir = eng.transferir


def _contar(G, pid, destino_id, valor):
    """Conta toda transferencia em que o comprador e um clube da IA, antes de ela acontecer."""
    j = G["jogadores"][pid]
    dest = G["clubes"][destino_id]
    if destino_id != G.get("clube"):
        origem = G["clubes"].get(j["clube"]) if j["clube"] else None
        t = COMPRAS.setdefault(int(G["temporada"]), {}).setdefault(dest["divisao"], {
            "pagas": 0, "valor": 0, "salario": 0, "livres": 0, "gratis": 0, "fora": 0, "valor_fora": 0, "dentro": 0})
        if valor and origem is not None:
            t["pagas"] += 1
            t["valor"] += int(valor)
            t["salario"] += int(j["salario"])
            origem_br = origem["divisao"] in BRASIL
            dest_br = dest["divisao"] in BRASIL
            if origem_br != dest_br:
                t["fora"] += 1
                t["valor_fora"] += int(valor)
            else:
                t["dentro"] += 1
        elif origem is None:
            t["livres"] += 1                  # agente livre
        else:
            t["gratis"] += 1                  # entre clubes por valor zero (devolucao, troca)
    return _transferir(G, pid, destino_id, valor)


eng.transferir = _contar


def p90(v):
    v = sorted(v)
    return v[0] if len(v) < 2 else st.quantiles(v, n=10, method="inclusive")[8]


def retrato(G, ano):
    """O mundo no fim do ano (depois da virada): uma foto por liga e o clube do jogador."""
    out = {"ano": ano, "ligas": {}}
    for d in LIGAS:
        cs = [c for c in G["clubes"].values() if c["divisao"] == d and c["id"] != G["clube"]]
        if not cs:
            continue
        salarios = [G["jogadores"][p]["salario"] for c in cs for p in c["elenco"]]
        medios = [st.mean(G["jogadores"][p]["salario"] for p in c["elenco"]) for c in cs if c["elenco"]]
        folha = [eng.folha_semanal(G, c) for c in cs]
        jogs = [G["jogadores"][p] for c in cs for p in c["elenco"]]
        faixa = [j["salario"] for j in jogs if 70 <= j["ovr"] <= 75]
        rec = [max(1, eng.receita_mensal(G, c)) / 4.0 for c in cs]
        out["ligas"][d] = {
            "n": len(cs),
            "caixa": int(st.median(c["dinheiro"] for c in cs)),
            "negativos": sum(1 for c in cs if c["dinheiro"] < 0),
            "salario_medio": int(st.median(medios)),
            "salario_p90": int(p90(salarios)),
            # controla o overall: o salario de quem tem 70-75 sobe sozinho (inflacao) ou so o elenco melhora?
            "ovr_medio": round(st.mean(j["ovr"] for j in jogs), 2),
            "salario_ovr70_75": int(st.median(faixa)) if faixa else 0,
            "n_ovr70_75": len(faixa),
            "folha_semanal": int(st.median(folha)),
            "receita_semanal": int(st.median(rec)),
            "folha_sobre_receita": round(st.median(f / r for f, r in zip(folha, rec)), 3),
        }
    c = G["clubes"][G["clube"]]
    mesma = sorted((x["dinheiro"] for x in G["clubes"].values() if x["divisao"] == c["divisao"]), reverse=True)
    out["jogador"] = {"divisao": c["divisao"], "caixa": int(c["dinheiro"]),
                      "posicao_no_caixa": mesma.index(c["dinheiro"]) + 1, "de": len(mesma),
                      "mediana_da_serie": int(st.median(mesma)),
                      "mediana_serie_a": int(st.median(x["dinheiro"] for x in G["clubes"].values()
                                                       if x["divisao"] == "A" and x["id"] != G["clube"])),
                      "folha_semanal": int(eng.folha_semanal(G, c))}
    return out


def rodar(anos, seed, divisao):
    if os.path.exists(apoio.SAVE_TESTE):
        os.remove(apoio.SAVE_TESTE)
    COMPRAS.clear()
    eng.rng.seed(seed)
    clubes = apoio.chamar("POST", "/api/novo", {"nome": "Longa", "opcoes": {"sem_demissao": True}})["clubes"]
    do_nivel = [c for c in clubes if c["divisao"] == divisao]
    apoio.chamar("POST", "/api/clube", {"id": do_nivel[3 if len(do_nivel) > 3 else 0]["id"]})
    G = apoio.SESSAO.G
    anos_fotos = [retrato(G, int(G["temporada"]))]
    anuais = []
    t0 = time.time()
    for _ in range(anos):
        for _ in range(90):
            if eng.temporada_encerrada(G):
                break
            apoio.avancar({"leve": True})
        s = eng.stats_ano(G)                       # receita e gasto do ano do clube do jogador
        anuais.append({"ano": int(G["temporada"]), "receita": int(s.get("receita", 0)),
                       "gasto": int(s.get("gasto", 0)), "divisao_no_ano": G["clubes"][G["clube"]]["divisao"]})
        apoio.avancar()
        apoio.SESSAO.pendencia = None
        G = apoio.SESSAO.G
        anos_fotos.append(retrato(G, int(G["temporada"])))
        print("  temporada %d fechada (%.0f s)" % (G["temporada"] - 1, time.time() - t0), flush=True)
    return {"seed": seed, "divisao_inicial": divisao, "fotos": anos_fotos, "jogador_ano": anuais,
            "compras": {str(k): v for k, v in sorted(COMPRAS.items())}}


def mi(x):
    return "%6.1f" % (x / 1e6)


def imprimir(r):
    fotos = r["fotos"]
    print("\n=== seed %d, jogador comeca na Serie %s" % (r["seed"], r["divisao_inicial"]))
    print("\n(a) clube do jogador: caixa (mi) | receita e gasto do ano (mi) | posicao no caixa da serie | mediana da serie | mediana da A")
    for i, f in enumerate(fotos):
        j = f["jogador"]
        anual = r["jogador_ano"][i - 1] if i else None
        ra = "%s %s" % (mi(anual["receita"]), mi(anual["gasto"])) if anual else "%13s" % "-"
        print("  %d  Serie %s  caixa %s  | %s | %2d de %d | serie %s | A %s" % (
            f["ano"], j["divisao"], mi(j["caixa"]), ra, j["posicao_no_caixa"], j["de"],
            mi(j["mediana_da_serie"]), mi(j["mediana_serie_a"])))
    print("\n(b) salario medio do elenco por liga (mil R$/mes)  |  folha semanal mediana (mil)  |  folha / receita")
    print("  liga  " + "".join("%11d" % f["ano"] for f in fotos[::2]))
    for chave, rotulo, fmt in (("salario_medio", "salario medio", lambda v: "%11.0f" % (v / 1e3)),
                               ("salario_p90", "salario p90", lambda v: "%11.0f" % (v / 1e3)),
                               ("ovr_medio", "overall medio do elenco", lambda v: "%11.1f" % v),
                               ("salario_ovr70_75", "salario de quem tem overall 70-75", lambda v: "%11.0f" % (v / 1e3)),
                               ("folha_semanal", "folha semanal", lambda v: "%11.0f" % (v / 1e3)),
                               ("folha_sobre_receita", "folha/receita", lambda v: "%11.2f" % v)):
        print("  -- %s" % rotulo)
        for d in LIGAS:
            if d in fotos[0]["ligas"]:
                print("  %-5s " % d + "".join(fmt(f["ligas"][d][chave]) for f in fotos[::2]))
    print("\n(c) compras pagas da IA por ano: n / valor (mi) / salario medio da contratada (mil) / % para fora do pais")
    anos_c = sorted(r["compras"])
    print("  liga  " + "".join("%29s" % a for a in anos_c[::2]))
    for d in LIGAS:
        linha = []
        for a in anos_c[::2]:
            t = r["compras"][a].get(d)
            if not t or not t["pagas"]:
                linha.append("%29s" % "-")
            else:
                linha.append("%5d %7.0f %6.0f %5.0f%%  " % (t["pagas"], t["valor"] / 1e6, t["salario"] / t["pagas"] / 1e3,
                                                          100.0 * t["fora"] / t["pagas"]))
        print("  %-5s " % d + "".join(linha))
    tot = {a: sum(t["pagas"] for t in r["compras"][a].values()) for a in anos_c}
    liv = {a: sum(t["livres"] for t in r["compras"][a].values()) for a in anos_c}
    print("  total pagas por ano: " + " ".join("%s:%d" % (a, tot[a]) for a in anos_c))
    print("  livres por ano:      " + " ".join("%s:%d" % (a, liv[a]) for a in anos_c))


def resumir(arquivos):
    rs = [json.load(open(a, encoding="utf-8")) for a in arquivos]
    for r in rs:
        imprimir(r)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--anos", type=int, default=12)
    p.add_argument("--seed", type=int, default=77)
    p.add_argument("--div", default="B", choices=list(BRASIL))
    p.add_argument("--saida")
    p.add_argument("--resumir", nargs="+")
    a = p.parse_args()
    if a.resumir:
        resumir(a.resumir)
        return
    r = rodar(a.anos, a.seed, a.div)
    imprimir(r)
    if a.saida:
        with open(a.saida, "w", encoding="utf-8") as f:
            json.dump(r, f)
        print("\ngravado em %s" % a.saida)


if __name__ == "__main__":
    main()
