# -*- coding: utf-8 -*-
"""Variantes de calibragem da economia por monkeypatch (E4, passo 2): so MEDE, nenhuma regra do jogo muda.

Reaproveita testes/economia_longa.py (a carreira longa, o recorte por liga e as compras da IA) e liga, so no
processo do harness, alavancas candidatas para ver o efeito delas contra as metas antes de qualquer codigo:

  L1   o mundo inicial nasce mais maduro: criar_mundo desconta a folga do potencial dos profissionais do mundo
       novo (pot = ovr + k * (pot - ovr)); a base e as criacoes futuras nao mudam. Mata a deriva transitoria.
  L3   o EQUILIBRIO do overall cai: sortear_potencial desconta `d` pontos do potencial sorteado (jogador do mundo
       novo e da base de todos os anos; nunca abaixo do overall). A L1 sozinha nao basta: o equilibrio do overall
       e definido pelo potencial das novas geracoes, nao pela folga do mundo inicial.
  L3BR como a L3, mas o desconto de potencial so vale para jogador de clube/base das series brasileiras (mundo novo,
       cria da base e candidatos da peneira); a Europa e o resto do mundo ficam como estao.
  L2a  teto de salario de contratacao e renovacao por serie, ligado a receita do clube: nenhum contrato da IA passa
       de `mult * alvo * receita_mensal / 28` (alvo = folha/receita desejada: A e B-D). Vale em transferir,
       exigencia_salarial, exigencia_renovacao e no fim de contrato.
  L2b  a receita (TV e patrocinio, via _receita_base) de B, C e D acompanha o overall medio da serie:
       fator = 1 + g * (overall medio hoje - overall medio no inicio), por ponto de overall.

    cd testes
    python variantes_economia.py --variante L1 --seed 77 --anos 20 --saida v_L1_77.json
    python variantes_economia.py --variante L1L2a --seed 1127 --anos 12 --saida v_L1L2a_1127.json
    python variantes_economia.py --variante L1L2b --g 0.25 --seed 77 --anos 12 --saida v_L1L2b_77.json
    python variantes_economia.py --tabela longa_77_B_20a.json v_L1_77.json v_L1L2a_77.json   # compara (anos 12 e 20)

`--variante base` roda sem alavanca (confere que o harness reproduz o baseline). Mede tambem os gols por jogo e
o aproveitamento do mandante (todas as partidas simuladas). Um harness por vez, sem navegador aberto.
"""

import argparse
import json
import os
import re
import statistics as st
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import economia_longa as el  # noqa: E402  (aponta o save para testes/_tmp e embrulha eng.transferir)

eng = el.eng
apoio = el.apoio
apoio.SAVE_TESTE = os.path.join(apoio.TMP, "variantes_economia_save.json")
eng.SAVE = apoio.SAVE_TESTE

ESTAT = {"jogos": 0, "gols": 0, "casa": 0, "empate": 0}
OVR_INICIAL = {}
FATOR_RECEITA = {}
_simular = eng.simular


def _simular_contado(G, casa_id, fora_id, comp="liga", neutro=False):
    r = _simular(G, casa_id, fora_id, comp, neutro)
    ESTAT["jogos"] += 1
    ESTAT["gols"] += r["gc"] + r["gf"]
    ESTAT["casa"] += r["gc"] > r["gf"]
    ESTAT["empate"] += r["gc"] == r["gf"]
    return r


eng.simular = _simular_contado


# --------------------------------------------------------------------------- L1
def aplicar_l1(k):
    original = eng.criar_mundo

    def criar_mundo(*a, **kw):
        G = original(*a, **kw)
        for j in G["jogadores"].values():
            if not eng.da_base(j):
                j["pot"] = max(j["ovr"], j["ovr"] + int(round(k * (j["pot"] - j["ovr"]))))
        return G

    eng.criar_mundo = criar_mundo


# --------------------------------------------------------------------------- L3
def aplicar_l3(d):
    original = eng.sortear_potencial

    def sortear_potencial(ovr, idade, qualidade):
        return int(max(ovr, original(ovr, idade, qualidade) - d))

    eng.sortear_potencial = sortear_potencial


# ------------------------------------------------------------------------- L3BR
def aplicar_l3br(d):
    def desconta(j):
        j["pot"] = int(max(j["ovr"], j["pot"] - d))

    criar_mundo, gerar_cria, novo_candidato = eng.criar_mundo, eng.gerar_cria, eng._novo_candidato

    def criar_mundo_br(*a, **kw):
        G = criar_mundo(*a, **kw)
        for j in G["jogadores"].values():
            c = G["clubes"].get(j["clube"]) if j.get("clube") else None
            if c and c["divisao"] in eng.DIVISOES_BR:
                desconta(j)
        return G

    def gerar_cria_br(G, c, usados, idade=None):
        j = gerar_cria(G, c, usados, idade)
        if c["divisao"] in eng.DIVISOES_BR:
            desconta(j)
        return j

    def novo_candidato_br(G, c, regiao, foco):
        k = novo_candidato(G, c, regiao, foco)
        if c["divisao"] in eng.DIVISOES_BR:
            k["pot"] = int(max(k["ovr"], k["pot"] - d))
        return k

    eng.criar_mundo, eng.gerar_cria, eng._novo_candidato = criar_mundo_br, gerar_cria_br, novo_candidato_br


