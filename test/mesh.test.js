import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { meshApi, sites } from '../mesh/edge.js'
import { closet, dailyOutfit, findOutfit, outfitSlug } from '../src/closet.js'

const origin = sites.closet[1]
const api = (path,env,init) => meshApi(new Request(origin+'/api/mesh/'+path,init), env,'closet')

test('every outfit survives the directory, old links and the login return path', async () => {
  const start = Date.parse('2026-12-30T00:00:00+09:00')
  const seen = new Set()
  const req = new Request(sites.school[1] + '/api/mesh/services')
  for (let i = 0; i < closet.length; i++) {
    const now = start + i * 86400000
    const item = dailyOutfit(now)
    assert.deepEqual(item, dailyOutfit(now + 86399999))
    const env = {DIRECTORY: {list: () => ({version:1,site:'school',items:[item]})}}
    const {entries} = await (await meshApi(req, env, 'school')).json()
    const href = new URL(entries.find(x => x.id === 'closet').href)
    const slug = href.searchParams.get('outfit')
    assert.match(slug, /^[a-z]{1,24}$/)
    const index = findOutfit(slug)
    const [code, title] = closet[index]
    assert.equal(findOutfit(code), index)
    assert.equal(outfitSlug(code), slug)
    assert.equal(item.detail, '오늘의 착장 · ' + title)
    seen.add(index)
  }
  assert.equal(seen.size, closet.length)
  assert.equal(findOutfit(null), -1)
  assert.equal(findOutfit('poloNavy/'), -1)
})

test('only the configured Cloudflare custom domain is an SSO client',async()=>{
  const config = JSON.parse(readFileSync(new URL('../wrangler.jsonc',import.meta.url)))
  assert.equal(config.routes[0].pattern,new URL(origin).hostname)
  assert.equal(config.services.find(x=>x.binding==='MAIL').entrypoint,'ClosetMail')
  assert.deepEqual(config.services.filter(x=>x.binding.startsWith('PEER_')).map(x=>x.binding),['PEER_ADIEU'])
  assert.equal(config.services.find(s=>s.binding==='DIRECTORY').entrypoint,'PublicDirectory')
  const {bindings}=JSON.parse(readFileSync(new URL('../directory/metadata.json',import.meta.url)))
  assert.equal(new Set(bindings.filter(x=>x.entrypoint==='MeshDirectory').map(s=>s.service)).size,4)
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
    DIRECTORY:{list(...args){
      assert.equal(args.length,0)
      return {version:1,site:'closet',items:[{id:'countdown',detail:'D-1',href:'https://example.invalid'},
        {id:'unknown',detail:'wrong identity'}]}
    }},
  }
  const result=await api('services',env,{headers:{Cookie:'private=value'}})
  const {entries}=await result.json()
  assert.equal(entries.length,4)
  assert.equal(entries.find(x=>x.id==='countdown').detail,'D-1')
  assert.equal(entries.filter(x=>x.detail===null).length,3)
  for (const x of entries) assert.equal(new URL(x.href).origin,sites[x.id][1])
  assert.match(result.headers.get('Cache-Control'),/no-store/)
})

test('missing, misrouted or incompatible directories leave all four fixed links and never ask for mail',async()=>{
  for(const value of [null,{version:2,site:'closet',items:[]},{version:1,site:'adieu',items:[{id:'school',detail:'unexpected'}]}]){
    const res=await api('services',{DIRECTORY:{list(){return value}}})
    const {entries,directory}=await res.json()
    assert.equal(entries.length,4)
    assert.deepEqual(directory,{version:0,live:0})
    assert(entries.every(x=>!x.detail && new URL(x.href).origin===sites[x.id][1]))
  }
})

test('a duplicate card, markup controls, and arbitrary properties do not cross the app boundary',async()=>{
  const items=[{id:'school',detail:'first'},{id:'school',detail:'second'},{id:'shore',detail:'x\ny'},
    {id:'adieu',detail:'편지',private:'never',href:'https://example.invalid'}]
  const {entries,directory}=await (await api('services',{DIRECTORY:{list:()=>({version:1,site:'closet',items})}})).json()
  assert.deepEqual(directory,{version:1,live:1})
  assert.deepEqual(entries.filter(item=>item.detail).map(item=>item.id),['adieu'])
  assert.doesNotMatch(JSON.stringify(entries),/never|example.invalid/)
})

test('the automatic directory deployment matches the offline RPC fixture and stays private',()=>{
  const read = name => JSON.parse(readFileSync(new URL('../directory/'+name,import.meta.url)))
  const meta = read('metadata.json')
  const config = read('wrangler.jsonc')
  assert.equal(config.name,'hanbom-gyobok-directory')
  assert.equal(config.workers_dev,false)
  assert.equal(config.preview_urls,false)
  assert.equal(config.routes,undefined)
  assert.equal(config.main,meta.main_module)
  assert.equal(config.compatibility_date,meta.compatibility_date)
  assert.deepEqual(config.vars,{SITE:'closet'})
  assert.deepEqual(meta.bindings,[
    {type:'plain_text',name:'SITE',text:config.vars.SITE},
    ...config.services.map(({binding,service,entrypoint})=>({type:'service',name:binding,service,entrypoint})),
  ])
})
