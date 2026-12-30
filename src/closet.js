export const closet = [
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

// Public URLs and the SSO return path use lowercase slugs. GLB/preview
// filenames are case-sensitive, and older shared URLs used those names.
export const outfitSlug = (code) => code.toLowerCase()
export function findOutfit(value) {
  return closet.findIndex(([code]) => value === code || value === outfitSlug(code))
}
export function dailyOutfit(now = Date.now()) {
  const day = Math.floor((now + 9 * 3600000) / 86400000)
  const [code, title] = closet[day % closet.length]
  return { id: 'closet', outfit: outfitSlug(code), detail: '오늘의 착장 · ' + title }
}
