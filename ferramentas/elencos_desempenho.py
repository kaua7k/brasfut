# -*- coding: utf-8 -*-
"""Elencos dos clubes brasileiros pelo desempenho de 2026 (a conta do Santos, para os outros clubes).

Pedido do Kaua: o overall nao pode vir so do valor de mercado. Cada jogador mistura o MERCADO (valor do
Transfermarkt + idade, calibrado no EA FC 27: ferramentas/atualizar_elencos_br.py) com o que fez em 2026:
nota media do FotMob na liga do clube, gols + assistencias (por 90' e total, so ATA/MEI, em percentil da liga) e
minutos jogados sobre os possiveis. Detalhe da conta: docs/elencos-br-2026-12.md, secao 5.2, e docs/elencos-serie-a-2027.md.

    python ferramentas/elencos_desempenho.py coletar  <clubes|etapa1|etapa2|etapa3>   # Transfermarkt, FotMob, calendarios do oGol
    python ferramentas/elencos_desempenho.py calcular <clubes|etapa1|etapa2|etapa3> [saida.json]
    python ferramentas/elencos_desempenho.py aplicar  <saida.json> [retirar]   # troca so esses clubes em ELENCOS_EMBUTIDOS; `retirar` = clubes que voltam a ser gerados

`<clubes>` e uma lista separada por virgula com os nomes do jogo (ver CLUBES). Pre-requisito: a calibragem
(`python ferramentas/atualizar_elencos_br.py --baixar`, que cria ferramentas/cache/elencos_br/calibracao.json).
Cache em ferramentas/cache/elencos_br/ (Transfermarkt) e ferramentas/cache/elencos_desempenho/ (FotMob e oGol), fora do git.
So biblioteca padrao. O Santos NAO passa por aqui (foi levantado a mao, com decisoes do Kaua); nenhum clube fora da lista muda.
"""

import base64
import glob
import gzip
import html
import json
import os
import re
import statistics as st
import sys
import time
import unicodedata
import urllib.request
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import atualizar_elencos_br as T  # noqa: E402

RAIZ = T.RAIZ
CACHE = os.path.join(AQUI, "cache", "elencos_desempenho")
UA = {"User-Agent": "Mozilla/5.0"}
TETO_NAO_SANTOS = 80          # o topo do mercado: so o Santos (decisao do Kaua) passa de 80
LIGA_ID = {"A": 268, "B": 8814}                                   # ids da Serie A e da Serie B no FotMob
TEMPORADA_FOTMOB = {"A": 1000000388, "B": 1000000394}
EDICAO_OGOL = {"A": (210277, "brasileirao-serie-a-2026"), "B": (210278, "brasileirao-serie-b-2026")}

# nome no jogo -> (slug no Transfermarkt, id no Transfermarkt, id no FotMob, liga em 2026)
CLUBES = {
    "Flamengo": ("flamengo-rio-de-janeiro", 614, 9770, "A"), "Palmeiras": ("se-palmeiras-sao-paulo", 1023, 10283, "A"),
    "Botafogo": ("botafogo-rio-de-janeiro", 537, 8517, "A"), "Sao Paulo": ("fc-sao-paulo", 585, 10277, "A"),
    "Corinthians": ("corinthians-sao-paulo", 199, 9808, "A"), "Atletico-MG": ("clube-atletico-mineiro", 330, 10272, "A"),
    "Internacional": ("sc-internacional-porto-alegre", 6600, 8702, "A"), "Gremio": ("gremio-porto-alegre", 210, 9769, "A"),
    "Cruzeiro": ("ec-cruzeiro-belo-horizonte", 609, 9781, "A"), "Fluminense": ("fluminense-rio-de-janeiro", 2462, 9863, "A"),
    "Bahia": ("esporte-clube-bahia", 10010, 7877, "A"), "Vasco da Gama": ("vasco-da-gama-rio-de-janeiro", 978, 10276, "A"),
    "Santos": ("fc-santos", 221, 8514, "A"), "Red Bull Bragantino": ("red-bull-bragantino", 8793, 109705, "A"),
    "Vitoria": ("esporte-clube-vitoria", 2125, 7733, "A"), "Mirassol": ("mirassol-futebol-clube-sp-", 3876, 163782, "A"),
    "Athletico-PR": ("club-athletico-paranaense", 679, 10273, "A"), "Coritiba": ("coritiba-fc", 776, 9767, "A"),
    "Chapecoense": ("chapecoense", 17776, 197693, "A"), "Remo": ("clube-do-remo-pa-", 10997, 1626, "A"),
    "Novorizontino": ("gremio-novorizontino-sp-", 37474, 581838, "B"), "Juventude": ("esporte-clube-juventude", 10492, 10274, "B"),
    "Vila Nova": ("vila-nova-futebol-clube-go-", 5677, 109706, "B"), "Fortaleza": ("fortaleza-esporte-clube", 10870, 8287, "B"),
    "Criciuma": ("criciuma-esporte-clube", 7178, 7729, "B"), "Atletico-GO": ("atletico-clube-goianiense", 15172, 165545, "B"),
    "CRB": ("clube-de-regatas-brasil-al-", 11449, 104821, "B"), "Goias": ("goias-ec", 3197, 9862, "B"),
    "Sport": ("sport-club-do-recife", 8718, 6305, "B"), "Operario-PR": ("operario-ferroviario-ec-pr-", 27214, 197429, "B"),
    "Sao Bernardo": ("sao-bernardo-futebol-clube-sp-", 16439, 231931, "B"), "Botafogo-SP": ("botafogo-futebol-clube-sp-", 9030, 8355, "B"),
    "Athletic": ("athletic-club-mg-", 64918, 1221604, "B"), "Cuiaba": ("cuiaba-ec-mt-", 28022, 197815, "B"),
    "Nautico": ("clube-nautico-capibaribe", 2646, 2369, "B"), "Ceara": ("ceara-sporting-club", 2029, 172341, "B"),
    "Avai": ("avai-fc-sc-", 2035, 104822, "B"), "Londrina": ("londrina-esporte-clube-pr-", 1693, 298660, "B"),
    "America-MG": ("america-futebol-clube-mg-", 2863, 1757, "B"), "Ponte Preta": ("aa-ponte-preta", 1134, 8630, "B"),
}
# Etapa 1: os 19 da Serie A 2027 (menos o Santos): os 15 da A 2026 que ficam + Novorizontino, Juventude, Vila Nova e Fortaleza
ETAPA1 = ["Flamengo", "Palmeiras", "Cruzeiro", "Fluminense", "Bahia", "Athletico-PR", "Red Bull Bragantino", "Vasco da Gama", "Atletico-MG",
          "Sao Paulo", "Corinthians", "Coritiba", "Vitoria", "Mirassol", "Gremio", "Novorizontino", "Juventude", "Vila Nova", "Fortaleza"]
