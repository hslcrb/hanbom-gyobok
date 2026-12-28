import { asset } from './files.js'
import '@fontsource-variable/noto-sans-kr'
import '@fontsource-variable/manrope'
import './style.css'
import {
  createIcons,
  Wind,
  Rotate3d,
  Camera,
  Check,
  RotateCcw,
  Download,
  Minus,
  Plus,
  Maximize,
  Minimize,
  Shirt,
  X,
  UsersRound,
  Mouse,
  BookOpenText,
} from 'lucide'
import journal from '../DEVLOG.md?raw'
import blend from '../Hanbom.blend?url'

const $ = (sel) => document.querySelector(sel)
const $$ = (sel) => document.querySelectorAll(sel)
const icons = () =>
  createIcons({
    icons: {
      Wind,
      Rotate3d,
      Camera,
      Check,
      RotateCcw,
      Download,
      Minus,
      Plus,
      Maximize,
      Minimize,
      Shirt,
      X,
      UsersRound,
      Mouse,
      BookOpenText,
    },
  })
const closet = [
  [
    'blazer',
    '동복 재킷',
    'Winter Uniform',
    '네이비 재킷과 베이지 하의에|와인색 넥타이와 리본을 매치했어요.',
    '24293e c2a28a 852440 fdfdfd',
  ],
  [
    'vest',
    '니트 조끼',
    'Knit Vest',
    '셔츠 위에 겹쳐 입는 브이넥 조끼예요.|목선과 밑단에 두 줄 배색을 넣었어요.',
    '74233c 4a5467 fdfdfd c2a28a',
  ],
  [
    'cardigan',
    '가디건',
    'Cardigan',
    '가볍게 여미는 단추와 골지 소맷단이|돋보이는 간절기 니트예요.',
    '74233c 4a5467 fdfdfd c2a28a',
  ],
  [
    'grey',
    '집업 재킷',
    'Zip Jacket',
    '회색 집업 안으로 조끼와 넥타이가|보이는 레이어드 스타일이에요.',
    'b3b7c0 74233c 4a5467 c2a28a',
  ],
  [
    'poloWhite',
    '흰색 생활복',
    'Summer Uniform',
    '흰색 반소매 폴로 셔츠에|체크무늬 칼라와 소맷단을 더했어요.',
    'fdfdfd 8d99ac 852440 c2a28a',
  ],
  [
    'poloNavy',
    '남색 생활복',
    'Summer Uniform',
    '네이비 폴로 셔츠에 체크무늬를 둘러|소매와 목선에 포인트를 줬어요.',
    '21263a 8d99ac 852440 c2a28a',
  ],
  [
    'track',
    '동계 체육복',
    'Winter Sportswear',
    '목을 감싸는 트랙 재킷과 긴 바지에|세 줄의 흰색 테이프를 덧댔어요.',
    '22253b 1c1e2d f4f4f6',
  ],
  [
    'tee',
    '하계 체육복',
    'Summer Sportswear',
    '어깨에 흰 줄이 들어간 반팔 티셔츠와|통이 넉넉한 반바지 조합이에요.',
    '1c1e2d f4f4f6',
  ],
]
let footwear = false,
  index = 0,
  person = 'both',
  view
const state = {
  spin: false,
  wind: !matchMedia('(prefers-reduced-motion: reduce)').matches,
}
const lower = (id) =>
  ['joggers', 'shorts'][index - 6] || (id === 'Yun' ? 'skirt' : 'trousers')
const files = () =>
  Object.fromEntries(
    ['Yun', 'Jun']
      .filter((id) => person === 'both' || person === id)
      .map((id) => [
        id,
        [
          id + '-head',
          id + '-body',
          id + '-' + closet[index][0],
          lower(id),
          id + '-court',
        ],
      ]),
  )

