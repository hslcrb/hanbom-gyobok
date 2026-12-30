# 한봄고등학교 3D 교복실

Blender 4.3.2와 Three.js로 만든 비공식 교복 연구 모델. [개발기](DEVLOG.md) · [Blender 원본](Hanbom.blend) · [스니커즈 참고 자료](https://www.adidas.co.kr/vl-코트-베이스/ID3711.html)

![교복실 전신 렌더](public/previews/pair.webp)

## [3D 교복실 열기](https://threeds.hanbomgyobok.rhee.life/)

상단 봉투에서 내 통합 편지함과 다른 네 공간을 연다. 로그인 연동은 전용 도메인의 Worker에서 지원한다. [기존 GitHub Pages](https://hslcrb.github.io/hanbom-gyobok/)와 오프라인 파일은 모델 탐색용이다. [서버 연결과 자동 배포 개발기](DEVLOG.md#24--교복실에-내-편지함을-연결하다)

[착장 변위](https://hslcrb.github.io/hanbom-gyobok/?outfit=council&view=field) · [얼굴 확대](https://hslcrb.github.io/hanbom-gyobok/?outfit=blazer&view=portrait) · [자수 작도 PDF](public/artwork/Hanbom.pdf) · [학잠 등판](https://hslcrb.github.io/hanbom-gyobok/?outfit=school&view=back) · [학생자치회 등판](https://hslcrb.github.io/hanbom-gyobok/?outfit=council&view=back) · [실 구조](https://hslcrb.github.io/hanbom-gyobok/?view=loom)

앞면과 뒷면을 선택하면 상의만 볼 수 있다. 두 과잠의 자수 도안에서 SVG를 받거나 소매 버튼으로 24와 25를 변경한다. GLB에는 두 연도가 모두 들어 있으며 기본값은 25이다. Blender 아웃라이너에서는 Year25를 끄고 Year24를 켠다.

## 실행

Node.js 22.12 이상 또는 24에서 `npm ci` 후 `npm run dev`를 실행한다. 배포용 빌드는 `npm run build`, 로컬 확인은 `npm run preview`를 사용한다. 생성된 모델이 저장소에 있어 웹 빌드에는 Blender가 필요 없다.

`npm run offline`은 브라우저용 단일 파일 `offline/Hanbom.html`을 만든다. 압축 파일로 전달받았다면 풀고 WebGL 2를 지원하는 브라우저에서 연다. 브라우저 정책이 로컬 파일 실행을 제한할 경우 위의 로컬 서버를 이용한다.

- 회전은 드래그, 확대는 휠 또는 두 손가락으로 한다. 확대 후 Shift와 드래그로 위치를 조정한다.
- 스니커즈 버튼은 신발만 분리해서 보여 준다. 여기서는 위아래로 돌려 바닥도 볼 수 있다.
- 카메라 버튼은 현재 각도를 PNG로 저장한다. 원본과 개별 GLB는 모델 다운로드에서 받는다.

## 착장에 적용한 실 단위 운동

변위 탭에서 색은 옷의 기준 위치로부터 이동한 거리다. 0 mm는 남색, 6 mm 이상은 붉은색이다. 변위 재생을 끄면 해당 시점에서 멈춘다. 실별 계산 보기에서 학생과 상의·하의·양말을 고를 수 있다. [연결점 집계와 계산 기록](public/models/fabric.json)은 패널별 실 간격, 방향별 격자 크기, 평균제곱근 변위와 상대 운동, 각 의상에서 추출한 12 × 12 교차점의 운동 계수를 포함한다. 이 기록은 제품의 실측 데이터가 아니다.

Blender에 이미 설정한 착장 형태를 기준으로 약한 바람에 대한 선형 운동을 미리 풀었다. 실마다 계산한 결과를 여섯 개 셰이프 키로 옮겼다. 운동을 적용한 의상 26개와 머리 2개의 개별 GLB에 8초 애니메이션을 내장했다. 실 구조 탭의 1cm 시편은 별도 학습용이다. 소스와 제한 사항은 [개발기](DEVLOG.md) 14~19절에서 확인할 수 있다.

## Blender

`Hanbom.blend`의 Yun과 Jun 컬렉션 아래에 신체와 의상을 분리했다. 아웃라이너 필터에서 뷰포트 비활성화(모니터)와 렌더 비활성화(카메라) 열을 켠다. 기본 blazer 컬렉션을 두 열에서 끄고 원하는 상의를 켠다. 체육복은 기본 skirt 또는 trousers를 끄고 track에는 joggers, tee에는 shorts를 켠다. 1–192 프레임을 재생하면 머리카락과 옷이 움직인다. 전신 포즈용 본 리그는 없다.

모델 제작 코드는 `studio/`에 있다. 재생성 및 검사에는 Blender가 사용하는 Python에서 NumPy와 SciPy가 필요하다. 이 환경에서는 Blender 4.3.2, Python 3.13.5, NumPy 2.2.4, SciPy 1.15.3으로 확인했다. `blender -b --python-expr "import numpy, scipy"`로 확인한다. 원단을 다시 풀 때는 같은 형상의 해를 `.yarn-cache/`에 보관한다. 새 재단면이나 계산식에는 자동으로 새 키가 부여된다. 원본을 직접 편집한 경우 재생성 전에 백업한다.

1. 학교 마크를 수정한 경우 `inkscape hanbom-emblem.svg -w 512 -o studio/badge.png`로 갱신한다.
2. `npm run models`는 Blender 원본과 GLB 32개, 바람 데이터 파일을 덮어쓴다.
3. `npm test`로 저장된 장면, 메시와 셰이프 키 변형, GLB 구조를 검사한다.
4. `blender -b Hanbom.blend -t 2 --python-exit-code 1 -P studio/check_clearance.py`로 두 재킷의 손목과 밑단을 검사한다.
5. `npm run previews`로 뷰어 썸네일을 다시 렌더링한다.

원단 시편은 `npm run loom`으로 별도 생성한다. 총 33개 GLB를 검사하므로 시편도 존재해야 한다. 자수를 수정할 때는 `npm ci` 후 Inkscape와 Liberation Serif가 있는 환경에서 `python -m pip install pillow numpy scipy "fonttools[woff]"`, `python studio/lettering.py`를 모델 재생성보다 먼저 실행한다. 수치와 원단 물성은 제품도를 참고한 근사값이다.

자수 작도 PDF는 `python studio/proof.py`로 갱신한다. 세 가지 SVG를 만드는 작업을 먼저 마친다. 이 단계는 Inkscape, Poppler의 pdfunite, Noto Sans CJK KR을 사용한다.

## GitHub Pages 게시

main에 원본을 커밋하고 푸시한 뒤 `npm run pages`를 실행한다. 빌드된 파일만 gh-pages 브랜치 루트에 게시한다. 별도 Actions 워크플로가 없다.

## Cloudflare Workers Builds

Cloudflare에서 rhee.life 존을 관리하는 계정으로 [Workers & Pages](https://dash.cloudflare.com/?to=/:account/workers-and-pages)를 연다. [Workers Builds의 Git 연결 절차](https://developers.cloudflare.com/workers/ci-cd/builds/git-integration/)에 따라 기존 GitHub 저장소 `hslcrb/hanbom-gyobok`의 `main` 브랜치를 연결한다. GitHub Actions 워크플로는 사용하지 않는다.

| 항목 | 값 |
|---|---|
| Worker | hanbom-gyobok |
| 루트 | 저장소 루트 |
| 빌드 | `npm run build` |
| 배포 | `npx wrangler deploy` |
| 프로덕션 자동 빌드 | main 푸시 시 활성화 |
| 커스텀 도메인 | threeds.hanbomgyobok.rhee.life |

Cloudflare 계정에 GitHub main 자동 빌드를 연결했다. `wrangler.jsonc`에 정적 파일, API Worker와 서비스 바인딩을 지정했다. 계정 인증을 마친 CLI에서는 `npm run deploy`로 한 번 배포할 수 있다.

### 대용량 파일과 얼굴 재질

Workers 배포에서는 25 MiB를 넘는 통합 장면을 제외하고, 다운로드 링크는 같은 커밋의 공개 GitHub 원본으로 연결한다. GitHub Pages와 오프라인 파일에서는 원본이 포함된다. Git 작업 디렉터리에서 빌드 후 `npx wrangler deploy --dry-run`으로 업로드 대상을 검사할 수 있다.

두 인물은 가상 캐릭터다. `studio/complexion.png`는 이 프로젝트를 위해 이미지 생성 도구로 제작한 피부 자료다. `studio/complexion.py`에서 각 인물의 눈꺼풀과 입술 등 45개 지점에 맞춰 3D 표면의 색 좌표를 구한다. 머리카락과 몸은 각각 독립된 메시로 편집할 수 있다. [개발기](DEVLOG.md) 21절에서 제작 순서와 한계를 확인할 수 있다.

### 공개 안내 Worker의 별도 배포

`hanbom-gyobok-directory`는 같은 저장소의 main 브랜치에서 `directory/*`가 바뀌었을 때만 별도 Workers Builds 작업으로 갱신한다. 루트에서 `node --check directory/worker.mjs && npm run test:mesh`를 통과한 뒤 `npx wrangler deploy --config directory/wrangler.jsonc`로 배포한다. 전용 도메인은 본체가 맡는다. 안내 서비스의 공개 URL과 미리보기는 꺼 둔다. [서비스별 개발 기록](docs/service-boundaries.md)에서 배포 후 `directory.live`를 확인하는 방법을 설명한다.
