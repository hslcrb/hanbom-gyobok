function u(e){return globalThis.hanbomFiles?.[e]??new URL("."+e,document.baseURI).href}const y={value:!1};function k(e){e.uniforms.uTravel=y,e.vertexShader=`varying float vTravel;
`+e.vertexShader.replace("#include <morphtarget_vertex>",`#include <morphtarget_vertex>
       vTravel = 1000.0 * length(mat3(modelMatrix) * (transformed - position));`),e.fragmentShader=`varying float vTravel; uniform bool uTravel;
`+e.fragmentShader.replace("#include <opaque_fragment>",`if (uTravel) {
         float s = clamp(vTravel / 6.0, 0.0, 1.0);
         vec3 cold = mix(vec3(.021,.029,.105), vec3(.018,.545,.66), smoothstep(0.,.34,s));
         vec3 warm = mix(vec3(1.,.676,.107), vec3(.91,.044,.089), smoothstep(.67,1.,s));
         outgoingLight = mix(cold,warm,smoothstep(.34,.67,s)) * (.67+.33*abs(normal.z));
       }
       #include <opaque_fragment>`)}const $={twill:"능직",plain:"평직",satin:"수자직",loop:"편물"},v=e=>e.toLocaleString("ko-KR");let x;function T(e){const{probe:i,panels:s}=e,{um:m,first:n}=i,l=s[i.index],o=Array.from({length:193},(r,c)=>m.reduce((g,[b,M],w)=>{const d=2*Math.PI*(2*w+1)*c/192,f=h=>h[0][6][6]-h[1][6][6];return g+f(b)*Math.cos(d)+f(M)*Math.sin(d)},0)),t=Math.max(...o.map(Math.abs)),a=Math.max(1,t),p=o.map((r,c)=>`${12+c*2},${58-r*43/a}`).join(" ");return`<p>${$[l.weave]} · 실 간격 ${l.pitchMM.map(r=>r.toFixed(2)).join(" × ")} mm</p>
    <svg class="wave" viewBox="0 0 408 137" role="img" aria-label="8초간 두 실의 상대 변위">
      <path d="M12 58H396 M108 13V104 M204 13V104 M300 13V104" stroke="#dedee7" stroke-width="1"/>
      <polyline fill="none" stroke="#a62052" stroke-width="2.2" points="${p}"/>
      <g font-size="13" fill="#575765"><text x="12" y="125">0초</text><text x="204" y="125" text-anchor="middle">4초</text>
      <text x="396" y="125" text-anchor="end">8초</text></g>
    </svg>
    <p>주 패널의 ${n[0]+7}행 ${n[1]+7}열에서 두 실의 상대 변위는 최대 ${t.toFixed(1)} μm입니다.</p>`}async function j(e,i){const s=document.createElement("p");s.textContent="착장 계산 결과를 읽고 있습니다.",e.append(s);try{if(x??=await fetch(u("/models/fabric.json")).then(t=>t.json()),!s.isConnected)return;const m=[];for(const[t,a]of Object.entries(i)){const p=t==="Yun"?"윤":"준";for(const[r,c]of[a[2],a[3],a[5]].entries())m.push({label:p+" · "+["상의","하의","양말"][r],key:c})}const n=document.createElement("select");n.setAttribute("aria-label","옷 선택");for(const{key:t,label:a}of m)n.add(new Option(a,t));const l=document.createElement("div");e.replaceChildren(n,l),n.onchange=()=>{const t=x[n.value];l.innerHTML=`
        <h3>실 교차점과 편물 연결점 ${v(t.crossings)}곳</h3>
        <p>계산한 원단 패널 ${v(t.panels.length)}개 · 8초 반복</p>
        <h3>두 실 사이의 움직임</h3>
        ${T(t)}
        <p>그래프는 원단에서 계산한 한 지점의 상대 운동입니다. 전신 색상은 옷이 몸에 닿는 범위를 고려한 뒤 정지 위치에서 이동한 거리입니다.</p>
        <p>실 간격과 탄성은 재질별 추정값입니다. 직물은 날실과 씨실을, 편물은 서로 맞물린 코의 두 방향을 계산했습니다.</p>`},n.onchange();const o=document.createElement("a");o.href=u("/models/fabric.json"),o.textContent="전체 패널 계산 기록 저장 · JSON",o.download="fabric.json",e.append(o)}catch{s.textContent="계산 기록을 불러오지 못했습니다."}}export{u as a,y as f,j as i,k as s};
