// Resolve assets from the project directory even on GitHub Pages subpaths.
// The single-file edition substitutes its own in-memory object URLs.
export function asset(path) {
  return (
    globalThis.hanbomFiles?.[path] ?? new URL('.' + path, document.baseURI).href
  )
}
