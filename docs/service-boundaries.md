# 교복실에서 오늘의 착장과 내 편지를 연결한 방법

[교복실](https://threeds.hanbomgyobok.rhee.life/)을 두 가지 상황에서 열어 보자. 학교의 소원 담장에서 **오늘의 착장**을 따라온 사람은 링크에 적힌 옷을 바로 보고 싶다. 반면 상단 봉투를 누른 사람은 조금 전 아듀에 보관한 자기 편지를 기대한다. 첫 번째 일에는 공개된 의상 코드면 충분하다. 두 번째 일에는 현재 로그인한 사람이 그 편지의 주인인지 확인하는 과정이 필요하다.

이 차이를 기준으로 3D 뷰어, 공개 안내, 개인 편지함의 실행 위치와 저장 책임을 나눴다. 의상 제작과 화면 구성은 [교복실 제작기](../DEVLOG.md)에, 한 계정으로 다섯 공간을 확인하는 방법은 [세션 검사](session-check.md)에 따로 적었다.

## 교복실이 직접 맡는 일

| 실행 위치 | 코드와 역할 | 데이터가 남는 곳 |
| --- | --- | --- |
| 브라우저 | [main.js](../src/main.js)가 착장과 화면 모드를 고른다. [studio.js](../src/studio.js)가 모델을 그리고, [panel.js](../mesh/panel.js)가 상단 봉투와 편지함을 연결한다. | 공개 보기 옵션은 URL에 남는다. 카메라 각도나 화면 캡처를 계정에 저장하는 API는 없다. |
| `hanbom-gyobok` | [worker/index.js](../worker/index.js)가 `/api/mesh/*`를 받아 처리한다. 같은 Worker가 다른 앱에서 부르는 `MeshDirectory.highlight()`도 내보낸다. | [배포 설정](../wrangler.jsonc)의 `ASSETS`에서 정적 파일을 제공한다. 교복실에는 자체 Durable Object나 개인 편지 DB가 없다. |
| `hanbom-gyobok-directory` | [별도 안내 Worker](../directory/)의 `PublicDirectory.list()`가 아듀·학교·카운트다운·추모 공간의 공개 요약을 모은다. | `SITE=closet`과 읽기 전용 서비스 바인딩 네 개를 사용한다. 공개 요청을 받는 주소와 로그인 설정, `MAIL`, 저장소가 없다. |
| `adieu2026` | Google 인증과 사용자별 편지함을 맡는다. 교복실의 `MAIL`은 아듀가 지정한 `ClosetMail` 진입점을 호출한다. | 아듀의 `VAULT`가 계정별 SQLite Durable Object인 `VaultStorage`를 찾는다. 여기에 원 세션 상태와 통합 편지, 사용한 일회용 코드 기록이 있다. |

[closet.js](../src/closet.js)는 브라우저와 교복실 Worker가 각각 가져다 쓰는 모듈이다. `dailyOutfit()` 호출은 교복실 Worker 안에서 끝난다. `env.DIRECTORY.list()`와 `env.MAIL.perform(...)`은 배포 단위가 다른 Worker에 보내는 Cloudflare RPC다. `MeshDirectory`는 본체에 포함되는 클래스이며, 네 공간의 응답을 모으는 `PublicDirectory`는 별도로 배포한다.

## 학교에서 교복실로 넘어오는 링크

1. 학교의 안내 Worker가 교복실 본체의 `MeshDirectory.highlight()`를 인자 없이 호출한다. 교복실은 요청자의 로그인이나 현재 입고 있는 옷을 조회할 필요가 없다.
2. `dailyOutfit()`은 현재 시각에 9시간을 더하고 하루 단위로 나눠 서울 날짜를 구한다. 날짜를 열 벌의 목록 길이로 나눈 나머지에 따라 한 벌을 고른다. 응답에는 `id`, `detail`, `outfit`을 담는다. 예를 들어 남색 생활복을 고른 날에는 `outfit`이 `polonavy`다.
3. 출발지에서 [사이트 등록표](../mesh/edge.js)의 주소에 `view=wear`, `connect=1`, 유효한 착장 코드를 붙인다. 결과는 [남색 생활복으로 이동하는 링크](https://threeds.hanbomgyobok.rhee.life/?view=wear&connect=1&outfit=polonavy)와 같은 형태다. 다음 날 열어도 주소에 적힌 옷을 표시한다.
4. 교복실이 `findOutfit()`으로 등록된 옷을 찾고 GLB를 고른다. 원래 모델 파일명의 `poloNavy`와 URL용 `polonavy`를 모두 읽는다. `update()`는 URL을 소문자 코드로 갱신한다. 대소문자를 구분하는 모델 파일은 기존 이름을 유지한다.

이 과정은 **의상 목록을 한 곳에서 관리하면서 각 앱의 화면은 독립적으로 갱신**할 수 있게 한다. 다른 앱이 받는 값은 당일 공개 추천이다. 방문자의 개인 선택을 전달하는 요청은 없다. 사용자가 직접 복사한 보기 주소에는 선택한 착장과 인물 등이 포함될 수 있다.

## 교복실에서 다른 네 공간을 표시할 때

봉투를 열면 패널이 같은 출처의 `GET /api/mesh/services`로 안내를 요청한다. 교복실 본체의 `DIRECTORY` 바인딩이 `hanbom-gyobok-directory`의 `PublicDirectory.list()`를 호출한다. 브라우저 쿠키와 계정 정보는 이 호출에 전달하지 않는다. 공개 안내 Worker는 [네 서비스 바인딩](../directory/metadata.json)으로 다음 진입점을 호출한다.

| 안내 Worker의 바인딩 | 호출 대상 | 사용자가 이동하는 기본 경로 |
| --- | --- | --- |
| `PEER_ADIEU` | `adieu2026.MeshDirectory` | [아듀의 편지](https://adieu2026.rhee.life/letters) |
| `PEER_SCHOOL` | `thehanbom-suwon.MeshDirectory` | [학교 소원 담장](https://twin.thehanbom.rhee.life/#ribbons) |
| `PEER_COUNTDOWN` | `years-counting.MeshDirectory` | [새해 카운트다운](https://newyear.rhee.life/) |
| `PEER_SHORE` | `memorial-1229.MeshDirectory` | [추모 해안](https://memorial1229.kr/) |

네 요청은 병렬로 진행하고 각 응답을 최대 1.5초 기다린다. 하나가 늦거나 잘못된 앱 이름을 보내면 그 항목은 기본 링크를 사용한다. 안내 Worker 자체가 응답하지 않으면 본체는 2초 안에 기다림을 끝내고 등록된 기본 링크를 돌려준다. 상대가 보낸 임의의 URL로 이동하지 않도록 주소는 등록표에서 조합한다.

본체에도 `PEER_ADIEU`가 하나 있다. 로그인 서비스가 준비됐는지 확인하기 위한 직접 호출이다. 편지함의 `MAIL`, 공개 목록의 `DIRECTORY`와 역할이 다르다. 예를 들어 학교의 담장 개수를 읽지 못한 날에도 내 편지는 열 수 있다. 반대로 아듀의 계정 서비스가 중단되면 착장 보기와 모델 다운로드는 가능해도 개인 편지 조회와 저장은 보장되지 않는다.

## Google 로그인 후에도 같은 착장을 보여 주기

[교복실 전용 도메인](https://threeds.hanbomgyobok.rhee.life/)에서 계정 연동을 처리한다. 기존 GitHub Pages와 오프라인 HTML은 모델을 보는 용도로 유지한다. `file:`과 `data:`에서는 패널이 봉투를 숨긴다. 서버도 등록된 교복실 출처를 확인한다.

- 처음 방문한 탭에서 `GET /api/mesh/session`으로 상태를 묻는다. 아듀 세션을 조용히 확인할 수 있으면 `/api/mesh/login?prompt=none`을 거친다. 다른 앱에서 `connect=1` 링크로 들어오면 교복실에 예전 쿠키가 있어도 아듀의 현재 계정을 다시 확인한다. 새 인증이 필요하면 사용자가 Google 로그인 버튼을 눌러 진행한다.
- 교복실은 10분짜리 호스트 전용 쿠키에 `state`와 PKCE 검증값을 보관한다. 아듀의 `/api/mesh/authorize`에는 대상 앱과 `state`, 검증값의 SHA-256 챌린지와 인증 방식만 전달한다. 아듀가 기존 Google OAuth 클라이언트로 인증하며 Google 콜백도 아듀에서 처리한다.
- 교복실의 `/api/mesh/callback`은 `state`를 확인한 뒤 `ClosetMail.exchange`로 60초짜리 일회용 코드와 검증값을 교환한다. 아듀는 대상 앱과 원 세션을 확인하고 코드 사용을 기록한다. 교복실은 최대 7일짜리 `__Host-202627` 쿠키를 이 호스트에만 설정한다. `Secure`, `HttpOnly`, `SameSite=Lax`가 적용된다. 학교나 추모 공간도 각자 자기 호스트에서 세션을 얻는다.
- 복귀할 때 `sessionStorage`에 잠시 둔 `mesh-return`으로 보기 옵션과 편지함 열기 여부를 복원한다. `year`는 `24` 또는 `25`, `person`은 `Jun`, `Yun`, `both` 중 하나다. `outfit`과 `view`에는 영문 소문자 1~24자만 허용하며 뷰어가 다시 등록된 값인지 검사한다. 인증 코드와 편지 본문은 이 복귀 정보에 보관하지 않는다.

### 세션 확인 도중 봉투를 먼저 누르면

패널은 `connecting`인 동안 편지를 조회하지 않는다. 화면 이동이 시작된 직후의 클릭도 `mesh-return`에 기록한다. 복귀한 뒤 같은 착장과 함께 편지함을 다시 연다. 인증 복귀가 만료되면 **다시 연결**을 보여 준다. 이때 이전 계정의 글이나 입력란이 보인다면 복귀 경로를 점검해야 한다.

## 편지 한 통의 저장과 삭제

`GET /api/mesh/letters`는 로그인한 사람이 자신에게 쓴 글과 아듀에서 선택해 보관한 사본을 반환한다. 새로 쓴 글은 `POST /api/mesh/letters`, 삭제는 `DELETE /api/mesh/letters/{id}`를 사용한다. 패널은 요청을 같은 출처로 제한하고 Worker가 브라우저의 출처와 요청 형식을 확인한다. 사용자가 계정 번호를 입력해 편지함을 선택하는 경로는 없다.

교복실에서 요청한 동작은 [아듀의 전용 진입점](https://github.com/hslcrb/adieu2026/blob/main/worker/index.ts)을 거친다. [계정별 저장 코드](https://github.com/hslcrb/adieu2026/blob/main/worker/mesh-store.ts)가 세션과 용량을 확인하고 저장한다. 본문은 최대 4,000자, 통합함은 최대 60통이다. 저장한 글은 다른 네 사이트에서 다음에 같은 계정으로 목록을 읽을 때 보인다. 여러 앱에 본문을 복제하거나 열린 화면에 실시간으로 전송하는 과정은 없다.

아듀는 계정별 키로 개인 편지를 암호화한다. 서버가 복호화할 수 있으며 정상 조회 시 교복실 Worker와 브라우저도 본문을 받는다. 원본 금고의 열쇠와 첨부 파일은 받지 않는다. 원본에서 사본을 만드는 동작은 아듀에서 금고 접근 권한을 확인한 뒤에만 가능하다. 교복실에서 사본을 삭제하면 다른 앱의 통합함에서도 사라지고 원본은 아듀에 남는다.

화면을 열 때 확인한 세션 버전을 `X-Mesh-Revision`으로 보내므로 다른 탭에서 계정을 바꾸면 이전 화면의 저장 요청을 거절할 수 있다. 열린 편지함이 보이는 동안 약 15초마다 세션을 확인한다. 세션이 달라지거나 확인에 실패하면 패널을 닫는다. 탭이 숨겨지면 본문과 미저장 입력이 지워진다. **모든 공간에서 로그아웃**은 현재 아듀 로그인과 거기서 발급된 앱 세션의 접근을 종료한다. 다른 기기의 별도 로그인은 유지될 수 있다.

## 변경을 검증하는 순서

Node.js 24에서 교복실 저장소 루트의 다음 명령으로 시작한다.

```sh
npm ci
npm run test:mesh
npm run build
npx wrangler deploy --dry-run
```

1. [교복실 테스트](../test/mesh.test.js)는 열 벌의 추천 코드와 서울 자정 경계, 도메인 제한, 안내 조회 실패를 확인한다. `npm test`는 Blender 모델 검사에 사용한다. `wrangler deploy --dry-run`은 번들 구성을 확인하며 운영 서비스 간 실제 호출 여부는 별도로 검사한다.
2. 다섯 저장소를 같은 상위 디렉터리에 놓고 각자 의존성 설치와 `npm run build`를 마친다. 아듀에서 `node scripts/sync-mesh.mjs`로 공통 코드를 대조하고 `node scripts/mesh-integration.mjs`로 계정과 공개 안내 호출을 확인한다.
3. 로컬 Chromium을 사용하는 환경에서는 아듀에서 아래 두 명령을 실행한다. [브라우저 시나리오](https://github.com/hslcrb/adieu2026/blob/main/scripts/mesh-inboxes.mjs)는 시험용 계정과 격리된 저장소로 편지 작성, 두 차례의 이동, 삭제와 통합 로그아웃을 확인한다. 두 번째 명령에서는 복귀를 만료시켜 다시 연결하기 전까지 기존 편지가 보이지 않는지 검사한다.

```sh
CHROMIUM_EXECUTABLE=/usr/bin/chromium node scripts/mesh-browser.mjs --inboxes
CHROMIUM_EXECUTABLE=/usr/bin/chromium node scripts/mesh-browser.mjs --inboxes --expired-return
```

실제 계정을 쓰는 [운영 확인 화면](session-check.md)은 별개다. 봉투 하단의 **다섯 공간 연결 확인**을 누르면 새 탭에서 안내가 열린다. 거기서 사용자가 명시적으로 시작하면 시험 편지 한 통을 저장하고 삭제한 뒤 통합 로그아웃한다. `X-Mesh-Check`로 시험 문구의 해시를 보내며 아듀가 해당 항목만 골랐다고 확인하지 못하면 조회를 중단한다. 도중에 탭을 닫으면 시험 편지가 남을 수 있다. 계정 정보나 쿠키, 인증 복귀 URL, 개인 편지 원문은 장애 보고에 넣지 않는다.

## 배포 후 살펴볼 지점

- 교복실 본체의 [Cloudflare Workers Builds 설정](../README.md#cloudflare-workers-builds)은 `main`에서 `npm run build`와 `npx wrangler deploy`를 사용한다. 공개 안내 Worker의 배포를 따로 확인한 뒤 본체의 `DIRECTORY`가 가리키는 서비스와 진입점을 확인한다.
- `/api/mesh/services`가 200이어도 `directory.version`이 0이면 `DIRECTORY`와 응답 형식을 확인한다. 버전 1에서 `directory.live`가 4보다 작으면 `detail`이 비어 있는 항목의 `PEER_*`를 먼저 본다. 같은 식별자가 두 번 왔거나 설명에 제어 문자가 섞인 경우에도 해당 설명은 빠진다. 편지함만 열리지 않으면 본체의 `MAIL → ClosetMail`과 `PEER_ADIEU`를 본다.
- 3D 화면은 열리는데 통합 Blender 원본만 내려받지 못하면 [Vite의 다운로드 처리](../vite.config.js)를 확인한다. Workers 정적 파일 크기 제한 때문에 `Hanbom.blend`는 업로드에서 제외하고 해당 Git 커밋의 공개 원본으로 연결한다. 로그인 유무와 무관한 경로다.
