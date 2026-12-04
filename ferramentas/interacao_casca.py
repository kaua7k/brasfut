"""Roteiro de interacao da casca da web (abas do topo, atalhos, dialogos, barra do pe).

Complementa fumaca_telas.py (que so confere que a tela desenhou): aqui o
navegador e dirigido de verdade pelo CDP (cdp_min.py), com tecla real e viewport
de celular emulado. Sobe a copia isolada do capturas.py (sem save cria carreira
nova; nada toca o save de verdade) e confere:

  teclado   (por ultimo: avanca semanas) aria-current na aba e na tela abertas; Q/E trocam de aba (com volta
            nas pontas); Q/E/Espaco ignorados em campo de texto, select, dialogo
            aberto e com Ctrl/Alt/Meta; Tab mostra foco visivel; Espaco com o
            foco numa ABA ou numa LINHA da grade NAO avanca a semana (ali ele
            ativa o controle); Espaco no corpo da pagina avanca
            "Pular para o conteudo": 1a parada de Tab, so visivel com foco; Enter leva o foco ao <main>
            (sem mudar o hash) e o Espaco seguinte continua avancando a semana
  mesa      Mercado -> Negociar abre a mesa; Elenco -> marcar 2 -> Renovar abre
            o dialogo em lote; os dois cabem na tela e o ultimo botao fica
            clicavel (nada atras da barra do pe) em 1280x720 e 390x844
  lista     Elenco e Mercado em 1440 px: setas cima/baixo andam de linha em linha, a
            carta do painel acompanha a linha em foco, Espaco na linha escolhe sem
            avancar a semana e Enter abre a ficha
  mosaico   Competicoes abre no mosaico sem foco automatico (o 1o bloco e so a parada
            de Tab): Espaco ao entrar avanca a semana, as setas andam em 2D pela
            posicao, Espaco/Enter num bloco focado abrem o torneio, '<- Mosaico'
            devolve o foco ao bloco aberto e o bloco Classificacao leva a tela dela
  central   (1280x720) dia de jogo: o hero e os dois botoes de jogar aparecem inteiros, sem rolar nem
            ficar atras de outro elemento; com mais de um jogo e cansados o atalho do aviso leva a
            Escalacao; 'Jogar sem assistir' avanca a semana. Mosaico (semana sem jogo): o primeiro
            bloco so e a parada do Tab (nada recebe foco ao abrir: o Espaco avanca a semana; um cursor
            so, sem classe fixa), as setas andam
            por geometria, Enter e Espaco abrem a tela do bloco, a alavanca Auto/Manual do XI fica fora
            do botao que abre a tela e funciona. Os casos que o save
            de teste nao tem (mais de um jogo + cansados, semana sem jogo) vem de uma resposta de
            /api/painel ajustada no navegador (fetch); o resto e o servidor de verdade
  campo2d   a Partida 2D no jogo ao vivo: o campo so mostra o que tem minuto <= M do relogio (1x, 2x, 4x,
            pausa, intervalo e fim), a bola e o gol batem com as chances da API, a lista e o placar, a posse so no
            intervalo e no fim; cabe em 1280, 1366, 1920, 2560 e 390; a chave (menu do jogo) desliga e persiste;
            sem o pedaco lazy ou com movimento reduzido o jogo segue pela lista, sem trajetoria
            e o replay 'Ver lance a lance' (a mesma tela, em modo resultado): abre em 0 x 0,
            o intervalo entra na lista, o apito bate com o placar e com os gols, estatisticas e Fechar.
            G3b: a partida e uma TELA (sem .fundo-modal), topo e abas travados (inert; Q/E/Espaco nao agem), o campo cabe
            na janela em 1280x720, 1366x768, 1920 e 2560, e Simular > Jogo a jogo abre a tela do jogo sozinha (resultado, com o 2D)
  simular   (G1a) Simular > 1 mes: o resumo do pulo bate com o relato, cada jogo e clicavel e abre o detalhe dele (ao lado no
            PC, embaixo no 390; Enter no teclado), o ultimo ja vem aberto e 'Ver lance a lance' abre a tela do jogo certo
  pe        em 390x844, nas 16 telas, o ultimo conteudo termina acima da barra
            fixa do pe; os botoes da barra de acoes do Elenco e do Mercado
            ficam visiveis

    python ferramentas/interacao_casca.py
    python ferramentas/interacao_casca.py --secoes pe,teclado --salvar pasta

Seletores da casca da fase 1 do redesign FIFA 17 (.aba-topo, header.topo,
.topo-acoes, .fundo-modal): na casca antiga (menu lateral) as verificacoes de
teclado falham de proposito. Roda no job Web do CI (google-chrome do ubuntu-latest), depois da fumaca. Sai com 1 se
alguma verificacao falhar. Portas: BRASFUT_PORTA (jogo) e
BRASFUT_PORTA_CDP (navegador); sem elas, uma livre de cada vez. So stdlib.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import capturas  # noqa: E402  (copia isolada, abrir_carreira, _edge)
import cdp_min  # noqa: E402

PORTA_JOGO = int(os.environ.get("BRASFUT_PORTA") or capturas.porta_livre())
PORTA_CDP = int(os.environ.get("BRASFUT_PORTA_CDP") or capturas.porta_livre())
SECOES = ["pe", "mesa1280", "mesa390", "lista", "lista390", "aposentadoria", "central390", "hub2col", "mosaico", "central", "campo2d", "tela", "simular", "teclado"]  # a central e o teclado avancam semanas: por ultimo
TELAS = ["painel", "calendario", "noticias", "elenco", "escalacao", "treino", "base", "mercado", "tabela",
         "copas", "estatisticas", "financas", "estadio", "infra", "clube", "carreira"]
RESULTADOS = []
SALVAR = None

DESENHOU = ("!!document.querySelector('header.topo') && !!document.querySelector('.conteudo') && "
            "document.readyState=='complete' && !/abrindo o jogo/.test(document.body.innerText) && "
            "document.body.innerText.length > 300")


def reg(nome, ok, detalhe=""):
    RESULTADOS.append((nome, ok, detalhe))
    print("%-5s %s%s" % ("ok" if ok else "FALHA", nome, (" - " + detalhe) if detalhe else ""), flush=True)


def foto(cdp, nome):
    if not SALVAR:
        return
    os.makedirs(SALVAR, exist_ok=True)
    with open(os.path.join(SALVAR, nome + ".png"), "wb") as f:
        f.write(cdp.foto())


def quando(url):
    """'Temporada 2026 . semana N de 38': muda quando a semana avanca."""
    return json.loads(urllib.request.urlopen(url + "api/painel", timeout=30).read())["painel"]["cabecalho"]["quando"]


def abrir_tela(cdp, url, tela, tentativas=2):
    """Abre a tela e espera ela desenhar (ate 30 s). Se nao desenhou, recarrega do zero e
    espera de novo: numa maquina com pouca memoria o Edge as vezes deixa a pagina meio
    carregada, e isso reprovava o roteiro por 'a tela abriu' sem a tela ter defeito."""
    for tentativa in range(1, tentativas + 1):
        cdp.call("Page.navigate", url="about:blank")
        cdp.call("Page.navigate", url=url + "#" + tela)
        if cdp.esperar(DESENHOU, 30):
            return True
        if tentativa < tentativas:
            print("  (a tela %s nao desenhou em 30 s: recarregando)" % tela, flush=True)
    return False


def hash_atual(cdp):
    return cdp.ev("location.hash.slice(1)")


def esperar_lista(cdp, seletor, minimo=3):
    return cdp.esperar("document.querySelectorAll('%s').length > %d" % (seletor, minimo), 25)


# ------------------------------------------------------------------- teclado

def marcar_linhas(cdp, quantas, tentativas=3):
    """Marca as primeiras `quantas` linhas da lista pela caixa e CONFERE que a marca ficou
    (.grade-linha.marcada). O clique logo depois de a lista aparecer podia cair antes de a
    tela assentar (a tela que volta do servidor zera as marcas): sem a conferencia o
    roteiro seguia com o botao de acao ainda desabilitado e reprovava de vez em quando."""
    for _ in range(tentativas):
        cdp.ev("""(()=>{[...document.querySelectorAll('.conteudo .grade-linha:not(.cab)')].slice(0,%d)
           .forEach(l=>{if(l.classList.contains('marcada')) return; const cx=l.querySelector('.marca-caixa'); (cx||l).click()})})()""" % quantas)
        if cdp.esperar("document.querySelectorAll('.conteudo .grade-linha.marcada').length>=%d" % quantas, 2.5):
            time.sleep(0.4)  # a barra de acoes habilita os botoes no render seguinte
            return True
        time.sleep(0.8)
    return False

def teclado_abas(cdp, url):
    reg("painel abre com a casca", bool(abrir_tela(cdp, url, "painel")))
    atuais = cdp.ev("[...document.querySelectorAll('[aria-current]')].map(e=>e.textContent.trim())")
    reg("aria-current na aba e na tela abertas", atuais == ["Central", "Painel"], str(atuais))

    cdp.ev("document.body.focus()")
    cdp.letra("e")
    cdp.esperar("location.hash=='#elenco'", 10)
    reg("E vai para a aba Elenco", hash_atual(cdp) == "elenco", hash_atual(cdp))
    cdp.letra("q")
    cdp.esperar("location.hash=='#painel'", 10)
    reg("Q volta para a Central, na tela em que estava", hash_atual(cdp) == "painel", hash_atual(cdp))
    cdp.letra("q")
    cdp.esperar("location.hash=='#carreira'", 10)
    reg("Q na primeira aba da a volta e vai a Carreira", hash_atual(cdp) == "carreira", hash_atual(cdp))
    cdp.letra("e")
    cdp.esperar("location.hash=='#painel'", 10)
    reg("E na ultima aba da a volta e vai a Central", hash_atual(cdp) == "painel", hash_atual(cdp))

    h0, s0 = hash_atual(cdp), quando(url)
    cdp.letra("e", mods=2)
    cdp.letra("q", mods=1)
    cdp.letra("e", mods=4)
    cdp.espaco(mods=2)
    cdp.espaco(mods=1)
    reg("Ctrl, Alt e Meta com Q/E/Espaco ignorados", hash_atual(cdp) == h0 and quando(url) == s0,
        "hash=%s %s" % (hash_atual(cdp), quando(url)))



def teclado_campos(cdp, url):
    # campo de texto, select e dialogo
    abrir_tela(cdp, url, "mercado")
    campo = "'.conteudo input[type=text], .conteudo input:not([type]), .conteudo input[type=search]'"
    cdp.esperar("!!document.querySelector(%s)" % campo, 15)
    achou = cdp.ev("(()=>{const i=document.querySelector(%s); if(!i) return false; i.focus(); return true})()" % campo)
    reg("Mercado tem campo de texto para o teste", bool(achou))
    if achou:
        h0, s0 = hash_atual(cdp), quando(url)
        cdp.letra("q")
        cdp.letra("e")
        cdp.espaco()
        reg("Q/E/Espaco ignorados com o foco num campo de texto", hash_atual(cdp) == h0 and quando(url) == s0,
            "hash=%s %s" % (hash_atual(cdp), quando(url)))
    cdp.ev("document.activeElement && document.activeElement.blur()")
    if cdp.ev("(()=>{const i=document.querySelector('.conteudo select'); if(!i) return false; i.focus(); return true})()"):
        h0, s0 = hash_atual(cdp), quando(url)
        cdp.letra("e")
        cdp.espaco()
        reg("Q/E/Espaco ignorados com o foco num select", hash_atual(cdp) == h0 and quando(url) == s0)
    cdp.ev("document.activeElement && document.activeElement.blur()")

    # dialogo (a ficha do jogador, aberta pelo Enter na linha do Elenco)
    abrir_tela(cdp, url, "elenco")
    esperar_lista(cdp, ".grade-linha.abrivel")
    cdp.ev("document.querySelector('.grade-linha.abrivel').focus()")
    cdp.tecla("Enter", "Enter", 13)
    aberta = cdp.esperar("!!document.querySelector('.fundo-modal')", 15)
    reg("Enter na linha do Elenco abre a ficha (dialogo)", bool(aberta))
    if aberta:
        h0, s0 = hash_atual(cdp), quando(url)
        # o foco fica onde o dialogo o pos: e dentro dele que o Esc e tratado
        cdp.letra("e")
        cdp.letra("q")
        cdp.espaco()
        reg("Q/E/Espaco ignorados com dialogo aberto", hash_atual(cdp) == h0 and quando(url) == s0,
            "hash=%s %s" % (hash_atual(cdp), quando(url)))
        cdp.tecla("Escape", "Escape", 27)
        reg("Esc fecha o dialogo", bool(cdp.esperar("!document.querySelector('.fundo-modal')", 8)))



def teclado_espaco(cdp, url):
    # foco visivel por teclado e o que o Espaco faz em cada foco
    abrir_tela(cdp, url, "elenco")
    esperar_lista(cdp, ".grade-linha.abrivel")
    cdp.ev("document.body.focus()")
    cdp.tecla("Tab", "Tab", 9)
    foco = cdp.ev("(()=>{const e=document.activeElement; const cs=getComputedStyle(e); "
                  "return {vis:e.matches(':focus-visible'), borda:cs.outlineStyle+' '+cs.outlineWidth}})()")
    reg("Tab leva o foco a um controle com contorno visivel", bool(foco and foco["vis"] and "none" not in foco["borda"]),
        str(foco))

    # Espaco com o foco num controle: ativa o controle, nao avanca a semana
    cdp.ev("document.querySelector('.aba-topo:not(.ativa):not(:disabled)').focus()")
    foto(cdp, "foco-aba")
    s0, h0 = quando(url), hash_atual(cdp)
    cdp.espaco()
    time.sleep(1.5)
    reg("Espaco com o foco numa aba do topo NAO avanca a semana", quando(url) == s0,
        "antes=%s depois=%s" % (s0, quando(url)))
    reg("Espaco com o foco numa aba do topo ATIVA a aba (a tela muda)", hash_atual(cdp) != h0,
        "%s -> %s" % (h0, hash_atual(cdp)))
    abrir_tela(cdp, url, "elenco")
    cdp.ev("document.querySelector('.subaba-topo:not(.ativa)').focus()")
    s0, h0 = quando(url), hash_atual(cdp)
    cdp.espaco()
    time.sleep(1.5)
    reg("Espaco com o foco numa sub-aba NAO avanca a semana e ativa a sub-aba",
        quando(url) == s0 and hash_atual(cdp) != h0,
        "semana %s -> %s; tela %s -> %s" % (s0, quando(url), h0, hash_atual(cdp)))
    abrir_tela(cdp, url, "elenco")
    esperar_lista(cdp, ".grade-linha.abrivel")
    cdp.ev("document.querySelector('.grade-linha.abrivel').focus()")
    s0 = quando(url)
    cdp.espaco()
    time.sleep(1.5)
    reg("Espaco com o foco numa linha da grade NAO avanca a semana", quando(url) == s0,
        "antes=%s depois=%s" % (s0, quando(url)))

    # momento-chave aberto (palco de .mom-palco, tabindex=-1 e com o foco): o Espaco nao avanca por baixo dele
    cdp.ev("""(()=>{const d=document.createElement('div'); d.id='teste-palco'; d.className='mom-palco';
       d.tabIndex=-1; document.body.appendChild(d); d.focus()})()""")
    s0 = quando(url)
    cdp.espaco()
    time.sleep(1.5)
    reg("Espaco com o foco no palco de um momento-chave NAO avanca a semana", quando(url) == s0,
        "antes=%s depois=%s" % (s0, quando(url)))
    cdp.ev("document.getElementById('teste-palco')?.remove()")


def teclado_clique(cdp, url):
    # clicar numa aba com o mouse e apertar Espaco em seguida avanca a semana
    abrir_tela(cdp, url, "painel")
    alvo = cdp.ev("""(()=>{const e=document.querySelector('.aba-topo:not(.ativa):not(:disabled)');
        const r=e.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]})()""")
    h0 = hash_atual(cdp)
    cdp.clique(*alvo)
    cdp.esperar("location.hash.slice(1) != %s" % json.dumps(h0), 10)
    cdp.esperar(DESENHOU, 15)
    time.sleep(0.8)
    reg("clique de mouse na aba troca de tela", hash_atual(cdp) != h0, "%s -> %s" % (h0, hash_atual(cdp)))
    fechar_dialogos(cdp)
    s0 = quando(url)
    cdp.espaco()
    avancou = False
    for _ in range(30):
        time.sleep(0.5)
        if quando(url) != s0:
            avancou = True
            break
    reg("Espaco logo apos clicar numa aba (mouse) avanca a semana", avancou,
        "antes=%s depois=%s" % (s0, quando(url)))

    # e no corpo da pagina ele avanca
    fechar_dialogos(cdp)
    abrir_tela(cdp, url, "painel")
    cdp.ev("document.activeElement && document.activeElement.blur(); document.body.focus()")
    s0 = quando(url)
    cdp.espaco()
    avancou = False
    for _ in range(30):
        time.sleep(0.5)
        if quando(url) != s0:
            avancou = True
            break
    reg("Espaco no corpo da pagina avanca a semana", avancou, "antes=%s depois=%s" % (s0, quando(url)))


def listas_com_painel(cdp, url):
    """Elenco e Mercado em PC largo (1440 px): as setas andam de linha em linha, a linha em
    foco alimenta a carta do painel ao lado, Enter abre a ficha e Espaco escolhe a linha sem
    avancar a semana."""
    LINHAS = "[role=row][tabindex]"
    for tela, rotulo in (("elenco", "Elenco"), ("mercado", "Mercado")):
        abrir_tela(cdp, url, tela)
        reg("%s: lista e painel do jogador desenham em 1440 px" % rotulo,
            bool(esperar_lista(cdp, LINHAS, 3)) and bool(cdp.esperar("!!document.querySelector('.painel-jogador .carta-fut')", 20)))
        cdp.ev("document.querySelectorAll('%s')[0].focus()" % LINHAS)
        cdp.tecla("ArrowDown", "ArrowDown", 40)
        cdp.tecla("ArrowDown", "ArrowDown", 40)
        info = cdp.ev("""(()=>{const l=[...document.querySelectorAll('%s')];
            const i=l.findIndex(e=>e.getAttribute('aria-selected')=='true');
            return {i:i, foco:l.indexOf(document.activeElement)}})()""" % LINHAS)
        reg("%s: duas setas para baixo levam o foco e a escolha a terceira linha" % rotulo,
            info["i"] == 2 and info["foco"] == 2, str(info))
        nome = cdp.ev("document.querySelectorAll('%s')[2].querySelector('[class^=tag-]').textContent.trim()" % LINHAS)
        cdp.esperar("document.querySelector('.painel-jogador .carta-nome') && "
                    "document.querySelector('.painel-jogador .carta-nome').textContent.trim().toLowerCase()==%s" % json.dumps(nome.lower()), 15)
        carta = cdp.ev("(document.querySelector('.painel-jogador .carta-nome')||{}).textContent")
        reg("%s: a carta do painel e a do jogador da linha em foco" % rotulo, (carta or "").strip().lower() == nome.lower(),
            "linha=%s carta=%s" % (nome, carta))
        cdp.tecla("ArrowUp", "ArrowUp", 38)
        reg("%s: seta para cima volta uma linha" % rotulo,
            cdp.ev("[...document.querySelectorAll('%s')].findIndex(e=>e.getAttribute('aria-selected')=='true')" % LINHAS) == 1)
        s0 = quando(url)
        cdp.espaco()
        time.sleep(1.0)
        reg("%s: Espaco na linha escolhe a linha e NAO avanca a semana" % rotulo, quando(url) == s0, quando(url))
        cdp.tecla("Enter", "Enter", 13, texto="\r")
        abriu = cdp.esperar("!!document.querySelector('.fundo-modal')", 10)
        reg("%s: Enter abre a ficha (dialogo)" % rotulo, bool(abriu))
        fechar_dialogos(cdp)

    # achado A do QA: marcar no Elenco, trocar de setor e a marcacao some (nada age no escondido)
    abrir_tela(cdp, url, "elenco")
    esperar_lista(cdp, LINHAS, 3)
    cdp.ev("document.querySelectorAll('.grade-linha:not(.cab) .marca-caixa')[0].click()")
    resumo = lambda: cdp.ev("document.querySelector('.barra-acoes .resumo').textContent")
    reg("Elenco: marcar o primeiro jogador conta 1 marcado", "1 marcado" in (resumo() or ""), resumo())
    cdp.ev("[...document.querySelectorAll('.chip-filtro')].find(b=>/^Ataque/.test(b.textContent)).click()")
    cdp.esperar("document.querySelector('.barra-acoes .resumo').textContent.startsWith('nenhum')", 10)
    reg("Elenco: trocar de setor tira da marcacao quem saiu da lista (Renovar/Vender nao agem no escondido)",
        (resumo() or "").startswith("nenhum"), resumo())
    reg("Elenco: com o filtro e sem marcado, Rescindir fica desligado",
        bool(cdp.ev("[...document.querySelectorAll('.barra-acoes button')].find(b=>/Rescindir/.test(b.textContent)).disabled")))

    # achado B do QA: o alvo do Mercado que o filtro tirou da lista deixa de ser o alvo
    abrir_tela(cdp, url, "mercado")
    esperar_lista(cdp, LINHAS, 3)
    cdp.esperar("!!document.querySelector('.painel-jogador .carta-fut')", 20)
    cdp.ev("document.querySelectorAll('%s')[0].click()" % LINHAS)
    nome0 = cdp.ev("document.querySelectorAll('%s')[0].querySelector('[class^=tag-]').textContent.trim()" % LINHAS)
    nome3 = cdp.ev("document.querySelectorAll('%s')[3].querySelector('[class^=tag-]').textContent.trim()" % LINHAS)
    escolhido = cdp.esperar("!!document.querySelector('%s[aria-selected=true]')" % LINHAS, 10)
    reg("Mercado: o primeiro jogador fica escolhido", bool(escolhido), "%s | foco=%s" % (nome0, cdp.ev("document.activeElement && document.activeElement.className")))
    cdp.ev("""(()=>{const i=document.querySelector('.busca-lista input'); const set=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;
        set.call(i, %s); i.dispatchEvent(new Event('input',{bubbles:true}))})()""" % json.dumps(nome3))
    cdp.esperar("document.querySelectorAll('%s').length < 4" % LINHAS, 10)
    info = cdp.ev("""({sel: !!document.querySelector('%s[aria-selected=true]'),
        negociar: [...document.querySelectorAll('.barra-presa button')].filter(b=>/Negociar/.test(b.textContent)).map(b=>b.disabled)})""" % LINHAS)
    reg("Mercado: o filtro tira o alvo da lista e a escolha volta a nenhuma (Negociar desligado)",
        not info["sel"] and all(info["negociar"]) and bool(info["negociar"]), str(info))


def listas_no_celular(cdp, url):
    """Elenco e Mercado em 390 px: sem rolagem horizontal na pagina e sem painel ao lado."""
    for tela, rotulo in (("elenco", "Elenco"), ("mercado", "Mercado")):
        abrir_tela(cdp, url, tela)
        esperar_lista(cdp, "[role=row]", 3)
        info = cdp.ev("({w:document.documentElement.scrollWidth, v:window.innerWidth, painel:!!document.querySelector('.painel-jogador')})")
        reg("%s no celular: sem rolagem horizontal na pagina e sem painel do jogador" % rotulo,
            info["w"] <= info["v"] and not info["painel"], str(info))
        # C3: nada marcado, a barra presa so mostra o que vale (fica baixa), os chips de filtro cabem numa
        # fileira que rola e a primeira linha da lista nao fica atras da barra
        c3 = cdp.ev("""(()=>{const b=document.querySelector('.barra-presa'); const r=b.getBoundingClientRect();
            const chips=[...document.querySelectorAll('.chips-filtro')].map(c=>Math.round(c.getBoundingClientRect().height));
            const apagados=[...b.querySelectorAll('button:disabled')].every(x=>getComputedStyle(x).display==='none');
            const l=document.querySelector('.grade-linha:not(.cab)').getBoundingClientRect();
            const el=document.elementFromPoint(l.left+l.width/2, l.top+l.height/2);
            return {barraH:Math.round(r.height), apagados, chips, linhaLivre:l.bottom<=r.top || !!el.closest('.grade-linha')}})()""")
        reg("%s no celular: barra presa baixa (so os botoes que valem), chips numa fileira e a 1a linha livre" % rotulo,
            bool(c3) and c3["barraH"] <= 130 and c3["apagados"] and all(h <= 48 for h in c3["chips"]) and c3["linhaLivre"], str(c3))
        foto(cdp, "c3-%s-390" % tela)
    # Escalacao com alguem marcado: a barra da troca fica compacta (uma linha) e colada na barra do pe,
    # e o campo inteiro cabe acima dela
    abrir_tela(cdp, url, "escalacao")
    cdp.esperar("!!document.querySelector('.esc-campo .esc-ficha')", 20)
    time.sleep(0.5)
    cdp.ev("document.querySelector('.esc-campo .esc-ficha').click()")
    time.sleep(0.4)
    # so um titular marcado: 'Ver ficha' e a unica entrada para a ficha dele no toque (duplo clique nao e confiavel)
    um = cdp.ev("""(()=>{const b=document.querySelector('.barra-fixa'); const f=[...b.querySelectorAll('button')].find(x=>x.textContent.trim()=='Ver ficha');
        const l=[...b.querySelectorAll('button')].find(x=>x.textContent.trim()=='Limpar');
        return {h:Math.round(b.getBoundingClientRect().height), ver:!!f && f.getBoundingClientRect().width>0, limpar:!!l && l.getBoundingClientRect().width>0,
                doc:document.documentElement.scrollWidth, v:innerWidth}})()""")
    reg("Escalacao no celular com 1 titular marcado: 'Ver ficha' segue visivel e a barra fica compacta",
        bool(um) and um["ver"] and not um["limpar"] and um["h"] <= 60 and um["doc"] <= um["v"], str(um))
    cdp.ev("document.querySelector('.esc-res-marca').click()")
    time.sleep(0.4)
    cdp.ev("document.querySelector('.esc-campo').scrollIntoView({block: 'start'})")
    time.sleep(0.5)
    troca = cdp.ev("""(()=>{const b=document.querySelector('.barra-fixa'); const r=b.getBoundingClientRect();
        const c=document.querySelector('.esc-campo').getBoundingClientRect(); const pe=document.querySelector('.topo-acoes').getBoundingClientRect();
        const t=document.querySelector('.tela').getBoundingClientRect();
        return {h:Math.round(r.height), pos:getComputedStyle(b).position, folga:Math.round(pe.top-r.bottom),
                campoH:Math.round(c.height), visivel:Math.round(Math.min(c.bottom,r.top)-Math.max(c.top,t.top)),
                resumo:b.querySelector('.resumo').textContent, trocar:b.querySelector('.bt-acao').getBoundingClientRect().width>0,
                doc:document.documentElement.scrollWidth, v:innerWidth}})()""")
    reg("Escalacao no celular com jogador marcado: barra da troca compacta e colada na barra do pe, sem esconder o campo",
        bool(troca) and troca["h"] <= 60 and troca["pos"] == "sticky" and abs(troca["folga"]) <= 2
        and troca["visivel"] >= troca["campoH"] - 4 and troca["resumo"].startswith("sai ") and troca["trocar"]
        and troca["doc"] <= troca["v"], str(troca))
    foto(cdp, "escalacao-390-marcado")
    # a ficha do jogador (modal de tela cheia): o topo nao pode passar da caixa e fazer o modal rolar de lado
    abrir_tela(cdp, url, "elenco")
    esperar_lista(cdp, "[role=row]", 3)
    cdp.ev("document.querySelector('.grade-linha.abrivel').focus()")
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    cdp.esperar("!!document.querySelector('.modal-ficha')", 15)
    time.sleep(0.8)
    ficha = cdp.ev("""(()=>{const m=document.querySelector('.modal-ficha'); const t=m.querySelector('.ficha-topo').getBoundingClientRect();
        return {sw:m.scrollWidth, cw:m.clientWidth, topoL:Math.round(t.left), topoW:Math.round(t.width), doc:document.documentElement.scrollWidth, v:innerWidth}})()""")
    reg("Ficha do jogador no celular: o modal nao rola na horizontal e o topo cabe na caixa",
        bool(ficha) and ficha["sw"] <= ficha["cw"] and ficha["topoL"] >= 0 and ficha["doc"] <= ficha["v"], str(ficha))
    foto(cdp, "ficha-390")
    cdp.tecla("Escape", "Escape", 27)
def mosaico_de_competicoes(cdp, url):
    BLOCOS = ".mosaico [data-tile]"
    centro = "(()=>{const r=document.activeElement.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]})()"
    reg("Competicoes abre no mosaico de blocos", bool(abrir_tela(cdp, url, "copas")) and bool(esperar_lista(cdp, BLOCOS, 3)))
    # B3: o bloco do meu torneio de pontos corridos traz a tabela ao meu redor (minha linha destacada)
    mini = cdp.ev("({linhas: document.querySelectorAll('.mosaico .hub-bloco .trow').length, minha: document.querySelectorAll('.mosaico .hub-bloco .trow.eu').length})")
    reg("mosaico: o bloco do torneio traz a mini-tabela (ate 5 linhas) com a minha linha destacada",
        bool(mini) and mini["minha"] >= 1 and mini["linhas"] >= 3, str(mini))
    # nada ganha foco sozinho: o primeiro bloco e so a parada de Tab
    info = cdp.ev("""({ativo: !!document.activeElement.closest('.mosaico'),
        tabs: [...document.querySelectorAll('%s')].map(b=>b.tabIndex)})""" % BLOCOS)
    reg("mosaico: nenhum bloco nasce focado; so o primeiro e parada de Tab (tabIndex 0, os outros -1)",
        not info["ativo"] and info["tabs"][0] == 0 and all(t == -1 for t in info["tabs"][1:]), str(info["tabs"]))
    # entrar na aba e apertar Espaco avanca a semana (nada abre por baixo)
    s0 = quando(url)
    cdp.espaco()
    avancou = False
    for _ in range(30):
        time.sleep(0.5)
        if quando(url) != s0:
            avancou = True
            break
    reg("mosaico: Espaco logo ao entrar na aba avanca a semana", avancou, "antes=%s depois=%s" % (s0, quando(url)))
    fechar_dialogos(cdp)
    abrir_tela(cdp, url, "copas")
    esperar_lista(cdp, BLOCOS, 3)
    # o ultimo controle antes da tela e a ultima sub-aba: o proximo Tab tem que cair no 1o bloco
    cdp.ev("[...document.querySelectorAll('.subaba-topo')].pop().focus()")
    cdp.tecla("Tab", "Tab", 9)
    chegou = cdp.ev("document.activeElement === document.querySelectorAll('%s')[0]" % BLOCOS)
    reg("mosaico: Tab chega ao primeiro bloco", bool(chegou),
        str(cdp.ev("(()=>{const a=document.activeElement; return a ? a.tagName+'.'+a.className+' | '+(a.textContent||'').slice(0,40) : null})()")))
    # setas em 2D, pela posicao
    x0, y0 = cdp.ev(centro)
    cdp.ev("window.__bloco0 = document.activeElement; 0")   # a tela rola ao focar: a volta se confere pelo bloco, nao pela coordenada
    cdp.tecla("ArrowRight", "ArrowRight", 39)
    x1, y1 = cdp.ev(centro)
    reg("mosaico: seta para a direita vai para um bloco mais a direita", x1 > x0 + 4, "%s -> %s" % (x0, x1))
    cdp.tecla("ArrowLeft", "ArrowLeft", 37)
    reg("mosaico: seta para a esquerda volta ao bloco de antes", bool(cdp.ev("document.activeElement === window.__bloco0")))
    cdp.tecla("ArrowDown", "ArrowDown", 40)
    abaixo = cdp.ev("document.activeElement.getBoundingClientRect().top > window.__bloco0.getBoundingClientRect().top + 4")
    reg("mosaico: seta para baixo vai para o bloco de baixo (nao o proximo da ordem)", bool(abaixo))
    cdp.tecla("ArrowUp", "ArrowUp", 38)
    reg("mosaico: seta para cima volta", bool(cdp.ev("document.activeElement === window.__bloco0")))
    # Espaco num bloco focado abre o torneio, sem avancar a semana
    s1 = quando(url)
    cdp.espaco()
    abriu = cdp.esperar("!document.querySelector('.mosaico')", 15)
    reg("mosaico: Espaco num bloco focado abre o torneio e NAO avanca a semana", bool(abriu) and quando(url) == s1, quando(url))
    # voltar pelo botao Mosaico devolve o foco ao bloco que estava aberto
    cdp.ev("[...document.querySelectorAll('button')].find(b=>/Mosaico/.test(b.textContent)).click()")
    cdp.esperar("!!document.querySelector('.mosaico')", 15)
    volta = cdp.esperar("document.activeElement && document.activeElement.matches('.mosaico [data-tile]') && document.activeElement.tabIndex === 0", 10)
    reg("mosaico: '<- Mosaico' devolve o foco ao bloco que estava aberto", bool(volta),
        str(cdp.ev("document.activeElement && document.activeElement.dataset && document.activeElement.dataset.id")))
    # Enter abre o detalhe de um torneio meu
    abrir_tela(cdp, url, "copas")
    esperar_lista(cdp, BLOCOS, 3)
    cdp.ev("document.querySelectorAll('%s')[0].focus()" % BLOCOS)
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    saiu = cdp.esperar("!document.querySelector('.mosaico') && !!document.querySelector('.comp-pele')", 20)
    reg("mosaico: Enter num bloco abre o detalhe do torneio", bool(saiu))
    # a tela de Classificacao pelo bloco vizinho
    abrir_tela(cdp, url, "copas")
    esperar_lista(cdp, BLOCOS, 3)
    cdp.ev("""[...document.querySelectorAll('%s')].find(b=>/Classifica/.test(b.textContent)).focus()""" % BLOCOS)
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    cdp.esperar("location.hash=='#tabela'", 20)
    reg("mosaico: o bloco Classificacao leva a tela de Classificacao", hash_atual(cdp) == "tabela", hash_atual(cdp))


def aposentados_na_tela(cdp, url):
    """Aposentadoria visivel: a aba Aposentadorias de Noticias (anunciados e lista da ultima
    virada) e o bloco "Aposentados" da busca por nome do Mercado. O save isolado nao tem
    aposentados, entao o navegador troca as respostas de /api/noticias e /api/aposentados por um
    registro de exemplo (o motor e a rota tem teste de unidade em test_aposentadoria.py)."""
    exemplo = {"nome": "Neymar Jr", "pos": "ATA", "idade": 36, "clube": "Santos", "temporada": 2027,
               "ovr": 78, "pico": 84, "jogos": 214, "gols": 98, "premios": ["Melhor jogador 2027"],
               "meu": False, "texto": ""}
    anunciado = {"id": 1, "nome": "Veterano Anunciado", "pos": "MEI", "idade": 38, "ovr": 70,
                 "clube": "Flamengo", "meu": True}
    cdp.call("Page.addScriptToEvaluateOnNewDocument", source="""(()=>{
      const EX = %s, AN = %s;
      const f = window.fetch;
      const json = (j, r) => new Response(JSON.stringify(j), {status: 200, headers: {'Content-Type': 'application/json'}});
      window.fetch = async function (u) {
        if (String(u).includes('/api/aposentados')) return json({aposentados: [EX]});
        const r = await f.apply(this, arguments);
        try {
          if (String(u).includes('/api/noticias')) {
            const j = await r.clone().json();
            j.tela.aposentadoria = {anunciados: [AN], temporada: 2027, aposentados: [EX]};
            return json(j);
          }
        } catch (e) {}
        return r;
      };
    })()""" % (json.dumps(exemplo), json.dumps(anunciado)))
    abrir_tela(cdp, url, "noticias")
    reg("Noticias: aba Aposentadorias existe", bool(cdp.esperar(
        "[...document.querySelectorAll('[role=tab]')].some(b=>b.textContent.trim()=='Aposentadorias')", 20)))
    cdp.ev("[...document.querySelectorAll('[role=tab]')].find(b=>b.textContent.trim()=='Aposentadorias').click()")
    reg("Noticias: a aba mostra os anunciados e os aposentados da temporada",
        # innerText respeita o text-transform dos titulos (MAIUSCULAS): compara sem caixa
        bool(cdp.esperar("""(()=>{const t=document.querySelector('.conteudo').innerText.toLowerCase();
            return t.includes('vão pendurar as chuteiras') && t.includes('veterano anunciado')
              && t.includes('aposentados da temporada 2027') && t.includes('neymar jr')
              && t.includes('214 jogos e 98 gols no jogo') && t.includes('auge de 84')})()""", 15)))
    abrir_tela(cdp, url, "mercado")
    reg("Mercado: sem busca, o bloco Aposentados nao aparece", bool(cdp.esperar(
        "document.querySelectorAll('.conteudo .grade-linha').length > 3", 25))
        and not cdp.ev("document.querySelector('[aria-label=\"Aposentados que batem com a busca\"]') !== null"))
    cdp.ev("""(()=>{const i=document.querySelector('.busca-lista input');
        Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(i,'neym');
        i.dispatchEvent(new Event('input',{bubbles:true}))})()""")
    reg("Mercado: buscar o nome mostra o jogador como aposentado",
        bool(cdp.esperar("""(()=>{const b=document.querySelector('[aria-label="Aposentados que batem com a busca"]');
            return !!b && b.innerText.includes('Neymar Jr') && b.innerText.includes('Santos')})()""", 15)))
    foto(cdp, "aposentadoria-mercado")


def fechar_dialogos(cdp):
    """O avanco da semana pode abrir o plantao ou o resumo: fecha antes do proximo teste."""
    for _ in range(3):
        if not cdp.ev("!!document.querySelector('.fundo-modal')"):
            return
        cdp.tecla("Escape", "Escape", 27)
        time.sleep(0.5)


def save_em_arquivo(cdp, url):
    """D6: 'Exportar save' e 'Importar save' no menu do jogo. O seletor de arquivo do navegador nao se
    dirige pelo teclado: o arquivo e posto no <input type=file> escondido (DataTransfer), como o
    usuario poria. Valido: abre a pergunta de substituir (e Cancelar nao muda nada); invalido: a tela
    recusa com o erro do servidor, sem pergunta e sem gravar."""
    abrir_tela(cdp, url, "painel")
    botao = "header.topo .menu-jogo > button"
    cdp.ev("document.querySelector('%s').focus()" % botao)
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    cdp.esperar("!!document.querySelector('[role=menu]')", 8)
    itens = cdp.ev("[...document.querySelectorAll('[role=menu] [role^=menuitem]')].map(i=>i.textContent.trim())")
    reg("menu: tem 'Exportar save' e 'Importar save' (itens do menu do jogo)",
        any(i.startswith("Exportar save") for i in itens) and any(i.startswith("Importar save") for i in itens), str(itens))
    cdp.tecla("Escape", "Escape", 27)
    s0 = quando(url)
    # o arquivo exportado pelo servidor, como o botao Exportar o baixaria
    colocar = """(async (conteudo, onde) => {
        const r = await fetch('/api/save/exportar', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: '{}'});
        const j = await r.json();
        const bin = atob(j.dados); const b = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) b[i] = bin.charCodeAt(i);
        const f = conteudo === 'valido' ? new File([b], j.arquivo) : new File(['isto nao e um save'], 'lixo.json');
        const dt = new DataTransfer(); dt.items.add(f);
        const el = document.querySelector(onde === 'ab' ? '.ab-grupo input[type=file]' : '.menu-jogo input[type=file]'); el.files = dt.files;
        el.dispatchEvent(new Event('change', {bubbles: true})); return j.arquivo})"""
    cdp.ev("%s('valido').then(a => { window.__arq = a })" % colocar)
    abriu = cdp.esperar("!!document.querySelector('.fundo-modal .modal')", 20)
    texto = cdp.ev("document.querySelector('.fundo-modal .modal')?.textContent || ''")
    reg("menu: importar um arquivo valido pergunta antes de substituir a carreira (e diz o que traz e o que perde)",
        bool(abriu) and "Substituir a carreira do slot" in texto and "sera substituido" in texto, texto[:200])
    clicar(cdp, ".fundo-modal .modal-acoes .bt-fantasma")
    cdp.esperar("!document.querySelector('.fundo-modal')", 8)
    reg("menu: Cancelar fecha a pergunta e a semana nao muda", quando(url) == s0, quando(url))
    # arquivo que nao e save do BRASFUT: recusado, sem pergunta
    cdp.ev("%s('lixo')" % colocar)
    recusou = cdp.esperar("!!document.querySelector('.recado-app.erro') && document.querySelector('.recado-app.erro').textContent.includes('nao e um save')", 15)
    reg("menu: arquivo que nao e save do BRASFUT e recusado com a mensagem do servidor, sem pergunta",
        bool(recusou) and not cdp.ev("!!document.querySelector('.fundo-modal')"),
        cdp.ev("document.querySelector('.recado-app')?.textContent || ''"))

    # na Abertura: Exportar no slot cheio e Importar para um slot livre; depois volta a carreira
    cdp.ev("""(()=>{const b=document.querySelector('header.topo .menu-jogo > button'); b.focus(); b.click()})()""")
    cdp.esperar("!!document.querySelector('[role=menu]')", 8)
    cdp.ev("""[...document.querySelectorAll('[role=menu] [role^=menuitem]')].find(i=>i.textContent.trim().startsWith('Menu principal')).click()""")
    cdp.esperar("!!document.querySelector('.ab-janela')", 15)
    cdp.ev("document.querySelector('.ab-janela .ab-bt-primario').click()")
    cdp.esperar("!!document.querySelector('.ab-slots')", 10)
    exportar = cdp.ev("[...document.querySelectorAll('.ab-slot:not(.vazio) .ab-link')].filter(b=>b.textContent.trim()==='Exportar').length")
    reg("Abertura: o slot cheio tem 'Exportar' e ha a secao de importar", exportar == 1 and bool(cdp.ev("!!document.querySelector('.ab-grupo input[type=file]')")), "exportar=%s" % exportar)
    time.sleep(1.0)
    foto(cdp, "abertura-slots-1280")
    # no celular a secao de importar e os botoes cabem na largura
    cdp.viewport(390, 844, True)
    time.sleep(0.6)
    foto(cdp, "abertura-slots-390")
    estouro = cdp.ev("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - innerWidth")
    reg("Abertura em 390 px: Exportar e Importar sem rolagem horizontal", estouro <= 0, str(estouro))
    cdp.viewport(1280, 720, False)
    time.sleep(0.4)
    cdp.ev("%s('valido', 'ab')" % colocar)
    pergunta = cdp.esperar("!!document.querySelector('.ab-grupo [role=alert]')", 20)
    txt = cdp.ev("document.querySelector('.ab-grupo [role=alert]')?.textContent || ''")
    reg("Abertura: importar para o slot livre pergunta, sem apagar nada (Importar para o slot 2?)",
        bool(pergunta) and "Importar para o slot 2?" in txt, txt[:160])
    cdp.ev("""[...document.querySelectorAll('.ab-grupo [role=alert] button')].find(b=>b.textContent.trim()==='Importar').click()""")
    cheios = cdp.esperar("document.querySelectorAll('.ab-slot:not(.vazio)').length === 2", 20)
    reg("Abertura: confirmado, o save aparece no slot 2 (dois slots cheios)", bool(cheios),
        str(cdp.ev("document.querySelectorAll('.ab-slot:not(.vazio)').length")))
    # limpa o slot 2 e reabre a carreira do slot 1 para as proximas secoes
    cdp.ev("fetch('/api/slot/apagar', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: '{\"slot\": 2}'})")
    cdp.ev("""[...document.querySelectorAll('.ab-slot:not(.vazio) .ab-bt-primario')][0].click()""")
    cdp.esperar("!!document.querySelector('header.topo')", 20)


def menu_de_tres_pontos(cdp, url):
    abrir_tela(cdp, url, "painel")
    botao = "header.topo .menu-jogo > button"
    cdp.ev("document.querySelector('%s').focus()" % botao)
    s0 = quando(url)
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    aberto = cdp.esperar("!!document.querySelector('[role=menu]')", 8)
    reg("Enter no botao de tres pontos abre um menu (role=menu)", bool(aberto))
    if not aberto:
        return
    info = cdp.ev("""(()=>{const b=document.querySelector('%s'); const a=document.activeElement;
        return {haspopup:b.getAttribute('aria-haspopup'), expandido:b.getAttribute('aria-expanded'),
                itens:[...document.querySelectorAll('[role=menu] [role^=menuitem]')].map(i=>i.textContent.trim()),
                foco:a.getAttribute('role'), focoTexto:a.textContent.trim()}})()""" % botao)
    reg("menu: aria-haspopup=menu, aria-expanded=true, 7 itens e o foco entra no primeiro",
        info["haspopup"] == "menu" and info["expandido"] == "true" and len(info["itens"]) == 7
        and info["foco"] == "menuitem" and info["focoTexto"] == info["itens"][0],
        json.dumps(info, ensure_ascii=True))
    texto = "document.activeElement.textContent.trim()"
    cdp.tecla("ArrowDown", "ArrowDown", 40)
    segundo = cdp.ev(texto)
    cdp.tecla("End", "End", 35)
    ultimo = cdp.ev(texto)
    cdp.tecla("Home", "Home", 36)
    primeiro = cdp.ev(texto)
    reg("menu: seta para baixo, End e Home andam pelos itens",
        segundo == info["itens"][1] and ultimo == info["itens"][-1] and primeiro == info["itens"][0],
        "%s / %s / %s" % (segundo, ultimo, primeiro))
    cdp.tecla("Escape", "Escape", 27)
    fechado = not cdp.ev("!!document.querySelector('[role=menu]')")
    voltou = cdp.ev("document.activeElement === document.querySelector('%s')" % botao)
    reg("menu: Esc fecha e devolve o foco ao botao", fechado and voltou,
        "fechado=%s foco_no_botao=%s" % (fechado, voltou))

    # a chave dos momentos de destaque: menuitemcheckbox com aria-checked, o mesmo Config.momentos
    # das Configuracoes da Abertura; fica com o menu aberto e a semana nao avanca
    chave = "[role=menu] [role=menuitemcheckbox]"
    estado = "document.querySelector('%s')?.getAttribute('aria-checked')" % chave

    def momentos_no_servidor():
        return json.loads(urllib.request.urlopen(url + "api/config", timeout=30).read())["config"]["momentos"]

    def abrir_menu():
        cdp.ev("document.querySelector('%s').focus()" % botao)
        cdp.tecla("Enter", "Enter", 13, texto="\r")
        return cdp.esperar("!!document.querySelector('%s')" % chave, 8)

    ligado = bool(abrir_menu()) and cdp.ev(estado) == "true" and momentos_no_servidor() is True
    reg("menu: a chave dos momentos e um menuitemcheckbox, ligada por padrao", ligado,
        "aria-checked=%s servidor=%s" % (cdp.ev(estado), momentos_no_servidor()))
    cdp.ev("document.querySelector('%s').focus()" % chave)
    s1 = quando(url)
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    cdp.esperar("%s == 'false'" % estado, 8)
    reg("menu: Enter na chave desliga os momentos (aria-checked=false, servidor false) e o menu fica aberto",
        cdp.ev(estado) == "false" and momentos_no_servidor() is False
        and bool(cdp.ev("!!document.querySelector('[role=menu]')")),
        "aria-checked=%s servidor=%s" % (cdp.ev(estado), momentos_no_servidor()))
    foto(cdp, "menu-momentos-desligado")
    abrir_tela(cdp, url, "painel")
    abrir_menu()
    reg("menu: momentos desligados persistem ao recarregar a pagina", cdp.ev(estado) == "false",
        "aria-checked=%s" % cdp.ev(estado))
    cdp.ev("document.querySelector('%s').focus()" % chave)
    cdp.espaco()
    cdp.esperar("%s == 'true'" % estado, 8)
    reg("menu: Espaco na chave religa os momentos e NAO avanca a semana",
        cdp.ev(estado) == "true" and momentos_no_servidor() is True and quando(url) == s1,
        "aria-checked=%s servidor=%s semana %s -> %s" % (cdp.ev(estado), momentos_no_servidor(), s1, quando(url)))
    cdp.tecla("Escape", "Escape", 27)

    # Q/E fecham o menu antes de a aba mudar
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    cdp.esperar("!!document.querySelector('[role=menu]')", 8)
    h0 = hash_atual(cdp)
    cdp.letra("e")
    cdp.esperar("location.hash.slice(1) != %s" % json.dumps(h0), 10)
    time.sleep(0.5)
    reg("menu: E fecha o menu e troca de aba",
        not cdp.ev("!!document.querySelector('[role=menu]')") and hash_atual(cdp) != h0,
        "%s -> %s" % (h0, hash_atual(cdp)))

    # Espaco num item ativa o item (Ajuda abre o dialogo) e nao avanca a semana
    abrir_tela(cdp, url, "painel")
    cdp.ev("document.querySelector('%s').focus()" % botao)
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    cdp.esperar("!!document.querySelector('[role=menu]')", 8)
    cdp.tecla("ArrowDown", "ArrowDown", 40)
    cdp.espaco()
    abriu = cdp.esperar("!!document.querySelector('.fundo-modal')", 8)
    reg("menu: Espaco no item Ajuda abre a Ajuda e nao avanca a semana", bool(abriu) and quando(url) == s0,
        "dialogo=%s semana %s -> %s" % (bool(abriu), s0, quando(url)))
    cdp.tecla("Escape", "Escape", 27)


def pular_para_o_conteudo(cdp, url):
    """O link 'Pular para o conteudo' e a 1a parada de Tab, so aparece com foco, leva o foco
    ao <main> da tela (sem mexer na rota por hash) e o Espaco seguinte continua avancando a semana."""
    abrir_tela(cdp, url, "painel")
    cdp.ev("document.activeElement && document.activeElement.blur(); document.body.focus()")
    link = "a.pular"
    info0 = cdp.ev("(()=>{const r=document.querySelector('%s').getBoundingClientRect(); return {w:r.width,h:r.height}})()" % link)
    reg("pular: sem foco o link fica escondido (1 px de altura, recortado)", bool(info0 and info0["h"] <= 1), str(info0))
    cdp.tecla("Tab", "Tab", 9)
    info = cdp.ev("""(()=>{const a=document.activeElement; const r=a.getBoundingClientRect(); const cs=getComputedStyle(a);
        return {ehLink:a.matches('%s'), texto:a.textContent.trim(), vis:a.matches(':focus-visible'),
                x:r.left, y:r.top, w:r.width, h:r.height, contorno:cs.outlineStyle,
                noTopo:a.compareDocumentPosition(document.querySelector('header.topo')) & Node.DOCUMENT_POSITION_FOLLOWING}})()""" % link)
    reg("pular: o 1o Tab cai no link 'Pular para o conteudo', visivel e com contorno, antes do cabecalho",
        bool(info and info["ehLink"] and info["vis"] and info["w"] > 100 and info["h"] > 20 and info["x"] >= 0
             and info["y"] >= 0 and info["contorno"] != "none" and info["noTopo"]), json.dumps(info, ensure_ascii=True))
    foto(cdp, "pular-conteudo")
    h0, s0 = hash_atual(cdp), quando(url)
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    time.sleep(0.4)
    foco = cdp.ev("""(()=>{const a=document.activeElement; return {id:a.id, tag:a.tagName, tab:a.getAttribute('tabindex')}})()""")
    reg("pular: Enter leva o foco ao <main> do conteudo e a rota (hash) nao muda",
        bool(foco and foco["id"] == "conteudo-tela" and foco["tag"] == "MAIN" and foco["tab"] == "-1") and hash_atual(cdp) == h0,
        "%s hash %s -> %s" % (foco, h0, hash_atual(cdp)))
    cdp.espaco()
    time.sleep(1.5)
    reg("pular: Espaco com o foco no conteudo continua avancando a semana",
        quando(url) != s0, "antes=%s depois=%s" % (s0, quando(url)))
    fechar_dialogos(cdp)
    cdp.ev("document.querySelector('#conteudo-tela').focus()")
    cdp.tecla("Tab", "Tab", 9)
    dentro = cdp.ev("!!document.activeElement.closest('#conteudo-tela')")
    reg("pular: o Tab seguinte entra na tela (nao volta ao cabecalho)", bool(dentro),
        cdp.ev("document.activeElement.tagName + '.' + document.activeElement.className"))


# ------------------------------------------------------------ mesa e renovar
def checar_dialogo(cdp, nome, tag):
    cdp.esperar("!!document.querySelector('.fundo-modal .modal')", 15)
    time.sleep(0.8)
    info = cdp.ev("""(()=>{
      const vw=innerWidth, vh=innerHeight;
      const m=document.querySelector('.fundo-modal .modal'); if(!m) return null;
      const r=m.getBoundingClientRect();
      const bs=[...m.querySelectorAll('button')].filter(b=>b.getBoundingClientRect().height>0);
      const ult=bs.length?bs[bs.length-1]:null; const ur=ult?ult.getBoundingClientRect():null;
      let no=null;
      if(ur){const el=document.elementFromPoint(ur.left+ur.width/2, Math.min(ur.top+ur.height/2, vh-1));
             no=el?(m.contains(el)?'modal':(el.closest('.topo-acoes')?'barra do pe':'outro')):null}
      return {vw, vh, modal:[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)],
              ultimoBotao:ult?ult.textContent.trim().slice(0,30):null, noPontoDoBotao:no}})()""")
    foto(cdp, "%s-%s" % (nome, tag))
    if not info:
        reg("%s %s: o dialogo abriu" % (nome, tag), False)
        return
    cabe = info["modal"][3] <= info["vh"] + 1 and info["modal"][2] <= info["vw"] + 1 and info["modal"][0] >= -1
    reg("%s %s: cabe na tela e o ultimo botao e clicavel (nada atras da barra do pe)" % (nome, tag),
        cabe and info["noPontoDoBotao"] == "modal", json.dumps(info))


def fechar_pelo_botao(cdp):
    cdp.ev("""(()=>{const b=[...document.querySelectorAll('.fundo-modal button')]
       .find(b=>/^(Fechar|Cancelar|Sair|Desistir)/.test(b.textContent.trim())); if(b) b.click()})()""")


def mesa_e_renovar(cdp, url, tag):
    abrir_tela(cdp, url, "mercado")
    esperar_lista(cdp, ".conteudo .grade-linha")
    marcar_linhas(cdp, 1)
    clicou = cdp.ev("""(()=>{const b=[...document.querySelectorAll('.conteudo button')]
       .find(b=>/Negociar (compra|contrato)/.test(b.textContent)&&!b.disabled);
       if(!b) return false; b.scrollIntoView({block:'center'}); b.click(); return true})()""")
    if clicou:
        checar_dialogo(cdp, "mesa de negociacao", tag)
        fechar_pelo_botao(cdp)
        time.sleep(0.8)
    else:
        reg("mesa de negociacao %s: botao Negociar habilitado" % tag, False)

    abrir_tela(cdp, url, "elenco")
    esperar_lista(cdp, ".conteudo .grade-linha")
    marcar_linhas(cdp, 2)
    clicou = cdp.ev("""(()=>{const b=[...document.querySelectorAll('.conteudo button')]
       .find(b=>b.textContent.trim()==='Renovar'&&!b.disabled);
       if(!b) return false; b.scrollIntoView({block:'center'}); b.click(); return true})()""")
    if clicou:
        checar_dialogo(cdp, "renovar em lote", tag)
        fechar_pelo_botao(cdp)
    else:
        reg("renovar em lote %s: botao Renovar habilitado" % tag, False)


# -------------------------------------------------------------- barra do pe
MEDIR_PE = """(()=>{
  const bar=document.querySelector('.topo-acoes'); const br=bar.getBoundingClientRect();
  // rola ate o fim todo conteiner rolavel (a pagina, .corpo, .tela...): o que sobrar
  // abaixo da barra depois disso e conteudo que o usuario nao alcanca
  for(const e of [document.scrollingElement, ...document.querySelectorAll('*')]){
    if(e.closest&&e.closest('.fundo-modal')) continue;
    const o=getComputedStyle(e).overflowY;
    if(e===document.scrollingElement||((o==='auto'||o==='scroll')&&e.scrollHeight>e.clientHeight+2)) e.scrollTop=e.scrollHeight}
  let maxB=0;
  for(const e of document.querySelector('.conteudo').querySelectorAll('*')){
    if(e.closest('.topo, .navtopo')||getComputedStyle(e).position==='fixed') continue;
    const r=e.getBoundingClientRect(); if(r.height>0&&r.width>0&&r.bottom>maxB) maxB=r.bottom}
  return {barraTop:Math.round(br.top), barraAltura:Math.round(br.height), ultimoConteudo:Math.round(maxB),
          folga:Math.round(br.top-maxB), horizontal:Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth}})()"""

BOTOES_PRESOS = """(()=>{const bp=document.querySelector('.barra-presa, .barra-acoes'); if(!bp) return null;
  bp.scrollIntoView({block:'end'}); const out=[];
  for(const b of bp.querySelectorAll('button')){const r=b.getBoundingClientRect(); if(r.height<=0) continue;
    const el=document.elementFromPoint(r.left+r.width/2, Math.min(r.top+r.height/2, innerHeight-1));
    out.push([b.textContent.trim().slice(0,22), (el===b||b.contains(el))?'visivel':'COBERTO'])}
  return out})()"""


def barra_do_pe(cdp, url):
    for tela in TELAS:
        if not abrir_tela(cdp, url, tela):
            reg("barra do pe 390 %s: a tela abriu" % tela, False)
            continue
        time.sleep(1.2)
        cdp.ev(MEDIR_PE)
        time.sleep(0.3)
        m = cdp.ev(MEDIR_PE)
        foto(cdp, "pe-%s-390" % tela)
        reg("barra do pe 390 %s: conteudo acaba acima da barra, sem rolagem horizontal" % tela,
            m["folga"] >= 0 and m["horizontal"] <= 0, json.dumps(m))
    for tela, quantos in (("elenco", 2), ("mercado", 1)):
        abrir_tela(cdp, url, tela)
        esperar_lista(cdp, ".conteudo .grade-linha")
        marcar_linhas(cdp, quantos)
        botoes = cdp.ev(BOTOES_PRESOS)
        foto(cdp, "barra-de-acoes-%s-390" % tela)
        reg("barra de acoes do %s em 390: botoes visiveis, nenhum atras da barra do pe" % tela,
            bool(botoes) and all(b[1] == "visivel" for b in botoes), json.dumps(botoes))
        # com alguem marcado a barra deixa de ser "vazia": o botao apagado fica (o porque nao some)
        marcada = cdp.ev("""(()=>{const bp=document.querySelector('.barra-presa'); return {vazia:bp.hasAttribute('data-vazia'),
            apagadosEscondidos:[...bp.querySelectorAll('button:disabled')].filter(b=>getComputedStyle(b).display==='none').length}})()""")
        reg("%s em 390: com jogador marcado a barra nao esconde os botoes apagados" % tela,
            bool(marcada) and not marcada["vazia"] and marcada["apagadosEscondidos"] == 0, str(marcada))


# ------------------------------------------------------------------- central
# Troca a resposta de /api/painel no proprio navegador (antes da pagina carregar):
# o save de teste nao tem semana com mais de um jogo + cansados nem semana sem jogo.
def ajustar_painel(cdp, corpo_js):
    """`corpo_js` e o corpo de uma funcao (p) que altera o painel; vale para as cargas da tela."""
    cdp.call("Page.addScriptToEvaluateOnNewDocument", source="""(()=>{
      const ajustar = (p) => { %s };
      const f = window.fetch;
      window.fetch = async function (u) {
        const r = await f.apply(this, arguments);
        try {
          if (String(u).includes('/api/painel')) {
            const j = await r.clone().json();
            ajustar(j.painel);
            return new Response(JSON.stringify(j), {status: r.status, headers: {'Content-Type': 'application/json'}});
          }
        } catch (e) {}
        return r;
      };
    })()""" % corpo_js)


HERO = """(()=>{const h=document.querySelector('.hero'); if(!h) return null;
  const dentro=r=>r.top>=0 && r.bottom<=innerHeight;
  const bs=[...h.querySelectorAll('.hero-botoes button')].map(b=>{
    const r=b.getBoundingClientRect(); const el=document.elementFromPoint(r.left+r.width/2, r.top+r.height/2);
    return [b.textContent.trim(), dentro(r) && (el===b||b.contains(el)) && !b.disabled]});
  return {hero:dentro(h.getBoundingClientRect()), botoes:bs,
          horizontal:Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth}})()"""


def clicar(cdp, seletor):
    return cdp.ev("""(()=>{const b=document.querySelector(%s); if(!b) return false;
        b.scrollIntoView({block:'center'}); b.click(); return true})()""" % json.dumps(seletor))


def central_dados_do_jogo(cdp, url):
    """B2: selo Classico, estadio do mandante, forma do rival (forma_adversario) e a dica de poupar
    vem do contrato de jogos_semana. O save de teste nao tem derbi nem semana mista no momento certo:
    a resposta de /api/painel e ajustada no navegador, como nas outras secoes da Central."""
    HEROI = """(()=>{const h=document.querySelector('.hero'); if(!h) return null;
      const l=h.querySelectorAll('.hero-lado'); const r=h.getBoundingClientRect();
      return {selos:[...h.querySelectorAll('.hero-etiquetas .selo')].map(x=>x.textContent.trim()),
              linhas:[...h.querySelectorAll('.hero-centro .hero-linha')].map(x=>x.textContent.trim()),
              rival:l.length==2 ? [...l[1].querySelectorAll('.forma-badge')].map(b=>b.textContent).join('') : null,
              botoes:[...h.querySelectorAll('.hero-botoes button')].every(b=>{const q=b.getBoundingClientRect(); return q.top>=0 && q.bottom<=innerHeight}),
              rolagem:Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth}})()"""
    NOTA = "[...document.querySelectorAll('.blocos .bloco-nota')].map(x=>x.textContent.trim())"
    # derbi, estadio de casa, forma de 5 jogos e semana mista, sem titulares cansados
    ajustar_painel(cdp, "const j=p.jogos_semana[0]; if(j){ j.classico=true; j.mando='casa'; "
                        "j.estadio={nome:'Estadio Teste', capacidade:78838, neutro:false}; "
                        "j.forma_adversario=['V','E','D','D','V'].map(l=>({letra:l, descricao:'x'})); j.poupar=true; "
                        "j.competicao_formato='pontos'; j.perna=null}; p.cansados=[]")
    reg("central (B2): o painel abre", bool(abrir_tela(cdp, url, "painel")))
    cdp.esperar("!!document.querySelector('.hero')", 15)
    h = cdp.ev(HEROI)
    foto(cdp, "central-b2-derbi-1280")
    reg("central (B2): o selo 'Classico' aparece no hero quando classico", bool(h) and "Clássico" in h["selos"], str(h))
    reg("central (B2): o estadio do mandante (nome e lugares) aparece no hero",
        bool(h) and any(l == "Estadio Teste · 78.838 lugares" for l in h["linhas"]), str(h))
    reg("central (B2): a forma do rival e a do contrato, na ordem (VEDDV)", bool(h) and h["rival"] == "VEDDV", str(h))
    reg("central (B2): com o selo e o estadio o hero cabe em 1280x720 (botoes a vista, sem rolagem horizontal)",
        bool(h) and h["botoes"] and h["rolagem"] <= 0, str(h))
    notas = cdp.ev(NOTA)
    reg("central (B2): semana com copa e liga traz a dica de poupar", any("pense em poupar" in n for n in notas), str(notas))
    clicar(cdp, ".blocos .bloco-bt")
    cdp.esperar("location.hash=='#escalacao'", 10)
    reg("central (B2): o atalho da dica de poupar leva a Escalacao", hash_atual(cdp) == "escalacao", hash_atual(cdp))

    # campo neutro, sem derbi, sem forma e sem poupar: nada disso aparece
    ajustar_painel(cdp, "const j=p.jogos_semana[0]; if(j){ j.classico=false; j.mando='neutro'; "
                        "j.estadio={nome:null, capacidade:null, neutro:true}; j.forma_adversario=[]}; p.jogos_semana.forEach(x=>{x.poupar=false})")
    abrir_tela(cdp, url, "painel")
    cdp.esperar("!!document.querySelector('.hero')", 15)
    h = cdp.ev(HEROI)
    foto(cdp, "central-b2-neutro-1280")
    reg("central (B2): campo neutro: sem selo Classico, sem 'lugares' e o mando diz 'campo neutro'",
        bool(h) and "Clássico" not in h["selos"] and not any("lugares" in l for l in h["linhas"])
        and any("campo neutro" in l for l in h["linhas"]), str(h))
    reg("central (B2): forma_adversario vazia = rival sem badges", bool(h) and h["rival"] == "", str(h))
    notas = cdp.ev(NOTA)
    reg("central (B2): sem semana mista nao ha dica de poupar", not any("poupar" in n for n in notas), str(notas))


def hub_duas_colunas(cdp, url):
    """C5: entre 641 e 900 px o hub tem 2 colunas e nenhuma fileira pode ficar com uma celula vazia
    (o ultimo bloco ocupa as duas colunas quando o total de celulas e impar)."""
    largura = cdp.ev("innerWidth")
    reg("hub %d px: Competicoes abre no mosaico" % largura,
        bool(abrir_tela(cdp, url, "copas")) and bool(esperar_lista(cdp, ".mosaico [data-tile]", 3)))
    time.sleep(0.8)
    r = cdp.ev("""(()=>{const m=document.querySelector('.mosaico'); const mr=m.getBoundingClientRect();
        const cols=getComputedStyle(m).gridTemplateColumns.split(' ').length; const linhas={};
        for(const b of m.querySelectorAll(':scope > [data-tile]')){const q=b.getBoundingClientRect(); const k=Math.round(q.top); (linhas[k]=linhas[k]||[]).push(q)}
        const vazias=Object.keys(linhas).filter(k=>Math.max(...linhas[k].map(q=>q.right)) < mr.right-2);
        return {cols, fileiras:Object.keys(linhas).length, vazias, horizontal:Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth}})()""")
    foto(cdp, "hub-%d" % largura)
    reg("hub %d px: 2 colunas e nenhuma fileira com celula vazia (o ultimo bloco fecha a fileira)" % largura,
        bool(r) and r["cols"] == 2 and r["vazias"] == [] and r["horizontal"] <= 0, str(r))
    # total PAR de celulas (a Copinha deixa de ser "minha": 3 blocos + 1 largo + 2 = 6): nada a esticar,
    # o ultimo bloco continua de uma coluna so e a grade segue sem buraco
    cdp.call("Page.addScriptToEvaluateOnNewDocument", source="""(()=>{
      const f = window.fetch;
      window.fetch = async function (u) {
        const r = await f.apply(this, arguments);
        try {
          if (String(u).includes('/api/competicoes')) {
            const j = await r.clone().json();
            j.tela.lista = j.tela.lista.map((i) => i.id === 'copinha' ? Object.assign({}, i, {meu: false}) : i);
            return new Response(JSON.stringify(j), {status: r.status, headers: {'Content-Type': 'application/json'}});
          }
        } catch (e) {}
        return r;
      };
    })()""")
    abrir_tela(cdp, url, "copas")
    esperar_lista(cdp, ".mosaico [data-tile]", 3)
    time.sleep(0.8)
    par = cdp.ev("""(()=>{const m=document.querySelector('.mosaico'); const mr=m.getBoundingClientRect();
        const bs=[...m.querySelectorAll(':scope > [data-tile]')]; const ult=bs[bs.length-1].getBoundingClientRect(); const linhas={};
        for(const b of bs){const q=b.getBoundingClientRect(); const k=Math.round(q.top); (linhas[k]=linhas[k]||[]).push(q)}
        const vazias=Object.keys(linhas).filter(k=>Math.max(...linhas[k].map(q=>q.right)) < mr.right-2);
        return {blocos:bs.length, ultimaLargura:Math.round(ult.width), mosaico:Math.round(mr.width), vazias}})()""")
    reg("hub %d px: total par de celulas, o ultimo bloco NAO estica e nao sobra buraco" % largura,
        bool(par) and par["vazias"] == [] and par["ultimaLargura"] < par["mosaico"] * 0.7, str(par))


def central_390(cdp, url):
    """C3: a Central em 390x844. Dia de jogo: os blocos numa fileira que rola na horizontal (dentro da
    fileira, nunca na pagina), o proximo bloco aparece pela borda, o hero nao repete os botoes da barra
    do pe e nada passa da largura da tela."""
    reg("central 390: o painel abre", bool(abrir_tela(cdp, url, "painel")))
    cdp.esperar("!!document.querySelector('.hero, .mosaico')", 15)
    time.sleep(0.8)
    if not cdp.ev("!!document.querySelector('.hero')"):
        reg("central 390: dia de jogo no save de teste", False, "sem hero")
        return
    info = cdp.ev("""(()=>{const f=document.querySelector('.blocos'); const bs=[...f.children].map(b=>b.getBoundingClientRect());
        const cs=getComputedStyle(f); const hb=document.querySelector('.hero-botoes');
        return {fileira:{sw:f.scrollWidth, cw:f.clientWidth, ox:cs.overflowX, snap:cs.scrollSnapType},
                primeiro:Math.round(bs[0].width), espia:bs.length>1 && bs[1].left < innerWidth - 8 && bs[1].left > bs[0].right - 1,
                heroBotoes: hb ? getComputedStyle(hb).display : null,
                horizontal:Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - innerWidth,
                barra:[...document.querySelectorAll('.topo-acoes button')].every(b=>b.getBoundingClientRect().width>0)}})()""")
    foto(cdp, "central-390")
    reg("central 390: a fileira de blocos rola na horizontal (dentro dela) e encaixa", bool(info) and info["fileira"]["sw"] > info["fileira"]["cw"] + 40
        and info["fileira"]["ox"] == "auto" and "x" in info["fileira"]["snap"], str(info))
    reg("central 390: cada bloco ocupa ~3/4 da largura e o proximo aparece pela borda", bool(info) and 230 <= info["primeiro"] <= 300 and info["espia"], str(info))
    reg("central 390: o hero nao repete os botoes de jogar da barra do pe", bool(info) and info["heroBotoes"] == "none" and info["barra"], str(info))
    reg("central 390: sem rolagem horizontal na pagina", bool(info) and info["horizontal"] <= 0, str(info))
    # por teclado: o foco num botao do ultimo bloco (fora da tela) rola a fileira ate ele
    cdp.ev("""(()=>{const b=[...document.querySelector('.blocos').children].pop().querySelector('button, a'); b && b.focus()})()""")
    time.sleep(0.5)
    depois = cdp.ev("""(()=>{const a=document.activeElement; const r=a.getBoundingClientRect(); const f=document.querySelector('.blocos');
        return {noBloco:!!a.closest('.blocos'), dentro:r.left>=0 && r.right<=innerWidth+1, rolou:f.scrollLeft>0}})()""")
    reg("central 390: o foco num botao do ultimo bloco rola a fileira e ele entra na tela",
        bool(depois) and depois["noBloco"] and depois["dentro"] and depois["rolou"], str(depois))


def central_dia_de_jogo(cdp, url):
    reg("central: o painel abre", bool(abrir_tela(cdp, url, "painel")))
    cdp.esperar("!!document.querySelector('.hero, .mosaico')", 15)
    m = cdp.ev(HERO)
    foto(cdp, "central-dia-de-jogo-1280")
    reg("central 1280x720: o hero do dia de jogo aparece (semana com jogo)", bool(m), "" if m else "sem .hero")
    if m:
        rotulos = [b[0] for b in m["botoes"]]
        reg("central 1280x720: hero e os dois botoes de jogar aparecem inteiros, sem rolar e sem nada por cima",
            m["hero"] and len(m["botoes"]) == 2 and all(b[1] for b in m["botoes"])
            and rotulos[0] == "Jogar sem assistir" and rotulos[1].startswith("Jogar"), json.dumps(m))
        reg("central 1280x720: sem rolagem horizontal", m["horizontal"] <= 0, str(m["horizontal"]))
        reg("central: o hero mostra ataque x defesa dos dois times e nenhum bloco tem o cursor azul fixo",
            cdp.ev("document.querySelectorAll('.hero-forca').length") == 2
            and cdp.ev("document.querySelectorAll('.blocos .foco, .tile.foco').length") == 0)
        # a forma do rival vem do contrato (jogos_semana[].forma_adversario)
        badges = "(()=>{const l=document.querySelectorAll('.hero-lado'); return l.length==2 ? l[1].querySelectorAll('.forma-badge').length : -1})()"
        cdp.esperar("%s >= 1" % badges, 10)
        n = cdp.ev(badges)
        reg("central: o hero mostra a forma do rival (1 a 5 resultados V/E/D, igual a nossa)", 1 <= n <= 5, "badges=%s" % n)

    # mais de um jogo e titulares cansados: o aviso leva a Escalacao
    ajustar_painel(cdp, "const j=p.jogos_semana[0]; if(j){p.jogos_semana=[j, Object.assign({}, j)]}; "
                        "p.cansados=[{id:1,nome:'Teste',curto:'Teste',iniciais:'T',pos:'MEI',vaga:'MEI',cond:58}]")
    abrir_tela(cdp, url, "painel")
    cdp.esperar("!!document.querySelector('.blocos')", 15)
    foto(cdp, "central-cansados-1280")
    tem = cdp.ev("!!document.querySelector('.blocos .atencao-bloco')")
    reg("central: com 2 jogos e cansados o primeiro bloco e o aviso de cansados (no lugar do XI)", bool(tem))
    reg("central: o aviso de cansados traz a alavanca Auto/Manual do XI",
        bool(cdp.ev("!!document.querySelector('.blocos .atencao-bloco .alavanca')")))
    if tem:
        clicar(cdp, ".blocos .atencao-bloco .bloco-bt")
        cdp.esperar("location.hash=='#escalacao'", 10)
        reg("central: 'Ver escalacao' do aviso de cansados leva a Escalacao", hash_atual(cdp) == "escalacao", hash_atual(cdp))

    # 'Jogar sem assistir' avanca a semana
    abrir_tela(cdp, url, "painel")
    cdp.esperar("!!document.querySelector('.hero-botoes')", 15)
    s0 = quando(url)
    ok = clicar(cdp, ".hero-botoes .bt-fantasma")
    avancou = False
    for _ in range(40):
        time.sleep(0.5)
        if quando(url) != s0:
            avancou = True
            break
    reg("central: 'Jogar sem assistir' avanca a semana", bool(ok) and avancou, "antes=%s depois=%s" % (s0, quando(url)))
    fechar_dialogos(cdp)


def central_mosaico(cdp, url):
    ajustar_painel(cdp, "p.jogos_semana=[]; p.cansados=[]; p.proximo.tipo='folga'; p.proximo.em_casa=null")
    reg("central (mosaico): o painel abre", bool(abrir_tela(cdp, url, "painel")))
    cdp.esperar("document.querySelectorAll('[data-tile]').length > 0", 15)
    time.sleep(0.5)
    foto(cdp, "central-mosaico-1280")
    nome = "(e=>e.closest('.tile').className.split(' ').find(c=>c.startsWith('mosaico-')))"
    blocos = cdp.ev("[...document.querySelectorAll('[data-tile]')].map(e=>[%s(e), e.tabIndex])" % nome)
    reg("mosaico: semana sem jogo desenha 6 blocos", len(blocos or []) == 6, json.dumps(blocos))
    if not blocos:
        return
    reg("mosaico: so o primeiro bloco esta na ordem do Tab",
        [b[1] for b in blocos] == [0, -1, -1, -1, -1, -1] and blocos[0][0] == "mosaico-proximo", json.dumps(blocos))
    ativo = "(()=>{const a=document.activeElement; return a&&a.matches('[data-tile]')?%s(a):null})()" % nome
    reg("mosaico: ao abrir nenhum bloco tem o foco e nao ha classe de foco fixa (um cursor so)",
        cdp.ev(ativo) is None and cdp.ev("document.querySelectorAll('.foco').length") == 0,
        "%s / .foco=%s" % (cdp.ev(ativo), cdp.ev("document.querySelectorAll('.foco').length")))

    # semana sem jogo: o bloco Proximo jogo traz um resumo util (janela de transferencias e os proximos jogos)
    util = cdp.esperar("(()=>{const t=document.querySelector('.mosaico-proximo'); "
                       "return !!t && /Janela de transfer/.test(t.innerText) && t.querySelectorAll('.semana li').length>0})()", 15)
    reg("mosaico: o bloco Proximo jogo mostra a janela de transferencias e os proximos jogos", bool(util),
        str(cdp.ev("document.querySelector('.mosaico-proximo').innerText.slice(0,160)")))

    # a alavanca do XI fica fora do botao que abre a tela
    reg("mosaico: a alavanca Auto/Manual esta no bloco do XI, fora do botao que abre a tela",
        bool(cdp.ev("(()=>{const b=document.querySelector('.mosaico-xi .alavanca button'); "
                    "return !!b && !b.closest('[data-tile]') && !!document.querySelector('.mosaico-xi [data-tile]')})()")))

    cdp.ev("document.activeElement && document.activeElement.blur(); document.body.focus()")
    chegou = None
    for _ in range(40):
        cdp.tecla("Tab", "Tab", 9, pausa=0.1)
        chegou = cdp.ev(ativo)
        if chegou:
            break
    reg("mosaico: Tab chega ao primeiro bloco (Proximo jogo)", chegou == "mosaico-proximo", str(chegou))
    time.sleep(0.6)  # a seta logo depois do Tab as vezes nem chega a pagina (o navegador ainda assenta o foco)

    cdp.tecla("ArrowRight", "ArrowRight", 39)
    a1 = cdp.ev(ativo)
    roving = cdp.ev("[...document.querySelectorAll('[data-tile]')].map(e=>e.tabIndex)")
    cdp.tecla("ArrowLeft", "ArrowLeft", 37)
    a2 = cdp.ev(ativo)
    cdp.tecla("ArrowDown", "ArrowDown", 40)
    a3 = cdp.ev(ativo)
    cdp.tecla("ArrowUp", "ArrowUp", 38)
    a4 = cdp.ev(ativo)
    reg("mosaico: as setas andam pela posicao (direita = Em alta, esquerda volta, baixo = Seu XI, cima volta)",
        [a1, a2, a3, a4] == ["mosaico-destaque", "mosaico-proximo", "mosaico-xi", "mosaico-proximo"],
        json.dumps([a1, a2, a3, a4]))
    reg("mosaico: a ordem do Tab acompanha o foco (so o bloco focado tem tabindex 0)",
        roving == [-1, 0, -1, -1, -1, -1], json.dumps(roving))

    # Espaco abre o bloco, como o Enter, e nao avanca a semana: baixo = Seu XI
    s0 = quando(url)
    cdp.tecla("ArrowDown", "ArrowDown", 40)
    cdp.espaco()
    cdp.esperar("location.hash=='#escalacao'", 10)
    reg("mosaico: Espaco no bloco Seu XI abre a Escalacao e NAO avanca a semana",
        hash_atual(cdp) == "escalacao" and quando(url) == s0, "%s; antes=%s depois=%s" % (hash_atual(cdp), s0, quando(url)))

    # Enter abre o primeiro bloco (a parada do Tab): Calendario
    abrir_tela(cdp, url, "painel")
    cdp.esperar("document.querySelectorAll('[data-tile]').length > 0", 15)
    cdp.ev("document.activeElement && document.activeElement.blur(); document.body.focus()")
    for _ in range(40):
        cdp.tecla("Tab", "Tab", 9, pausa=0.1)
        if cdp.ev(ativo):
            break
    time.sleep(0.4)
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    cdp.esperar("location.hash=='#calendario'", 10)
    reg("mosaico: Enter no primeiro bloco abre o Calendario", hash_atual(cdp) == "calendario", hash_atual(cdp))

    # a alavanca funciona: Manual liga, Auto desliga (a resposta traz a semana com jogo, entao o bloco do XI muda de lugar)
    abrir_tela(cdp, url, "painel")
    cdp.esperar("!!document.querySelector('.mosaico-xi .alavanca')", 15)
    clicar(cdp, ".mosaico-xi .alavanca button:nth-child(2)")
    manual = cdp.esperar("(()=>{const b=document.querySelector('.alavanca button.ativo'); return !!b && b.textContent.trim()=='Manual'})()", 15)
    reg("mosaico: 'Manual' na alavanca do bloco do XI liga o manual", bool(manual))
    clicar(cdp, ".alavanca button:nth-child(1)")
    cdp.esperar("(()=>{const b=document.querySelector('.alavanca button.ativo'); return !!b && b.textContent.trim()=='Auto'})()", 15)

    # o clique tambem abre
    abrir_tela(cdp, url, "painel")
    cdp.esperar("document.querySelectorAll('[data-tile]').length > 0", 15)
    centro = cdp.ev("""(()=>{const r=document.querySelector('.mosaico-noticias').getBoundingClientRect();
        return [r.left+r.width/2, r.top+r.height/2]})()""")
    cdp.clique(*centro)
    cdp.esperar("location.hash=='#noticias'", 10)
    reg("mosaico: clique de mouse no meio do bloco Noticias abre as Noticias", hash_atual(cdp) == "noticias", hash_atual(cdp))

    # o clique vale tambem sobre um filho posicionado (o mini campo do XI)
    abrir_tela(cdp, url, "painel")
    cdp.esperar("document.querySelectorAll('[data-tile]').length > 0", 15)
    centro = cdp.ev("""(()=>{const e=document.querySelector('.mosaico-xi .mini-campo'); e.scrollIntoView({block:'center'});
        const r=e.getBoundingClientRect();
        return [r.left+r.width/2, r.top+r.height/2]})()""")
    cdp.clique(*centro)
    cdp.esperar("location.hash=='#escalacao'", 10)
    reg("mosaico: clique de mouse sobre o campinho do XI abre a Escalacao", hash_atual(cdp) == "escalacao", hash_atual(cdp))

    # entrar na Central (semana sem jogo) e apertar Espaco avanca a semana: nada rouba o foco
    abrir_tela(cdp, url, "painel")
    cdp.esperar("document.querySelectorAll('[data-tile]').length > 0", 15)
    cdp.ev("document.activeElement && document.activeElement.blur(); document.body.focus()")
    time.sleep(0.5)
    s0 = quando(url)
    cdp.espaco()
    avancou = False
    for _ in range(40):
        time.sleep(0.5)
        if quando(url) != s0:
            avancou = True
            break
    reg("mosaico: Espaco logo ao entrar na Central (semana sem jogo) avanca a semana", avancou,
        "antes=%s depois=%s" % (s0, quando(url)))
    fechar_dialogos(cdp)


# ------------------------------------------------------------------- motor
# ----------------------------------------------------------------- campo 2D
# A partida 2D (ata 2026-12-01): o campo so mostra o que o motor decidiu ate o minuto M do relogio.
# O roteiro guarda as chances que a API entregou (fetch) e confere, a cada amostra, o que o campo
# desenhou contra elas, contra o relogio, o placar e a lista de lances.

GUARDAR_CHANCES = """(()=>{
  const f = window.fetch;
  const achar = (o) => { if (!o || typeof o !== 'object') return null; if (Array.isArray(o.chances)) return o.chances;
    for (const k of Object.keys(o)) { const r = achar(o[k]); if (r) return r } return null };
  window.fetch = async function () {
    const r = await f.apply(this, arguments);
    try { if (String(arguments[0]).includes('/api/')) { const c = achar(await r.clone().json()); if (c && c.length) window.__chances = c } } catch (e) {}
    return r;
  };
})()"""

ESTADO_2D = """(()=>{
  const c = document.querySelector('.jogo-ao-vivo .campo2d'); const rel = document.querySelector('.ao-vivo-relogio');
  const pl = document.querySelector('.jogo-ao-vivo .detalhe-gols');
  if (!c || !rel || !pl) return null;
  const m = parseInt(rel.textContent);
  const lances = [...document.querySelectorAll('.ao-vivo-lances .lance-minuto')].map(e => parseInt(e.textContent));
  const golsLista = [...document.querySelectorAll('.ao-vivo-lance.gol .lance-minuto')].map(e => parseInt(e.textContent));
  const ch = window.__chances || [];
  const ate = ch.filter(x => x.minuto <= m);
  const gols = [0, 1].map(l => ate.filter(x => x.desfecho == 'gol' && x.lado == l).length);
  const peso = {gol: 3, defesa: 2, escanteio: 1, fora: 0};
  let esp = '';
  ate.filter(x => x.minuto == m).forEach(x => { if (esp === '' || peso[x.desfecho] >= peso[esp]) esp = x.desfecho });
  return {m, campoMin: +c.dataset.minuto, placarCampo: c.dataset.placar, placarTela: pl.textContent.replace(/\\s/g, ''),
          placarChances: gols.join('-'), bola: c.dataset.bola, bolaEsperada: esp, maxLance: Math.max(0, ...lances),
          golNaLista: golsLista.includes(m), posse: !!document.querySelector('.campo2d-posse'), n: ch.length}
})()"""


def clicar_texto(cdp, escopo, padrao):
    """Clica o primeiro botao habilitado de `escopo` cujo texto casa com a regex `padrao`."""
    return cdp.ev("""(()=>{const b=[...document.querySelectorAll(%s)].find(x=>new RegExp(%s).test(x.textContent)&&!x.disabled);
        if(!b) return false; b.click(); return true})()""" % (json.dumps(escopo + " button"), json.dumps(padrao)))


def abrir_jogo(cdp, url, tentativas=8):
    """Abre o jogo ao vivo da semana ('Jogar'); sem jogo na semana, 'Ir para o jogo' pula ate ele."""
    for _ in range(tentativas):
        abrir_tela(cdp, url, "painel")
        cdp.esperar("!!document.querySelector('header.topo .bt-jogo')", 15)
        clicar(cdp, "header.topo .bt-jogo:not([disabled])")
        if cdp.esperar("!!document.querySelector('.jogo-ao-vivo')", 20):
            return True
    return False


def terminar_jogo(cdp):
    """Leva o(s) jogo(s) abertos ate o fim: pula para o intervalo, segue o 2o tempo, pula para o fim, continua."""
    for _ in range(4):
        if not cdp.esperar("!!document.querySelector('.jogo-ao-vivo')", 5):
            return True
        if cdp.esperar("[...document.querySelectorAll('.ao-vivo-controles button')].some(b=>/intervalo/.test(b.textContent))", 4):
            clicar_texto(cdp, ".ao-vivo-controles", "intervalo")
        if cdp.esperar("[...document.querySelectorAll('.modal-acoes button')].some(b=>/2[oº] tempo/.test(b.textContent)&&!b.disabled)", 15):
            clicar_texto(cdp, ".modal-acoes", "2[oº] tempo")
        if cdp.esperar("[...document.querySelectorAll('.ao-vivo-controles button')].some(b=>/fim/.test(b.textContent))", 25):
            clicar_texto(cdp, ".ao-vivo-controles", "fim")
        if cdp.esperar("!!document.querySelector('.ao-vivo-lance.apito')", 10):
            clicar_texto(cdp, ".modal-acoes", "Continuar|Pr[oó]ximo")
            time.sleep(0.8)
    return not cdp.ev("!!document.querySelector('.jogo-ao-vivo')")


def amostrar(cdp, ate_js=None, limite=40.0, passo=0.04):
    """Le o estado da 2D repetidas vezes (cada leitura e atomica) ate `ate_js` ficar verdadeiro ou o limite."""
    amostras, fim = [], time.time() + limite
    while time.time() < fim:
        e = cdp.ev(ESTADO_2D)
        if e:
            amostras.append(e)
        if ate_js and cdp.ev(ate_js):
            break
        time.sleep(passo)
    return amostras


def conferir_amostras(amostras):
    """A 2D so mostra o que tem minuto <= M, no mesmo minuto da lista, do placar e do relogio: devolve a 1a falha."""
    for e in amostras:
        if e["campoMin"] != e["m"]:
            return "campo no minuto %s com o relogio em %s" % (e["campoMin"], e["m"])
        if e["placarCampo"] != e["placarChances"]:
            return "placar do campo %s x gols das chances ate %s' %s" % (e["placarCampo"], e["m"], e["placarChances"])
        if e["placarTela"] != e["placarChances"].replace("-", "x"):
            return "placar da tela %s x gols das chances %s (min %s)" % (e["placarTela"], e["placarChances"], e["m"])
        if e["maxLance"] > e["m"]:
            return "lista com lance do minuto %s com o relogio em %s" % (e["maxLance"], e["m"])
        if e["bola"] != e["bolaEsperada"]:
            return "bola %r no minuto %s (as chances dizem %r)" % (e["bola"], e["m"], e["bolaEsperada"])
        if e["bola"] == "gol" and not e["golNaLista"]:
            return "gol da 2D no minuto %s sem o gol na lista" % e["m"]
    return None


def escolher_velocidade(cdp, rotulo):
    clicar_texto(cdp, ".ao-vivo-controles .segmento", "^%s$" % rotulo)
    time.sleep(0.2)
    return cdp.ev("document.querySelector('.campo2d-bola') && getComputedStyle(document.querySelector('.campo2d-bola')).transitionDuration")


def layout_do_campo(cdp):
    return cdp.ev("""(()=>{const c=document.querySelector('.campo2d'); const l=document.querySelector('.ao-vivo-lances');
        if(!c||!l) return null; const rc=c.getBoundingClientRect(), rl=l.getBoundingClientRect();
        return {aria:c.getAttribute('aria-hidden'), foco:!!c.querySelector('a,button,input,[tabindex]'),
                dentro:rc.left>=0&&rc.right<=innerWidth&&rc.width>0&&rc.height>0, lista:rl.width>0&&rl.height>0,
                ladoALado:rc.right<=rl.left+1, abaixo:rc.bottom<=rl.top+1,
                horizontal:Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth}})()""")


def campo2d_ao_vivo(cdp, url):
    cdp.call("Page.addScriptToEvaluateOnNewDocument", source=GUARDAR_CHANCES)
    reg("2D: o jogo ao vivo abre", bool(abrir_jogo(cdp, url)))
    achou = cdp.esperar("!!document.querySelector('.jogo-ao-vivo .campo2d')", 20)
    reg("2D: o campo aparece no jogo ao vivo (pedaco lazy)", bool(achou))
    if not achou:
        return
    cdp.esperar("(window.__chances||[]).length>0", 10)
    reg("2D: a API entregou as chances do 1o tempo (minutos de 1 a 45)",
        bool(cdp.ev("(window.__chances||[]).length>0 && window.__chances.every(c=>c.minuto>=1&&c.minuto<=45)")))
    cdp.esperar("document.querySelector('.campo2d') && true", 5)
    # os quatro tamanhos de PC: o campo cabe, a lista continua ao lado, nada rola de lado
    for w, h in ((1280, 720), (1366, 768), (1920, 1080), (2560, 1440)):
        cdp.viewport(w, h, False)
        time.sleep(0.4)
        lay = layout_do_campo(cdp)
        reg("2D %d: campo e lista aparecem, lado a lado, aria-hidden, sem foco e sem rolagem horizontal" % w,
            bool(lay) and lay["aria"] == "true" and not lay["foco"] and lay["dentro"] and lay["lista"]
            and lay["ladoALado"] and lay["horizontal"] <= 0, json.dumps(lay))
        foto(cdp, "campo2d-%d" % w)
    cdp.viewport(1280, 720, False)

    # 1x: a bola troca de posicao com trajetoria (transition de transform); pausa congela o campo
    dur1 = escolher_velocidade(cdp, "1x")
    amostras = amostrar(cdp, limite=3.5, passo=0.05)
    falha = conferir_amostras(amostras)
    reg("2D 1x: o campo sempre no minuto do relogio, so com o que tem minuto <= M (%d leituras)" % len(amostras),
        len(amostras) > 10 and falha is None, str(falha))
    reg("2D 1x: a bola anda por transition (duracao %s)" % dur1, bool(dur1) and float(dur1.rstrip("s")) >= 0.3, str(dur1))
    clicar_texto(cdp, ".ao-vivo-controles", "Pausar")
    time.sleep(0.3)
    antes = cdp.ev(ESTADO_2D)
    time.sleep(1.6)
    depois = cdp.ev(ESTADO_2D)
    reg("2D pausa: o minuto, a bola e o placar ficam parados", bool(antes) and antes == depois, "%s -> %s" % (antes, depois))
    clicar_texto(cdp, ".ao-vivo-controles", "Continuar")
    dur2 = escolher_velocidade(cdp, "2x")
    amostras = amostrar(cdp, limite=2.5, passo=0.04)
    falha = conferir_amostras(amostras)
    reg("2D 2x: o campo segue o relogio sem mostrar o futuro (%d leituras)" % len(amostras),
        len(amostras) > 10 and falha is None, str(falha))
    reg("2D 2x: a trajetoria e mais curta que no 1x (%s)" % dur2, bool(dur2) and 0 < float(dur2.rstrip("s")) < float(dur1.rstrip("s")), str(dur2))
    dur4 = escolher_velocidade(cdp, "4x")
    reg("2D 4x: so troca de posicao, sem trajetoria (duracao %s)" % dur4, dur4 == "0s", str(dur4))
    amostras = amostrar(cdp, ate_js="!document.querySelector('.ao-vivo-controles')", limite=40, passo=0.03)
    falha = conferir_amostras(amostras)
    bolas = {e["bola"] for e in amostras if e["bola"]}
    reg("2D 4x ate o intervalo: sem o futuro, gol no minuto da lista e do placar (%d leituras, bolas %s)" % (len(amostras), sorted(bolas)),
        len(amostras) > 20 and falha is None and bool(bolas), str(falha))
    # intervalo: o campo fica em 45', com a posse do 1o tempo (so aqui e no fim)
    time.sleep(0.4)
    e = cdp.ev(ESTADO_2D)
    reg("2D: nenhuma chance depois do minuto M chega ao campo: o 1o tempo nunca passa de 45'",
        all(x["m"] <= 45 for x in amostras) and bool(e) and e["m"] == 45)
    posse = cdp.ev("document.querySelector('.campo2d-posse')?.textContent || ''")
    reg("2D intervalo: o campo fica em 45' com as decisoes na tela e mostra a posse", bool(e) and e["m"] == 45
        and conferir_amostras([e]) is None and bool(re.search(r"Posse \d+% x \d+%", posse)), "%s / %s" % (posse, e))
    reg("2D: a posse so aparece no intervalo e no fim, nunca com o jogo correndo",
        not any(x["posse"] for x in amostras if x["m"] < 45))
    foto(cdp, "campo2d-intervalo")

    # 2o tempo: o jogo todo (as chances do fim da partida vem inteiras, de 1 a 92)
    clicar_texto(cdp, ".modal-acoes", "2[oº] tempo")
    cdp.esperar("parseInt(document.querySelector('.ao-vivo-relogio').textContent)>=46", 20)
    amostras2 = amostrar(cdp, ate_js="!!document.querySelector('.ao-vivo-lance.apito')", limite=60, passo=0.03)
    falha = conferir_amostras(amostras2)
    reg("2D 2o tempo: sem o futuro, gol no minuto da lista e do placar (%d leituras)" % len(amostras2),
        len(amostras2) > 20 and falha is None, str(falha))
    time.sleep(0.4)
    fim = cdp.ev(ESTADO_2D)
    posse_fim = cdp.ev("document.querySelector('.campo2d-posse')?.textContent || ''")
    reg("2D fim de jogo: o campo fecha no minuto do apito, placar igual ao da tela, e mostra a posse do jogo",
        bool(fim) and conferir_amostras([fim]) is None and "Posse" in posse_fim, "%s / %s" % (posse_fim, fim))
    foto(cdp, "campo2d-fim")
    terminar_jogo(cdp)


def campo2d_chave(cdp, url):
    cdp.call("Page.addScriptToEvaluateOnNewDocument", source=GUARDAR_CHANCES)
    botao = "header.topo .menu-jogo > button"
    chave = "[role=menu] [role=menuitemcheckbox][aria-label='Campo 2D']"
    estado = "document.querySelector(%s)?.getAttribute('aria-checked')" % json.dumps(chave)

    def no_servidor():
        return json.loads(urllib.request.urlopen(url + "api/config", timeout=30).read())["config"]["campo_2d"]

    def abrir_menu():
        cdp.ev("document.querySelector('%s').focus()" % botao)
        cdp.tecla("Enter", "Enter", 13, texto="\r")
        return cdp.esperar("!!document.querySelector(%s)" % json.dumps(chave), 8)

    abrir_tela(cdp, url, "painel")
    reg("2D menu: a chave do campo 2D e um menuitemcheckbox, ligada por padrao",
        bool(abrir_menu()) and cdp.ev(estado) == "true" and no_servidor() is True, "aria-checked=%s servidor=%s" % (cdp.ev(estado), no_servidor()))
    cdp.ev("document.querySelector(%s).focus()" % json.dumps(chave))
    cdp.tecla("Enter", "Enter", 13, texto="\r")
    cdp.esperar("%s == 'false'" % estado, 8)
    reg("2D menu: Enter desliga o campo 2D (aria-checked=false, servidor false) e o menu fica aberto",
        cdp.ev(estado) == "false" and no_servidor() is False and bool(cdp.ev("!!document.querySelector('[role=menu]')")),
        "aria-checked=%s servidor=%s" % (cdp.ev(estado), no_servidor()))
    abrir_tela(cdp, url, "painel")
    abrir_menu()
    reg("2D menu: o campo desligado persiste ao recarregar a pagina", cdp.ev(estado) == "false", "aria-checked=%s" % cdp.ev(estado))

    # desligado: so a lista e o placar, certos
    reg("2D desligado: o jogo abre", bool(abrir_jogo(cdp, url)))
    time.sleep(2.0)
    sem = cdp.ev("""(()=>({campo:document.querySelectorAll('.campo2d').length, lista:!!document.querySelector('.ao-vivo-lances'),
        relogio:parseInt(document.querySelector('.ao-vivo-relogio').textContent),
        placar:document.querySelector('.jogo-ao-vivo .detalhe-gols').textContent.replace(/\\s/g,''),
        gols:document.querySelectorAll('.ao-vivo-lance.gol').length}))()""")
    reg("2D desligado: sem campo, com a lista de lances e o relogio andando", sem["campo"] == 0 and sem["lista"] and sem["relogio"] > 0, json.dumps(sem))
    terminar_jogo(cdp)

    # falha do chunk: cai na lista de hoje, sem erro na tela
    urllib.request.urlopen(urllib.request.Request(url + "api/config", data=json.dumps({"campo_2d": True}).encode(),
                                                  headers={"Content-Type": "application/json"}), timeout=30).read()
    cdp.call("Network.enable")
    cdp.call("Network.setCacheDisabled", cacheDisabled=True)
    try:
        cdp.call("Network.setBlockedURLs", urls=["*Campo2D*"])
    except RuntimeError:
        cdp.call("Network.setBlockedURLs", urlPatterns=[{"urlPattern": "*Campo2D*", "block": True}])
    reg("2D chunk que falha: o jogo abre", bool(abrir_jogo(cdp, url)))
    time.sleep(3.0)
    sem = cdp.ev("""(()=>({campo:document.querySelectorAll('.campo2d').length, lista:!!document.querySelector('.ao-vivo-lances'),
        relogio:parseInt(document.querySelector('.ao-vivo-relogio').textContent),
        erro:/N[aã]o deu para|Algo deu errado/.test(document.body.innerText),
        chances:(window.__chances||[]).length>0,
        placar:document.querySelector('.jogo-ao-vivo .detalhe-gols').textContent.replace(/\\s/g,''),
        gols:document.querySelectorAll('.ao-vivo-lance.gol').length}))()""")
    reg("2D chunk que falha: sem campo, a lista de lances e o relogio seguem e a tela nao quebra",
        sem["campo"] == 0 and sem["lista"] and sem["relogio"] > 0 and not sem["erro"], json.dumps(sem))
    # sem isto o teste passaria em falso: o campo so some por causa do bloqueio (a chave esta ligada, as chances vieram)
    reg("2D chunk que falha: o campo faltou por causa do bloqueio (chave ligada e chances entregues pela API)",
        sem["chances"] and no_servidor() is True, json.dumps(sem))
    terminar_jogo(cdp)
    cdp.call("Network.setBlockedURLs", urls=[])

    # movimento reduzido do sistema: o campo aparece e a bola so troca de posicao, sem trajetoria
    cdp.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
    reg("2D movimento reduzido: o jogo abre", bool(abrir_jogo(cdp, url)))
    reg("2D movimento reduzido: o campo aparece", bool(cdp.esperar("!!document.querySelector('.jogo-ao-vivo .campo2d')", 20)))
    time.sleep(1.0)
    mov = cdp.ev("""(()=>{const b=document.querySelector('.campo2d-bola'); const r=document.querySelector('.campo2d-rotulo');
        const p=document.querySelector('.campo2d-pressao-cheia');
        const seg=v=>parseFloat(v||'0')*(/ms$/.test(v||'')?0.001:1);
        return {bola:seg(getComputedStyle(b).transitionDuration), pressao:seg(getComputedStyle(p).transitionDuration),
                animacao:getComputedStyle(r).animationName}})()""")
    reg("2D movimento reduzido: sem trajetoria (transicoes ~0 e sem animacao)",
        mov["bola"] < 0.001 and mov["pressao"] < 0.001 and mov["animacao"] == "none", json.dumps(mov))
    terminar_jogo(cdp)
    cdp.call("Emulation.setEmulatedMedia", features=[])


def replay_lance_a_lance(cdp, url):
    """O 'Ver lance a lance' do cartao da partida (a tela da partida, modo resultado): o mesmo relogio, placar e lista do jogo ao vivo,
    com a linha do intervalo, o apito e as estatisticas no fim. Cobre a refatoracao que as duas telas dividem."""
    reg("replay: o jogo ao vivo abre", bool(abrir_jogo(cdp, url)))
    reg("replay: o jogo termina e volta ao painel", bool(terminar_jogo(cdp)))
    achou = cdp.esperar("[...document.querySelectorAll('button')].some(b=>/Ver lance a lance/.test(b.textContent))", 20)
    reg("replay: o cartao da partida tem 'Ver lance a lance'", bool(achou))
    if not achou:
        return
    cdp.ev("[...document.querySelectorAll('button')].find(b=>/Ver lance a lance/.test(b.textContent)).click()")
    reg("replay: a tela abre em 0' com o placar 0 x 0", bool(cdp.esperar(
        "(()=>{const m=document.querySelector('.partida-tela');return !!m"
        "&&/^0'/.test(m.querySelector('.ao-vivo-relogio').textContent)&&/^0 x 0$/.test(m.querySelector('.detalhe-gols').textContent.trim())})()", 8)))
    foto(cdp, "replay-0")
    cdp.ev("[...document.querySelectorAll('.segmento button')].find(b=>b.textContent==='4x').click()")
    reg("replay: 4x fica marcado (aria-pressed)", bool(cdp.ev("document.querySelector('.segmento button[aria-pressed=true]').textContent==='4x'")))
    reg("replay: o intervalo entra na lista (linha 'Intervalo: ...')",
        bool(cdp.esperar("[...document.querySelectorAll('.ao-vivo-lance.apito')].some(l=>/Intervalo:/.test(l.textContent))", 25)))
    reg("replay: 'Pular para o fim' leva ao apito", bool(clicar_texto(cdp, ".ao-vivo-controles", "fim")))
    fim = cdp.esperar("[...document.querySelectorAll('.ao-vivo-lance.apito')].some(l=>/Fim de jogo/.test(l.textContent))", 15)
    reg("replay: apito com 'Fim de jogo' na lista", bool(fim))
    r = cdp.ev("""(()=>{const m=document.querySelector('.partida-tela'); if(!m) return null;
        const pl=m.querySelector('.detalhe-gols').textContent.trim();
        const ap=[...m.querySelectorAll('.ao-vivo-lance.apito')].find(l=>/Fim de jogo/.test(l.textContent));
        const gols=m.querySelectorAll('.ao-vivo-lance.gol').length;
        const n=pl.split(' x ').reduce((a,b)=>a+Number(b),0);
        return {pl, apito:/([0-9]+) x ([0-9]+)/.exec(ap?ap.textContent:'')?.slice(1,3).join(' x '), gols, n,
                estat:!!m.querySelector('.partida-estat tr'), controles:!!m.querySelector('.ao-vivo-controles'),
                notas:[...m.querySelectorAll('button')].some(b=>/Ver notas/.test(b.textContent)), barra:m.querySelector('.ao-vivo-barra').getAttribute('aria-valuenow')}})()""")
    ok = bool(r) and r["pl"] == r["apito"] and r["gols"] == r["n"] and r["estat"] and not r["controles"] and r["notas"]
    reg("replay: no apito o placar bate com a linha do fim e com os gols da lista; estatisticas e 'Ver notas' aparecem, sem controles",
        ok, json.dumps(r))
    foto(cdp, "replay-fim")
    cdp.ev("[...document.querySelectorAll('.partida-tela .modal-acoes button')].find(b=>/Fechar/.test(b.textContent)).click()")
    reg("replay: Fechar volta ao painel (a tela de baixo volta e o topo destrava)", bool(cdp.esperar(
        "!document.querySelector('.partida-tela') && !document.getElementById('conteudo-tela').hidden "
        "&& !document.querySelector('header.topo').inert && !document.querySelector('.navtopo').inert", 5)))


def partida_em_tela(cdp, url):
    """G3b: a partida e uma tela do jogo (nao uma janela), com o topo e as abas travados enquanto ela esta aberta, o
    campo 2D grande dentro da janela do PC e o 'Ver lance a lance' do Simular na mesma tela (modo resultado)."""
    cdp.call("Page.addScriptToEvaluateOnNewDocument", source=GUARDAR_CHANCES)
    reg("tela: o jogo ao vivo abre", bool(abrir_jogo(cdp, url)))
    cdp.esperar("!!document.querySelector('.partida-tela .campo2d')", 20)
    est = cdp.ev("""(()=>{const t=document.querySelector('.partida-tela'); if(!t) return null; const r=t.getBoundingClientRect();
        const aba=document.querySelector('.aba-topo'); const ra=aba&&aba.getBoundingClientRect();
        const alvo=ra&&document.elementFromPoint(ra.left+ra.width/2, ra.top+ra.height/2);
        return {modal:!!document.querySelector('.fundo-modal'), tela:r.width>=innerWidth*0.9&&r.height>200,
                principal:document.getElementById('conteudo-tela').hidden, topo:document.querySelector('header.topo').inert,
                abas:document.querySelector('.navtopo').inert, jogarTravado:!!document.querySelector('.bt-jogo').closest('[inert]'), cliqueNaAba:!!(alvo&&alvo.closest('.aba-topo')),
                visivel:document.querySelector('header.topo').getBoundingClientRect().height>0}})()""")
    reg("tela: o jogo ocupa a area de conteudo, sem janela por cima (nenhum .fundo-modal) e a tela de baixo some",
        bool(est) and est["tela"] and not est["modal"] and est["principal"], json.dumps(est))
    reg("tela: o topo (com Simular, Avancar e Jogar) e as abas seguem visiveis, mas travados (inert) e a aba nao recebe o clique",
        bool(est) and est["visivel"] and est["topo"] and est["abas"] and est["jogarTravado"] and not est["cliqueNaAba"], json.dumps(est))
    hash0 = hash_atual(cdp)
    for tecla in ("e", "q"):
        cdp.letra(tecla)
    cdp.espaco()
    reg("tela: Q, E e Espaco nao trocam de aba nem avancam a semana com a partida aberta",
        hash_atual(cdp) == hash0 and bool(cdp.ev("!!document.querySelector('.partida-tela')")), hash0)
    # o campo cabe na janela do PC: o gramado inteiro, o rodape e a barra de pressao sem rolar a tela da partida
    for w, h in ((1280, 720), (1366, 768), (1920, 1080), (2560, 1440)):
        cdp.viewport(w, h, False)
        time.sleep(0.4)
        lay = cdp.ev("""(()=>{const c=document.querySelector('.partida-tela .campo2d'); const t=document.querySelector('.partida-tela');
            if(!c) return null; const r=c.getBoundingClientRect();
            return {dentro:r.top>=0&&r.bottom<=innerHeight+1, largura:Math.round(r.width), altura:Math.round(r.height), fundo:Math.round(r.bottom),
                    janela:innerHeight, rolagem:t.scrollHeight-t.clientHeight}})()""")
        reg("tela %dx%d: o campo 2D inteiro cabe na janela, sem rolar a partida" % (w, h),
            bool(lay) and lay["dentro"] and lay["rolagem"] <= 1, json.dumps(lay))
        foto(cdp, "partida-tela-%d" % w)
    cdp.viewport(1280, 720, False)
    terminar_jogo(cdp)
    reg("tela: ao terminar, a tela de baixo volta e o topo destrava", bool(cdp.esperar(
        "!document.querySelector('.partida-tela') && !document.getElementById('conteudo-tela').hidden "
        "&& !document.querySelector('header.topo').inert", 8)))

    # Simular > Jogo a jogo: a mesma tela, em modo resultado, com o 2D das chances da partida
    abrir_tela(cdp, url, "painel")
    cdp.esperar("!!document.querySelector('header.topo .topo-acoes')", 15)
    clicar_texto(cdp, "header.topo", "^Simular")
    reg("simular: o dialogo abre", bool(cdp.esperar("!!document.querySelector('[aria-label=Simular]')", 15)))
    cdp.esperar("!!document.querySelector('.ritmo')", 10)
    cdp.ev("[...document.querySelectorAll('.ritmo')].find(l=>/Jogo a jogo/.test(l.textContent)).querySelector('input').click()")
    clicar_texto(cdp, "[aria-label=Simular] .modal-acoes", "^Simular")
    # G2: o ritmo "Jogo a jogo" para quando meu clube joga e a tela da partida abre sozinha, em modo resultado.
    # O pulo tambem para antes se um titular se machuca (ou sai proposta): ai o Simular fica aberto e se continua com
    # 'Simular mais', como o simular_detalhado faz; so conta como falha se nunca chegar ao jogo do meu clube
    parou = "[...document.querySelectorAll('[aria-label=Simular] .modal-acoes button')].some(b=>/^Simular mais/.test(b.textContent))"
    abriu = False
    for _ in range(6):
        cdp.esperar("!!document.querySelector('.partida-tela') || (" + parou + ")", 60)
        abriu = bool(cdp.ev("!!document.querySelector('.partida-tela') && document.querySelector('[aria-label=Simular]').hidden"))
        if abriu or not cdp.ev(parou):
            break
        clicar_texto(cdp, "[aria-label=Simular] .modal-acoes", "^Simular mais")
    reg("G2 jogo a jogo: o pulo para no jogo do meu clube e a tela da partida abre sozinha (o Simular fica guardado por baixo)", abriu)
    reg("G2 jogo a jogo: a tela de resultado mostra o campo 2D com as chances da partida", bool(cdp.esperar(
        "!!document.querySelector('.partida-tela .campo2d')", 15)))
    foto(cdp, "partida-resultado-2d")
    reg("G2 jogo a jogo: e o jogo do meu clube, no modo resultado (sem decisoes de intervalo, com 'Pular para o fim')", bool(cdp.ev(
        "!document.querySelector('.partida-tela .intervalo-nome, .partida-tela [aria-label*=Decisoes]') "
        "&& [...document.querySelectorAll('.partida-tela .ao-vivo-controles button')].some(b=>/Pular para o fim/.test(b.textContent))")))
    clicar_texto(cdp, ".partida-tela .ao-vivo-controles", "fim")
    reg("G2 jogo a jogo: no apito aparecem as estatisticas e o botao Fechar", bool(cdp.esperar(
        "!!document.querySelector('.partida-tela .partida-estat tr') && [...document.querySelectorAll('.partida-tela .modal-acoes button')].some(b=>/^Fechar/.test(b.textContent))", 15)))
    clicar_texto(cdp, ".partida-tela .modal-acoes", "^Fechar")
    reg("G2 jogo a jogo: Fechar volta ao Simular com o relato, o motivo 'seu clube jogou' e Simular mais", bool(cdp.esperar(
        "!document.querySelector('.partida-tela') && !document.querySelector('[aria-label=Simular]').hidden "
        "&& !!document.querySelector('.relato-jogo') && /seu clube jogou/.test(document.querySelector('.relato-fim').textContent) "
        "&& [...document.querySelectorAll('[aria-label=Simular] .modal-acoes button')].some(b=>/^Simular mais/.test(b.textContent))", 6)))
    cdp.ev("[...document.querySelectorAll('[aria-label=Simular] button')].find(b=>/Ver lance a lance/.test(b.textContent)).click()")
    reg("simular: o Ver lance a lance do detalhe abre a tela de novo e o Esc a fecha, voltando ao Simular", bool(cdp.esperar(
        "!!document.querySelector('.partida-tela')", 8)))
    cdp.tecla("Escape", "Escape", 27)
    cdp.esperar("!document.querySelector('.partida-tela') && !document.querySelector('[aria-label=Simular]').hidden", 6)
    reg("simular: o foco volta para o Simular (Esc seguinte o fecha, sem foco perdido atras dele)",
        bool(cdp.ev("!!document.activeElement.closest('[aria-label=Simular]')")))
    cdp.tecla("Escape", "Escape", 27)
    reg("simular: o Esc fecha o Simular", bool(cdp.esperar("!document.querySelector('[aria-label=Simular]')", 5)))


def simular_detalhado(cdp, url, largo=True):
    """G1a: o Simular guarda as partidas de cada semana; cada jogo do relato abre o detalhe (ao lado no PC, embaixo no
    celular), o resumo do pulo bate com a lista e o ultimo jogo ja vem aberto. So dado do relato e das partidas."""
    tag = "simular %s" % ("PC" if largo else "390")
    pronto = ("[...document.querySelectorAll('[aria-label=Simular] .modal-acoes button')].some(b=>/^Simular mais/.test(b.textContent))"
              " && document.querySelectorAll('.relato-jogo').length>=3")
    fim = False
    # o pulo pode parar cedo (lesao, proposta) ou fechar o Simular (a janela de transferencias abriu): refaz ate haver 3 jogos
    for _ in range(5):
        if cdp.ev("!!document.querySelector('[aria-label=Simular]')"):
            clicar_texto(cdp, "[aria-label=Simular] .modal-acoes", "^Simular mais")
        else:
            abrir_tela(cdp, url, "painel")
            cdp.esperar("!!document.querySelector('header.topo .topo-acoes')", 15)
            clicar_texto(cdp, "header.topo", "^Simular")
            cdp.esperar("!!document.querySelector('.ritmo')", 15)
            cdp.ev("""(()=>{const r=[...document.querySelectorAll('.ritmo:not(.desligada)')]; const l=r.find(x=>/1 m[eê]s/.test(x.textContent))||r[0]; l.querySelector('input').click()})()""")
            clicar_texto(cdp, "[aria-label=Simular] .modal-acoes", "^Simular$")
        cdp.esperar("[...document.querySelectorAll('[aria-label=Simular] .modal-acoes button')].some(b=>/^Parar/.test(b.textContent))", 10)
        cdp.esperar("!document.querySelector('[aria-label=Simular]') || [...document.querySelectorAll('[aria-label=Simular] .modal-acoes button')].some(b=>/^Simular mais/.test(b.textContent))", 120)
        if cdp.ev(pronto):
            fim = True
            break
    reg("%s: o pulo termina com pelo menos 3 jogos no relato" % tag, bool(fim))
    if not fim:
        return
    est = cdp.ev("""(()=>{const linhas=[...document.querySelectorAll('.relato-jogo')];
        let v=0,e=0,d=0,pro=0,contra=0;
        for(const l of linhas){const r=l.querySelector('.forma-badge').textContent.trim(); if(r==='V')v++; else if(r==='E')e++; else d++;
          const t=l.querySelector('.relato-placar').textContent.trim().split(' x ').map(Number); const eu=l.querySelector('.relato-time.eu');
          const meuLado=eu&&eu.classList.contains('fora')?1:0; pro+=t[meuLado]; contra+=t[1-meuLado];}
        const p=document.querySelector('.simular-pulo'); const m=p&&/(\\d+) jogos?.*?(\\d+)V (\\d+)E (\\d+)D.*?gols (\\d+) x (\\d+)/.exec(p.textContent);
        return {linhas:linhas.length, lista:[linhas.length,v,e,d,pro,contra], pulo:m?m.slice(1,7).map(Number):null,
                clicaveis:document.querySelectorAll('.relato-jogo.clicavel').length}})()""")
    reg("%s: o resumo do pulo (jogos, V/E/D e gols) bate com as linhas do relato" % tag,
        bool(est) and est["linhas"] > 1 and est["pulo"] == est["lista"], json.dumps(est))
    reg("%s: cada jogo do relato e clicavel (as partidas ficaram guardadas por semana, nao so as 5 ultimas)" % tag,
        bool(est) and est["clicaveis"] == est["linhas"], json.dumps(est))
    ult = cdp.ev("""(()=>{const l=[...document.querySelectorAll('.relato-jogo.clicavel')]; const a=document.querySelector('.relato-jogo.aberto');
        const d=document.querySelector('.simular-detalhe');
        return {aberto: !!a && l.indexOf(a)===l.length-1, detalhe: !!d, resumoDeBaixo: document.querySelectorAll('[aria-label=Simular] [aria-label="Ultima partida"]').length}})()""")
    reg("%s: o ultimo jogo ja vem aberto no detalhe (e o cartao antigo de baixo sumiu)" % tag,
        bool(ult) and ult["aberto"] and ult["detalhe"] and ult["resumoDeBaixo"] == 0, json.dumps(ult))
    # clicar no primeiro jogo: o detalhe passa a ser dele, so um fica marcado
    cdp.ev("document.querySelector('.relato-jogo.clicavel').click()")
    time.sleep(0.4)
    r = cdp.ev("""(()=>{const l=document.querySelector('.relato-jogo.clicavel'); const d=document.querySelector('.simular-detalhe');
        const t=[...l.querySelectorAll('.relato-time')].map(x=>x.textContent.trim()); const pl=l.querySelector('.relato-placar').textContent.trim();
        const dt=d?[...d.querySelectorAll('.partida-time-nome')].map(x=>x.textContent.trim()):[];
        const dp=d&&d.querySelector('.partida-placar .placar-numero')&&d.querySelector('.partida-placar .placar-numero').textContent.trim();
        return {times:t, placar:pl, dTimes:dt, dPlacar:dp, marcados:document.querySelectorAll('.relato-jogo[aria-pressed=true]').length,
                gols:!!d&&!!d.querySelector('.partida-lances'), posse:!!d&&/Posse/.test(d.textContent)}})()""")
    ok = bool(r) and r["times"] == r["dTimes"] and r["placar"] == r["dPlacar"] and r["marcados"] == 1 and r["gols"] and r["posse"]
    reg("%s: clicar no 1o jogo abre o detalhe dele (times, placar, lances e posse iguais) e so ele fica marcado" % tag, ok, json.dumps(r))
    # G1b: a posicao na tabela (so liga) no titulo da semana e a rodada inteira no detalhe do jogo aberto
    pos = cdp.ev("""(()=>{const sem=[...document.querySelectorAll('.relato-semana')]; let liga=0, certas=0;
        for(const s of sem){const t=s.querySelector('.relato-titulo').textContent; const comps=[...s.querySelectorAll('.relato-comp')].map(x=>x.textContent);
          const temLiga=comps.some(c=>/Brasileir[aã]o/.test(c)); const tem=/[0-9]+º de [0-9]+ [(][0-9]+ pontos?[)]/.test(t);
          if(temLiga){liga++; if(tem) certas++;} else if(!tem) certas++; else certas--;}
        return {semanas:sem.length, liga, certas, total:sem.length}})()""")
    reg("%s: o titulo da semana traz a posicao na liga (so quando houve jogo do Brasileirao)" % tag,
        bool(pos) and pos["certas"] == pos["total"], json.dumps(pos))
    rd = cdp.ev("""(()=>{const d=document.querySelector('.simular-detalhe'); const r=d&&d.querySelector('.simular-rodada'); if(!r) return null;
        const l=document.querySelector('.relato-jogo.clicavel'); const meu=[...r.querySelectorAll('li.eu')];
        const t=[...l.querySelectorAll('.relato-time')].map(x=>x.textContent.trim()); const pl=l.querySelector('.relato-placar').textContent.trim();
        const sp=meu[0]?[...meu[0].children].map(x=>x.textContent.trim()):[];
        return {jogos:r.querySelectorAll('li').length, meus:meu.length, times:t, placar:pl, rodadaTimes:[sp[0],sp[2]], rodadaPlacar:sp[1]}})()""")
    reg("%s: o detalhe mostra a rodada inteira (liga: 10 jogos) com o meu jogo igual ao do relato" % tag,
        bool(rd) and rd["jogos"] >= 2 and rd["meus"] == 1 and rd["times"] == rd["rodadaTimes"] and rd["placar"] == rd["rodadaPlacar"], json.dumps(rd))
    # semana com liga e copa: o jogo da copa nao mostra a rodada do Brasileirao
    cdp.ev("""(()=>{const l=[...document.querySelectorAll('.relato-jogo.clicavel')].find(x=>!/Brasileir[aã]o/.test(x.querySelector('.relato-comp').textContent)); if(l) l.click()})()""")
    time.sleep(0.3)
    cp = cdp.ev("""(()=>{const a=document.querySelector('.relato-jogo.aberto'); if(!a) return null;
        return {comp:a.querySelector('.relato-comp').textContent.trim(), rodada:!!document.querySelector('.simular-rodada'),
                titulo:(document.querySelector('.simular-rodada .painel-titulo')||{}).textContent||''}})()""")
    reg("%s: a rodada inteira so aparece no jogo da mesma competicao (jogo de copa nao a mostra)" % tag,
        bool(cp) and (bool(re.search("Brasileir[aã]o", cp["comp"])) == cp["rodada"]), json.dumps(cp))
    cdp.ev("document.querySelector('.relato-jogo.clicavel').click()")
    time.sleep(0.3)
    # teclado: Enter no 2o jogo
    cdp.ev("document.querySelectorAll('.relato-jogo.clicavel')[1].focus()")
    cdp.tecla("Enter", "Enter", 13)
    reg("%s: Enter num jogo (foco no teclado) abre o detalhe dele" % tag, bool(cdp.ev(
        "document.querySelectorAll('.relato-jogo.clicavel')[1].getAttribute('aria-pressed')==='true'")))
    lay = cdp.ev("""(()=>{const r=document.querySelector('.relato').getBoundingClientRect(), d=document.querySelector('.simular-detalhe').getBoundingClientRect();
        const m=document.querySelector('[aria-label=Simular] .modal').getBoundingClientRect();
        return {aoLado:r.right<=d.left+2, embaixo:r.bottom<=d.top+2, visivel:d.top<innerHeight&&d.bottom>0, modalDentro:m.left>=0&&m.right<=innerWidth&&m.top>=0&&m.bottom<=innerHeight+1,
                horizontal:Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth}})()""")
    if largo:
        reg("simular PC: o detalhe fica ao lado da lista e a janela cabe, sem rolagem horizontal",
            bool(lay) and lay["aoLado"] and lay["modalDentro"] and lay["horizontal"] <= 0, json.dumps(lay))
    else:
        reg("simular 390: o detalhe fica embaixo da lista, a janela rola ate ele ao clicar e cabe, sem rolagem horizontal",
            bool(lay) and lay["embaixo"] and not lay["aoLado"] and lay["visivel"] and lay["modalDentro"] and lay["horizontal"] <= 0, json.dumps(lay))
    foto(cdp, "simular-detalhe-%s" % ("pc" if largo else "390"))
    # assistir: o "Ver lance a lance" do detalhe abre a tela da partida daquele jogo
    cdp.ev("[...document.querySelectorAll('.simular-detalhe button')].find(b=>/Ver lance a lance/.test(b.textContent)).click()")
    reg("%s: Ver lance a lance (no detalhe do jogo aberto) abre a tela da partida desse jogo" % tag, bool(cdp.esperar(
        "(()=>{const t=document.querySelector('.partida-tela'); const l=document.querySelectorAll('.relato-jogo')[1]; "
        "return !!t&&!!l&&[...l.querySelectorAll('.relato-time')].every(x=>t.textContent.includes(x.textContent.trim()))})()", 8)))
    cdp.tecla("Escape", "Escape", 27)
    reg("%s: Esc volta ao Simular, com o relato e o mesmo jogo aberto" % tag, bool(cdp.esperar(
        "!document.querySelector('.partida-tela') && !!document.querySelector('.relato-jogo.aberto')", 6)))
    # Simular mais: o ultimo jogo do novo pulo tambem abre sozinho
    antes = cdp.ev("document.querySelectorAll('.relato-jogo').length")
    clicar_texto(cdp, "[aria-label=Simular] .modal-acoes", "^Simular mais")
    cdp.esperar("[...document.querySelectorAll('[aria-label=Simular] .modal-acoes button')].some(b=>/^Parar/.test(b.textContent))", 10)
    cdp.esperar("[...document.querySelectorAll('[aria-label=Simular] .modal-acoes button')].some(b=>/^Simular mais/.test(b.textContent))", 120)
    # "ultimo" = o ultimo jogo CLICAVEL (uma linha sem partida guardada nao abre detalhe; o pulo abre o ultimo que abre)
    n = cdp.ev("(()=>{const l=[...document.querySelectorAll('.relato-jogo')]; const c=l.filter(x=>x.classList.contains('clicavel')); const a=document.querySelector('.relato-jogo.aberto'); return {n:l.length, ultimo:!!a&&c.indexOf(a)===c.length-1}})()")
    reg("%s: Simular mais acumula o relato e o ultimo jogo do novo pulo abre sozinho" % tag,
        bool(n) and (n["n"] in (0, antes) or (n["n"] > antes and n["ultimo"])), json.dumps(n) + " antes=%s (0: a janela de transferencias abriu e fechou o Simular)" % antes)


def campo2d_celular(cdp, url):
    cdp.call("Page.addScriptToEvaluateOnNewDocument", source=GUARDAR_CHANCES)
    reg("2D 390: o jogo ao vivo abre", bool(abrir_jogo(cdp, url)))
    achou = cdp.esperar("!!document.querySelector('.jogo-ao-vivo .campo2d')", 20)
    reg("2D 390: o campo aparece (versao simplificada)", bool(achou))
    if not achou:
        return
    time.sleep(0.5)
    lay = layout_do_campo(cdp)
    reg("2D 390: campo inteiro na tela, em cima da lista, sem rolagem horizontal, aria-hidden e sem foco",
        bool(lay) and lay["dentro"] and lay["abaixo"] and lay["horizontal"] <= 0 and lay["aria"] == "true" and not lay["foco"], json.dumps(lay))
    foto(cdp, "campo2d-390")
    reg("2D 390: Simular, Avancar e Jogar (barra do pe) ficam travados enquanto a partida esta aberta",
        bool(cdp.ev("!!document.querySelector('.bt-jogo').closest('[inert]') && !!document.querySelector('.partida-tela')")))
    durs = [escolher_velocidade(cdp, v) for v in ("1x", "2x", "4x")]
    reg("2D 390: sem trajetoria em nenhuma velocidade (so troca de posicao)", all(d == "0s" for d in durs), str(durs))
    amostras = amostrar(cdp, ate_js="!document.querySelector('.ao-vivo-controles')", limite=40, passo=0.03)
    falha = conferir_amostras(amostras)
    reg("2D 390: sem o futuro e com o gol no minuto da lista e do placar (%d leituras)" % len(amostras),
        len(amostras) > 20 and falha is None, str(falha))
    foto(cdp, "campo2d-390-intervalo")
    terminar_jogo(cdp)


def _esperar_porta_livre(limite=20.0):
    """O navegador da secao anterior ainda pode estar fechando e segurando a porta
    do CDP: ligar nele derrubaria a conexao no meio da secao."""
    fim = time.time() + limite
    while time.time() < fim:
        try:
            urllib.request.urlopen("http://127.0.0.1:%d/json/version" % PORTA_CDP, timeout=1).read()
        except Exception:
            return
        time.sleep(0.3)


def com_navegador(secao, url, *args, viewport=(1280, 720, False)):
    """Um navegador novo por secao. Se ele cair no meio (acontece em maquina com
    pouca memoria) a secao repete uma vez; erro de JS vira falha, nao trava."""
    for tentativa in (1, 2):
        marca = len(RESULTADOS)
        _esperar_porta_livre()
        perfil = tempfile.mkdtemp(prefix="brasfut-cdp-")
        navegador = subprocess.Popen(
            [capturas._edge(), "--headless=new", "--disable-gpu", "--remote-debugging-port=%d" % PORTA_CDP,
             "--remote-allow-origins=*", "--user-data-dir=" + perfil, "about:blank"]
            + capturas.flags_do_sistema(),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cdp = None
        caiu = False
        try:
            cdp = cdp_min.conectar(PORTA_CDP)
            cdp.call("Page.enable")
            cdp.viewport(*viewport)
            secao(cdp, url, *args)
        except (ConnectionError, OSError) as e:
            caiu = True
            print("  (o navegador caiu em %s: %r)" % (secao.__name__, e), flush=True)
        except Exception as e:
            reg("ERRO em %s" % secao.__name__, False, repr(e)[:300])
        finally:
            if cdp:
                cdp.fechar()
            navegador.terminate()
            try:
                navegador.wait(timeout=10)
            except subprocess.TimeoutExpired:
                navegador.kill()
            shutil.rmtree(perfil, ignore_errors=True)
        if not caiu:
            return
        del RESULTADOS[marca:]
        if tentativa == 2:
            reg("ERRO em %s" % secao.__name__, False, "o navegador caiu duas vezes")
        else:
            print("  repetindo a secao %s" % secao.__name__, flush=True)


def main(args):
    global SALVAR
    secoes = SECOES
    if "--secoes" in args:
        secoes = args[args.index("--secoes") + 1].split(",")
        desconhecidas = [s for s in secoes if s not in SECOES]
        if desconhecidas:
            sys.exit("secao desconhecida: %s (validas: %s)" % (", ".join(desconhecidas), ", ".join(SECOES)))
    if "--salvar" in args:
        SALVAR = os.path.abspath(args[args.index("--salvar") + 1])
    pasta = capturas._copia_isolada()
    env = dict(os.environ, BRASFUT_PORTA=str(PORTA_JOGO))
    servidor = subprocess.Popen([sys.executable, "lancador_capturas.py"], cwd=pasta, env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = "http://127.0.0.1:%d/" % PORTA_JOGO
    inicio = time.time()
    try:
        capturas._esperar_servidor(url)
        capturas.abrir_carreira(url)
        if "pe" in secoes:
            com_navegador(barra_do_pe, url, viewport=(390, 844, True))
        if "mesa1280" in secoes:
            com_navegador(mesa_e_renovar, url, "1280", viewport=(1280, 720, False))
        if "mesa390" in secoes:
            com_navegador(mesa_e_renovar, url, "390", viewport=(390, 844, True))
        if "lista" in secoes:
            com_navegador(listas_com_painel, url, viewport=(1440, 900, False))
        if "lista390" in secoes:
            com_navegador(listas_no_celular, url, viewport=(390, 844, True))
        if "aposentadoria" in secoes:
            com_navegador(aposentados_na_tela, url)
        if "central390" in secoes:
            com_navegador(central_390, url, viewport=(390, 844, True))
        if "hub2col" in secoes:
            com_navegador(hub_duas_colunas, url, viewport=(700, 900, False))
            com_navegador(hub_duas_colunas, url, viewport=(900, 900, False))
        if "mosaico" in secoes:
            com_navegador(mosaico_de_competicoes, url)
        if "central" in secoes:
            com_navegador(central_mosaico, url)
            com_navegador(central_dados_do_jogo, url)
            com_navegador(central_dia_de_jogo, url)
        if "campo2d" in secoes:
            # joga partidas de verdade (a semana avanca): depois da central, antes do teclado
            com_navegador(campo2d_ao_vivo, url)
            com_navegador(campo2d_chave, url)
            com_navegador(campo2d_celular, url, viewport=(390, 844, True))
            com_navegador(replay_lance_a_lance, url)
        if "tela" in secoes:
            com_navegador(partida_em_tela, url)
        if "simular" in secoes:
            # joga um mes de verdade (a semana avanca): antes do teclado
            com_navegador(simular_detalhado, url, True)
            com_navegador(simular_detalhado, url, False, viewport=(390, 844, True))
        if "teclado" in secoes:
            # secoes curtas, cada uma com navegador proprio (o Edge desta maquina cai
            # depois de muita atividade); as duas ultimas avancam semanas
            for parte in (teclado_abas, teclado_campos, menu_de_tres_pontos, save_em_arquivo, pular_para_o_conteudo, teclado_espaco, teclado_clique):
                com_navegador(parte, url)
    finally:
        servidor.terminate()
        servidor.wait(timeout=10)
        shutil.rmtree(pasta, ignore_errors=True)
    falhas = [r for r in RESULTADOS if not r[1]]
    print("%d verificacoes, %d falhas (%.0fs)" % (len(RESULTADOS), len(falhas), time.time() - inicio))
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    main(sys.argv[1:])
