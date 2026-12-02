# -*- coding: utf-8 -*-
"""Gate da D3: as ligas de fora jogadas na versao leve parecem as de antes?

Nao e teste da suite (nao comeca com test_): leva minutos. Joga uma temporada inteira por seed pelo caminho da tela e
guarda, por liga de fora (as leves e duas de controle), a distribuicao de pontos, gols por jogo e mando/empate/visita,
e o meu clube na serie dele. Rode na versao de referencia e na nova e compare:

    cd testes
    python liga_leve.py --gravar antes.json          # na main sem a D3
    python liga_leve.py --comparar antes.json        # com a D3

Um mundo novo por seed (11, 23, 37 por padrao), sem demissao. Muda a saida do jogo de proposito (as ligas leves nao
consomem mais o rng do jogo): o que tem que ficar no lugar e a distribuicao, nao o hash.
"""

import argparse
import json
import statistics as st
import time

import apoio

eng = apoio.eng

SEEDS = (11, 23, 37)
LEVES = ("USA", "ARG", "SAU", "NED", "URU", "PAR", "CHI", "COL", "EQU", "PER", "BOL", "VEN")
CONTROLE = ("ENG", "ESP", "A", "B")


def resumo_liga(G, div):
    liga = G["ligas"][div]
    pts = sorted((t["p"] for t in liga["tabela"].values()), reverse=True)
    jogos = [j for rodada in liga.get("resultados", []) for j in rodada]
    n = max(1, len(jogos))
    return {"clubes": len(pts), "jogos": len(jogos),
            "pts_media": st.mean(pts), "pts_desvio": st.pstdev(pts), "campeao": pts[0], "lanterna": pts[-1],
            "gols": sum(j[2] + j[3] for j in jogos) / n,
            "casa": sum(1 for j in jogos if j[2] > j[3]) / n,
            "empate": sum(1 for j in jogos if j[2] == j[3]) / n,
            "fora": sum(1 for j in jogos if j[2] < j[3]) / n}


def rodar(seed):
    eng.rng.seed(seed)
    clubes = apoio.chamar("POST", "/api/novo", {"nome": "Leve", "opcoes": {"sem_demissao": True}})["clubes"]
    apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == "A"][0]["id"]})
    G = apoio.SESSAO.G
    t0 = time.perf_counter()
    for _ in range(140):
        if eng.temporada_encerrada(G):
            break
        apoio.avancar({"leve": True})
        G = apoio.SESSAO.G
    seg = time.perf_counter() - t0
    liga = G["ligas"][G["clubes"][G["clube"]]["divisao"]]
    ordem = eng.classificacao(G, liga)
    t = liga["tabela"][str(G["clube"])]
    meu = {"posicao": ordem.index(G["clube"]) + 1, "pontos": t["p"], "gp": t["gp"], "gc": t["gc"]}
    return {"seg": seg, "meu": meu, "ligas": {d: resumo_liga(G, d) for d in LEVES + CONTROLE}}


def agrega(corridas):
    out = {}
    for d in LEVES + CONTROLE:
        xs = [c["ligas"][d] for c in corridas]
        out[d] = {k: st.mean(x[k] for x in xs) for k in xs[0]}
    return out


def tabela(ag, rotulo):
    print("%s: liga | clubes jogos | pontos media (desvio) campeao lanterna | gols/jogo | casa empate fora" % rotulo)
    for d in LEVES + CONTROLE:
        x = ag[d]
        print("  %-4s %3d %5.0f | %5.1f (%4.1f) %5.1f %5.1f | %.2f | %.2f %.2f %.2f"
              % (d, x["clubes"], x["jogos"], x["pts_media"], x["pts_desvio"], x["campeao"], x["lanterna"], x["gols"],
                 x["casa"], x["empate"], x["fora"]))
    leves = [ag[d] for d in LEVES]
    print("  leves (media das 12): gols %.2f, casa %.2f, empate %.2f, fora %.2f"
          % tuple(st.mean(x[k] for x in leves) for k in ("gols", "casa", "empate", "fora")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gravar")
    ap.add_argument("--comparar")
    a = ap.parse_args()
    corridas = [rodar(s) for s in SEEDS]
    ag = agrega(corridas)
    tabela(ag, "agora")
    print("meu clube (posicao, pontos, gols pro-contra) por seed:",
          [(c["meu"]["posicao"], c["meu"]["pontos"], "%d-%d" % (c["meu"]["gp"], c["meu"]["gc"])) for c in corridas])
    print("tempo da temporada por seed (s):", [round(c["seg"], 1) for c in corridas], "total %.1f"
          % sum(c["seg"] for c in corridas))
    if a.gravar:
        with open(a.gravar, "w", encoding="utf-8") as f:
            json.dump({"corridas": corridas, "agregado": ag}, f)
    if a.comparar:
        with open(a.comparar, encoding="utf-8") as f:
            ref = json.load(f)
        tabela(ref["agregado"], "antes")
        print("meu clube antes:", [(c["meu"]["posicao"], c["meu"]["pontos"], "%d-%d" % (c["meu"]["gp"], c["meu"]["gc"]))
                                    for c in ref["corridas"]])
        antes = sum(c["seg"] for c in ref["corridas"])
        agora = sum(c["seg"] for c in corridas)
        print("tempo: antes %.1f s, agora %.1f s (%+.1f%%)" % (antes, agora, 100.0 * (agora - antes) / antes))


if __name__ == "__main__":
    main()
