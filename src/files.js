// The optional standalone bundle creates object URLs for the embedded files.
export function asset(path) {
  return globalThis.hanbomFiles?.[path] || path
}