$('#count').textContent = closet.length
for (const [i, [code, label]] of closet.entries()) {
  const item = document.createElement('button')
  item.innerHTML =
    '<img src="' +
    asset('/previews/' + code + '.webp') +
    '" alt=""><span>' +
    label +
    '</span><i data-lucide="check"></i>'
  item.onclick = () => {
    index = i
    selectMode(false)
    update()
  }
  $('#clothes').append(item)
}
function selectMode(on) {
  if (footwear === on) return
  footwear = on
  view?.reset()
}
$('#shoes').onclick = () => {
  selectMode(!footwear)
  update()
}
function update() {
  const [, name, season, description, colors] = footwear
    ? [
        'court',
        '스니커즈',
        'VL Court Base · ID3711',
        '화이트 갑피와 블랙 세 줄 장식,|검 브라운 밑창을 돌려서 살펴보세요.',
        'f3f3f7 ccc6ba 19191e 654d41',
      ]
    : closet[index]
  $('#shoes').setAttribute('aria-pressed', footwear)
  $('#shoes').title = footwear ? '전신으로 돌아가기' : '스니커즈만 보기'
  $('#shoes').setAttribute('aria-label', $('#shoes').title)
  $('#wind').disabled = footwear
  $('h1').textContent = name
  $('#season').textContent = season
  $('#description').innerText = description.replace('|', '\n')
  $('#palette').innerHTML = colors
    .split(' ')
    .map(
      (hex) =>
        '<span title="#' + hex + '" style="background:#' + hex + '"></span>',
    )
    .join('')
  $$('#clothes button').forEach((b, i) =>
    b.setAttribute('aria-pressed', !footwear && i === index),
  )
  $$('.people button').forEach((b) =>
    b.setAttribute('aria-pressed', person === b.dataset.person),
  )
  view?.dress(
    footwear
      ? { court: [(person === 'Yun' ? 'Yun' : 'Jun') + '-court'] }
      : files(),
  )
}
function toggle(id, value) {
  state[id] = value
  $('#' + id).setAttribute('aria-checked', value)
}
for (const key of ['wind', 'spin']) {
  toggle(key, state[key])
  $('#' + key).onclick = () => toggle(key, !state[key])
}
$$('.people button').forEach(
  (b) =>
    (b.onclick = () => {
      person = b.dataset.person
      view?.reset()
      update()
    }),
)
function focus(on) {
  document.body.classList.toggle('focused', on)
  const label = on ? '원래 크기로' : '크게 보기'
  $('#focus').setAttribute('aria-label', label)
  $('#focus').title = label
  $('#focus').innerHTML =
    '<i data-lucide="' + (on ? 'minimize' : 'maximize') + '"></i>'
  icons()
}
$('#focus').onclick = () => focus(!document.body.classList.contains('focused'))
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && !$('dialog').open) {
    focus(false)
    if (footwear) {
      selectMode(false)
      update()
    }
  }
})

function show(title) {
  $('dialog h2').textContent = title
  $('#content').replaceChildren()
  $('dialog').showModal()
  $('dialog').scrollTop = 0
}
$('#journal').onclick = () => {
  show('개발기')
  for (const text of journal
    .split('\n')
    .filter((t) => t && !t.startsWith('# '))) {
    const el = document.createElement(text.startsWith('## ') ? 'h3' : 'p')
    el.textContent = text
      .replace(/^## /, '')
      .replaceAll(String.fromCharCode(96), '')
    $('#content').append(el)
  }
}
$('#download').onclick = () => {
  show('모델 다운로드')
  function link(url, name, caption, type) {
    const a = document.createElement('a')
    a.href = url
    a.download = name
    a.innerHTML =
      '<strong>' +
      caption +
      '</strong><small>' +
      type +
      '</small><i data-lucide="download"></i>'
    $('#content').append(a)
  }
  link(blend, 'Hanbom.blend', '전체 Blender 프로젝트', 'BLEND')
  if (footwear) {
    const model = person === 'Yun' ? 'Yun' : 'Jun'
    link(
      asset('/models/' + model + '-court.glb'),
      model + '-court.glb',
      'VL Court Base · ID3711',
      'GLB',
    )
    icons()
    return
  }
  for (const [id, list] of Object.entries(files())) {
    const title = document.createElement('h3')
    title.textContent =
      (id === 'Yun' ? '여학생' : '남학생') + ' · ' + closet[index][1]
    $('#content').append(title)
    list.forEach((file, i) =>
      link(
        asset('/models/' + file + '.glb'),
        file + '.glb',
        ['머리와 얼굴', '몸', '상의', '하의', '스니커즈'][i],
        'GLB',
      ),
    )
  }
  icons()
}
$('dialog').onclick = (e) => {
  if (e.target === $('dialog')) $('dialog').close()
}
update()
icons()
function notice(message = '') {
  $('#notice').textContent = message
}
try {
  const { studio } = await import('./studio.js')
  view = await studio($('#viewport'), state, notice, () =>
    toggle('spin', false),
  )
  $('#minus').onclick = () => view.zoom(1 / 1.2)
  $('#plus').onclick = () => view.zoom(1.2)
  $('#home').onclick = () => {
    if (footwear) {
      selectMode(false)
      update()
    } else view.reset()
  }
  $('#photo').onclick = () => view.save($('h1').textContent)
  update()
} catch (err) {
  console.error(err)
  notice('3D를 열 수 없습니다. WebGL 2 지원과 연결을 확인해 주세요.')
}
