import { field, showTravel } from './fabric.js'
import { asset } from './files.js'
import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const clamp = T.MathUtils.clamp
const loader = new GLTFLoader()
const cache = new Map()

// glTF primitives carrying multiple fabric slots may become child meshes.
async function piece(name) {
  if (!cache.has(name)) {
    const model = loader
      .loadAsync(asset('/models/' + name + '.glb'))
      .then(({ scene, animations }) => {
        scene.animations = animations
        scene.traverse((o) => {
          if (!o.isMesh) return
          if (o.morphTargetInfluences)
            o.userData.wind ??= o.parent.userData.wind
          const m = o.material
          if (o.userData.wind === 'yarn') m.onBeforeCompile = showTravel
          o.castShadow = !m.name.startsWith('Badge') && !name.endsWith('court')
          o.receiveShadow = true
          if (m.name.startsWith('Badge')) {
            m.alphaTest = 0.018
            m.transparent = true
            m.depthWrite = false
            m.forceSinglePass = true
          }
          if (m.name.startsWith('Metal')) m.metalness = 0.32
          if (m.sheen) m.sheen = 0.7
          if (m.normalMap) m.normalMap.anisotropy = 4
          // Thin ribbon tips cover fractions of a pixel at wardrobe scale.
          // Limit their glints under the small directional studio lights.
          if (/^Silk[_ ]hair/.test(m.name)) {
            m.anisotropy = 0.16
            m.specularIntensity = 0.15
            m.normalScale.multiplyScalar(0.72)
          }
          if (
            m.vertexColors &&
            name.endsWith('head') &&
            !/Cornea|Lips|Silk[_ ]hair/.test(m.name)
          )
            m.roughness = Math.max(0.48, m.roughness)
        })
        return scene
      })
      .catch((err) => {
        cache.delete(name)
        throw err
      })
    cache.set(name, model)
  }
  return (await cache.get(name)).clone()
}

function floor() {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 128
  const ctx = canvas.getContext('2d')
  const fade = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  fade.addColorStop(0, '#302738a8')
  fade.addColorStop(0.36, '#30273965')
  fade.addColorStop(0.7, '#35283b1c')
  fade.addColorStop(1, '#33293900')
  ctx.fillStyle = fade
  ctx.fillRect(0, 0, 128, 128)
  const map = new T.CanvasTexture(canvas)
  map.colorSpace = T.SRGBColorSpace
  const group = new T.Group()
  function blot(x, z, w, h, alpha) {
    const mat = new T.SpriteMaterial({ map, opacity: alpha, depthWrite: false })
    const patch = new T.Sprite(mat)
    patch.position.set(x, -0.003, z)
    patch.scale.set(w, h, 1)
    group.add(patch)
  }
  blot(0.055, -0.05, 0.93, 0.145, 0.31)
  for (let side of [-1, 1]) blot(side * 0.094, 0.065, 0.26, 0.055, 0.8)
  return group
}

