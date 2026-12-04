#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Atualiza o overall dos elencos da Serie A do jogo (ELENCOS_EMBUTIDOS, em brasfut.py) pela realidade atual.

Nao roda dentro do jogo: e ferramenta de quem mantem o jogo (so biblioteca padrao, como o importar_elencos.py).

Fontes, todas publicas e verificaveis (veja docs/elencos-br-2026-12.md):
  - Transfermarkt: plantel de cada clube (valor de mercado, idade, posicao) e jogos/minutos da temporada;
  - EA SPORTS FC 27 (drop-api.ea.com): nota oficial de 26 clubes argentinos, para CALIBRAR a escala. A liga brasileira
    nao tem jogadores no EA (so o clube); a argentina tem um mercado parecido e tem nota para quase todo mundo.

Metodo: overall = a + b*ln(valor) + c*ln(valor)^2 + d*min(max(idade-27,0),3) + e*max(23-idade,0) + f*goleiro, com os
coeficientes ajustados por minimos quadrados nos jogadores argentinos (jogador casado por data de nascimento + nome).
Minutos NAO entram na nota (testado: nao explicam a nota do EA depois do valor); servem so para escolher quem fica no
elenco. O elenco novo = plantel atual do Transfermarkt (quem saiu sai, quem chegou entra), com o nome do jogo para
quem ja estava.

    python ferramentas/atualizar_elencos_br.py --baixar      # baixa e guarda em ferramentas/cache/elencos_br/
    python ferramentas/atualizar_elencos_br.py --gerar       # ajusta, mostra a tabela e troca os clubes no brasfut.py
    python ferramentas/atualizar_elencos_br.py --gerar --sem-gravar
