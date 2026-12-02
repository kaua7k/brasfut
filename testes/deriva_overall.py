# -*- coding: utf-8 -*-
"""De onde vem a deriva do overall medio (E4, passo 1): so mede, nao muda regra.

Em 12 temporadas o overall medio dos elencos sobe +5 a +10 pontos (testes/economia_longa.py) e a folha
sobe junto (a curva salario x overall e plana). Aqui a variacao do overall medio de cada GRUPO de ligas
e quebrada, ano a ano, nas partes que a explicam. Para os profissionais de um grupo (clubes das ligas dele):

    media_fim - media_inicio = (  crescimento de quem ficou
                                - saida por aposentadoria    (overall do aposentado menos a media)
                                - saida viva (foi para outro grupo ou virou livre)
                                + entrada por promocao da base
                                + entrada de outro grupo ou de livre
                                + entrada de jogador novo     ) / jogadores_no_fim

(identidade exata: a soma das seis parcelas fecha com a variacao da media). Tambem mostra o ganho anual
de overall e de potencial de quem sobrevive, por faixa de idade, e quantos entram e saem por ano.

    cd testes
    python deriva_overall.py --anos 12 --seed 77 --saida deriva_77.json
    python deriva_overall.py --resumir deriva_77.json deriva_1127.json

Grupos: BRA (Serie A), BRBD (B, C e D), EU (ENG e ESP), OUT (POR, USA, ARG, COL e BOL). Leitura das saidas:
"aposentados" e todo jogador que sumiu de G["jogadores"] (hoje so a aposentadoria e a limpeza da base removem);
"saiu_vivo" existe mas fora do grupo (transferencia, rebaixamento ou acesso do clube, virou livre ou foi para a
base). Quem fica no grupo mas passa a "da base" no fim do ano sai do conjunto e cai em "saiu_vivo". Usa um save proprio
em testes/_tmp. Nao e teste da suite (leva ~40 s por temporada).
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
apoio.SAVE_TESTE = os.path.join(apoio.TMP, "deriva_overall_save.json")
eng.SAVE = apoio.SAVE_TESTE

GRUPOS = {"BRA": ("A",), "BRBD": ("B", "C", "D"), "EU": ("ENG", "ESP"), "OUT": ("POR", "USA", "ARG", "COL", "BOL")}
DIV_PARA_GRUPO = {d: g for g, ds in GRUPOS.items() for d in ds}
FAIXAS_IDADE = ((19, "ate 19"), (22, "20-22"), (25, "23-25"), (28, "26-28"), (31, "29-31"), (99, "32+"))
PARCELAS = ("crescimento", "aposentados", "saiu_vivo", "promovidos", "chegou_de_fora", "novos")


def fotografar(G):
    """pid -> (ovr, pot, idade, base?, grupo ou None). Grupo None = livre, sem clube ou fora dos grupos."""
    s = {}
    for pid, j in G["jogadores"].items():
        c = G["clubes"].get(j["clube"]) if j["clube"] else None
        grupo = DIV_PARA_GRUPO.get(c["divisao"]) if c else None
        s[pid] = (j["ovr"], j["pot"], j["idade"], eng.da_base(j), grupo)
    return s


def faixa(idade):
    return next(r for lim, r in FAIXAS_IDADE if idade <= lim)


def comparar(a, b):
    """Decomposicao do ano entre as fotos a (inicio) e b (fim)."""
    out = {"grupos": {}, "idade": {}}
    for g in GRUPOS:
        p0 = {pid: v for pid, v in a.items() if v[4] == g and not v[3]}
        p1 = {pid: v for pid, v in b.items() if v[4] == g and not v[3]}
        n0, n1 = len(p0), len(p1)
        if not n0 or not n1:
            continue
        m0 = sum(v[0] for v in p0.values()) / n0
        m1 = sum(v[0] for v in p1.values()) / n1
        cont = {k: 0.0 for k in PARCELAS}
        cont_n = {k: 0 for k in PARCELAS}
        soma_ap_idade = 0
        for pid, v in p0.items():
            if pid in p1:
                cont["crescimento"] += p1[pid][0] - v[0]
                cont_n["crescimento"] += 1
            elif pid not in b:
                cont["aposentados"] -= v[0] - m0
                cont_n["aposentados"] += 1
                soma_ap_idade += v[2]
            else:
                cont["saiu_vivo"] -= v[0] - m0
                cont_n["saiu_vivo"] += 1
        for pid, v in p1.items():
            if pid in p0:
                continue
            if pid not in a:
                chave = "novos"
            elif a[pid][3]:
                chave = "promovidos"
            else:
                chave = "chegou_de_fora"
            cont[chave] += v[0] - m0
            cont_n[chave] += 1
        out["grupos"][g] = {
            "n0": n0, "n1": n1, "m0": round(m0, 3), "m1": round(m1, 3),
            # a folga que ainda ha para crescer (potencial menos overall) e a idade media, no fim do ano
            "folga1": round(sum(v[1] - v[0] for v in p1.values()) / n1, 3),
            "idade1": round(sum(v[2] for v in p1.values()) / n1, 2),
            "parcelas": {k: round(cont[k] / n1, 3) for k in PARCELAS},
            "contagem": cont_n,
            "idade_aposentado": round(soma_ap_idade / cont_n["aposentados"], 1) if cont_n["aposentados"] else None,
        }
    # ganho de quem sobrevive, por faixa de idade (todos os profissionais do mundo que seguem como profissionais)
    por_faixa = {}
    for pid, v in a.items():
        w = b.get(pid)
        if v[3] or w is None or w[3]:
            continue
        r = por_faixa.setdefault(faixa(v[2]), [0, 0, 0])
        r[0] += 1
        r[1] += w[0] - v[0]
        r[2] += w[1] - v[1]
    out["idade"] = {k: {"n": r[0], "d_ovr": r[1], "d_pot": r[2]} for k, r in por_faixa.items()}
    return out


def rodar(anos, seed):
    if os.path.exists(apoio.SAVE_TESTE):
        os.remove(apoio.SAVE_TESTE)
    eng.rng.seed(seed)
    clubes = apoio.chamar("POST", "/api/novo", {"nome": "Deriva", "opcoes": {"sem_demissao": True}})["clubes"]
    apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == "B"][3]["id"]})
    G = apoio.SESSAO.G
    anterior = fotografar(G)
    anos_out = []
    t0 = time.time()
    for _ in range(anos):
        for _ in range(90):
            if eng.temporada_encerrada(G):
                break
            apoio.avancar({"leve": True})
        apoio.avancar()
        apoio.SESSAO.pendencia = None
        G = apoio.SESSAO.G
        atual = fotografar(G)
        d = comparar(anterior, atual)
        d["ano"] = int(G["temporada"]) - 1
        anos_out.append(d)
        anterior = atual
        print("  temporada %d fechada (%.0f s)" % (G["temporada"] - 1, time.time() - t0), flush=True)
    return {"seed": seed, "anos": anos_out}


def imprimir(r):
    print("\n=== seed %d" % r["seed"])
    anos = r["anos"]
    print("\nvariacao do overall medio por grupo, soma dos %d anos, e de onde ela vem (pontos de overall):" % len(anos))
    print("%-5s %7s %7s %7s | %11s %11s %9s %11s %14s %7s" % (
        "grupo", "inicio", "fim", "var", "crescimento", "aposentados", "saiu_vivo", "promovidos", "chegou_de_fora", "novos"))
    for g in GRUPOS:
        linhas = [a["grupos"][g] for a in anos if g in a["grupos"]]
        if not linhas:
            continue
        soma = {k: sum(x["parcelas"][k] for x in linhas) for k in PARCELAS}
        print("%-5s %7.1f %7.1f %+7.1f | %+11.2f %+11.2f %+9.2f %+11.2f %+14.2f %+7.2f" % (
            g, linhas[0]["m0"], linhas[-1]["m1"], linhas[-1]["m1"] - linhas[0]["m0"],
            soma["crescimento"], soma["aposentados"], soma["saiu_vivo"], soma["promovidos"],
            soma["chegou_de_fora"], soma["novos"]))
    print("\nano a ano: overall medio no fim | crescimento do ano | folga (potencial - overall) | idade media | jogadores")
    print("%-5s " % "grupo" + "".join("%26d" % a["ano"] for a in anos[::2]))
    for g in GRUPOS:
        celulas = []
        for a in anos[::2]:
            x = a["grupos"].get(g)
            celulas.append("%5.1f %+5.2f %5.1f %4.1f %5d  " % (x["m1"], x["parcelas"]["crescimento"], x["folga1"], x["idade1"], x["n1"]) if x else "%26s" % "-")
        print("%-5s " % g + "".join(celulas))
    print("\npor ano e por grupo (media dos anos): jogadores no inicio | aposentam | saem vivos | promovidos | chegam | novos | idade do aposentado")
    for g in GRUPOS:
        linhas = [a["grupos"][g] for a in anos if g in a["grupos"]]
        if not linhas:
            continue
        m = lambda k: st.mean(x["contagem"][k] for x in linhas)
        ids = [x["idade_aposentado"] for x in linhas if x["idade_aposentado"]]
        print("%-5s %6.0f | %5.1f | %5.1f | %5.1f | %5.1f | %5.1f | %s" % (
            g, st.mean(x["n0"] for x in linhas), m("aposentados"), m("saiu_vivo"), m("promovidos"), m("chegou_de_fora"), m("novos"),
            "%.1f" % st.mean(ids) if ids else "-"))
    print("\nganho anual de quem sobrevive como profissional, por idade (media dos anos): overall / potencial (pontos por jogador)")
    nomes = [n for _, n in FAIXAS_IDADE]
    print("%-8s %9s %9s %9s %9s" % ("idade", "n/ano", "d_ovr", "d_pot", "d_ovr 1o ano"))
    for nome in nomes:
        n = sum(a["idade"].get(nome, {}).get("n", 0) for a in anos)
        if not n:
            continue
        do = sum(a["idade"].get(nome, {}).get("d_ovr", 0) for a in anos) / n
        dp = sum(a["idade"].get(nome, {}).get("d_pot", 0) for a in anos) / n
        p1 = anos[0]["idade"].get(nome, {})
        print("%-8s %9.0f %+9.2f %+9.2f %+9.2f" % (nome, n / len(anos), do, dp, (p1.get("d_ovr", 0) / p1["n"]) if p1.get("n") else 0))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--anos", type=int, default=12)
    p.add_argument("--seed", type=int, default=77)
    p.add_argument("--saida")
    p.add_argument("--resumir", nargs="+")
    a = p.parse_args()
    if a.resumir:
        for arq in a.resumir:
            imprimir(json.load(open(arq, encoding="utf-8")))
        return
    r = rodar(a.anos, a.seed)
    imprimir(r)
    if a.saida:
        with open(a.saida, "w", encoding="utf-8") as f:
            json.dump(r, f)
        print("\ngravado em %s" % a.saida)


if __name__ == "__main__":
    main()