# -------------------------------------------------------------------------- L2a
def aplicar_l2a(alvo_a, alvo_bd, mult):
    def teto_do_clube(G, c):
        alvo = alvo_a if c["divisao"] == "A" else alvo_bd if c["divisao"] in ("B", "C", "D") else None
        return int(mult * alvo * eng.receita_mensal(G, c) / 28.0) if alvo else None

    exig, ren, tr, fim = eng.exigencia_salarial, eng.exigencia_renovacao, eng.transferir, eng.fim_de_contrato

    def exigencia_salarial(G, j, destino, anos=3):
        v, t = exig(G, j, destino, anos), teto_do_clube(G, destino)
        return min(v, t) if t else v

    def exigencia_renovacao(G, j, anos=3):
        v = ren(G, j, anos)
        c = G["clubes"].get(j["clube"]) if j["clube"] else None
        t = teto_do_clube(G, c) if c else None
        return min(v, t) if t else v

    def transferir(G, pid, destino_id, valor):
        r = tr(G, pid, destino_id, valor)
        if destino_id != G.get("clube"):
            t, j = teto_do_clube(G, G["clubes"][destino_id]), G["jogadores"][pid]
            if t and j["salario"] > t:
                j["salario"] = t
        return r

    def fim_de_contrato(G):
        r = fim(G)
        tetos = {}
        for j in G["jogadores"].values():
            c = G["clubes"].get(j["clube"]) if j["clube"] else None
            if not c or c["id"] == G.get("clube") or eng.da_base(j):
                continue
            if c["id"] not in tetos:
                tetos[c["id"]] = teto_do_clube(G, c)
            if tetos[c["id"]] and j["salario"] > tetos[c["id"]]:
                j["salario"] = tetos[c["id"]]
        return r

    eng.exigencia_salarial, eng.exigencia_renovacao = exigencia_salarial, exigencia_renovacao
    eng.transferir, eng.fim_de_contrato = transferir, fim_de_contrato


# -------------------------------------------------------------------------- L2b
def aplicar_l2b(g, divisoes=("B", "C", "D")):
    base, economia = eng._receita_base, eng.economia_semanal

    def atualizar(G):
        for d in divisoes:
            pros = [G["jogadores"][p]["ovr"] for c in G["clubes"].values() if c["divisao"] == d for p in c["elenco"]]
            if pros:
                media = sum(pros) / len(pros)
                OVR_INICIAL.setdefault(d, media)
                FATOR_RECEITA[d] = 1.0 + g * max(0.0, media - OVR_INICIAL[d])

    def economia_semanal(G):
        atualizar(G)
        return economia(G)

    def receita_base(c):
        return int(base(c) * FATOR_RECEITA.get(c["divisao"], 1.0))

    eng.economia_semanal, eng._receita_base = economia_semanal, receita_base


# ------------------------------------------------------------------------ resumo
def marcos(fotos, ano_n):
    return fotos[ano_n] if ano_n < len(fotos) else None


def resumir(r):
    """As metas, nos anos 12 e 20 (quando a carreira tem): o que a tabela compara."""
    f = r["fotos"]
    out = {"variante": r["variante"], "seed": r["seed"], "anos": len(f) - 1}
    for n in (12, 20):
        x = marcos(f, n)
        if not x:
            continue
        L = x["ligas"]
        eu = [st.mean((L["ENG"][k], L["ESP"][k])) for k in ("salario_medio",)]
        out[str(n)] = {
            "ovr_A": L["A"]["ovr_medio"], "ovr_B": L["B"]["ovr_medio"], "ovr_C": L["C"]["ovr_medio"], "ovr_D": L["D"]["ovr_medio"],
            "deriva_A": round(L["A"]["ovr_medio"] - f[0]["ligas"]["A"]["ovr_medio"], 1),
            "deriva_BCD": round(st.mean(L[d]["ovr_medio"] - f[0]["ligas"][d]["ovr_medio"] for d in "BCD"), 1),
            "sal_A_sobre_EU": round(L["A"]["salario_medio"] / eu[0], 2),
            "folha_receita": {d: L[d]["folha_sobre_receita"] for d in ("A", "B", "C", "D", "ENG", "ESP")},
            "caixa_mi": {d: round(L[d]["caixa"] / 1e6) for d in ("A", "B", "C", "D", "ENG")},
            "ovr_EU": round(st.mean((L["ENG"]["ovr_medio"], L["ESP"]["ovr_medio"])), 1),
            "sal_EU": round(eu[0] / 1e3),
        }
    negativos = sum(x["ligas"][d]["negativos"] for x in f for d in "ABCD")
    out["negativos_BR_total"] = negativos
    anos = sorted(r["compras"])
    meio = [a for a in anos if 2029 <= int(a) <= 2037]
    pagas = [sum(t["pagas"] for t in r["compras"][a].values()) for a in meio]
    valor = [sum(t["valor"] for t in r["compras"][a].values()) / 1e6 for a in meio]
    out["compras_pagas_ano"] = round(st.mean(pagas)) if pagas else None
    out["valor_compras_ano_mi"] = round(st.mean(valor)) if valor else None
    if r.get("estat", {}).get("jogos"):
        e = r["estat"]
        out["gols_jogo"] = round(e["gols"] / e["jogos"], 2)
        out["mandante"] = round(e["casa"] / e["jogos"], 3)
    return out