"""

import base64
import difflib
import html
import json
import math
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
CACHE = os.path.join(AQUI, "cache", "elencos_br")
BASE = "https://www.transfermarkt.com.br"
SAISON = 2025                      # no Transfermarkt a temporada 2026 do Brasil e a saison_id 2025
MAXIMO_ELENCO = 34
CAP_IDADE = 3                      # o ganho por idade acima de 27 anos para depois de 3 pontos

CLUBES = {  # nome no jogo -> (slug, id no Transfermarkt)
    "Flamengo": ("flamengo-rio-de-janeiro", 614), "Palmeiras": ("se-palmeiras-sao-paulo", 1023),
    "Botafogo": ("botafogo-rio-de-janeiro", 537), "Sao Paulo": ("fc-sao-paulo", 585),
    "Corinthians": ("corinthians-sao-paulo", 199), "Atletico-MG": ("clube-atletico-mineiro", 330),
    "Internacional": ("sc-internacional-porto-alegre", 6600), "Gremio": ("gremio-porto-alegre", 210),
    "Cruzeiro": ("ec-cruzeiro-belo-horizonte", 609), "Fluminense": ("fluminense-rio-de-janeiro", 2462),
    "Bahia": ("esporte-clube-bahia", 10010), "Vasco da Gama": ("vasco-da-gama-rio-de-janeiro", 978),
    "Santos": ("fc-santos", 221), "Fortaleza": ("fortaleza-ec", 10870),
    "Red Bull Bragantino": ("red-bull-bragantino", 8793), "Ceara": ("ceara-sporting-club", 2029),
    "Sport": ("sport-club-do-recife", 8718), "Vitoria": ("esporte-clube-vitoria", 2125),
    "Juventude": ("esporte-clube-juventude", 10492), "Mirassol": ("mirassol-futebol-clube-sp-", 3876),
}
# clubes argentinos da calibragem: id no Transfermarkt -> (slug, id do time no EA)
ARGENTINOS = {
    209: ("club-atletico-river-plate", 1876), 189: ("club-atletico-boca-juniors", 1877),
    1029: ("club-atletico-velez-sarsfield", 101088), 3938: ("club-atletico-talleres", 112670),
    1775: ("club-atletico-san-lorenzo-de-almagro", 1013), 1444: ("racing-club", 101085),
    333: ("club-atletico-lanus", 110395), 11831: ("club-atletico-tigre", 111715),
    288: ("club-estudiantes-de-la-plata", 101083), 1286: ("club-atletico-newells-old-boys", 110396),
    2402: ("defensa-y-justicia", 111710), 2063: ("club-atletico-huracan", 111711),
    1030: ("argentinos-juniors", 111019), 1418: ("club-atletico-rosario-central", 110580),
    830: ("club-atletico-banfield", 110404), 14554: ("club-atletico-tucuman", 111708),
    928: ("club-atletico-platense", 112689), 1106: ("club-de-gimnasia-y-esgrima-la-plata", 101084),
    31284: ("club-atletico-central-cordoba-sde-", 112965), 1234: ("club-atletico-independiente", 110093),
    12179: ("independiente-rivadavia", 111020), 1829: ("instituto-ac-cordoba", 110953),
    25184: ("club-atletico-barracas-central", 113044), 7097: ("club-atletico-union", 111716),
    12454: ("club-atletico-sarmiento-junin-", 112713), 2417: ("ca-belgrano", 111022),
}


# ------------------------------------------------------------------ rede e texto
def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", errors="replace")


def limpo(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def sem_acento(n):
    return unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().strip()


def norm(n):
    n = sem_acento(n).lower()
    n = re.sub(r"\b(jr|junior|filho|neto)\b\.?", "", n)
    return re.sub(r"[^a-z ]", "", n).strip()


def valor(txt):
    """'12.00mi' -> 12.0; '800 mil' -> 0.8; '-' -> 0."""
    m = re.search(r"([\d.,]+)\s*(bi|mil|mi)", txt.replace("\xa0", " "))
    if not m:
        return 0.0
    n = float(m.group(1).replace(".", "").replace(",", ".")) if "," in m.group(1) else float(m.group(1))
    return n / 1000.0 if m.group(2) == "mil" else n * 1000.0 if m.group(2) == "bi" else n


# --------------------------------------------------------------- Transfermarkt
def plantel(slug, cid):
    h = baixar("%s/%s/kader/verein/%d/saison_id/%d/plus/1" % (BASE, slug, cid, SAISON))
    out = []
    for r in re.findall(r'<tr class="(?:odd|even)">(.*?)</tr>\s*(?=<tr class="(?:odd|even)">|</tbody>)', h, re.S):
        m = re.search(r'class="hauptlink">\s*<a href="/([^"/]+)/profil/spieler/(\d+)">\s*(.*?)\s*</a>', r, re.S)
        if not m:
            continue
        posm = re.findall(r"<tr>\s*<td>\s*([^<]*?)\s*</td>\s*</tr>\s*</table>", r, re.S)
        tds = [limpo(t) for t in re.findall(r'<td class="zentriert">(.*?)</td>', r, re.S)]
        nasc = next((t for t in tds if re.search(r"\d{2}/\d{2}/\d{4}", t)), "")
        idade = re.search(r"\((\d+)\)", nasc)
        vm = re.search(r'class="rechts hauptlink">(.*?)</td>', r, re.S)
        flag = re.search(r'class="flaggenrahmen"', r) and re.search(r'title="([^"]*)"[^>]*class="flaggenrahmen"', r)
        datas = [t for t in tds if re.fullmatch(r"\d{2}/\d{2}/\d{4}", t)]         # nascimento tem "(idade)": sobram chegada e fim do contrato
        out.append({"nome": limpo(m.group(3)), "tm_id": int(m.group(2)), "pos": limpo(posm[-1]) if posm else "",
                    "nasc": nasc.split(" ")[0], "idade": int(idade.group(1)) if idade else None,
                    "nac": html.unescape(flag.group(1)) if flag else "",
                    "valor_mi": valor(limpo(vm.group(1))) if vm else 0.0,
                    "chegou": tds[4] if len(tds) > 4 and tds[4] in datas else "",
                    "contrato_ate": tds[6] if len(tds) > 6 and tds[6] in datas else ""})
    return out


def estatisticas(slug, cid):
    h = baixar("%s/%s/leistungsdaten/verein/%d/reldata/%%26%d/plus/1" % (BASE, slug, cid, SAISON))
    out = {}
    for r in re.findall(r'<tr class="(?:odd|even)">(.*?)</tr>\s*(?=<tr class="(?:odd|even)">|</tbody>)', h, re.S):
        m = re.search(r'href="/([^"/]+)/profil/spieler/(\d+)"', r)
        if not m:
            continue
        n = [limpo(t) for t in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)][-11:]
        if len(n) == 11:
            num = lambda t: int(t.replace("'", "").replace(".", "")) if t.replace("'", "").replace(".", "").isdigit() else 0
            out[int(m.group(2))] = {"jogos": num(n[1]), "gols": num(n[2]), "assist": num(n[3]), "min": num(n[10])}
    return out


# -------------------------------------------------------------------------- EA
def ea_do_time(team):
    out, off = [], 0
    while True:
        q = urllib.parse.urlencode({"locale": "en", "limit": 50, "offset": off, "team": team})
        req = urllib.request.Request("https://drop-api.ea.com/rating/ea-sports-fc?" + q, headers={"User-Agent": "Mozilla/5.0"})
        d = json.load(urllib.request.urlopen(req, timeout=40))
        out += d["items"]
        if len(out) >= d["totalItems"] or not d["items"]:
            break
        off += 50
    return out


def data_ea(s):                          # "7/25/1999 12:00:00 AM" -> "25/07/1999"
    m, d, a = s.split(" ")[0].split("/")
    return "%02d/%02d/%s" % (int(d), int(m), a)


def comando_baixar():
    os.makedirs(CACHE, exist_ok=True)
    for nome, (slug, cid) in CLUBES.items():
        arq = os.path.join(CACHE, nome.replace(" ", "_") + ".json")
        if os.path.exists(arq):
            continue
        p = plantel(slug, cid)
        time.sleep(1.2)
        e = estatisticas(slug, cid)
        time.sleep(1.2)
        json.dump({"clube": nome, "tm_id": cid, "plantel": p, "stats": {str(k): v for k, v in e.items()}},
                  open(arq, "w", encoding="utf-8"), ensure_ascii=False)
        print(nome, len(p), "jogadores")
    arq = os.path.join(CACHE, "calibracao.json")
    if not os.path.exists(arq):
        cal = []
        for tid, (slug, eid) in ARGENTINOS.items():
            tm = plantel(slug, tid)
            time.sleep(1.0)
            est = estatisticas(slug, tid)
            time.sleep(1.0)
            ea = ea_do_time(eid)
            time.sleep(0.3)
            por_data = {}
            for p in tm:
                por_data.setdefault(p["nasc"], []).append(p)
            for i in ea:
                cands = por_data.get(data_ea(i["birthdate"]), [])
                alvo = set(norm((i["commonName"] or "") + " " + i["firstName"] + " " + i["lastName"]).split())
                ps = [c for c in cands if set(norm(c["nome"]).split()) & alvo]
                if len(ps) == 1 or (not ps and len(cands) == 1):
                    p = (ps or cands)[0]
                    cal.append({"nome": p["nome"], "ea": i["overallRating"], "valor_mi": p["valor_mi"],
                                "idade": p["idade"], "pos_tm": p["pos"], "min": (est.get(p["tm_id"]) or {}).get("min", 0)})
            print(slug, len(cal), "jogadores na calibragem")
        json.dump(cal, open(arq, "w", encoding="utf-8"), ensure_ascii=False)


# ------------------------------------------------------------------------ modelo
def grupo(pos_tm):
    p = (pos_tm or "").lower()
    if "goleiro" in p:
        return "GOL"
    if "zagueiro" in p:
        return "ZAG"
    if "lateral" in p or p.startswith("ala"):
        return "LAT"
    if "volante" in p or "defensivo" in p:
        return "VOL"
    if "meia" in p or "meio" in p:
        return "MEI"
    return "ATA"


def feats(v, idade, pos_tm):
    lv = math.log(max(v, 0.05))
    idade = idade or 25
    return [1.0, lv, lv * lv, float(min(max(0, idade - 27), CAP_IDADE)), float(max(0, 23 - idade)),
            1.0 if grupo(pos_tm) == "GOL" else 0.0]


def minimos_quadrados(X, y):
    """Resolve (X'X) w = X'y por eliminacao de Gauss com pivo."""
    n = len(X[0])
    A = [[sum(r[i] * r[j] for r in X) for j in range(n)] + [sum(r[i] * yv for r, yv in zip(X, y))] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda k: abs(A[k][c]))
        A[c], A[p] = A[p], A[c]
        for k in range(n):
            if k != c:
                f = A[k][c] / A[c][c]
                A[k] = [a - f * b for a, b in zip(A[k], A[c])]
    return [A[i][n] / A[i][i] for i in range(n)]


def ajustar(cal):
    X = [feats(x["valor_mi"], x["idade"], x["pos_tm"]) for x in cal]
    y = [float(x["ea"]) for x in cal]
    w = minimos_quadrados(X, y)
    rmse = math.sqrt(sum((sum(a * b for a, b in zip(r, w)) - yv) ** 2 for r, yv in zip(X, y)) / len(y))
    return w, rmse


def pot_de(ovr, idade, v):
    if idade >= 24:
        return None
    cresce = {17: 12, 18: 12, 19: 10, 20: 8, 21: 7, 22: 5, 23: 4}.get(idade, 12 if idade < 17 else 0)
    extra = min(4.0, max(0.0, 1.5 * math.log(max(v, 0.3) / 3.0)))
    return int(min(90, round(ovr + cresce + extra)))


# ----------------------------------------------------------------- elencos novos
def embutido():
    src = open(os.path.join(RAIZ, "brasfut.py"), encoding="utf-8", newline="").read()
    i = src.index("ELENCOS_EMBUTIDOS = (")
    m = re.search(r"\r?\n\)\r?\n", src[i:])
    bloco = src[i:i + m.end()]
    return src, i, i + m.end(), json.loads(zlib.decompress(base64.b64decode("".join(re.findall(r'"([^"]*)"', bloco)))).decode("utf-8"))


def casar(nome, candidatos, ref=None):
    """O jogador do jogo no plantel do Transfermarkt. Com `ref` (o jogador do jogo), so casa a mesma pessoa: idade a
    ate 2 anos e goleiro so com goleiro (evita xará)."""
    if ref is not None:
        candidatos = [c for c in candidatos if abs((c["idade"] or 0) - ref["idade"]) <= 2
                      and ("goleiro" in (c["pos"] or "").lower()) == (ref["pos"] == "GOL")]
    n = norm(nome)
    pares = [(norm(c["nome"]), c) for c in candidatos]
    for k, c in pares:
        if k == n:
            return c
    pn = set(n.split())
    achados = [(len(pn & set(k.split())), c) for k, c in pares if pn and k and (pn <= set(k.split()) or set(k.split()) <= pn)]
    if achados:
        return max(achados, key=lambda x: x[0])[1]
    r = difflib.get_close_matches(n, [k for k, _ in pares], n=1, cutoff=0.82)
    return next((c for k, c in pares if k == r[0]), None) if r else None


def posicao_do_jogo(pos_tm, antes):
    g = grupo(pos_tm)
    # o Transfermarkt chama de meia quem o jogo trata como volante ou atacante (e vice-versa): fica a posicao do jogo
    return antes if antes and antes != g and {antes, g} in ({"MEI", "VOL"}, {"MEI", "ATA"}) else g


def montar(w, atual):
    novos, linhas_por_clube = {}, {}
    for nome in CLUBES:
        tm = json.load(open(os.path.join(CACHE, nome.replace(" ", "_") + ".json"), encoding="utf-8"))
        stats, livres, antes_por_id = tm["stats"], list(tm["plantel"]), {}
        for j in atual[nome]:
            c = casar(j["nome"], livres, j)
            if c:
                antes_por_id[c["tm_id"]] = j
                livres.remove(c)
        minutos = lambda p: (stats.get(str(p["tm_id"])) or {}).get("min", 0)
        ordem = sorted(tm["plantel"], key=lambda p: (0 if minutos(p) > 0 else 1, -minutos(p), -p["valor_mi"]))
        escolhidos = [p for p in ordem if minutos(p) > 0 or p["valor_mi"] >= 0.3 or (p["idade"] or 30) <= 20][:MAXIMO_ELENCO]
        goleiros = [p for p in escolhidos if grupo(p["pos"]) == "GOL"]
        for p in ordem:
            if len(goleiros) >= 3:
                break
            if grupo(p["pos"]) == "GOL" and p not in escolhidos:
                escolhidos.append(p)
                goleiros.append(p)
        lista, linhas = [], []
        for p in escolhidos:
            antes = antes_por_id.get(p["tm_id"])
            ovr = int(max(40, min(90, round(sum(a * b for a, b in zip(feats(p["valor_mi"], p["idade"], p["pos"]), w))))))
            item = {"nome": antes["nome"] if antes else sem_acento(p["nome"]), "pos": posicao_do_jogo(p["pos"], antes["pos"] if antes else None),
                    "idade": int(p["idade"] or 25), "ovr": ovr}
            pot = pot_de(ovr, item["idade"], p["valor_mi"])
            if pot is not None:
                item["pot"] = max(pot, ovr)
            lista.append(item)
            linhas.append((item, antes, p, minutos(p)))
        novos[nome] = lista
        linhas_por_clube[nome] = linhas
    return novos, linhas_por_clube


def comando_gerar(gravar):
    cal = json.load(open(os.path.join(CACHE, "calibracao.json"), encoding="utf-8"))
    w, rmse = ajustar(cal)
    print("calibragem: %d jogadores argentinos (EA FC 27 x Transfermarkt), rmse %.2f" % (len(cal), rmse))
    print("coeficientes:", [round(x, 3) for x in w])
    src, i, fim, atual = embutido()
    novos, linhas = montar(w, atual)
    for nome, ls in linhas.items():
        mov = sorted((abs(it["ovr"] - a["ovr"]), it["nome"], a["ovr"], it["ovr"]) for it, a, p, m in ls if a)[-3:]
        print("%-20s %2d jogadores | maiores movimentos: %s" % (nome, len(ls), ", ".join("%s %d>%d" % (n, x, y) for _, n, x, y in reversed(mov))))
    if not gravar:
        return
    for nome, lista in novos.items():
        atual[nome] = lista
    nl = "\r\n" if "\r\n" in src else "\n"
    b = base64.b64encode(zlib.compress(json.dumps(atual, ensure_ascii=False, indent=2).encode("utf-8"), 9)).decode("ascii")
    bloco = "ELENCOS_EMBUTIDOS = (" + nl + nl.join('    "%s"' % b[k:k + 100] for k in range(0, len(b), 100)) + nl + ")" + nl
    open(os.path.join(RAIZ, "brasfut.py"), "w", encoding="utf-8", newline="").write(src[:i] + bloco + src[fim:])
    print("brasfut.py atualizado: %d clubes trocados." % len(novos))


if __name__ == "__main__":
    if "--baixar" in sys.argv:
        comando_baixar()
    elif "--gerar" in sys.argv:
        comando_gerar("--sem-gravar" not in sys.argv)
    else:
        print(__doc__)