# Etapa 2: os 16 da Serie B 2027 que ja tinham dado de 2026 (os 4 rebaixados da A + os 12 que ficaram na B). Os 4 acessos da C
# (Maringa, Ferroviaria, Santa Cruz, Inter de Limeira) ficam de fora: o FotMob nao tem nota nem assistencia da Serie C 2026.
ETAPA2 = ["Botafogo", "Internacional", "Remo", "Chapecoense", "Ceara", "Sport", "Atletico-GO", "Botafogo-SP", "CRB", "Criciuma", "Cuiaba",
          "Goias", "Nautico", "Operario-PR", "Sao Bernardo", "Athletic"]
# Jogadores que o FotMob ja tem no clube em 2026 e o plantel (kader) do Transfermarkt ainda nao, porque o perfil do TM
# segue no clube antigo. Sem eles o Ceara abre com 1 goleiro (o motor nao completa goleiro). Data de nascimento igual
# nas duas fontes; valor do perfil do TM em 04/12/2026 (Matheus Nogueira EUR 0,2 mi; Caique Franca sem valor).
# FotMob: https://www.fotmob.com/players/1200386/x e https://www.fotmob.com/players/657989/x (2026 no Ceara, Serie B).
COMPLEMENTOS = {"Ceara": [
    {"nome": "Matheus Nogueira", "tm_id": 636741, "pos": "Goleiro", "nasc": "20/09/1997", "idade": 29, "nac": "Brasil", "valor_mi": 0.2,
     "chegou": "", "contrato_ate": ""},
    {"nome": "Caique Franca", "tm_id": 408850, "pos": "Goleiro", "nasc": "03/06/1995", "idade": 31, "nac": "Brasil", "valor_mi": 0.0,
     "chegou": "", "contrato_ate": ""}]}
# Etapa 3: os 4 acessos da Serie C 2026 para a B 2027. Nao ha como aplicar a conta da A: no Transfermarkt quase ninguem
# tem valor de mercado e o FotMob nao tem nota nem assistencia da Serie C. Elenco real do TM (nome, idade, posicao) e
# overall so por minutos + gols da Serie C 2026 (listas da liga no FotMob), na curva dos 4 clubes reais mais fracos da B.
# Os minutos do TM somam todas as competicoes do clube (Maringa e Santa Cruz, +30% e +41% sobre a Serie C); a lista da
# liga e a mesma competicao para os 4.
LISTAS_FM_C = (8971, 1000000324, ("mins_played", "goals"))        # liga, temporada e listas que a Serie C tem no FotMob
CLUBES.update({
    "Maringa": ("maringa-futebol-clube-pr-", 33003, 509487, "C"), "Ferroviaria": ("associacao-ferroviaria-de-esportes-sp-", 15882, 581832, "C"),
    "Santa Cruz": ("santa-cruz-futebol-clube-pe-", 1785, 9920, "C"), "Inter de Limeira": ("aa-internacional-limeira", 308, 581840, "C"),
})
ETAPA3 = ["Maringa", "Ferroviaria", "Santa Cruz", "Inter de Limeira"]
# O `kader` da Serie C no Transfermarkt vem desatualizado (idades de ate ~1 ano atras; lista quem ja saiu). Duas correcoes:
# a idade sai da data de nascimento na data do retrato, e sai do elenco da C quem aparece no `kader` de outro clube do bloco
# ou, no perfil do TM, ja esta em outro clube e quase nao jogou a Serie C (menos de 100'). Perfil de quem jogou a serie pelo clube
# nao vale: o TM da C esta desatualizado (7 de 9 perfis em outro clube tem 249' ou mais na Serie C 2026 pelo clube).
RETRATO = (2026, 12, 4)
JA_SAIRAM = {   # tm_id -> clube atual (o `kader` desse clube, de 04/12/2026, lista o jogador; Rhuan: perfil 371992 = Ferroviaria desde 26/03/2026)
    "Maringa": {347017: "Tony Batista, no Athletic desde 15/07/2026", 371992: "Rhuan, na Ferroviaria desde 26/03/2026",
                437998: "Ignacio Neira, no Albion desde 06/08/2026 (13' na Serie C)"},
    # Gabriel Affonso (1227161, goleiro, 0' na Serie C) tambem aparece no Sao Jose no perfil, mas fica: sem ele o Maringa tem 2 goleiros.
    "Inter de Limeira": {688686: "Heitor Roca, no Criciuma (kader da B)", 265649: "Alemao, no Nautico (kader da B)"},
}
NOMES_OGOL = {"athletico paranaense": "Athletico-PR", "atletico mineiro": "Atletico-MG", "gremio": "Gremio", "red bull bragantino": "Red Bull Bragantino",
              "sao paulo": "Sao Paulo", "vitoria": "Vitoria", "vasco": "Vasco da Gama", "gremio novorizontino": "Novorizontino",
              "botafogo sp": "Botafogo-SP", "athletic mg": "Athletic", "atletico goianiense": "Atletico-GO", "operario ferroviario": "Operario-PR",
              "america mineiro": "America-MG", "criciuma": "Criciuma", "cuiaba": "Cuiaba", "ceara": "Ceara", "goias": "Goias", "avai": "Avai",
              "nautico": "Nautico", "sao bernardo": "Sao Bernardo"}


