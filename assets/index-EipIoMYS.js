const __vite__mapDeps=(i,m=__vite__mapDeps,d=(m.f||(m.f=["./studio-DRTyyCO5.js","./fabric-BJH1fpOF.js"])))=>i.map(i=>d[i]);
import{a as M,i as I}from"./fabric-BJH1fpOF.js";(function(){const n=document.createElement("link").relList;if(n&&n.supports&&n.supports("modulepreload"))return;for(const o of document.querySelectorAll('link[rel="modulepreload"]'))a(o);new MutationObserver(o=>{for(const s of o)if(s.type==="childList")for(const l of s.addedNodes)l.tagName==="LINK"&&l.rel==="modulepreload"&&a(l)}).observe(document,{childList:!0,subtree:!0});function r(o){const s={};return o.integrity&&(s.integrity=o.integrity),o.referrerPolicy&&(s.referrerPolicy=o.referrerPolicy),o.crossOrigin==="use-credentials"?s.credentials="include":o.crossOrigin==="anonymous"?s.credentials="omit":s.credentials="same-origin",s}function a(o){if(o.ep)return;o.ep=!0;const s=r(o);fetch(o.href,s)}})();const W="modulepreload",$=function(e,n){return new URL(e,n).href},O={},z=function(n,r,a){let o=Promise.resolve();if(r&&r.length>0){let H=function(m){return Promise.all(m.map(y=>Promise.resolve(y).then(B=>({status:"fulfilled",value:B}),B=>({status:"rejected",reason:B}))))};const l=document.getElementsByTagName("link"),c=document.querySelector("meta[property=csp-nonce]"),b=c?.nonce||c?.getAttribute("nonce");o=H(r.map(m=>{if(m=$(m,a),m in O)return;O[m]=!0;const y=m.endsWith(".css"),B=y?'[rel="stylesheet"]':"";if(a)for(let E=l.length-1;E>=0;E--){const A=l[E];if(A.href===m&&(!y||A.rel==="stylesheet"))return}else if(document.querySelector(`link[href="${m}"]${B}`))return;const g=document.createElement("link");if(g.rel=y?"stylesheet":W,y||(g.as="script"),g.crossOrigin="",g.href=m,b&&g.setAttribute("nonce",b),document.head.appendChild(g),y)return new Promise((E,A)=>{g.addEventListener("load",E),g.addEventListener("error",()=>A(new Error(`Unable to preload CSS for ${m}`)))})}))}function s(l){const c=new Event("vite:preloadError",{cancelable:!0});if(c.payload=l,window.dispatchEvent(c),!c.defaultPrevented)throw l}return o.then(l=>{for(const c of l||[])c.status==="rejected"&&s(c.reason);return n().catch(s)})};const U={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":2,"stroke-linecap":"round","stroke-linejoin":"round"};const Y=([e,n,r])=>{const a=document.createElementNS("http://www.w3.org/2000/svg",e);return Object.keys(n).forEach(o=>{a.setAttribute(o,String(n[o]))}),r?.length&&r.forEach(o=>{const s=Y(o);a.appendChild(s)}),a},q=(e,n={})=>{const a={...U,...n};return Y(["svg",a,e])};const J=e=>Array.from(e.attributes).reduce((n,r)=>(n[r.name]=r.value,n),{}),_=e=>typeof e=="string"?e:!e||!e.class?"":e.class&&typeof e.class=="string"?e.class.split(" "):e.class&&Array.isArray(e.class)?e.class:"",F=e=>e.flatMap(_).map(r=>r.trim()).filter(Boolean).filter((r,a,o)=>o.indexOf(r)===a).join(" "),K=e=>e.replace(/(\w)(\w*)(_|-|\s*)/g,(n,r,a)=>r.toUpperCase()+a.toLowerCase()),T=(e,{nameAttr:n,icons:r,attrs:a})=>{const o=e.getAttribute(n);if(o==null)return;const s=K(o),l=r[s];if(!l)return console.warn(`${e.outerHTML} icon name was not found in the provided icons object.`);const c=J(e),b={...U,"data-lucide":o,...a,...c},H=F(["lucide",`lucide-${o}`,c,a]);H&&Object.assign(b,{class:H});const m=q(l,b);return e.parentNode?.replaceChild(m,e)};const X=[["path",{d:"M12 7v14"}],["path",{d:"M16 12h2"}],["path",{d:"M16 8h2"}],["path",{d:"M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"}],["path",{d:"M6 12h2"}],["path",{d:"M6 8h2"}]];const Z=[["path",{d:"M13.997 4a2 2 0 0 1 1.76 1.05l.486.9A2 2 0 0 0 18.003 7H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h1.997a2 2 0 0 0 1.759-1.048l.489-.904A2 2 0 0 1 10.004 4z"}],["circle",{cx:"12",cy:"13",r:"3"}]];const Q=[["path",{d:"M20 6 9 17l-5-5"}]];const ee=[["path",{d:"M12 15V3"}],["path",{d:"M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"}],["path",{d:"m7 10 5 5 5-5"}]];const te=[["path",{d:"M8 3H5a2 2 0 0 0-2 2v3"}],["path",{d:"M21 8V5a2 2 0 0 0-2-2h-3"}],["path",{d:"M3 16v3a2 2 0 0 0 2 2h3"}],["path",{d:"M16 21h3a2 2 0 0 0 2-2v-3"}]];const ne=[["path",{d:"M8 3v3a2 2 0 0 1-2 2H3"}],["path",{d:"M21 8h-3a2 2 0 0 1-2-2V3"}],["path",{d:"M3 16h3a2 2 0 0 1 2 2v3"}],["path",{d:"M16 21v-3a2 2 0 0 1 2-2h3"}]];const oe=[["path",{d:"M5 12h14"}]];const re=[["rect",{x:"5",y:"2",width:"14",height:"20",rx:"7"}],["path",{d:"M12 6v4"}]];const ae=[["path",{d:"M5 12h14"}],["path",{d:"M12 5v14"}]];const se=[["path",{d:"M16.466 7.5C15.643 4.237 13.952 2 12 2 9.239 2 7 6.477 7 12s2.239 10 5 10c.342 0 .677-.069 1-.2"}],["path",{d:"m15.194 13.707 3.814 1.86-1.86 3.814"}],["path",{d:"M19 15.57c-1.804.885-4.274 1.43-7 1.43-5.523 0-10-2.239-10-5s4.477-5 10-5c4.838 0 8.873 1.718 9.8 4"}]];const ce=[["path",{d:"M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"}],["path",{d:"M3 3v5h5"}]];const ie=[["path",{d:"M3 7V5a2 2 0 0 1 2-2h2"}],["path",{d:"M17 3h2a2 2 0 0 1 2 2v2"}],["path",{d:"M21 17v2a2 2 0 0 1-2 2h-2"}],["path",{d:"M7 21H5a2 2 0 0 1-2-2v-2"}],["path",{d:"M8 14s1.5 2 4 2 4-2 4-2"}],["path",{d:"M9 9h.01"}],["path",{d:"M15 9h.01"}]];const le=[["path",{d:"M20.38 3.46 16 2a4 4 0 0 1-8 0L3.62 3.46a2 2 0 0 0-1.34 2.23l.58 3.47a1 1 0 0 0 .99.84H6v10c0 1.1.9 2 2 2h8a2 2 0 0 0 2-2V10h2.15a1 1 0 0 0 .99-.84l.58-3.47a2 2 0 0 0-1.34-2.23z"}]];const de=[["path",{d:"M18 21a8 8 0 0 0-16 0"}],["circle",{cx:"10",cy:"8",r:"5"}],["path",{d:"M22 20c0-3.37-2-6.5-4-8a5 5 0 0 0-.45-8.3"}]];const me=[["path",{d:"M12.8 19.6A2 2 0 1 0 14 16H2"}],["path",{d:"M17.5 8a2.5 2.5 0 1 1 2 4H2"}],["path",{d:"M9.8 4.4A2 2 0 1 1 11 8H2"}]];const ue=[["path",{d:"M18 6 6 18"}],["path",{d:"m6 6 12 12"}]];const fe=({icons:e={},nameAttr:n="data-lucide",attrs:r={},root:a=document}={})=>{if(!Object.values(e).length)throw new Error(`Please provide an icons object.
If you want to use all the icons you can import it like:
 \`import { createIcons, icons } from 'lucide';
lucide.createIcons({icons});\``);if(typeof a>"u")throw new Error("`createIcons()` only works in a browser environment.");const o=a.querySelectorAll(`[${n}]`);if(Array.from(o).forEach(s=>T(s,{nameAttr:n,icons:e,attrs:r})),n==="data-lucide"){const s=a.querySelectorAll("[icon-name]");s.length>0&&(console.warn("[Lucide] Some icons were found with the now deprecated icon-name attribute. These will still be replaced for backwards compatibility, but will no longer be supported in v1.0 and you should switch to data-lucide"),Array.from(s).forEach(l=>T(l,{nameAttr:"icon-name",icons:e,attrs:r})))}},pe=`# 한봄 교복실 제작기

## 01 · 자료와 작업 기준

작업 브랜치에서 \`git fetch origin\`과 \`git pull --ff-only origin main\`을 실행해 로고가 추가된 20ae95f까지 맞췄다. 한봄 방패 문양은 저장소의 hanbom-emblem.svg를 512px 너비로 래스터화했다. 모델의 배지는 앞면을 따라 휘는 작은 메시 위에 올린다.

착장 기준은 제공된 정면 마네킹 사진, 옷걸이에 걸린 생활복의 소매 끝과 옆선, 동복·생활복·체육복을 비교한 사진이다. 네이비 재킷, 모래색 하의, 흰 셔츠와 와인색 사선 줄무늬를 기준색으로 삼았다. 사진 속 인물의 얼굴이나 사진 원본은 사용하지 않는다. 학생은 게임 캐릭터처럼 눈과 머리카락 덩어리가 잘 읽히는 독립된 가상 인물로 설계한다.

정면은 Blender의 -Y, 단위는 m, 지면은 Z=0으로 맞췄다. 머리·몸·상의·하의·신발을 같은 기준점에서 제작하면 옷을 바꿔도 발과 목의 위치가 어긋나지 않는다. 체형과 옷 치수는 사진을 토대로 잡은 추정치다.

## 02 · 두 학생의 표정과 자세

윤과 준은 앞머리의 흐름과 가르마, 눈썹, 눈매, 턱선을 따로 잡았다. 얼굴 표면에 볼과 입술의 색을 입히고, 홍채와 반사광은 별도 곡면으로 만들었다. 첫 전신 렌더에서 준의 눈이 앞머리에 가려져 끝을 올렸다. 윤의 긴 머리는 뒤로 내려오는 층과 한쪽 어깨 앞으로 흐르는 가닥을 나눴다. 정자세에서도 팔이 자연스럽게 떨어지도록 소매와 팔꿈치에 같은 굽힘을 적용했다.

## 03 · 옷과 신발

정복 재킷에는 라펠과 포켓, 소매 단추, 와펜을 두고, 니트 조끼와 가디건은 목선과 여밈을 다르게 설계했다. 하복은 흰색과 남색 폴로 두 종류다. 생활복을 입혔을 때 안쪽 메시가 드러난 부분은 바지의 양쪽 원통을 허리에서 반타원으로 이어 수정했다. 체육복에는 긴팔·긴바지와 반팔·반바지 두 조합이 있다.

아디다스 공식 제품 사진에서 VL Court Base ID3711의 옆선, 앞코, 밑창을 확인했다. 신발끈과 끈 구멍, 세 줄 장식, 봉제선, 고무 컵솔을 분리해 모델링했다. 발볼과 밑창 무늬, 로고 형태는 사진을 바탕으로 단순화했다.

## 04 · 재질과 바람

Blender에서 니트는 물결과 노이즈를 섞어 골을 만들고, 울과 셔츠는 더 가는 요철을 넣었다. 웹에서는 재질별 거칠기와 정점 색상으로 접힌 부위의 음영을 표현한다. 어두운 원단이 유난히 반짝이는 문제를 줄이려고 내보낸 재질의 광택도 낮췄다.

바람은 서로 연결된 세 개의 감쇠 스프링으로 계산한다. 초당 240번 계산한 값을 초당 24프레임으로 기록했다. 모근과 허리 쪽은 고정하고 끝으로 갈수록 흔들림을 키웠다. 8초마다 이어지는 동작을 Blender 셰이프 키와 웹 뷰어에서 함께 재생한다. 몸과 옷이 부딪힐 때마다 다시 계산하는 전신 충돌 시뮬레이션은 포함하지 않았다.

## 05 · 확인 방법

밑단과 긴 머리는 뒤로 돌려 보면 시차가 더 잘 보인다. 신발 아이콘을 누르고 위아래로 드래그하면 밑창까지 확인할 수 있다. 두 학생은 각각 여덟 벌의 상의를 가지며, 머리·몸·상의·하의·신발은 개별 GLB로 내려받을 수 있다.

## 06 · GitHub Pages로 이전

저장소에서 다시 fetch와 pull을 실행해 d77c8b7을 기준점으로 삼았다. GitHub Pages 프로젝트는 루트 아래에 저장소 이름이 붙는 경우가 있다. 예전의 /models 경로는 이때 다른 사이트를 가리킨다. 정적 파일은 Vite의 상대 경로 옵션으로 만들고, 동적으로 읽는 GLB와 바람 데이터도 현재 문서의 주소를 기준으로 찾도록 바꿨다.

배포 스크립트는 dist 파일만 임시 Git 인덱스에 넣어 gh-pages 브랜치로 보낸다. 원본 Blender 장면과 제작 코드는 main에서 관리하고, 별도의 GitHub Actions 워크플로는 작성하지 않는다.

## 07 · 도안을 다시 읽고 등판 그리기

사용자가 보내 준 HYCOOP 제품 도안 네 장에서 두 재킷의 공통 사양을 확인했다. 몸판은 폴리에스터 80%, 레이온 20%의 TR, 소매는 폴리우레탄 100% 습식 합성가죽, 안감은 폴리에스터 100%의 4온스 누빔이다. 크림슨 학잠은 전교생용이고 블랙 과잠은 학생자치회용이다. 색이 달라도 두 제품 모두 소매가 흰색이다.

등판의 HANBOM은 활자를 그대로 조판하면 호의 양 끝이 잘 맞지 않았다. H·A·N·B·O·M의 안팎 윤곽을 32 × 40 격자로 그려 각 글자를 16.7도 간격으로 회전시켰다. 학잠에는 저장소의 방패형 교표, 학생자치회 과잠에는 꽃·1980·월계수·동심원·영문을 조합한 원형 문장을 배치했다. 작은 글씨는 각각 Hanbom High School과 Hanbom High School Student Council이다. 원서체 이름이 도안에 없어 필기체는 Yellowtail, 원형 문장 안의 세리프체는 Liberation Serif로 근사했다.

studio/lettering.py는 원단과 아플리케의 경계까지 거리를 계산하고 가장자리에 볼록한 수를 놓은 것처럼 높은 띠를 만든다. 안쪽은 실 방향을 달리해 색과 법선 맵을 함께 생성한다. 원본 도안 이미지는 모델에 붙이지 않았다.

## 08 · 자수 도안을 좌표로 다시 작도한 과정

첫 시안은 여섯 글자를 같은 각도 간격으로 놓아 M이 좁았고 월계수 잎이 다이아몬드처럼 이어졌다. 두 번째 작업은 사용자가 다시 보낸 819 × 2048 제품도 상세 그림을 기준으로 했다. 화면에 보이는 선의 외곽을 눈으로 읽은 값이라 인쇄용 원본과 오차가 있다.

가슴 H는 상세도에서 가로 128, 세로 148인 영역으로 잡았다. 왼쪽 위를 원점으로 하여 가로획을 y=51부터 91, 안쪽 두 기둥 사이를 x=52부터 76으로 잡고 오목한 모서리까지 총 28점을 이었다. 모서리와 은회색 4단위 테두리를 따라 면을 나눈 뒤 가슴 곡률에 맞게 정점 깊이를 바꿨다. 완성된 패치의 평면 기준 크기는 75.52 × 87.32 mm다.

왼팔 연도는 착장도의 25와 상세도의 24, 25를 대조했다. 두 자리 숫자 하나를 가로 135, 세로 93인 좌표계에 그렸다. 2의 긴 사선, 4의 삼각형 속공간, 5의 모서리를 각각 설계했다. 각 숫자의 안쪽 경계는 1.6 mm로 설정했다. 오른팔에는 진분홍 교표를 배치했다. 두 연도를 별도 메시로 만들어 기본 25에서 24로 바꿀 수 있다.

등판 작업 영역은 상세도 x=360, y=940부터 가로 320, 세로 329로 잡았다. 각 글자의 중심과 회전을 개별 지정했다. 검은 과잠의 원형 문장은 (520, 1126)을 중심으로 반지름 86.3, 83, 59.6의 원을 그렸다. 두 줄의 학교명과 학생자치회 영문은 각 글자의 폭에 비례해 각도를 배분했다. 좌우 월계수 가지는 거울 대칭이고 잎마다 위치와 크기가 다르다. 도안 버튼에서 SVG를 직접 확인할 수 있다.

## 09 · 인체, 발, 신발의 맞물림

두 얼굴의 눈확과 턱선을 다듬고 양쪽 홍채에 방사형 색 변화, 눈꺼풀, 눈썹 가닥, 콧방울, 인중, 입술 굴곡을 추가했다. 머리카락은 앞머리 다발을 작게 분리하고 서로 다른 길이로 흘러내리게 만들었다. 손가락과 손바닥, 엄지두덩은 1.6 mm 복셀로 합친 후 관절과 손등을 부드럽게 연결했다. 팔 두께와 손 길이는 인물별로 달리하고 무릎 앞면과 종아리 안쪽에 굴곡을 더했다.

가상의 착용 치수는 윤 235 mm, 준 265 mm로 정했다. 준의 루트 배율 1.055를 포함하고 발의 바깥 회전 5.5도를 보정해 양말의 뒤꿈치부터 발가락 끝까지 재측정했다. 밑창 길이는 약 259.5 mm와 292.6 mm다. 양말에 40줄 골지와 앞코 봉제선, 덧댄 뒤꿈치와 발 안쪽 아치를 추가했다. 좌우 모두 양말과 갑피, 고무창의 교차를 검사했다. 발목 입구와 부드러운 신발 안감은 겹치도록 했다.

## 10 · 확대하면 보이는 직물

11개 재질군의 요철을 법선 맵으로 계산해 Blender와 GLB 안에 함께 넣었다. TR은 사선 능직, 니트는 V자 코, 합성가죽은 눌린 알갱이, 고무는 미세한 입자로 특성을 달리했다. 직물의 실 굵기와 엮임은 사진을 해석한 가정이다.

실 구조 화면에서는 1cm 크기의 능직 시편을 확대한다. 날실 18가닥과 씨실 18가닥을 두 올씩 교차시키고 648개의 질점과 324개의 접촉 조건을 계산했다. 한쪽 끝을 고정하고 실의 신장, 굽힘, 마찰, 중력과 바람을 초당 120회 계산했다. 3초 반복 애니메이션을 24fps로 표본 검사한 결과 첫 프레임과 마지막 프레임의 정점 위치가 일치했다. 실 단위 계산 범위는 시편이다. 전신 모델은 의복 표면과 모발에 셰이프 키를 쓰고, 직물 조직은 표면 요철로 표시한다.

## 11 · 자수 가장자리와 게시 검수

웹에서 등판을 정면으로 돌려 보니 투명한 원단 패널까지 광선 검사에 포함돼 교표 주변에 직사각형 그림자가 생겼다. 배경이 투명한 장식은 이 검사에서 분리하고, 얇은 원형 테두리의 계단 현상을 줄이기 위해 알파 블렌딩을 사용했다.

아플리케는 원본 마스크의 가장자리에서 안쪽 방향을 구해 1.12 mm 간격의 양 끝을 잇는 실을 올렸다. 36 × 36칸의 등판에서 각 실의 위치를 보간했다. 글자를 따라 올라오는 바늘땀의 정점과 앞면 H 및 소매의 은색 테두리 메시를 Blender에서 별도로 편집할 수 있다. 원형 문장과 필기체의 미세한 자수는 색과 법선 맵으로 표현했다.

## 12 · 원형 문장의 글자 간섭 수정

등판을 확대했을 때 STUDENT COUNCIL의 첫 S와 마지막 L이 양쪽 구분점에 닿았다. 아래쪽을 표시하던 -1도 파이썬의 조건식에서는 참이므로 두 줄에 같은 각도가 쓰였다. 위쪽에는 180도, 아래쪽에는 120도를 명시하고 모든 글자의 안쪽 모서리로 간격을 계산했다.

문자 중심선의 반지름을 R, 글자의 폭과 높이를 w, h라 놓으면 두 안쪽 모서리가 차지하는 각도는 2 × atan2(w/2, R − h/2)다. 낱글자에 필요한 각도의 합을 전체 호에서 빼고 남은 각도를 사이마다 나누었다. 양옆 점은 원의 중심에서 가로 66, 아래 20에 있다. 새 도안은 두 구분점의 중심과 각 줄 끝에 5도 넘는 여백이 있는지 생성할 때 검사한다. 꽃 주변에 남아 있던 방패의 작은 조각 두 곳은 원형 경계로 잘라냈다. 월계수 잎도 줄여 잎과 잎 사이로 바탕이 보이게 했다.

Blender 원본과 두 학생의 과잠 파일을 다시 생성하고 33개 GLB와 장면 속 290개 물체를 검사했다.

## 13 · 자수 작도 PDF

학생자치회 과잠, 크림슨 학잠, 가슴과 소매, 원형 문장 작도를 A4 네 쪽으로 구성했다. 모델의 자수 생성에 쓴 SVG를 그대로 불러왔다. 흰색 자수를 바탕색 위에서 볼 수 있고 마지막 쪽에는 문자 중심선과 각도를 청록색으로 표시했다. 실제 자수기의 바늘 위치를 정하는 생산용 파일과는 용도가 다르다.

검사 코드에서 두 학생의 학잠과 과잠 GLB에 내장된 색상 이미지와 법선 맵을 꺼내 제작 원본과 바이트 단위로 비교한다. 웹과 오프라인 모두 자수 도안 화면에 PDF 저장 링크를 추가했다.

## 14 · 교복 한 벌에서 풀어야 하는 실의 운동

기존 시편은 1cm 정사각형에 실이 18올씩 걸려 있다. 같은 간격으로 약 0.45㎡의 과잠 몸판을 짜면 교차점이 약 146만 곳이다. 종전 상의는 허리 높이 아래에서만 세 개의 스프링 값을 나눠 썼고 바지와 양말은 정지해 있었다. 이 한계를 해결하려고 각 재단면의 실제 길이에서 올 수를 구하고 실의 장력과 교차점의 상대 운동을 푸는 코드를 새로 작성했다.

이미 중력 아래에서 몸에 맞게 늘어진 옷을 기준으로 약한 바람에 대한 작은 변위를 계산한다. 직물은 날실과 씨실, 편물은 코와 코가 연결되는 두 방향의 탄성 사슬로 모델링했다. 교차점마다 두 실에 따로 힘을 주고 실의 장력, 굽힘, 질량, 감쇠와 접촉부의 탄성 및 마찰을 적용한다. 능직은 2올씩 위아래가 교대하며 한 칸씩 어긋난다. 합성가죽은 표면과 접착된 직물 기재의 질량과 강성을 높였다. 실측되지 않은 계수는 재질별 추정값이다.

둘레를 이은 옷은 주기 경계, 펼친 패널은 양 끝 자유 경계로 계산한다. 한쪽을 고정하고 반대쪽을 자유롭게 둔 세로 사슬에는 제4종 이산 코사인 변환을 쓴다. 8초 동안 1회·3회·5회 반복하는 압력에 대한 각 교차점의 진폭과 위상을 구한다. 교차마다 두 운동 방정식을 함께 푸는 방식이다. 5 × 6 교차점에서 60개 미지수에 대한 강성 행렬을 독립적으로 조립해 직접 푼 값과 비교했다. 닫힌 능직과 열린 편물 모두 검사를 통과했다.

## 15 · 손끝과 목, 정강이를 다시 만든 과정

다섯 손가락을 손등과 손바닥에 직접 잇고 손가락 사이에 물갈퀴 형태의 피부를 연결했다. 손가락 마디를 따라 단면을 줄여 끝의 둥근 살집을 만들었다. 손톱판은 손가락과 별개의 얇은 곡면이다. 두 학생의 손톱 20개가 모두 손끝에 닿는지 확인했다. 피부 위 돌출량의 중앙값은 손에 따라 약 0.24~0.32 mm였다. 혈색이 도는 관절과 피부 결은 정점 색과 256픽셀 법선 맵으로 표현했다.

목 옆 근육과 쇄골로 이어지는 면, 무릎뼈와 정강이 능선, 종아리 좌우 비대칭을 조정했다. 시험 착장에서 종아리가 바지 안쪽을 뚫고 나오던 부분은 다리의 위치와 폭을 수정했다. 팔·다리 자체의 교차를 검사했다. 몸판과 소매가 만나는 겨드랑이처럼 겉옷 속에 가려진 메시의 겹침은 일부 남아 있다.

## 16 · 제품도 네 장과 다시 맞춘 학잠과 과잠

크림슨과 검정의 앞뒷면 그림은 소매의 방향, 팔꿈치 주름, 몸통 양옆의 여유분을 확인하는 데 썼다. 세부 제품도 두 장에서는 원단 경계, 스냅, 칼라와 가슴 H의 중심을 읽었다. 두 제품 모두 하얀 합성가죽 소매에 연도와 교표가 들어간다. 크림슨은 전교생용 방패, 검정은 학생자치회용 월계수 문장을 유지했다.

앞면은 819 × 2048 제품도에서 목 윗선 y=95부터 밑단 y=418까지를 기준으로 했다. 윤의 착장에서는 이 길이가 601 mm다. 스냅의 세로 좌표는 위에서부터 161, 207, 264, 320, 373, 399, 413이다. 스냅 지름을 15.8 mm로 맞추고 맨 아래 두 개의 간격을 좁혔다. H 중심은 (279, 201)이다. 포켓 입구는 폭 29.5 mm에서 13.5 mm로, 세로 길이는 134 mm에서 104.2 mm로 줄인 뒤 양 끝에 바텍을 달았다.

등판은 뒤 목선 y=114부터 밑단 y=419까지를 기준으로 했다. 하단 필기체가 y=310에 오도록 윤의 등판 자수를 약 36 mm 올렸다. 칼라를 V자로 접어 여민 안쪽에 안감을 넣었다. 손목은 도면 속 평면 소매를 그대로 늘어뜨리면 손등을 가려 착장 자세에 맞춰 주름을 잡았다. 준의 왼손과 오른손에 닿던 안쪽 접힘을 1.9 mm로 줄였다. 소매의 바깥 솔기는 연도와 교표 뒤로 돌아간다. 어깨와 소매가 만나는 선은 두 곡면의 교점을 찾아 그 위에 박음질을 놓았다.

## 17 · 두 학생의 얼굴과 머리

윤은 가는 앞머리와 긴 생머리, 준은 이마가 보이는 비대칭 가르마로 정했다. 두 얼굴의 광대, 하관과 턱 길이를 구분하고 눈꺼풀, 눈물선, 입술 경계, 콧방울, 귓바퀴와 눈썹을 따로 만들었다. 피부에는 가는 결, 머리에는 모발 흐름을 따라가는 법선 맵을 넣었다. 두 인물은 사진 속 사람을 본뜬 초상이 아니다.

모발은 뿌리가 고정된 다발과 잔머리의 중심선을 따라 굽힘과 감쇠를 계산한다. 뿌리에 가까운 구간은 아래쪽 머리의 무게만큼 장력이 커진다. 각 중심선의 길이, 두상에서 떨어지는 위치, 바람에 노출되는 방향이 달라서 머리끝이 서로 다른 위상으로 움직인다. 앞머리는 최대 4.5 mm, 앞으로 내린 긴 머리는 21 mm, 등 뒤의 머리는 54 mm로 이동 한계를 정했다. 머리카락끼리의 모든 충돌을 푸는 방식은 아니다.

## 18 · 시편에서 착장 전체로

상의 10종을 두 학생 체형에 맞춘 20개 파일, 치마·긴바지·반바지·동계 체육복 바지 4개 파일, 양말 2개 파일을 계산했다. 합계 1,275개 패널과 67,177,589개 실 교차점 및 편물 연결점이다. 서로 같은 재단면은 동일한 해를 재사용한다. 이 숫자는 옷장에 저장된 의상별 합계로, 한 장면에서 동시에 계산하는 개수와는 다르다.

격자 간격은 각 패널의 가로세로 모서리 길이를 누적한 평균 호 길이와 재질의 올 간격에서 정했다. 옷이 몸을 감싸는 형태와 주름을 고려해 전체 격자에 바람의 위상과 압력을 분배했다. 소매, 몸판, 치마, 좌우 바짓단 및 양말은 각자 계산한다. 테이프와 주머니 등 덧댄 원단은 기저 패널에 매달려 조금 더 움직인다. 단추와 자수, 가는 봉제선은 가장 가까운 원단 삼각형 세 꼭짓점의 운동을 보간해 따라간다. 원단이 몸을 파고들지 않도록 구간별로 이동 폭을 제한했다.

바람이 약한 범위에서 실이 옆으로 움직이는 양을 선형화한 해다. 편물은 고리끼리 물리는 탄성을 두 방향으로 모델링했다. 실제 코 하나의 입체 경로 전체를 펼치거나 실의 미끄러짐·풀림·파손을 모두 재현하지 않는다. 중력에 의한 처음 옷의 처짐은 직접 잡은 착장 형태에 들어 있다. 피부와 원단, 머리카락 사이의 모든 접촉을 매번 계산하는 전신 충돌 시뮬레이션도 아니다.

각 패널의 두 실 운동을 평균한 뒤 세 주파수의 사인과 코사인 성분을 여섯 개 셰이프 키로 옮겼다. Blender와 GLB에서 24 fps로 8초간 반복한다. 바람을 켜면 웹에서도 같은 계수를 사용한다. 변위 화면은 물체에 실제로 적용한 이동 거리를 mm 단위로 표시한다. 실별 계산 보기에서 주 패널의 실제 교차점 한 곳을 고르면 두 실이 서로 얼마나 어긋나는지 μm 단위로 볼 수 있다. 전체 패널별 통계와 의상별 12 × 12곳의 두 실 계수는 fabric.json에 담았다.

## 19 · 손목과 밑단, 애니메이션 검사

저장한 Hanbom.blend를 다시 열어 두 색상의 리브 커프·허리 리브·몸판 정점과 셰이프 키가 같은지 비교했다. 정지 상태와 193개 시점에서 윤의 학잠과 치마, 준의 학잠과 긴바지를 검사했다. 양손과 소맷단, 하의와 몸판·허리 리브 사이의 삼각형 교차는 없었다. 다른 부위와 다른 복장의 접촉 여부는 이 수치에 포함하지 않았다.

33개 GLB와 290개 장면 물체를 검사했다. 시작과 끝의 위치가 일치하고 1프레임에서 46프레임까지 윤의 긴 머리는 최대 약 13.3 mm, 치마 주름은 3.6 mm, 준의 정복 몸판은 2.1 mm 움직였다. 이 값은 두 시점 사이의 차이이며 주기 전체의 최대 이동 거리는 아니다.

## 20 · 웹에서 확인한 착장

두 학생을 함께 세워 상의 열 벌과 하의 조합을 바꾸어 보았다. 크림슨과 검정의 앞뒤, 소매 연도 변경, 얼굴 확대, 실의 상대 운동 그래프를 데스크톱과 휴대폰 크기로 검사했다. 변위 화면에서는 재생을 멈춰도 마지막 시점의 수치를 유지한다. 다른 착장 화면에서 바람을 끄면 정지 자세로 돌아온다. 오프라인 파일은 처음부터 모든 모델을 풀지 않고 필요한 모델을 선택할 때마다 브라우저에서 읽는다.

세부 형상과 8초 애니메이션을 추가하면서 Blender 통합 파일이 약 62 MiB가 되었다. GitHub의 권장 파일 크기 50 MiB를 넘었지만 저장과 푸시는 성공했다. 웹 뷰어는 착장에 필요한 GLB만 가져오며 Blender 전체 파일은 다운로드 메뉴에서 별도로 받는다.

## 21 · 확대해서 본 얼굴과 머리카락

처음에는 얼굴 전체에 정점 색만 썼다. 확대해 보니 눈 밑, 콧방울과 입술 주변의 색이 지나치게 균일했다. 두 가상 인물의 피부 자료를 이미지 생성 도구로 새로 만들었다. 사용자가 올린 착용 사진에서 얼굴을 가져오지 않았다.

눈 안팎의 모서리와 눈꺼풀 위아래, 콧방울, 입꼬리, 턱 등 각 인물의 기준점 45개를 직접 정했다. Blender에서 정한 mm 좌표를 1536 × 1024 피부 자료의 픽셀 위치에 대응시키고 나머지는 박판 스플라인으로 보간했다. 피부·눈·입술의 메시가 같은 좌표계를 사용한다. 모공 높낮이는 별도 UV를 써서 피부색이 늘어나도 결의 크기를 유지한다. 사선에서 볼 때 옆볼의 점이 길게 늘어지던 부분은 UV 가장자리의 기울기를 조정했다. 앞에서 보이지 않는 귀와 두상 뒤는 별도 재질이다.

기존 정점 색이 웹에서 피부색 위에 다시 곱해지는 문제가 있었다. 얼굴 쪽에만 흰 정점 색을 넣고 귀 쪽에는 이전 음영을 유지했다. 내보낸 GLB의 텍스처와 원본 파일의 일치 여부, 피부와 모공의 UV 분리, 곱해지는 색을 자동 검사한다.

긴 머리와 가르마의 굵은 다발 위에 가는 모발을 따로 배치했다. 다발에 따라 끝을 여러 갈래로 나누고 뒤틀리는 각과 길이에 차이를 줬다. 바람을 받는 중심선은 윤 1,398개, 준 1,506개다. 1프레임과 46프레임을 비교했을 때 긴 머리의 최대 변위는 약 13.4 mm였다. 목 근육이 이어지는 방향과 턱 아래의 음영도 다시 맞췄다. 표정은 고정돼 있고 가까이서 보면 가는 모발을 지지하는 다발 형상이 남는다.

## 22 · 큰 Blender 파일 다운로드 검사

통합 장면이 70,310,280바이트로 늘었다. GitHub에 올린 원본은 권장 크기 경고가 있었고 푸시는 성공했다. GitHub Pages와 오프라인판은 Blender 파일을 그대로 제공한다.

Workers 정적 파일의 개별 크기 제한 때문에 그쪽 빌드에서는 통합 원본 한 개를 업로드 목록에서 제외한다. 해당 다운로드 주소가 빌드 당시의 공개 Git 커밋을 가리키도록 리디렉션을 만들었다. Wrangler로 업로드 전 검사와 로컬 서버 테스트를 했다. 302 응답을 따라가 받은 파일을 열어 로컬 원본과 바이트 단위로 일치하는 것을 확인했다. 계정 인증이 필요한 Workers 자동 빌드 연결과 도메인 배포는 이 로컬 검사의 범위 밖이다.

## 23 · 정수리와 관자놀이 접촉

두 과잠을 나눠 입히고 32프레임을 가까이 렌더링하니 준의 오른쪽 머리 위로 두피가 작게 드러났다. 머리카락의 안쪽 곡면을 타원체로 근사하고 눈높이에서 44 mm보다 높은 두상 부분에만 여유를 줬다. 이전 GLB와 새 GLB의 위치를 대조했다. 윤의 최대 수정량은 0.82 mm, 준은 2.49 mm였다. 눈, 입술, 머리카락의 기준 정점 위치는 바뀌지 않았다.

착장 열 가지를 두 학생에게 입혀 보고 휴대폰 크기에서는 한 사람씩 얼굴을 확인했다. 오프라인 HTML을 프로젝트 아래 둘 때 Vite가 이 대용량 파일까지 분석하는 문제가 있어 개발 서버의 의존성 탐색 범위를 웹 진입 파일로 한정했다.
`,he=""+new URL("Loom-CigvqMow.blend",import.meta.url).href,ge=""+new URL("Hanbom-BXMve8Vj.blend",import.meta.url).href,t=e=>document.querySelector(e),v=e=>document.querySelectorAll(e),C=()=>fe({icons:{Wind:me,ScanFace:ie,Rotate3d:se,Camera:Z,Check:Q,RotateCcw:ce,Download:ee,Minus:oe,Plus:ae,Maximize:te,Minimize:ne,Shirt:le,X:ue,UsersRound:de,Mouse:re,BookOpenText:X}}),p=[["school","크림슨 학잠","School Jacket","전교생이 입는 크림슨 학잠이에요.|등판에는 방패형 교표를 수놓았어요.","68101e f6f5f4 b01846 d4d3d4"],["council","학생자치회 과잠","Student Council","학생자치회 전용 블랙 과잠이에요.|등판에 월계수와 원형 문장이 있어요.","111115 f6f5f4 b01846 d4d3d4"],["blazer","동복 재킷","Winter Uniform","네이비 재킷과 베이지 하의에|와인색 넥타이와 리본을 매치했어요.","24293e c2a28a 852440 fdfdfd"],["vest","니트 조끼","Knit Vest","셔츠 위에 겹쳐 입는 브이넥 조끼예요.|목선과 밑단에 두 줄 배색을 넣었어요.","74233c 4a5467 fdfdfd c2a28a"],["cardigan","가디건","Cardigan","가볍게 여미는 단추와 골지 소맷단이|돋보이는 간절기 니트예요.","74233c 4a5467 fdfdfd c2a28a"],["grey","집업 재킷","Zip Jacket","회색 집업 안으로 조끼와 넥타이가|보이는 레이어드 스타일이에요.","b3b7c0 74233c 4a5467 c2a28a"],["poloWhite","흰색 생활복","Summer Uniform","흰색 반소매 폴로 셔츠에|체크무늬 칼라와 소맷단을 더했어요.","fdfdfd 8d99ac 852440 c2a28a"],["poloNavy","남색 생활복","Summer Uniform","네이비 폴로 셔츠에 체크무늬를 둘러|소매와 목선에 포인트를 줬어요.","21263a 8d99ac 852440 c2a28a"],["track","동계 체육복","Winter Sportswear","목을 감싸는 트랙 재킷과 긴 바지에|세 줄의 흰색 테이프를 덧댔어요.","22253b 1c1e2d f4f4f6"],["tee","하계 체육복","Summer Sportswear","어깨에 흰 줄이 들어간 반팔 티셔츠와|통이 넉넉한 반바지 조합이에요.","1c1e2d f4f4f6"]];let d=!1,i="wear",L="25",u=1,f="both",h;const k=new URLSearchParams(location.search),j=p.findIndex(([e])=>e===k.get("outfit"));j!==-1&&(u=j);["front","back","wear","portrait","field","loom","sleeve","court"].includes(k.get("view"))&&(i=k.get("view"),d=i==="court");["Yun","Jun"].includes(k.get("person"))&&(f=k.get("person"));k.get("year")==="24"&&(L="24");const S={spin:!1,wind:!matchMedia("(prefers-reduced-motion: reduce)").matches},we=e=>({track:"joggers",tee:"shorts"})[p[u][0]]||(e==="Yun"?"skirt":"trousers"),P=()=>Object.fromEntries(["Yun","Jun"].filter(e=>f==="both"||f===e).map(e=>[e,[e+"-head",e+"-body",e+"-"+p[u][0],we(e),e+"-court",e+"-socks"]]));t("#count").textContent=p.length;for(const[e,[n,r]]of p.entries()){const a=document.createElement("button");a.innerHTML='<img src="'+M("/previews/"+n+".webp")+'" alt=""><span>'+r+'</span><i data-lucide="check"></i>',a.onclick=()=>{u=e,(d||i==="loom"||i==="sleeve"&&u>1)&&x(!1),w()},t("#clothes").append(a)}function V(e){d=e==="court",i=e,h?.reset(),w()}v("#views button").forEach(e=>e.onclick=()=>V(e.dataset.view));t("#measure").onclick=()=>{N("착장의 실 단위 계산"),I(t("#content"),P())};t("#portrait").onclick=()=>{const e=i==="portrait"?"wear":"portrait";e==="portrait"&&f==="both"&&innerWidth<760&&(f="Yun"),d=!1,V(e)};t("#year").onclick=()=>{L=L==="25"?"24":"25",V("sleeve")};t("#art").onclick=()=>{const e=p[u][0];N(p[u][1]+" · 자수 도안");const n=document.createElement("img");n.className="sheet",n.src=M("/artwork/"+e+".svg"),n.alt=e==="school"?"HANBOM과 방패형 교표":"HANBOM과 학생자치회 원형 문장",n.style.background=e==="school"?"#68101e":"#111115";const r=document.createElement("a");r.href=n.src,r.download=e+".svg",r.textContent="등판 SVG 저장";const a=r.cloneNode();a.href=M("/artwork/Hanbom.pdf"),a.download="Hanbom.pdf",a.textContent="두 등판과 자수 작도 PDF 저장",t("#content").append(n,a,r);const o=document.createElement("img");o.src=M("/artwork/details.svg"),o.className="sheet",o.alt="왼쪽 가슴 H와 양 소매의 숫자 및 학교 교표",t("#content").append(o);const s=r.cloneNode();s.href=o.src,s.download="details.svg",s.textContent="앞면과 소매 SVG 저장",t("#content").append(s)};function x(e){i=e?"court":"wear",d=e,h?.reset()}t("#shoes").onclick=()=>{x(!d),w()};function w(){const[,e,n,r,a]=i==="loom"?["loom","능직 조직","Twill · 2 / 2","가로와 세로로 실 18가닥씩 엮은|1cm 직물의 움직임을 살펴보세요.","68101e 941f38"]:d?["court","스니커즈","VL Court Base · ID3711","화이트 갑피와 블랙 세 줄 장식,|검 브라운 밑창을 돌려서 살펴보세요.","f3f3f7 ccc6ba 19191e 654d41"]:p[u];t("#shoes").setAttribute("aria-pressed",d),t("#shoes").title=d?"전신으로 돌아가기":"스니커즈만 보기",t("#shoes").setAttribute("aria-label",t("#shoes").title),t("#wind").disabled=d;const o=i==="field"?"변위 재생":"바람 효과";if(t("#wind span").textContent=o,t("#wind").setAttribute("aria-label",o),t("#wind").title=o,t("#portrait").setAttribute("aria-pressed",i==="portrait"),t("#portrait").title=i==="portrait"?"전신으로 돌아가기":"얼굴 확대",t("#portrait").setAttribute("aria-label",t("#portrait").title),t("#measure").hidden=i!=="field",t("#patches").hidden=u>1||d||["loom","field","portrait"].includes(i),t("#year").textContent="소매 "+L,t("#intro").classList.toggle("long",e.length>6),v("#views button").forEach(c=>c.setAttribute("aria-pressed",c.dataset.view===i)),v(".people button").forEach(c=>c.disabled=i==="loom"),t("h1").textContent=e,t("#season").textContent=d?"ID3711 · "+(f==="Yun"?"윤 235 mm":"준 265 mm"):n,t("#description").innerText=i==="field"?`색상은 정지 위치에서 옷이
이동한 거리를 나타내요.`:r.replace("|",`
`),t("#palette").style.display=i==="field"?"none":"",t("#palette").innerHTML=a.split(" ").map(c=>'<span title="#'+c+'" style="background:#'+c+'"></span>').join(""),v("#clothes button").forEach((c,b)=>c.setAttribute("aria-pressed",!d&&i!=="loom"&&b===u)),v(".people button").forEach(c=>c.setAttribute("aria-pressed",f===c.dataset.person)),location.protocol==="http:"||location.protocol==="https:"){const c=new URL(location.href);c.searchParams.set("view",i),c.searchParams.set("outfit",p[u][0]),c.searchParams.set("year",L),c.searchParams.set("person",f),history.replaceState(null,"",c)}const s=f==="Jun"?"Jun":"Yun",l=["wear","field","portrait"].includes(i)?P():i==="loom"?{loom:["loom"]}:d?{court:[(f==="Yun"?"Yun":"Jun")+"-court"]}:{garment:[s+"-"+p[u][0]]};h?.dress(l,i,L)}function G(e,n){S[e]=n,t("#"+e).setAttribute("aria-checked",n)}for(const e of["wind","spin"])G(e,S[e]),t("#"+e).onclick=()=>G(e,!S[e]);v(".people button").forEach(e=>e.onclick=()=>{f=e.dataset.person,h?.reset(),w()});function D(e){document.body.classList.toggle("focused",e);const n=e?"원래 크기로":"크게 보기";t("#focus").setAttribute("aria-label",n),t("#focus").title=n,t("#focus").innerHTML='<i data-lucide="'+(e?"minimize":"maximize")+'"></i>',C()}t("#focus").onclick=()=>D(!document.body.classList.contains("focused"));document.addEventListener("keydown",e=>{e.key==="Escape"&&!t("dialog").open&&(D(!1),i!=="wear"&&(x(!1),w()))});function N(e){t("dialog h2").textContent=e,t("#content").replaceChildren(),t("dialog").showModal(),t("dialog").scrollTop=0}t("#journal").onclick=()=>{N("개발기");for(const e of pe.split(`
`).filter(n=>n&&!n.startsWith("# "))){const n=document.createElement(e.startsWith("## ")?"h3":"p");n.textContent=e.replace(/^## /,"").replaceAll("`",""),t("#content").append(n)}};t("#download").onclick=()=>{N("모델 다운로드");function e(n,r,a,o){const s=document.createElement("a");s.href=n,s.download=r,s.innerHTML="<strong>"+a+"</strong><small>"+o+'</small><i data-lucide="download"></i>',t("#content").append(s)}if(e(ge,"Hanbom.blend","전체 Blender 프로젝트","BLEND"),e(he,"Loom.blend","능직 조직 시뮬레이션","BLEND"),i==="loom"){e(M("/models/loom.glb"),"loom.glb","실 36가닥의 움직임","GLB"),C();return}if(d){const n=f==="Yun"?"Yun":"Jun";e(M("/models/"+n+"-court.glb"),n+"-court.glb","VL Court Base · ID3711","GLB"),C();return}for(const[n,r]of Object.entries(P())){const a=document.createElement("h3");a.textContent=(n==="Yun"?"여학생":"남학생")+" · "+p[u][1],t("#content").append(a),r.forEach((o,s)=>e(M("/models/"+o+".glb"),o+".glb",["머리와 얼굴","몸","상의","하의","스니커즈","양말"][s],"GLB"))}C()};t("dialog").onclick=e=>{e.target===t("dialog")&&t("dialog").close()};w();C();function R(e=""){t("#notice").textContent=e}try{const{studio:e}=await z(async()=>{const{studio:n}=await import("./studio-DRTyyCO5.js");return{studio:n}},__vite__mapDeps([0,1]),import.meta.url);h=await e(t("#viewport"),S,R,()=>G("spin",!1)),t("#minus").onclick=()=>h.zoom(1/1.2),t("#plus").onclick=()=>h.zoom(1.2),t("#home").onclick=()=>{i!=="wear"?(x(!1),w()):h.reset()},t("#photo").onclick=()=>h.save(t("h1").textContent),w()}catch(e){console.error(e),R("3D를 열 수 없습니다. WebGL 2 지원과 연결을 확인해 주세요.")}
