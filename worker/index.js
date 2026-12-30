import { WorkerEntrypoint } from 'cloudflare:workers'
import { meshApi, fail } from '../mesh/edge.js'
import { closet } from '../src/closet.js'

export class MeshDirectory extends WorkerEntrypoint {
  highlight() {
    const today = Math.floor((Date.now() + 9 * 3600000) / 86400000)
    const [outfit, title] = closet[today % closet.length]
    return {id:'closet', outfit, detail:'오늘의 착장 · ' + title}
  }
}

export default {
  async fetch(request, env) {
    const {pathname} = new URL(request.url)
    if (pathname.startsWith('/api/mesh/')) return meshApi(request, env, 'closet')
    if (pathname.startsWith('/api/')) return fail(404)
    return env.ASSETS.fetch(request)
  }
}
