# -*- coding: utf-8 -*-
"""Gate da P2: reaproveitar o XI da IA muda o rodizio dos clubes da maquina?

Nao e teste da suite (nao comeca com test_): leva minutos. Joga uma temporada por seed pelo caminho da tela e mede,
nos clubes da MAQUINA (series A-D e ligas de fora; nunca o do jogador): quantos titulares trocam de uma semana para a
outra, quantos jogadores estao fora por lesao, a condicao media do XI, e no fim da temporada o reparto de jogos entre
titulares e reservas. Rode na versao de referencia e na nova e compare:

    cd testes
    python escalacao_ia.py --gravar antes.json       # na main sem a P2
    python escalacao_ia.py --comparar antes.json     # com a P2

Muda a saida do jogo de proposito (o XI da IA deixa de ser refeito toda semana): o que tem que ficar no lugar e a
distribuicao, nao o hash.
"""

import argparse
import json
import statistics as st
import time

import apoio

eng = apoio.eng

SEEDS = (11, 23, 37)
BR = ("A", "B", "C", "D")


def rodar(seed):
    eng.rng.seed(seed)
    clubes = apoio.chamar("POST", "/api/novo", {"nome": "Rodizio", "opcoes": {"sem_demissao": True}})["clubes"]
    apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == "A"][0]["id"]})
    G = apoio.SESSAO.G
    anterior = {}
    trocas, fora, cond, semanas = [], [], [], 0
    t0 = time.perf_counter()
    for _ in range(140):
        if eng.temporada_encerrada(G):
            break
        apoio.avancar({"leve": True})
        G = apoio.SESSAO.G
        semanas += 1
        for c in G["clubes"].values():
            if c["divisao"] == "EX" or c["id"] == G["clube"] or len(c.get("escalacao") or []) != 11:
                continue
            esc = set(c["escalacao"])
            if c["id"] in anterior:
                trocas.append(len(esc - anterior[c["id"]]))
            anterior[c["id"]] = esc
            jogs = [G["jogadores"][p] for p in c["escalacao"] if p in G["jogadores"]]
            cond.append(st.mean(j["cond"] for j in jogs))
            fora.append(sum(1 for p in c["elenco"] if G["jogadores"][p]["lesao"] > 0) / max(1, len(c["elenco"])))
    seg = time.perf_counter() - t0
    # reparto de jogos no fim da temporada, nos clubes brasileiros da maquina
    tit, res, zero, desvio, jogos_ia = [], [], 0, [], 0
    for c in G["clubes"].values():
        if c["divisao"] not in BR or c["id"] == G["clube"]:
            continue
        pros = [G["jogadores"][p] for p in c["elenco"] if not eng.da_base(G["jogadores"][p])]
        pros.sort(key=lambda j: -j["ovr"])
        tit += [j["j"] for j in pros[:11]]
        res += [j["j"] for j in pros[11:]]
        zero += sum(1 for j in pros if j["j"] == 0)
        desvio.append(st.pstdev(j["j"] for j in pros))
    gols = jogos = casa = emp = 0
    for d in BR + tuple(k for k in G["ligas"] if k not in BR):
        for rodada in G["ligas"][d].get("resultados", []):
            for j in rodada:
                jogos += 1
                gols += j[2] + j[3]
                casa += j[2] > j[3]
                emp += j[2] == j[3]
    return {"seg": seg, "semanas": semanas, "trocas_por_semana": st.mean(trocas), "fora_lesao": st.mean(fora),
            "cond_xi": st.mean(cond), "jogos_titular": st.mean(tit), "jogos_reserva": st.mean(res),
            "sem_jogo": zero, "desvio_jogos": st.mean(desvio), "gols": gols / jogos, "casa": casa / jogos,
            "empate": emp / jogos, "fora": 1 - (casa + emp) / jogos}


CAMPOS = ("trocas_por_semana", "fora_lesao", "cond_xi", "jogos_titular", "jogos_reserva", "sem_jogo", "desvio_jogos",
          "gols", "casa", "empate", "fora")


def tabela(corridas, rotulo):
    print("%s (media das %d seeds):" % (rotulo, len(corridas)))
    for k in CAMPOS:
        print("  %-18s %8.3f   por seed: %s" % (k, st.mean(c[k] for c in corridas),
                                                [round(c[k], 3) for c in corridas]))
    print("  tempo da temporada: %.1f s por seed %s" % (st.mean(c["seg"] for c in corridas),
                                                       [round(c["seg"], 1) for c in corridas]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gravar")
    ap.add_argument("--comparar")
    a = ap.parse_args()
    corridas = [rodar(s) for s in SEEDS]
    tabela(corridas, "agora")
    if a.gravar:
        with open(a.gravar, "w", encoding="utf-8") as f:
            json.dump({"corridas": corridas}, f)
    if a.comparar:
        with open(a.comparar, encoding="utf-8") as f:
            ref = json.load(f)
        tabela(ref["corridas"], "antes")
        for k in CAMPOS + ("seg",):
            x, y = st.mean(c[k] for c in ref["corridas"]), st.mean(c[k] for c in corridas)
            print("  %-18s antes %8.3f  agora %8.3f  (%+.1f%%)" % (k, x, y, 100.0 * (y - x) / x if x else 0.0))


if __name__ == "__main__":
    main()
