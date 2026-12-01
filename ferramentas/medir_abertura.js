// Roda DENTRO da pagina do dist-pages (ferramentas/medir_abertura.py injeta este arquivo): mede a abertura
// do motor (Pyodide) por partes e compara as saidas possiveis para abrir mais rapido (D2). Cada cenario sobe
// um Pyodide novo, como o Web Worker faz na primeira mensagem. Devolve um objeto com tempos em ms e
// tamanhos em bytes. Sem rede de verdade (servidor local): o download so aparece como TAMANHO.
(async () => {
  const base = location.origin + '/'
  const agora = () => performance.now()
  const R = { cenarios: {}, tamanhos: {} }
  const gz = async (bytes) => {
    const s = new Blob([bytes]).stream().pipeThrough(new CompressionStream('gzip'))
    return (await new Response(s).arrayBuffer()).byteLength
  }
  const lista = await (await fetch(base + 'motor/arquivos.json')).json()
  let t0 = agora()
  const fontes = await Promise.all(lista.arquivos.map(async (a) => {
    const r = await fetch(base + 'motor/py/' + a + '?v=' + lista.versao)
    return [a, new Uint8Array(await r.arrayBuffer())]
  }))
  R.baixar_py_local_ms = agora() - t0
  R.tamanhos.py_bytes = fontes.reduce((s, [, b]) => s + b.length, 0)
  R.tamanhos.py_gzip = (await Promise.all(fontes.map(([, b]) => gz(b)))).reduce((s, x) => s + x, 0)
  // o que o Pyodide ja custa de download hoje (gzip, como o GitHub Pages serve)
  const baixos = await Promise.all(['pyodide.asm.wasm', 'pyodide.asm.js', 'python_stdlib.zip', 'pyodide.mjs'].map(async (n) => {
    const b = new Uint8Array(await (await fetch(base + 'pyodide/' + n)).arrayBuffer())
    return [n, b.length, await gz(b)]
  }))
  R.tamanhos.pyodide_base = baixos

  const { loadPyodide } = await import(base + 'pyodide/pyodide.mjs')
  const subir = async (opcoes = {}) => {
    const t = agora()
    const py = await loadPyodide({ indexURL: base + 'pyodide/', stdout: () => {}, stderr: () => {}, ...opcoes })
    return [py, agora() - t]
  }
  const gravarArquivos = (py, itens, pasta) => {
    for (const [nome, bytes] of itens) {
      const destino = pasta + '/' + nome
      py.FS.mkdirTree(destino.slice(0, destino.lastIndexOf('/')))
      py.FS.writeFile(destino, bytes)
    }
  }
  // os imports do motor, um a um (a ordem respeita as dependencias: o 1o a importar paga o brasfut.py)
  const IMPORTS = ['dados_clubes', 'dados_mundo', 'brasfut', 'api.numeros', 'api.config', 'api.sessao', 'api.dto',
    'api.avanco', 'api.competicoes', 'api.campo', 'api.mercado', 'api.rotas', 'api.navegador']
  const importar = (py, caminho, extra = '') => JSON.parse(py.runPython(`
import sys, time, json
sys.path.insert(0, ${JSON.stringify(caminho)})
sys.dont_write_bytecode = True
${extra}
r = {}
for m in ${JSON.stringify(IMPORTS)}:
    a = time.perf_counter()
    __import__(m)
    r[m] = (time.perf_counter() - a) * 1000
a = time.perf_counter()
from api import navegador
navegador.iniciar('/brasfut/save')
r['iniciar'] = (time.perf_counter() - a) * 1000
json.dumps(r)
`))
  const soma = (o) => Object.values(o).reduce((s, x) => s + x, 0)

  // ---- 1) como o app abre hoje: .py a frio (compila brasfut.py de 770 KB a cada abertura)
  let [py, ms_pyodide] = await subir()
  py.FS.mkdirTree('/brasfut/save')
  t0 = agora()
  gravarArquivos(py, fontes, '/brasfut/codigo')
  const gravar_py = agora() - t0
  const imps = importar(py, '/brasfut/codigo')
  R.cenarios.frio = { pyodide_ms: ms_pyodide, gravar_py_ms: gravar_py, importar_ms: soma(imps), por_modulo: imps }

  // ---- gerar os .pyc com o proprio Python do Pyodide (mesma versao): unchecked-hash, sem mtime
  const versao_python = py.runPython('import sys; sys.version.split()[0]')
  R.versao_python = versao_python
  const gerar = JSON.parse(py.runPython(`
import py_compile, importlib.util, json, os, zipfile, io
raiz = '/brasfut/codigo'
saida = {}
zp = io.BytesIO()
zf_pyc = zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED)
for dp, _, nomes in os.walk(raiz):
    for n in nomes:
        if not n.endswith('.py'):
            continue
        p = os.path.join(dp, n)
        pyc = importlib.util.cache_from_source(p)
        py_compile.compile(p, cfile=pyc, doraise=True, invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
        saida[p] = pyc
        # no zip e sem fonte: <modulo>.pyc na mesma pasta
        rel = os.path.relpath(p, raiz)[:-3] + '.pyc'
        with open(pyc, 'rb') as f:
            zf_pyc.writestr(rel, f.read())
zf_pyc.close()
open('/tmp/motor-pyc.zip', 'wb').write(zp.getvalue())
json.dumps(saida)
`))
  const pycs = Object.entries(gerar).map(([fonte, pyc]) => [pyc, py.FS.readFile(pyc)])
  const zipPyc = py.FS.readFile('/tmp/motor-pyc.zip')
  R.tamanhos.pyc_bytes = pycs.reduce((s, [, b]) => s + b.length, 0)
  R.tamanhos.pyc_gzip = (await Promise.all(pycs.map(([, b]) => gz(b)))).reduce((s, x) => s + x, 0)
  R.tamanhos.zip_pyc_bytes = zipPyc.length
  // um save de verdade nao existe aqui: o snapshot abaixo parte do motor ja iniciado

  // ---- 2) .py + __pycache__/.pyc (unchecked-hash): o import nao compila
  ;[py, ms_pyodide] = await subir()
  py.FS.mkdirTree('/brasfut/save')
  t0 = agora()
  gravarArquivos(py, fontes, '/brasfut/codigo')
  for (const [pyc, bytes] of pycs) {
    const destino = pyc // ja vem como /brasfut/codigo/.../__pycache__/x.cpython-NNN.pyc
    py.FS.mkdirTree(destino.slice(0, destino.lastIndexOf('/')))
    py.FS.writeFile(destino, bytes)
  }
  const gravar_pyc = agora() - t0
  const imps2 = importar(py, '/brasfut/codigo')
  R.cenarios.py_e_pyc = { pyodide_ms: ms_pyodide, gravar_py_ms: gravar_pyc, importar_ms: soma(imps2), por_modulo: imps2 }

  // ---- 3) so .pyc sem fonte (menos bytes a baixar): brasfut.pyc ao lado, sem .py
  ;[py, ms_pyodide] = await subir()
  py.FS.mkdirTree('/brasfut/save')
  t0 = agora()
  for (const [pyc, bytes] of pycs) {
    const rel = pyc.replace('/brasfut/codigo/', '').replace(/__pycache__\//, '').replace(/\.cpython-\d+\.pyc$/, '.pyc')
    const destino = '/brasfut/codigo/' + rel
    py.FS.mkdirTree(destino.slice(0, destino.lastIndexOf('/')))
    py.FS.writeFile(destino, bytes)
  }
  const gravar_sem_fonte = agora() - t0
  const imps3 = importar(py, '/brasfut/codigo')
  R.cenarios.so_pyc = { pyodide_ms: ms_pyodide, gravar_py_ms: gravar_sem_fonte, importar_ms: soma(imps3), por_modulo: imps3 }

  // ---- 4) um zip importavel com os .pyc (1 download, zipimport)
  ;[py, ms_pyodide] = await subir()
  py.FS.mkdirTree('/brasfut/save')
  t0 = agora()
  py.FS.writeFile('/brasfut/motor.zip', zipPyc)
  const gravar_zip = agora() - t0
  const imps4 = importar(py, '/brasfut/motor.zip')
  R.cenarios.zip_pyc = { pyodide_ms: ms_pyodide, gravar_py_ms: gravar_zip, importar_ms: soma(imps4), por_modulo: imps4 }

  // ---- 5) snapshot da memoria do Pyodide com o motor ja importado (se esta versao suportar)
  try {
    const [pyS, msS] = await subir({ _makeSnapshot: true })
    pyS.FS.mkdirTree('/brasfut/save')
    gravarArquivos(pyS, fontes, '/brasfut/codigo')
    const impsS = importar(pyS, '/brasfut/codigo')
    t0 = agora()
    const snap = pyS.makeMemorySnapshot()
    const ms_fazer = agora() - t0
    R.tamanhos.snapshot_bytes = snap.length
    R.tamanhos.snapshot_gzip = await gz(snap)
    t0 = agora()
    const pyL = await loadPyodide({ indexURL: base + 'pyodide/', stdout: () => {}, stderr: () => {}, _loadSnapshot: snap })
    const ms_carregar = agora() - t0
    const ok = pyL.runPython('import sys; "brasfut" in sys.modules and "api.navegador" in sys.modules')
    // o motor restaurado responde um pedido de verdade? (cria carreira e le o estado)
    t0 = agora()
    const resp = JSON.parse(pyL.runPython(`
import json
from api import navegador
r = json.loads(navegador.pedido('GET', '/api/estado', None))
json.dumps({'status': r['status'], 'jogo': r['corpo'].get('jogo')})
`))
    R.cenarios.snapshot = { pyodide_mais_motor_ms: ms_carregar, fazer_ms: ms_fazer, motor_ja_importado: ok, primeiro_pedido: resp, primeiro_pedido_ms: agora() - t0 }
  } catch (e) {
    R.cenarios.snapshot = { erro: String(e && e.message || e).slice(0, 300) }
  }
  return JSON.stringify(R)
})()
