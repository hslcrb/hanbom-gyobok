import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { meshApi, sites } from '../mesh/edge.js'
import { closet } from '../src/closet.js'

const origin = sites.closet[1]
const api = (path,env,init) => meshApi(new Request(origin+'/api/mesh/'+path,init), env,'closet')

test('only the configured Cloudflare custom domain is an SSO client',async()=>{
  const config = JSON.parse(readFileSync(new URL('../wrangler.jsonc',import.meta.url)))
  assert.equal(config.routes[0].pattern,new URL(origin).hostname)
  assert.equal(config.services.find(x=>x.binding==='MAIL').entrypoint,'ClosetMail')
  assert.equal(new Set(config.services.filter(x=>x.binding.startsWith('PEER_')).map(s=>s.service)).size,4)
  assert.equal((await meshApi(new Request('https://hslcrb.github.io/api/mesh/login'),{},'closet')).status,403)
  assert(closet.length > 0 && closet.every(x=>x[0] && x[1]))
})

test('an unavailable identity service never redirects an anonymous visit',async()=>{
  const env = {MAIL:{}, PEER_ADIEU:{highlight(){throw Error('unavailable')}}}
  assert.deepEqual(await (await api('session',env)).json(),{signedIn:false,enabled:false})
  assert.equal((await api('letters',env)).status,401)
  assert.equal((await api('letters',env,{method:'POST',headers:{Origin:sites.school[1]}})).status,403)
})

test('live service descriptions are isolated, with fixed destinations and no request forwarding',async()=>{
  const env = {
    PEER_COUNTDOWN:{highlight(...args){assert.equal(args.length,0);return {id:'countdown',detail:'D-1',href:'https://example.invalid'}}},
    PEER_SHORE:{highlight(){throw Error('unavailable')}},
    PEER_SCHOOL:{highlight(){return {id:'adieu',detail:'wrong identity'}}},
  }
  const result=await api('services',env,{headers:{Cookie:'private=value'}})
  const {entries}=await result.json()
  assert.equal(entries.length,4)
  assert.equal(entries.find(x=>x.id==='countdown').detail,'D-1')
  assert.equal(entries.filter(x=>x.detail===null).length,3)
  for (const x of entries) assert.equal(new URL(x.href).origin,sites[x.id][1])
  assert.match(result.headers.get('Cache-Control'),/no-store/)
})
