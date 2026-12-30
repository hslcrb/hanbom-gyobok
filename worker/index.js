import { WorkerEntrypoint } from 'cloudflare:workers'
import { meshApi, fail } from '../mesh/edge.js'
import { dailyOutfit } from '../src/closet.js'

export class MeshDirectory extends WorkerEntrypoint {
  highlight() {
    return dailyOutfit()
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
