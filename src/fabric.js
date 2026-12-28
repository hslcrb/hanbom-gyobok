import { asset } from './files.js'

// Relative morph targets store the displacement in metres. Measure the same
// deformed positions used for rendering, including each person's root scale.
export const field = { value: false }
export function showTravel(shader) {
  shader.uniforms.uTravel = field
  shader.vertexShader =
    'varying float vTravel;\n' +
    shader.vertexShader.replace(
      '#include <morphtarget_vertex>',
      `#include <morphtarget_vertex>
       vTravel = 1000.0 * length(mat3(modelMatrix) * (transformed - position));`,
    )
  shader.fragmentShader =
    'varying float vTravel; uniform bool uTravel;\n' +
    shader.fragmentShader.replace(
      '#include <opaque_fragment>',
      `if (uTravel) {
         float s = clamp(vTravel / 6.0, 0.0, 1.0);
         vec3 cold = mix(vec3(.021,.029,.105), vec3(.018,.545,.66), smoothstep(0.,.34,s));
         vec3 warm = mix(vec3(1.,.676,.107), vec3(.91,.044,.089), smoothstep(.67,1.,s));
         outgoingLight = mix(cold,warm,smoothstep(.34,.67,s)) * (.67+.33*abs(normal.z));
       }
       #include <opaque_fragment>`,
    )
}

const kind = { twill: '능직', plain: '평직', satin: '수자직', loop: '편물' }
const format = (number) => number.toLocaleString('ko-KR')
let data
// Inspect an actual pair of crossing yarns from the precomputed panel.
// The graph shows relative motion, before the final contact envelope.
function trace(report) {
  const { probe, panels } = report
  const { um, first } = probe
  const panel = panels[probe.index]
  const values = Array.from({ length: 193 }, (_, i) =>
    um.reduce((sum, [a, b], j) => {
      const t = (2 * Math.PI * (2 * j + 1) * i) / 192
      const delta = (s) => s[0][6][6] - s[1][6][6]
      return sum + delta(a) * Math.cos(t) + delta(b) * Math.sin(t)
    }, 0),
  )
  const maximum = Math.max(...values.map(Math.abs))
  const limit = Math.max(1, maximum)
  const points = values
    .map((v, i) => `${12 + i * 2},${58 - (v * 43) / limit}`)
    .join(' ')
  return `<p>${kind[panel.weave]} · 실 간격 ${panel.pitchMM.map((v) => v.toFixed(2)).join(' × ')} mm</p>
    <svg class="wave" viewBox="0 0 408 137" role="img" aria-label="8초간 두 실의 상대 변위">
      <path d="M12 58H396 M108 13V104 M204 13V104 M300 13V104" stroke="#dedee7" stroke-width="1"/>
      <polyline fill="none" stroke="#a62052" stroke-width="2.2" points="${points}"/>
      <g font-size="13" fill="#575765"><text x="12" y="125">0초</text><text x="204" y="125" text-anchor="middle">4초</text>
      <text x="396" y="125" text-anchor="end">8초</text></g>
    </svg>
    <p>주 패널의 ${first[0] + 7}행 ${first[1] + 7}열에서 두 실의 상대 변위는 최대 ${maximum.toFixed(1)} μm입니다.</p>`
}

export async function inspect(content, sets) {
  const msg = document.createElement('p')
  msg.textContent = '착장 계산 결과를 읽고 있습니다.'
  content.append(msg)
  try {
    data ??= await fetch(asset('/models/fabric.json')).then((res) => res.json())
    if (!msg.isConnected) return
    const entries = []
    for (const [person, files] of Object.entries(sets)) {
      const label = person === 'Yun' ? '윤' : '준'
      for (const [i, key] of [files[2], files[3], files[5]].entries()) {
        entries.push({
          label: label + ' · ' + ['상의', '하의', '양말'][i],
          key,
        })
      }
    }
    const select = document.createElement('select')
    select.setAttribute('aria-label', '옷 선택')
    for (const { key, label } of entries) select.add(new Option(label, key))
    const card = document.createElement('div')
    content.replaceChildren(select, card)
    select.onchange = () => {
      const report = data[select.value]
      card.innerHTML = `
        <h3>실 교차점과 편물 연결점 ${format(report.crossings)}곳</h3>
        <p>계산한 원단 패널 ${format(report.panels.length)}개 · 8초 반복</p>
        <h3>두 실 사이의 움직임</h3>
        ${trace(report)}
        <p>그래프는 원단에서 계산한 한 지점의 상대 운동입니다. 전신 색상은 옷이 몸에 닿는 범위를 고려한 뒤 정지 위치에서 이동한 거리입니다.</p>
        <p>실 간격과 탄성은 재질별 추정값입니다. 직물은 날실과 씨실을, 편물은 서로 맞물린 코의 두 방향을 계산했습니다.</p>`
    }
    select.onchange()
    const save = document.createElement('a')
    save.href = asset('/models/fabric.json')
    save.textContent = '전체 패널 계산 기록 저장 · JSON'
    save.download = 'fabric.json'
    content.append(save)
  } catch {
    msg.textContent = '계산 기록을 불러오지 못했습니다.'
  }
}
