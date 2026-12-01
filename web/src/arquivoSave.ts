// O save como arquivo, para levar a carreira entre aparelhos (D6). O Python fala em base64
// (`/api/save/exportar` e `/api/save/importar`); aqui o navegador baixa e le o arquivo.

/** Baixa o arquivo que /api/save/exportar mandou (o save em gzip). */
export function baixarSave(r: { arquivo: string; dados: string }) {
  const bin = atob(r.dados)
  const bytes = new Uint8Array(bin.length)
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i)
  const url = URL.createObjectURL(new Blob([bytes], { type: 'application/gzip' }))
  const a = document.createElement('a')
  a.href = url
  a.download = r.arquivo
  document.body.appendChild(a)
  a.click()
  a.remove()
  window.setTimeout(() => URL.revokeObjectURL(url), 2000)
}

/** O arquivo escolhido em base64, como /api/save/importar espera (gzip do save ou o JSON dele). */
export function lerSave(arquivo: File): Promise<string> {
  return new Promise((ok, falha) => {
    const leitor = new FileReader()
    leitor.onerror = () => falha(new Error('Nao deu para ler esse arquivo.'))
    leitor.onload = () => ok(String(leitor.result).split(',')[1] ?? '')
    leitor.readAsDataURL(arquivo)
  })
}