def n(x):
    return re.sub(r"[^a-z ]", "", unicodedata.normalize("NFKD", x or "").encode("ascii", "ignore").decode().lower()).strip()


def dmy(s):
    m = re.match(r"(\d\d)/(\d\d)/(\d{4})", s or "")
    return "%s-%s-%s" % (m.group(3), m.group(2), m.group(1)) if m else s


def num(x):
    try:
        return int(float(x))
    except Exception:
        return 0


def pedir(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def slug(x):
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()).strip("-")


def next_data(h):
    return json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S).group(1))


def quais(arg):
    return ETAPA1 if arg == "etapa1" else ETAPA2 if arg == "etapa2" else ETAPA3 if arg == "etapa3" else [c.strip() for c in arg.split(",")]


def baixar_jogador(pid, nome):
    """Pagina do jogador no FotMob (so os campos que a conta usa), em cache."""
    f = os.path.join(CACHE, "fm", "p_%d.json" % pid)
    if os.path.exists(f):
        return
    try:
        d = next_data(pedir("https://www.fotmob.com/players/%d/%s" % (pid, slug(nome))).decode("utf-8", "replace"))
        p = list(d["props"]["pageProps"]["fallback"].values())[0]
        keep = {k: p.get(k) for k in ("id", "name", "birthDate", "injuryInformation", "mainLeague", "careerHistory")}
        json.dump(keep, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception as ex:
        print("FotMob falhou", pid, ex, flush=True)
    time.sleep(0.9)


def candidatos_liga(p, fid, liga):
    """Quem o FotMob lista na liga pelo clube com um nome parecido com o do Transfermarkt: [(id, nome)].
    Cobre quem ja saiu do elenco atual do FotMob mas jogou a liga pelo clube. A identidade so vale com a data de
    nascimento igual (casar_liga)."""
    k = set(n(p["nome"]).split())
    lista = ler_lista(os.path.join(CACHE, "fm", "liga%s_mins_played.json" % liga))
    return [(x["ParticiantId"], x["ParticipantName"]) for x in lista if x["TeamId"] == fid and k & set(n(x["ParticipantName"]).split())][:3]


def casar_liga(p, fid, liga):
    for pid, _ in candidatos_liga(p, fid, liga):
        f = os.path.join(CACHE, "fm", "p_%d.json" % pid)
        if not os.path.exists(f):
            continue
        nasc = (((json.load(open(f, encoding="utf-8")).get("birthDate") or {}).get("utcTime")) or "")[:10]
        if nasc and nasc == dmy(p["nasc"]):
            return {"id": pid}
    return None

# ---------------------------------------------------------------------------------------------- coleta
def coletar(nomes):
    os.makedirs(os.path.join(CACHE, "fm"), exist_ok=True)
    os.makedirs(os.path.join(CACHE, "cal"), exist_ok=True)
    for nome in nomes:                                   # Transfermarkt: plantel + estatisticas (so se faltar)
        sl, cid, fid, liga = CLUBES[nome]
        f = os.path.join(T.CACHE, nome.replace(" ", "_") + ".json")
        if not os.path.exists(f):
            p = T.plantel(sl, cid)
            time.sleep(1.2)
            e = T.estatisticas(sl, cid)
            time.sleep(1.2)
            json.dump({"clube": nome, "tm_id": cid, "plantel": p, "stats": {str(k): v for k, v in e.items()}},
                      open(f, "w", encoding="utf-8"), ensure_ascii=False)
            print("TM", nome, len(p), flush=True)
    if all(CLUBES[n_][3] == "C" for n_ in nomes):          # Serie C: o FotMob so tem minutos e gols da liga
        return coletar_c(nomes)
    for liga, sid in TEMPORADA_FOTMOB.items():           # listas da liga no FotMob
        for k in ("rating", "mins_played", "_goals_and_goal_assist"):
            f = os.path.join(CACHE, "fm", "liga%s_%s.json" % (liga, k))
            if not os.path.exists(f):
                open(f, "wb").write(pedir("https://data.fotmob.com/stats/%d/season/%d/%s.json" % (LIGA_ID[liga], sid, k)))
                time.sleep(0.5)
    for liga, (ed, nome_ed) in EDICAO_OGOL.items():      # calendario de cada liga no oGol
        for pg in range(1, 10):
            f = os.path.join(CACHE, "cal", "%d_%d.html" % (ed, pg))
            if not os.path.exists(f):
                open(f, "wb").write(pedir("https://www.ogol.com.br/edicao/%s/%d/calendario?fase_in=0&equipa=0&estado=&filtro=&op=calendario&page=%d" % (nome_ed, ed, pg)))
                time.sleep(0.8)
    for nome in nomes:                                   # FotMob: elenco do clube e a pagina de cada jogador
        fid, liga = CLUBES[nome][2], CLUBES[nome][3]
        fsq = os.path.join(CACHE, "fm", "squad_%d.json" % fid)
        if not os.path.exists(fsq):
            d = next_data(pedir("https://www.fotmob.com/teams/%d/squad/x" % fid).decode("utf-8", "replace"))
            fb = d["props"]["pageProps"]["fallback"]
            k = [x for x in fb if x.startswith("team-")][0]
            mem = [m for g in fb[k]["squad"]["squad"] for m in g["members"] if m["role"]["key"] != "coach"]
            json.dump(mem, open(fsq, "w", encoding="utf-8"), ensure_ascii=False)
            time.sleep(1.0)
        membros = json.load(open(fsq, encoding="utf-8"))
        for m in membros:
            baixar_jogador(m["id"], m["name"])
        tm = json.load(open(os.path.join(T.CACHE, nome.replace(" ", "_") + ".json"), encoding="utf-8"))["plantel"]
        for p in tm:                                     # quem o elenco atual do FotMob nao tem, mas jogou a liga pelo clube
            if not casar_fm(p, membros):
                for pid, nm in candidatos_liga(p, fid, liga):
                    baixar_jogador(pid, nm)
        print("FotMob", nome, flush=True)


def coletar_c(nomes):
    """Serie C: listas de minutos e gols da liga no FotMob + a pagina (data de nascimento) de quem a lista traz pelo clube."""
    os.makedirs(os.path.join(CACHE, "fm"), exist_ok=True)
    liga, sid, listas = LISTAS_FM_C
    for k in listas:
        f = os.path.join(CACHE, "fm", "ligaC_%s.json" % k)
        if not os.path.exists(f):
            open(f, "wb").write(pedir("https://data.fotmob.com/stats/%d/season/%d/%s.json" % (liga, sid, k)))
            time.sleep(0.5)
    mins = ler_lista(os.path.join(CACHE, "fm", "ligaC_mins_played.json"))
    for nome in nomes:
        for x in [x for x in mins if x["TeamId"] == CLUBES[nome][2]]:
            baixar_jogador(x["ParticiantId"], x["ParticipantName"])
        print("FotMob Serie C", nome, flush=True)


def fm_serie_c(nome, plantel):
    """{tm_id: {"min", "jogos", "gols"}} da Serie C 2026 pelo clube: casa o plantel do TM com a lista da liga do FotMob
    pela data de nascimento (e o nome do FotMob, que vem abreviado, contido no do TM). Quem nao casa fica sem minutos."""
    fid = CLUBES[nome][2]
    mins = [x for x in ler_lista(os.path.join(CACHE, "fm", "ligaC_mins_played.json")) if x["TeamId"] == fid]
    gols = {x["ParticiantId"]: int(x["StatValue"]) for x in ler_lista(os.path.join(CACHE, "fm", "ligaC_goals.json")) if x["TeamId"] == fid}
    nasc_fm = {}
    for x in mins:
        f = os.path.join(CACHE, "fm", "p_%d.json" % x["ParticiantId"])
        if os.path.exists(f):
            nasc_fm[x["ParticiantId"]] = (((json.load(open(f, encoding="utf-8")).get("birthDate") or {}).get("utcTime")) or "")[:10]
    usados, out = set(), {}
    for p in sorted(plantel, key=lambda p: -len(n(p["nome"]).split())):          # nomes mais longos primeiro
        tokens = set(n(p["nome"]).split())
        c = [x for x in mins if x["ParticiantId"] not in usados and nasc_fm.get(x["ParticiantId"]) == dmy(p["nasc"])
             and set(n(x["ParticipantName"]).split()) <= tokens]
        if c:
            x = max(c, key=lambda y: y["MinutesPlayed"])
            usados.add(x["ParticiantId"])
            out[p["tm_id"]] = {"min": x["MinutesPlayed"], "jogos": x["MatchesPlayed"], "gols": gols.get(x["ParticiantId"], 0), "fm_id": x["ParticiantId"]}
    for p in plantel:       # data de nascimento diferente nas duas fontes (Yan Silva): vale o nome inteiro igual, sem outro candidato
        if p["tm_id"] in out:
            continue
        c = [x for x in mins if x["ParticiantId"] not in usados and set(n(x["ParticipantName"]).split()) == set(n(p["nome"]).split())]
        if len(c) == 1:
            usados.add(c[0]["ParticiantId"])
            out[p["tm_id"]] = {"min": c[0]["MinutesPlayed"], "jogos": c[0]["MatchesPlayed"], "gols": gols.get(c[0]["ParticiantId"], 0), "fm_id": c[0]["ParticiantId"]}
    return out


# ---------------------------------------------------------------------------------------------- conta
def ler_lista(f):
    b = open(f, "rb").read()
    b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b
    return json.loads(b.decode("utf-8"))["TopLists"][0]["StatList"]


def grupo_fm(pos_ids):
    i = (pos_ids or [None])[0]
    if i is None:
        return None
    return "GOL" if i == 11 else "DEF" if i < 59 else "VOL" if i < 70 else "OFF"


def grupo_tm(pos_tm):
    return {"GOL": "GOL", "ZAG": "DEF", "LAT": "DEF", "VOL": "VOL"}.get(T.grupo(pos_tm), "OFF")


def pct(x, xs):
    return sum(1 for v in xs if v <= x) / float(len(xs)) if xs else 0.5


def ovr_q(lst, p):
    return lst[min(len(lst) - 1, int((1 - p) * len(lst)))]


class Mundo:
    """Tudo o que a conta precisa: calibragem, populacao de cada liga e jogos de cada clube."""

    def __init__(self):
        cal = json.load(open(os.path.join(T.CACHE, "calibracao.json"), encoding="utf-8"))
        self.W, _ = T.ajustar(cal)
        self.jogos = self.calendarios()
        self.pop = {liga: self.populacao(liga) for liga in ("A", "B")}

    def base_ovr(self, p):
        return int(max(40, min(90, round(sum(a * b for a, b in zip(T.feats(p["valor_mi"], p["idade"], p["pos"]), self.W))))))

    def calendarios(self):
        jogos = {}
        for ed, liga in ((210277, "A"), (210278, "B")):
            for f in sorted(glob.glob(os.path.join(CACHE, "cal", "%d_*.html" % ed))):
                s = open(f, encoding="utf-8", errors="replace").read()
                s = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
                s = html.unescape(re.sub(r"<[^>]+>", "|", s))
                s = re.sub(r"\|[\s|]*\|", "|", s)
                for m in re.finditer(r"h2h\|(\d{4}-\d\d-\d\d)\|[\d:]+\|([^|]+)\|(\d+)-(\d+)\|([^|]+)\|R(\d+)", s):
                    d, h, a, b, fr, r = m.groups()
                    for t in (h, fr):
                        k = n(t.replace("-", " "))
                        c = NOMES_OGOL.get(k) or next((g for g in CLUBES if n(g.replace("-", " ")) == k), None)
                        if c:
                            jogos.setdefault((liga, c), set()).add((d, int(r)))
        return {k: sorted(v) for k, v in jogos.items()}

    def possiveis(self, liga, clube, desde=None, ate=None):
        return sum(1 for d, r in self.jogos.get((liga, clube), []) if (desde is None or d >= desde) and (ate is None or d <= ate))

    def populacao(self, liga):
        pre = os.path.join(CACHE, "fm", "liga" + liga)
        mins = ler_lista(pre + "_mins_played.json")
        ga = {p["ParticiantId"]: p["StatValue"] for p in ler_lista(pre + "__goals_and_goal_assist.json")}
        rat = {p["ParticiantId"]: p["StatValue"] for p in ler_lista(pre + "_rating.json")}
        perf = {"GOL": [], "DEF": [], "VOL": [], "OFF": []}
        for p in mins:
            g = grupo_fm(p.get("Positions"))
            if p["StatValue"] >= 900 and g:
                perf[g].append({"nota": rat.get(p["ParticiantId"]), "ga": ga.get(p["ParticiantId"], 0), "min": p["StatValue"]})
        ovr = {"GOL": [], "DEF": [], "VOL": [], "OFF": []}
        for c, (sl, cid, fid, lg) in CLUBES.items():
            f = os.path.join(T.CACHE, c.replace(" ", "_") + ".json")
            if lg != liga or not os.path.exists(f):
                continue
            d = json.load(open(f, encoding="utf-8"))
            for p in d["plantel"]:
                if (d["stats"].get(str(p["tm_id"])) or {}).get("min", 0) >= 900:
                    ovr[grupo_tm(p["pos"])].append(self.base_ovr(p))
        for g in ovr:
            ovr[g].sort(reverse=True)
        return perf, ovr


def casar_fm(p, membros):
    achados = [m for m in membros if m.get("dateOfBirth", "")[:10] == dmy(p["nasc"])]
    if len(achados) == 1:
        return achados[0]
    k = set(n(p["nome"]).split())
    melhor = [m for m in achados if k & set(n(m["name"]).split())]
    return melhor[0] if melhor else None


def dados_fm(pf, liga):
    """Nota e G+A da liga pelo clube atual (1a entrada de 2026), titularidade, lesao longa."""
    out = {"nota": None, "nota_ano": None, "jogos_liga": 0, "g_liga": 0, "a_liga": 0, "mover": False, "min_liga_comb": None, "jogos_liga_comb": None, "lesao_ate": None}
    if not pf:
        return out
    ml = pf.get("mainLeague") or {}
    sx = {x["localizedTitleId"]: x["value"] for x in (ml.get("stats") or [])}
    if ml.get("leagueId") == LIGA_ID[liga]:
        out["min_liga_comb"], out["jogos_liga_comb"] = sx.get("minutes_played"), sx.get("matches_uppercase")
    ch = ((pf.get("careerHistory") or {}).get("careerItems") or {}).get("senior") or {}
    ses = [e for e in (ch.get("seasonEntries") or []) if e.get("seasonName") == "2026"][:1]
    e = ses[0] if ses else {}
    r = (e.get("rating") or {}).get("rating")
    out["nota_ano"] = float(r) if r else None
    tl = None
    for t in (e.get("tournamentStats") or []):
        if t.get("leagueId") == LIGA_ID[liga] and not t.get("isFriendly"):
            tl = t
    if tl:
        out["jogos_liga"], out["g_liga"], out["a_liga"] = num(tl.get("appearances")), num(tl.get("goals")), num(tl.get("assists"))
        r = (tl.get("rating") or {}).get("rating")
        out["nota"] = float(r) if r else None
    if out["jogos_liga_comb"] is not None and out["jogos_liga"] and int(out["jogos_liga_comb"]) != out["jogos_liga"]:
        out["mover"] = True                               # jogou a liga por outro clube em 2026: os minutos combinados nao valem
    inj = pf.get("injuryInformation") or {}
    er = inj.get("expectedReturn") or {}
    if inj and ("out_for_season" in (er.get("expectedReturnKey") or "") or "2027" in (er.get("expectedReturnFallback") or "")):
        out["lesao_ate"] = (((inj.get("lastUpdated") or {}).get("utcTime")) or "")[:10] or None
    return out


def calcular_clube(M, nome, atual):
    sl, cid, fid, liga = CLUBES[nome]
    d = json.load(open(os.path.join(T.CACHE, nome.replace(" ", "_") + ".json"), encoding="utf-8"))
    stats = d["stats"]
    membros = json.load(open(os.path.join(CACHE, "fm", "squad_%d.json" % fid), encoding="utf-8"))
    perf_pop, ovr_pop = M.pop[liga]
    ja = {p["tm_id"] for p in d["plantel"]}
    d["plantel"] = list(d["plantel"]) + [c for c in COMPLEMENTOS.get(nome, []) if c["tm_id"] not in ja]
    livres, antes = list(d["plantel"]), {}
    for j in atual.get(nome, []):                         # o nome do jogo fica para quem ja estava
        c = T.casar(j["nome"], livres, j)
        if c:
            antes[c["tm_id"]] = j
            livres.remove(c)
    minutos = lambda p: (stats.get(str(p["tm_id"])) or {}).get("min", 0)
    ordem = sorted(d["plantel"], key=lambda p: (0 if minutos(p) > 0 else 1, -minutos(p), -p["valor_mi"]))
    esc = [p for p in ordem if minutos(p) > 0 or p["valor_mi"] >= 0.3 or (p["idade"] or 30) <= 20][:T.MAXIMO_ELENCO]
    gk = [p for p in esc if T.grupo(p["pos"]) == "GOL"]
    for p in ordem:
        if len(gk) >= 3:
            break
        if T.grupo(p["pos"]) == "GOL" and p not in esc:
            esc.append(p)
            gk.append(p)
    valores = sorted(p["valor_mi"] for p in esc)
    linhas = []
    for p in esc:
        g = grupo_tm(p["pos"])
        m = casar_fm(p, membros) or casar_liga(p, fid, liga)
        pf_path = os.path.join(CACHE, "fm", "p_%d.json" % m["id"]) if m else None
        f = dados_fm(json.load(open(pf_path, encoding="utf-8")) if pf_path and os.path.exists(pf_path) else None, liga)
        sp = stats.get(str(p["tm_id"])) or {}
        min_t, jog_t = sp.get("min", 0), sp.get("jogos", 0)
        base = M.base_ovr(p)
        nota = f["nota"] if (f["nota"] and f["jogos_liga"] >= 8) else (f["nota_ano"] or f["nota"])
        chegou = dmy(p.get("chegou"))
        desde = chegou if chegou and chegou > "2026-02-01" else None
        disp = M.possiveis(liga, nome, desde, f["lesao_ate"])
        if f["min_liga_comb"] and not f["mover"]:
            min_liga = float(f["min_liga_comb"])
        else:
            min_liga = f["jogos_liga"] * ((min_t / jog_t) if jog_t else 0)
        ga_liga, ga_t = f["g_liga"] + f["a_liga"], sp.get("gols", 0) + sp.get("assist", 0)
        perf = ga_map = pct_a = None
        if nota is not None and perf_pop[g]:
            notas = [x["nota"] for x in perf_pop[g] if x["nota"]]
            med_n = st.median(notas)
            med_o = st.median(ovr_pop[g]) if ovr_pop[g] else base
            lin = (73 + 9 * (nota - 7.0)) if liga == "A" else (med_o + 9 * (nota - med_n))      # A: constantes do Santos; B: mediana da liga
            nota_map = lin
            if g == "OFF" and nota >= med_n and ovr_pop[g]:
                nota_map = max(lin, ovr_q(ovr_pop[g], pct(nota, notas)))
            perf = nota_map
            if g == "OFF" and min_t > 0 and ovr_pop[g]:
                ga90s = sorted(x["ga"] / (x["min"] / 90.0) for x in perf_pop["OFF"])
                gats = sorted(x["ga"] for x in perf_pop["OFF"])
                pa = pct(ga_liga / (min_liga / 90.0), ga90s) if min_liga > 0 else 0.5
                pa = 0.5 + (pa - 0.5) * min(1.0, min_liga / 900.0)
                pt = 0.5 + (pct(ga_t / (min_t / 90.0), ga90s) - 0.5) * min(1.0, min_t / 1500.0)
                pct_a = (pa + pt) / 2.0 if min_liga > 0 else pt
                ga_map = (ovr_q(ovr_pop["OFF"], pct_a) + ovr_q(ovr_pop["OFF"], pct(ga_liga, gats))) / 2.0
                perf = 0.5 * nota_map + 0.5 * ga_map
        v = sum(1 for x in valores if x <= p["valor_mi"]) / float(len(valores))
        w = (0.65 - 0.15 * v) * min(1.0, min_t / 2000.0)
        blend = base if perf is None else (1 - w) * base + w * perf
        pp = min(1.0, min_liga / (90.0 * disp)) if disp >= 5 else None
        idade = int(p["idade"] or 25)
        adj = 0.0
        if pp is not None and idade >= 21 and base >= 62:
            adj = -8 * (1 - min(1, pp / 0.5)) if pp < 0.5 else 2.0 * (pp - 0.5) / 0.5
            if adj < 0 and pct_a is not None:
                adj *= 1 - 0.6 * max(0.0, min(1.0, (pct_a - 0.5) / 0.35))       # quem entra e decide perde menos
            if adj < 0:
                adj *= 1 - 0.7 * max(0.0, min(1.0, (v - 0.5) / 0.5))            # e quem o mercado valoriza
        piso = False
        if pct_a is not None and pct_a >= 0.7 and v >= 0.7 and blend + adj < base:
            adj, piso = base - blend, True                                       # quem decide gol e e caro nao fica abaixo do mercado
        final = int(round(max(40, min(TETO_NAO_SANTOS, blend + adj))))
        ref = antes.get(p["tm_id"])
        item = {"nome": T.sem_acento(ref["nome"]) if ref else T.sem_acento(p["nome"]), "pos": T.grupo(p["pos"]), "idade": idade, "ovr": final}
        pot = T.pot_de(final, idade, p["valor_mi"])
        if pot is not None:
            item["pot"] = max(pot, final)
        linhas.append({"item": item, "antes": ref, "base": base, "tm": p, "min": min_t, "jogos": jog_t, "nota": nota, "ga_liga": ga_liga, "ga_t": ga_t,
                       "min_liga": int(min_liga), "disp": disp, "p": pp, "perf": perf, "w": round(w, 2), "adj": round(adj, 1), "piso": piso,
                       "ga_map": ga_map, "fm_id": m["id"] if m else None, "mover": f["mover"], "jogos_liga": f["jogos_liga"], "vp": round(v, 2)})
    return linhas


GRUPO_ITEM = {"GOL": "GOL", "ZAG": "DEF", "LAT": "DEF", "VOL": "VOL"}      # MEI e ATA = OFF


def pct_meio(x, xs):
    """Percentil com meio-empate: quem empata fica no meio do bloco (os que nao jogaram nao ficam todos no topo)."""
    if not xs:
        return 0.5
    return (sum(1 for v in xs if v < x) + 0.5 * sum(1 for v in xs if v == x)) / float(len(xs))


def idade_no_retrato(nasc):
    d, m, a = (int(x) for x in nasc.split("/"))
    return RETRATO[0] - a - ((RETRATO[1], RETRATO[2]) < (m, d))


def calcular_c(nomes, saida):
    """Acessos da Serie C (etapa 3): overall so por minutos e gols+assistencias de 2026, na curva do fundo da B.

    Curva = os overalls (por grupo) dos 4 clubes reais da B com menor media do top-11, ja calculados pela conta da
    etapa 2. Cada jogador recebe um percentil dentro dos 4 clubes juntos, por grupo (goleiro, defensor, volante, meia/
    atacante): minutos da Serie C sobre o maior minutagem do clube; so meia/atacante soma gols, **por 90 minutos** e
    encolhido para a media por minutos/1.500 (a Serie C no FotMob nao tem assistencia). Minutos e gols vem da lista da
    liga no FotMob (a mesma competicao para os 4; o TM soma todas as do clube). O percentil vira o overall que a curva da
    B da a esse percentil. Nao existe nota nem valor aqui."""
    _, _, _, atual = embutido_atual()
    fundo = sorted(ETAPA2, key=lambda c: st.mean(sorted((j["ovr"] for j in atual[c]), reverse=True)[:11]))[:4]
    ref = {"GOL": [], "DEF": [], "VOL": [], "OFF": []}
    for c in fundo:
        for j in atual[c]:
            ref[GRUPO_ITEM.get(j["pos"], "OFF")].append(j["ovr"])
    for g in ref:
        ref[g].sort(reverse=True)
    print("curva de referencia (fundo da B):", fundo, {g: len(v) for g, v in ref.items()})
    pool = []
    for nome in nomes:
        d = json.load(open(os.path.join(T.CACHE, nome.replace(" ", "_") + ".json"), encoding="utf-8"))
        plantel = [dict(p, idade=idade_no_retrato(p["nasc"]) if p["nasc"] else p["idade"]) for p in d["plantel"] if p["tm_id"] not in JA_SAIRAM.get(nome, {})]
        stats = fm_serie_c(nome, plantel)                  # minutos e gols da Serie C (FotMob), nao os do TM (todas as competicoes)
        minutos = lambda p: (stats.get(p["tm_id"]) or {}).get("min", 0)
        ordem = sorted(plantel, key=lambda p: (0 if minutos(p) > 0 else 1, -minutos(p), -p["valor_mi"]))
        esc = [p for p in ordem if minutos(p) > 0 or p["valor_mi"] >= 0.3 or (p["idade"] or 30) <= 20][:T.MAXIMO_ELENCO]
        gk = [p for p in esc if T.grupo(p["pos"]) == "GOL"]
        for p in ordem:
            if len(gk) >= 3:
                break
            if T.grupo(p["pos"]) == "GOL" and p not in esc:
                esc.append(p)
                gk.append(p)
        maior = max([minutos(p) for p in esc] + [1])
        for p in esc:
            sp = stats.get(p["tm_id"]) or {}
            pool.append({"clube": nome, "tm": p, "g": grupo_tm(p["pos"]), "min": sp.get("min", 0), "jogos": sp.get("jogos", 0),
                         "ga": sp.get("gols", 0), "share": min(1.0, sp.get("min", 0) / float(maior)), "fm_id": sp.get("fm_id")})
    for g in ("GOL", "DEF", "VOL", "OFF"):
        grupo = [x for x in pool if x["g"] == g]
        shares = [x["share"] for x in grupo]
        if g == "OFF":
            ga90s = [x["ga"] / (x["min"] / 90.0) if x["min"] > 0 else 0.0 for x in grupo]
            for x, a90 in zip(grupo, ga90s):
                p90 = 0.5 + (pct_meio(a90, ga90s) - 0.5) * min(1.0, x["min"] / 1500.0)
                x["score"] = 0.5 * pct_meio(x["share"], shares) + 0.5 * p90
        else:
            for x in grupo:
                x["score"] = pct_meio(x["share"], shares)
        scores = [x["score"] for x in grupo]
        for x in grupo:
            x["p"] = pct_meio(x["score"], scores)
            x["ovr"] = ovr_q(ref[g], x["p"])
    res = {}
    for nome in nomes:
        linhas = []
        for x in [y for y in pool if y["clube"] == nome]:
            p = x["tm"]
            idade = int(p["idade"] or 25)
            item = {"nome": T.sem_acento(p["nome"]), "pos": T.grupo(p["pos"]), "idade": idade, "ovr": x["ovr"]}
            pot = T.pot_de(x["ovr"], idade, p["valor_mi"])
            if pot is not None:
                item["pot"] = max(pot, x["ovr"])
            linhas.append({"item": item, "tm": p, "min": x["min"], "jogos": x["jogos"], "ga": x["ga"], "share": round(x["share"], 2), "fm_id": x["fm_id"],
                           "p": round(x["p"], 2), "grupo": x["g"], "fundo_da_b": fundo})
        res[nome] = linhas
        print("%-20s %2d jogadores | XI (top 11) %.1f" % (nome, len(linhas), st.mean(sorted((l["item"]["ovr"] for l in linhas), reverse=True)[:11])), flush=True)
    json.dump(res, open(saida, "w", encoding="utf-8"), ensure_ascii=False, default=str)


def embutido_atual():
    src = open(os.path.join(RAIZ, "brasfut.py"), encoding="utf-8", newline="").read()
    i = src.index("ELENCOS_EMBUTIDOS = (")
    m = re.search(r"\r?\n\)\r?\n", src[i:])
    b64 = "".join(re.findall(r'"([^"]*)"', src[i:i + m.end()]))
    return src, i, i + m.end(), json.loads(zlib.decompress(base64.b64decode(b64)).decode("utf-8"))


def calcular(nomes, saida):
    if all(CLUBES[n_][3] == "C" for n_ in nomes):
        return calcular_c(nomes, saida)
    _, _, _, atual = embutido_atual()
    M = Mundo()
    res = {}
    for c in nomes:
        assert c != "Santos", "o Santos foi levantado a mao (docs/elencos-br-2026-12.md, secao 5)"
        res[c] = calcular_clube(M, c, atual)
        print("%-20s %2d jogadores | sem FotMob: %d" % (c, len(res[c]), sum(1 for l in res[c] if not l["fm_id"])), flush=True)
    json.dump(res, open(saida, "w", encoding="utf-8"), ensure_ascii=False, default=str)


def aplicar(arquivo, retirar=()):
    """Troca (ou cria) os clubes do arquivo; `retirar` tira clubes do bloco (voltam a ser gerados no mundo novo)."""
    res = json.load(open(arquivo, encoding="utf-8"))
    src, i, fim, atual = embutido_atual()
    nl = "\r\n" if "\r\n" in src else "\n"
    for clube, linhas in res.items():
        assert clube != "Santos", clube
        atual[clube] = [l["item"] for l in sorted(linhas, key=lambda l: -l["item"]["ovr"])]
    for clube in retirar:
        assert clube in atual and clube not in res, clube
        del atual[clube]
    b = base64.b64encode(zlib.compress(json.dumps(atual, ensure_ascii=False, indent=2).encode("utf-8"), 9)).decode("ascii")
    novo = "ELENCOS_EMBUTIDOS = (" + nl + nl.join('    "%s"' % b[k:k + 100] for k in range(0, len(b), 100)) + nl + ")" + nl
    open(os.path.join(RAIZ, "brasfut.py"), "w", encoding="utf-8", newline="").write(src[:i] + novo + src[fim:])
    print("ok: %d clubes trocados e %d retirados de ELENCOS_EMBUTIDOS" % (len(res), len(retirar)))


def main(args):
    if len(args) < 2 or args[0] not in ("coletar", "calcular", "aplicar"):
        sys.exit(__doc__)
    if args[0] == "coletar":
        coletar(quais(args[1]))
    elif args[0] == "calcular":
        calcular(quais(args[1]), args[2] if len(args) > 2 else os.path.join(CACHE, "resultado.json"))
    else:
        aplicar(args[1], [c.strip() for c in args[2].split(",")] if len(args) > 2 else [])


if __name__ == "__main__":
    main(sys.argv[1:])
