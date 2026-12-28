// Build a self-contained reader for local use. No HTTP server or remote CDN.
import { build } from 'esbuild'
import { readFileSync, readdirSync, mkdirSync, writeFileSync } from 'node:fs'
import { extname } from 'node:path'
const files = {}
const mimes = {
  '.pdf': 'application/pdf',
  '.svg': 'image/svg+xml',
  '.json': 'application/json',
  '.webp': 'image/webp',
  '.glb': 'model/gltf-binary',
}
for (const folder of ['previews', 'models', 'artwork']) {
  for (const name of readdirSync('public/' + folder)) {
    const file = '/' + folder + '/' + name
    files[file] = [
      mimes[extname(name)],
      readFileSync('public' + file, 'base64'),
    ]
  }
}
const result = await build({
  entryPoints: ['src/main.js'],
  format: 'esm',
  outfile: 'bundle.js',
  bundle: true,
  write: false,
  minify: true,
  loader: { '.woff2': 'dataurl', '.blend': 'dataurl', '.md': 'text' },
})
const code = result.outputFiles.find((f) => f.path.endsWith('.js')).text
const css = result.outputFiles.find((f) => f.path.endsWith('.css')).text
function unpack(items) {
  const urls = {}
  for (const [key, [type, text]] of Object.entries(items)) {
    Object.defineProperty(urls, key, {
      configurable: true,
      get() {
        const data = Uint8Array.fromBase64
          ? Uint8Array.fromBase64(text)
          : Uint8Array.from(atob(text), (c) => c.charCodeAt(0))
        const value = URL.createObjectURL(new Blob([data], { type }))
        Object.defineProperty(urls, key, { value })
        return value
      },
    })
  }
  globalThis.hanbomFiles = urls
}
const html = readFileSync('index.html', 'utf8')
  .replace(
    /\.\/(hanbom-[a-z]+\.svg)/g,
    (_, file) => 'data:image/svg+xml;base64,' + readFileSync(file, 'base64'),
  )
  .replace(
    /\/previews\/[\w]+\.webp/g,
    (key) => 'data:image/webp;base64,' + files[key][1],
  )
  .replace('</head>', () => '<style>' + css + '</style></head>')
  .replace(
    /<script type="module"[^<]+<\/script>/,
    () =>
      '<script type="module">(' +
      unpack.toString() +
      ')(' +
      JSON.stringify(files) +
      ');' +
      code.replaceAll('</script', '<\\/script') +
      '</script>',
  )
mkdirSync('offline', { recursive: true })
writeFileSync('offline/Hanbom.html', html)