export async function studio(el, state, notice, stop) {
  const wind = await fetch(asset('/models/wind.json')).then((r) => r.json())
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  el.append(renderer.domElement)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  const scene = new T.Scene()
  const camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.1, 20)
  const light = (color, power, x, y, z) => {
    const light = new T.DirectionalLight(color, power)
    light.position.set(x, y, z)
    scene.add(light)
    return light
  }
  scene.add(new T.HemisphereLight(0xfffcff, 0xe6dbe0, 1.33))
  const key = light(0xfff4ed, 1.91, -2.85, 4.1, 4)
  key.castShadow = true
  key.target.position.y = 0.92
  scene.add(key.target)
  Object.assign(key.shadow.camera, {
    left: -1.15,
    right: 1.15,
    top: 1.15,
    bottom: -1.15,
    near: 2,
    far: 9,
  })
  key.shadow.camera.updateProjectionMatrix()
  key.shadow.mapSize.set(2048, 2048)
  key.shadow.normalBias = 0.0018
  key.shadow.bias = -0.00011
  key.shadow.intensity = 0.65
  light(0xe5eeff, 0.67, 4, 0.7, 3)
  light(0xf1f1ff, 2.16, 1, 3, -3)
  const zoomLabel = document.querySelector('#zoom')
  const group = new T.Group()
  scene.add(group)
  const shade = floor()
  let yaw = 0,
    pitch = 0.068,
    amount = 1,
    size = 2,
    panX = 0,
    panY = 0
  let request = 0,
    meshes = [],
    dirty = true,
    last = 0,
    time = 0,
    force = Number(state.wind)
  let mode = 'wear',
    mixer,
    court = false,
    w,
    h
  function frame() {
    const half = clamp(1 / amount, 0.06, 1.25)
    size = court
      ? Math.max(0.46, (0.52 * h) / w) * half
      : Math.max(group.children.length === 1 ? 1.92 : 1.96, (1.36 * h) / w) *
        half
    if (mode === 'portrait') {
      // Frame the faces between the toolbars and leave breathing room above the hair.
      size =
        (group.children.length > 1
          ? Math.max(0.56, (1.09 * h) / w)
          : Math.max(0.445, (0.36 * h) / w)) * half
    }
    if (mode === 'loom') size = Math.max(1.34, (1.37 * h) / w) * half
    if (['front', 'back', 'sleeve'].includes(mode))
      size = Math.max(0.78, (0.72 * h) / w) * half
    const sw = (size * w) / h
    camera.left = -sw / 2
    camera.right = sw / 2
    camera.top = size / 2
    camera.bottom = -size / 2
    const cx = clamp(panX, -0.75, 0.75)
    const cy =
      mode === 'loom'
        ? panY
        : mode === 'portrait'
          ? (group.children.length === 1
              ? group.children[0].name === 'Yun'
                ? 1.495
                : 1.58
              : 1.488) + panY
          : mode === 'wear' || mode === 'field' || court
            ? court
              ? 0.05 + panY
              : clamp(
                  (group.children.length === 1 &&
                  group.children[0].name === 'Yun'
                    ? 0.83
                    : 0.88) + panY,
                  0.05,
                  1.7,
                )
            : 1.11 + panY
    camera.position.set(cx, cy + 5 * Math.sin(pitch), 5 * Math.cos(pitch))
    camera.lookAt(cx, cy, 0)
    camera.updateProjectionMatrix()
    zoomLabel.textContent = Math.round(amount * 100) + '%'
    dirty = true
  }
  new ResizeObserver(() => {
    w = el.clientWidth
    h = el.clientHeight
    if (!w || !h) return
    renderer.setSize(w, h, false)
    frame()
  }).observe(el)

  async function dress(files, nextMode, year) {
    const token = ++request
    const timer = setTimeout(() => {
      if (request === token) notice('모델 불러오는 중…')
    }, 350)
    try {
      const people = await Promise.all(
        Object.entries(files).map(async ([id, list]) => {
          const root = new T.Group()
          root.name = id
          const parts = await Promise.all(list.map(piece))
          root.add(...parts)
          if (id === 'court') {
            parts[0].position.z = -0.063
          } else if (['wear', 'field', 'portrait'].includes(nextMode))
            root.add(shade.clone())
          for (const part of parts)
            part.traverse((o) => {
              if (/^Year(24|25)/.test(o.name)) {
                o.scale.setScalar(1)
                o.visible = o.name.startsWith('Year' + year)
              }
            })
          const spacing = nextMode === 'portrait' ? 0.247 : 0.335
          root.position.x =
            Object.keys(files).length === 1
              ? 0
              : id === 'Yun'
                ? -spacing
                : spacing
          root.scale.setScalar(id === 'loom' ? 100 : id === 'Jun' ? 1.055 : 1)
          return root
        }),
      )
      if (token !== request) return
      const changed = mode !== nextMode
      mode = nextMode
      if (changed) {
        const floor = mode === 'portrait' && w * h < 2200000 ? 1.4 : 1
        renderer.setPixelRatio(Math.min(Math.max(devicePixelRatio, floor), 2))
      }
      court = mode === 'court'
      field.value = mode === 'field'
      key.castShadow = !field.value && !court && mode !== 'loom'
      mixer = null
      if (mode === 'loom') {
        const swatch = people[0].children[0]
        mixer = new T.AnimationMixer(swatch)
        mixer.clipAction(swatch.animations[0]).play()
      }
      if (changed || mode !== 'wear') reset()
      el.dataset.mode = mode
      el.dataset.loaded = Object.values(files).flat().join(' ')
      group.clear().add(...people)
      meshes = []
      group.traverse((o) => {
        if (o.morphTargetInfluences && o.userData.wind) meshes.push(o)
      })
      frame()
      draw()
      document.querySelector('#poster')?.remove()
      notice()
    } catch (error) {
      if (request === token)
        notice('모델을 불러오지 못했습니다. 의상을 다시 선택해 주세요.')
      console.error(error)
    } finally {
      clearTimeout(timer)
    }
  }

  function draw() {
    for (const root of group.children) {
      root.rotation.y = yaw - root.position.x * 0.39
    }
    for (const mesh of meshes) {
      const track = wind[mesh.userData.wind]
      const t = (time * 24) % (track.length - 1)
      const i = Math.floor(t)
      for (let k = 0; k < mesh.morphTargetInfluences.length; k++) {
        mesh.morphTargetInfluences[k] =
          T.MathUtils.lerp(track[i][k], track[i + 1][k], t - i) *
          (field.value ? 1 : force)
      }
    }
    renderer.render(scene, camera)
    dirty = false
  }
  function animate(now) {
    requestAnimationFrame(animate)
    if (!w || !h || document.hidden || now - last < 1000 / 48) return
    const dt = Math.min(0.1, (now - last) / 1000)
    last = now
    if (document.querySelector('dialog[open], mesh-inbox[open]')) return
    if (state.spin) yaw += dt * 0.48
    if (state.wind) mixer?.update(dt)
    if (state.wind || (!field.value && force > 0.001)) time += dt
    if (!dirty && !state.spin && (court || (!state.wind && force === 0))) return
    force = T.MathUtils.damp(force, Number(state.wind), 7, dt)
    if (force < 0.001) force = 0
    draw()
  }
  requestAnimationFrame(animate)
  function zoom(factor, x = 0.5, y = 0.5) {
    const prev = amount
    amount = clamp(amount * factor, 0.8, 16)
    const diff = size * (1 - prev / amount)
    panX += ((x - 0.5) * diff * w) / h
    panY += (0.5 - y) * diff
    if (amount <= 1) {
      panX = 0
      panY = 0
    }
    panX = clamp(panX, -0.72, 0.72)
    panY = clamp(panY, -0.82, 0.82)
    frame()
  }
  function reset() {
    stop()
    panX = panY = 0
    yaw =
      {
        court: -0.98,
        front: 0,
        back: Math.PI,
        sleeve: -Math.PI * 0.5,
        loom: -0.22,
      }[mode] ?? 0
    pitch = court ? 0.36 : ['wear', 'field'].includes(mode) ? 0.068 : 0
    amount = 1
    frame()
  }
  el.addEventListener(
    'wheel',
    (e) => {
      e.preventDefault()
      const rect = el.getBoundingClientRect()
      zoom(
        Math.exp(-e.deltaY * 0.0016),
        (e.clientX - rect.left) / w,
        (e.clientY - rect.top) / h,
      )
    },
    { passive: false },
  )
  const pointers = new Map()
  const distance = () => {
    const [a, b] = pointers.values()
    return Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY)
  }
  el.onpointerdown = (e) => {
    el.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId, e)
    stop()
  }
  el.oncontextmenu = (e) => e.preventDefault()
  el.onlostpointercapture = (e) => pointers.delete(e.pointerId)
  el.onpointermove = (e) => {
    const prev = pointers.get(e.pointerId)
    if (!prev) return
    const dx = e.clientX - prev.clientX,
      dy = e.clientY - prev.clientY
    const dist = pointers.size === 2 ? distance() : 0
    pointers.set(e.pointerId, e)
    if (dist) {
      const [a, b] = pointers.values()
      const rect = el.getBoundingClientRect()
      zoom(
        distance() / dist,
        ((a.clientX + b.clientX) / 2 - rect.left) / w,
        ((a.clientY + b.clientY) / 2 - rect.top) / h,
      )
    }
    if (dist || e.shiftKey || e.buttons === 2) {
      panX = clamp(panX - (dx * size) / h / (dist ? 2 : 1), -0.72, 0.72)
      panY = clamp(panY + (dy * size) / h / (dist ? 2 : 1), -0.82, 0.82)
    } else {
      yaw += dx * 0.009
      if (!['wear', 'field', 'portrait'].includes(mode) && amount <= 1.05)
        pitch = clamp(pitch + dy * 0.009, -1.56, 1.56)
      else if (amount > 1.05) panY = clamp(panY + (dy * size) / h, -0.82, 0.82)
      else pitch = clamp(pitch + 0.004 * dy, 0, 0.45)
    }
    frame()
  }
  el.ondblclick = reset
  el.onkeydown = (e) => {
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      stop()
      yaw += e.key === 'ArrowLeft' ? -0.15 : 0.15
      dirty = true
    }
    if (e.key === '+') zoom(1.2)
    if (e.key === '-') zoom(1 / 1.2)
    if (e.key === 'Home') reset()
  }
  function save(name) {
    const canvas = document.createElement('canvas')
    canvas.width = renderer.domElement.width
    canvas.height = renderer.domElement.height
    const ctx = canvas.getContext('2d')
    ctx.fillStyle = '#f3f3f7'
    ctx.fillRect(0, 0, canvas.width, canvas.height)
    draw()
    ctx.drawImage(renderer.domElement, 0, 0)
    const a = document.createElement('a')
    a.download = '한봄고등학교-' + name + '.png'
    a.href = canvas.toDataURL()
    a.click()
  }
  return { dress, zoom, reset, save }
}