def tabela(arquivos):
    resumos = []
    for a in arquivos:
        r = json.load(open(a, encoding="utf-8"))
        r.setdefault("variante", os.path.basename(a))
        resumos.append(resumir(r))
    for n in ("12", "20"):
        linhas = [x for x in resumos if n in x]
        if not linhas:
            continue
        print("\n=== ano %s" % n)
        print("%-26s %6s %7s %7s %5s | folha/receita A   B    C    D  ENG | caixa mi A  B  C  D  ENG | ovr EU sal EU | gols" % (
            "variante (seed)", "derA", "derBCD", "salA/EU", "vermelho"))
        for x in linhas:
            y = x[n]
            fr = y["folha_receita"]
            cx = y["caixa_mi"]
            print("%-26s %+6.1f %+7.1f %7.2f %5d | %14.2f %4.2f %4.2f %4.2f %4.2f | %9d %3d %3d %3d %4d | %6.1f %6d | %s" % (
                "%s (%s)" % (x["variante"], x["seed"]), y["deriva_A"], y["deriva_BCD"], y["sal_A_sobre_EU"], x["negativos_BR_total"],
                fr["A"], fr["B"], fr["C"], fr["D"], fr["ENG"], cx["A"], cx["B"], cx["C"], cx["D"], cx["ENG"], y["ovr_EU"], y["sal_EU"],
                "%.2f/%.0f%%" % (x["gols_jogo"], 100 * x["mandante"]) if "gols_jogo" in x else "-"))
    print("\ncompras da IA (anos 2029-2037, media): %s" % "; ".join(
        "%s(%s) %s pagas/ano, %s mi/ano" % (x["variante"], x["seed"], x["compras_pagas_ano"], x["valor_compras_ano_mi"]) for x in resumos))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--variante", default="base", help="base ou combinacao de L1, L2a, L2b, L3, L3BR (ex.: L3L2a, L3BRL2a)")
    p.add_argument("--k", type=float, default=0.4)
    p.add_argument("--d", type=float, default=6.0)
    p.add_argument("--alvo-a", type=float, default=0.35)
    p.add_argument("--alvo-bd", type=float, default=0.5)
    p.add_argument("--mult", type=float, default=2.2)
    p.add_argument("--g", type=float, default=0.25)
    p.add_argument("--anos", type=int, default=12)
    p.add_argument("--seed", type=int, default=77)
    p.add_argument("--div", default="B")
    p.add_argument("--saida")
    p.add_argument("--tabela", nargs="+")
    a = p.parse_args()
    if a.tabela:
        tabela(a.tabela)
        return
    partes = re.findall(r"L3BR|L1|L2a|L2b|L3", a.variante)
    if a.variante != "base" and "".join(partes) != a.variante:
        sys.exit("variante desconhecida: %s" % a.variante)
    if "L1" in partes:
        aplicar_l1(a.k)
    if "L3" in partes:
        aplicar_l3(a.d)
    if "L3BR" in partes:
        aplicar_l3br(a.d)
    if "L2a" in partes:
        aplicar_l2a(a.alvo_a, a.alvo_bd, a.mult)
    if "L2b" in partes:
        aplicar_l2b(a.g)
    ESTAT.update({"jogos": 0, "gols": 0, "casa": 0, "empate": 0})
    r = el.rodar(a.anos, a.seed, a.div)
    r["variante"] = a.variante
    r["params"] = {"k": a.k, "d": a.d, "alvo_a": a.alvo_a, "alvo_bd": a.alvo_bd, "mult": a.mult, "g": a.g}
    r["estat"] = dict(ESTAT)
    if a.saida:
        with open(a.saida, "w", encoding="utf-8") as f:
            json.dump(r, f)
    print(json.dumps(resumir(r), indent=1))


if __name__ == "__main__":
    main()
