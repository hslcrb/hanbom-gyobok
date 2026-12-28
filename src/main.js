import { inspect } from './fabric.js'
import { asset } from './files.js'
import '@fontsource-variable/noto-sans-kr'
import '@fontsource-variable/manrope'
import './style.css'
import {
  createIcons,
  Wind,
  ScanFace,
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
import loomBlend from '../Loom.blend?url'
import blend from '../Hanbom.blend?url'

const $ = (sel) => document.querySelector(sel)
const $$ = (sel) => document.querySelectorAll(sel)
const icons = () =>
  createIcons({
    icons: {
      Wind,
      ScanFace,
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
    'school',
    '크림슨 학잠',
    'School Jacket',
    '전교생이 입는 크림슨 학잠이에요.|등판에는 방패형 교표를 수놓았어요.',
    '68101e f6f5f4 b01846 d4d3d4',
  ],
  [
    'council',
    '학생자치회 과잠',
    'Student Council',
    '학생자치회 전용 블랙 과잠이에요.|등판에 월계수와 원형 문장이 있어요.',
    '111115 f6f5f4 b01846 d4d3d4',
  ],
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
  mode = 'wear',
  year = '25',
  index = 1,
  person = 'both',
  view
const query = new URLSearchParams(location.search)
const outfit = closet.findIndex(([code]) => code === query.get('outfit'))
if (outfit !== -1) index = outfit
if (
  [
    'front',
    'back',
    'wear',
    'portrait',
    'field',
    'loom',
    'sleeve',
    'court',
  ].includes(query.get('view'))
) {
  mode = query.get('view')
  footwear = mode === 'court'
}
if (['Yun', 'Jun'].includes(query.get('person'))) person = query.get('person')
if (query.get('year') === '24') year = '24'
const state = {
  spin: false,
  wind: !matchMedia('(prefers-reduced-motion: reduce)').matches,
}
const lower = (id) =>
  ({ track: 'joggers', tee: 'shorts' })[closet[index][0]] ||
  (id === 'Yun' ? 'skirt' : 'trousers')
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
          id + '-socks',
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
    if (footwear || mode === 'loom' || (mode === 'sleeve' && index > 1))
      selectMode(false)
    update()
  }
  $('#clothes').append(item)
}
function setMode(value) {
  footwear = value === 'court'
  mode = value
  view?.reset()
  update()
}
$$('#views button').forEach((b) => (b.onclick = () => setMode(b.dataset.view)))
$('#measure').onclick = () => {
  show('착장의 실 단위 계산')
  inspect($('#content'), files())
}
$('#portrait').onclick = () => {
  const next = mode === 'portrait' ? 'wear' : 'portrait'
  if (next === 'portrait' && person === 'both' && innerWidth < 760)
    person = 'Yun'
  footwear = false
  setMode(next)
}
$('#year').onclick = () => {
  year = year === '25' ? '24' : '25'
  setMode('sleeve')
}
$('#art').onclick = () => {
  const code = closet[index][0]
  show(closet[index][1] + ' · 자수 도안')
  const img = document.createElement('img')
  img.className = 'sheet'
  img.src = asset('/artwork/' + code + '.svg')
  img.alt =
    code === 'school' ? 'HANBOM과 방패형 교표' : 'HANBOM과 학생자치회 원형 문장'
  img.style.background = code === 'school' ? '#68101e' : '#111115'
  const download = document.createElement('a')
  download.href = img.src
  download.download = code + '.svg'
  download.textContent = '등판 SVG 저장'
  const pdf = download.cloneNode()
  pdf.href = asset('/artwork/Hanbom.pdf')
  pdf.download = 'Hanbom.pdf'
  pdf.textContent = '두 등판과 자수 작도 PDF 저장'
  $('#content').append(img, pdf, download)
  const detail = document.createElement('img')
  detail.src = asset('/artwork/details.svg')
  detail.className = 'sheet'
  detail.alt = '왼쪽 가슴 H와 양 소매의 숫자 및 학교 교표'
  $('#content').append(detail)
  const other = download.cloneNode()
  other.href = detail.src
  other.download = 'details.svg'
  other.textContent = '앞면과 소매 SVG 저장'
  $('#content').append(other)
}
function selectMode(on) {
  mode = on ? 'court' : 'wear'

  footwear = on
  view?.reset()
}
$('#shoes').onclick = () => {
  selectMode(!footwear)
  update()
}
function update() {
  const [, name, season, description, colors] =
    mode === 'loom'
      ? [
          'loom',
          '능직 조직',
          'Twill · 2 / 2',
          '가로와 세로로 실 18가닥씩 엮은|1cm 직물의 움직임을 살펴보세요.',
          '68101e 941f38',
        ]
      : footwear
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
  const windTitle = mode === 'field' ? '변위 재생' : '바람 효과'
  $('#wind span').textContent = windTitle
  $('#wind').setAttribute('aria-label', windTitle)
  $('#wind').title = windTitle
  $('#portrait').setAttribute('aria-pressed', mode === 'portrait')
  $('#portrait').title = mode === 'portrait' ? '전신으로 돌아가기' : '얼굴 확대'
  $('#portrait').setAttribute('aria-label', $('#portrait').title)
  $('#measure').hidden = mode !== 'field'
  $('#patches').hidden =
    index > 1 || footwear || ['loom', 'field', 'portrait'].includes(mode)
  $('#year').textContent = '소매 ' + year
  $('#intro').classList.toggle('long', name.length > 6)
  $$('#views button').forEach((b) =>
    b.setAttribute('aria-pressed', b.dataset.view === mode),
  )
  $$('.people button').forEach((b) => (b.disabled = mode === 'loom'))

  $('h1').textContent = name
  $('#season').textContent = footwear
    ? 'ID3711 · ' + (person === 'Yun' ? '윤 235 mm' : '준 265 mm')
    : season
  $('#description').innerText =
    mode === 'field'
      ? '색상은 정지 위치에서 옷이\n이동한 거리를 나타내요.'
      : description.replace('|', '\n')
  $('#palette').style.display = mode === 'field' ? 'none' : ''
  $('#palette').innerHTML = colors
    .split(' ')
    .map(
      (hex) =>
        '<span title="#' + hex + '" style="background:#' + hex + '"></span>',
    )
    .join('')
  $$('#clothes button').forEach((b, i) =>
    b.setAttribute('aria-pressed', !footwear && mode !== 'loom' && i === index),
  )
  $$('.people button').forEach((b) =>
    b.setAttribute('aria-pressed', person === b.dataset.person),
  )
  if (location.protocol === 'http:' || location.protocol === 'https:') {
    const url = new URL(location.href)
    url.searchParams.set('view', mode)
    url.searchParams.set('outfit', closet[index][0])
    url.searchParams.set('year', year)
    url.searchParams.set('person', person)
    history.replaceState(null, '', url)
  }
  const id = person === 'Jun' ? 'Jun' : 'Yun'
  const set = ['wear', 'field', 'portrait'].includes(mode)
    ? files()
    : mode === 'loom'
      ? { loom: ['loom'] }
      : footwear
        ? { court: [(person === 'Yun' ? 'Yun' : 'Jun') + '-court'] }
        : { garment: [id + '-' + closet[index][0]] }
  view?.dress(set, mode, year)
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
    if (mode !== 'wear') {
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
  link(loomBlend, 'Loom.blend', '능직 조직 시뮬레이션', 'BLEND')
  if (mode === 'loom') {
    link(asset('/models/loom.glb'), 'loom.glb', '실 36가닥의 움직임', 'GLB')
    icons()
    return
  }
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
        ['머리와 얼굴', '몸', '상의', '하의', '스니커즈', '양말'][i],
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
    if (mode !== 'wear') {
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
