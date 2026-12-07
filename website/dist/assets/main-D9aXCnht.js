(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const i of document.querySelectorAll('link[rel="modulepreload"]'))r(i);new MutationObserver(i=>{for(const o of i)if(o.type==="childList")for(const n of o.addedNodes)n.tagName==="LINK"&&n.rel==="modulepreload"&&r(n)}).observe(document,{childList:!0,subtree:!0});function a(i){const o={};return i.integrity&&(o.integrity=i.integrity),i.referrerPolicy&&(o.referrerPolicy=i.referrerPolicy),i.crossOrigin==="use-credentials"?o.credentials="include":i.crossOrigin==="anonymous"?o.credentials="omit":o.credentials="same-origin",o}function r(i){if(i.ep)return;i.ep=!0;const o=a(i);fetch(i.href,o)}})();async function P(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function j(e,t){try{const a=localStorage.getItem(e);if(!a)return t;const r=JSON.parse(a);return typeof r=="object"&&r!==null?{...t,...r}:t}catch{return t}}function F(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}function _(e,t,a,r){const i={schema:1,package_version:a.package_version,data_sha256:a.data_sha256,claim_ids:r,exported_at:new Date().toISOString(),...t},o=new Blob([JSON.stringify(i,null,1)],{type:"application/json"}),n=document.createElement("a");n.href=URL.createObjectURL(o),n.download=e,n.click(),URL.revokeObjectURL(n.href)}const f=document.querySelector("#status"),R=document.querySelector("#error"),p=document.querySelector("#app"),A="lbrc-blockselect-prefs",$=[[1e-4,"1e-4"],[1e-5,"1e-5"],[1e-6,"1e-6"]],b=e=>$.find(([t])=>t===e)?.[1]??String(e),q=e=>e.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]),d=(e,t)=>q(e.claims.find(a=>a.id===t)?.text??""),w=e=>e.toLocaleString("en-US"),k=(e,t=2)=>`${(e*100).toFixed(t)}%`,v=e=>Math.min(e.bytes.lorenzo,e.bytes.identity)+1,y=e=>1-e.bytes.select/v(e),S=e=>Math.floor(e/16)<2,T=e=>[...e.choices].filter((t,a)=>t==="0"===S(a)).length/64;function H(e){p.innerHTML=`
  <header class="sheet-head">
    <p class="kicker">Study of arXiv 2606.05389v2, LBRC residual coder</p>
    <h1>Choosing a predictor per block in a residual coder for scientific data</h1>
    <p class="question">Question: inside the training-free LBRC coder, does choosing per block between the Lorenzo stencil and no prediction save bytes when the residual is smooth in one region and close to white noise in another?</p>
  </header>

  <section class="first" aria-label="Question and results">
    <div class="split">
      <article class="card">
        <h2 class="card-h">What the paper showed, on its E3SM, JHTDB and ERA5 data</h2>
        <p>LBRC codes the residual left after a learned base reconstruction. Against the GAE residual coder it reports a 30% to 60% higher compression ratio at block-level NRMSE 1e-6 to 1e-4.</p>
      </article>
      <article class="card accent-edge">
        <h2 class="card-h">What we measured, on 30 synthetic mixed fields (noise in one half)</h2>
        <p class="lead-num">${d(e,"C1")}</p>
        <p class="control-line">Control, on 30 smooth fields with no noise: ${d(e,"C3")}</p>
      </article>
    </div>
    <div class="example" id="example"></div>
  </section>

  <section aria-labelledby="paper-h">
    <h2 id="paper-h">The paper: residual coding after a learned base</h2>
    <div class="stack-grid">
      <div><h3>What it set out to do</h3><p>Learned compressors for scientific data leave a residual that must still be coded to meet a per-block error bound. The paper proposes LBRC, a coder that needs no training, and compares it with GAE and NGLR.</p></div>
      <div><h3>Method in plain terms</h3><p>Each block of the residual is quantized with the largest step that keeps its NRMSE at the target, predicted from its neighbours with the 3D Lorenzo stencil, mapped to unsigned integers, split into bit planes and coded losslessly.</p></div>
      <div><h3>What we reproduced, on synthetic fields with a Fourier base</h3><p>${d(e,"C5")}</p><p class="muted">Our base is a Fourier low-pass, not the paper's learned CAESAR-V base, and GAE is replaced by a field-level PCA stand-in. The gap in size may come from these differences in setup; that was not tested.</p></div>
    </div>
  </section>

  <section aria-labelledby="ext-h">
    <h2 id="ext-h">Our extension: one predictor choice per block</h2>
    <p>Lorenzo prediction helps where the residual is correlated and hurts where it is close to white, because it multiplies the variance of a decorrelated integer residual. The extension picks, for each of the 64 blocks of 16 cubed, the smaller of Lorenzo and no prediction, and pays 1 flag byte per block. The control picks one predictor for the whole field.</p>
    <h3>On the mixed family (noise in one half)</h3>
    <ul class="facts">
      <li>${d(e,"C1")}</li>
      <li>${d(e,"C2")}</li>
      <li>${d(e,"C4")}</li>
    </ul>
    <h3>On the smooth family (no noise)</h3>
    <p>${d(e,"C3")}</p>
    <figure class="chart-fig">
      <figcaption id="chart-cap"></figcaption>
      <div class="scroll-region" role="region" aria-label="Per-field saving chart" tabindex="0" id="chart"></div>
    </figure>
  </section>

  <section aria-labelledby="app-h" id="inspector">
    <h2 id="app-h">Block inspector: one field from the validated run</h2>
    <p>Pick a field, see which blocks switched to no prediction, compare the byte counts and export the record. Every count comes from the validated evaluation rows.</p>
    <div class="inspector">
      <form class="controls" id="controls">
        <label>Family <select id="family"><option value="mixed">mixed (noise in one half)</option><option value="smooth">smooth (no noise)</option></select></label>
        <label>Field seed <select id="seed"></select></label>
        <label>NRMSE target <select id="tau">${$.map(([s,u])=>`<option value="${s}">${u}</option>`).join("")}</select></label>
        <button type="button" id="export">Export this field record</button>
        <p class="muted small">The export carries the data hash and claim ids; tools/check_export.py checks it.</p>
      </form>
      <div class="lattice-wrap">
        <h3 id="lattice-h"></h3>
        <div class="lattice" id="lattice"></div>
        <p class="legend"><span class="cell L sample" aria-hidden="true">L</span> Lorenzo <span class="cell z sample" aria-hidden="true"></span> no prediction <span class="cell sample hatch" aria-hidden="true"></span> noisy half</p>
        <p id="agree"></p>
      </div>
      <div class="ledger-wrap">
        <h3>Coded bytes for this field</h3>
        <dl class="ledger" id="ledger"></dl>
        <p id="ledger-note"></p>
      </div>
    </div>
  </section>

  <section aria-labelledby="more-h">
    <h2 id="more-h">Methods, limits and evidence</h2>
    <details><summary>Methods</summary>
      <p>Synthetic 64 by 64 by 64 float32 Gaussian random fields with spectrum slope -6. The mixed family adds white noise of standard deviation 0.3 where the first index is below 32. Base: Fourier low-pass with 3 modes per axis. Coders share one quantizer, zigzag map, bit-plane split and LZMA2. Seeds 0 to 29 per family; the protocol was sealed before the evaluation run.</p>
      <p>Saving g is 1 minus select bytes over control bytes, where control is the better single predictor for the field plus 1 flag byte.</p>
    </details>
    <details><summary>Limits</summary>
      <ul>
        <li>Synthetic fields only. The mixed family has a clean noisy half by construction, so the measured saving is not an estimate for E3SM, JHTDB or ERA5.</li>
        <li>The base is not the learned CAESAR-V base, and GAE is a PCA stand-in.</li>
        <li>Block size and the lossless coder are our choices; the paper does not state them.</li>
      </ul>
    </details>
    <details><summary>Evidence and checks</summary>
      <ul><li>${d(e,"C6")}</li><li>${d(e,"C7")}</li><li>${d(e,"C8")}</li></ul>
      <p class="muted small">Data hash <code class="hash">${q(e.data_sha256)}</code></p>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Zhu, Ranka, Rangarajan, "Residual Modeling for High-Fidelity Learned Compression of Scientific Data", <a href="https://arxiv.org/abs/2606.05389">arXiv 2606.05389v2</a>, arXiv non-exclusive distribution license.</li>
        <li>No code was released with the paper; LBRC and the PCA stand-in were reimplemented in NumPy.</li>
        <li>Design review checklist adapted from Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;const t=j(A,{family:"mixed",seed:0,tau:1e-5}),a=p.querySelector("#family"),r=p.querySelector("#seed"),i=p.querySelector("#tau");r.innerHTML=[...new Set(e.cases.map(s=>s.seed))].map(s=>`<option value="${s}">${s}</option>`).join(""),a.value=t.family==="smooth"?"smooth":"mixed",r.value=String(e.cases.some(s=>s.seed===t.seed)?t.seed:0),i.value=String($.some(([s])=>s===t.tau)?t.tau:1e-5);const o=()=>e.cases.find(s=>s.family===a.value&&s.seed===Number(r.value)&&s.tau===Number(i.value)),n=()=>{const s=o();F(A,{family:s.family,seed:s.seed,tau:s.tau}),D(s),U(s),N(e,s)};[a,r,i].forEach(s=>s.addEventListener("change",n)),p.querySelector("#export").addEventListener("click",()=>{const s=o();_(`lbrc-blockselect-${s.family}-seed${s.seed}-tau${b(s.tau)}.json`,{case:s,control_bytes:v(s),saving_g:y(s),agreement:T(s)},e,["C1","C2","C3"])});const h=e.cases.find(s=>s.family==="mixed"&&s.seed===0&&s.tau===1e-5);p.querySelector("#example").innerHTML=`<p><span class="tag">Saved example</span> Mixed field, seed ${h.seed}, NRMSE ${b(h.tau)}: per-block selection coded <b class="num">${w(h.bytes.select)}</b> bytes against <b class="num">${w(v(h))}</b> for the per-field control, a saving of ${k(y(h))}.</p><a class="action" href="#inspector">Inspect this field block by block</a>`,n()}function D(e){const t=e.family==="mixed"?"Mixed field (noise in one half)":"Smooth field (no noise)";document.querySelector("#lattice-h").textContent=`${t}, seed ${e.seed}, NRMSE ${b(e.tau)}: chosen predictor per block`;const a=e.family==="mixed",r=[0,1,2,3].map(o=>{const n=Array.from({length:16},(h,s)=>{const u=o*16+s,c=e.choices[u];return`<span class="cell ${c==="L"?"L":"z"}${a&&S(u)?" hatch":""}" role="img" aria-label="block ${u}: ${c==="L"?"Lorenzo":"no prediction"}${a&&S(u)?", noisy half":""}">${c==="L"?"L":""}</span>`}).join("");return`<div class="slice"><p class="slice-label">first index ${o}</p><div class="slice-grid">${n}</div></div>`}).join("");document.querySelector("#lattice").innerHTML=r;const i=[...e.choices].filter(o=>o==="0").length;document.querySelector("#agree").textContent=a?`${i} of 64 blocks chose no prediction; ${Math.round(T(e)*64)} of 64 blocks match the noisy-half mask.`:`${i} of 64 blocks chose no prediction. Smooth fields have no noisy half, so there is no mask to match.`}function U(e){const t=[["Per-block selection",e.bytes.select],["Control (better single predictor + 1 byte)",v(e)],["Lorenzo on every block",e.bytes.lorenzo],["No prediction on every block",e.bytes.identity],["PCA stand-in for GAE",e.bytes.pca]];document.querySelector("#ledger").innerHTML=t.map(([i,o],n)=>`<dt${n===0?' class="sel"':""}>${i}</dt><dd class="num">${w(o)}</dd>`).join("");const a=y(e),r=Math.min(e.bytes.lorenzo,e.bytes.identity);document.querySelector("#ledger-note").textContent=`Saving g for this field: ${k(a)} (${a>0?"selection smaller":"selection larger"} than the control). Better LBRC predictor over the PCA stand-in: ${(e.bytes.pca/r).toFixed(3)} times the compression ratio.`}let L=null,C=0;function z(){const e=document.querySelector("#chart"),t=e?Math.floor(e.clientWidth):0;return t>0?Math.min(640,Math.max(280,t)):640}function N(e,t){L=[e,t],C=z();const a=["mixed","smooth"].map(l=>e.cases.filter(g=>g.family===l&&g.tau===t.tau)),r=a.flat().map(y),i=Math.min(-.01,...r),o=Math.max(.01,...r)*1.08,n=C,h=168,s=n<480?64:96,u=16,c=l=>s+(l-i)/(o-i)*(n-s-u),x=[56,116],M=[];for(let l=Math.ceil(i*100);l<=Math.floor(o*100);l++)M.push(l/100);const O=a.map((l,g)=>l.map(m=>{const E=m.family===t.family&&m.seed===t.seed;return`<circle cx="${c(y(m)).toFixed(1)}" cy="${x[g]}" r="${E?6:3.5}" class="${E?"dot sel":"dot "+m.family}"><title>${m.family} seed ${m.seed}: ${k(y(m))}</title></circle>`}).join("")).join("");document.querySelector("#chart-cap").textContent=`Saving g per field at NRMSE ${b(t.tau)}, 30 mixed and 30 smooth fields. Band: the 0.5% tie margin. Ringed: the field in the inspector.`,document.querySelector("#chart").innerHTML=`<svg viewBox="0 0 ${n} ${h}" width="${n}" height="${h}" role="img" aria-label="Dot chart of per-field saving at NRMSE ${b(t.tau)}">
    <rect x="${c(-.005)}" y="28" width="${c(.005)-c(-.005)}" height="112" class="band"/>
    ${M.map(l=>`<line x1="${c(l)}" x2="${c(l)}" y1="28" y2="140" class="${l===0?"zero":"grid"}"/><text x="${c(l)}" y="158" class="tick">${(l*100).toFixed(0)}%</text>`).join("")}
    <text x="8" y="${x[0]+4}" class="row-label">mixed</text><text x="8" y="${x[1]+4}" class="row-label">smooth</text>
    ${O}
  </svg>`}async function B(){f.setAttribute("aria-busy","true"),f.textContent="Loading saved results",R.hidden=!0;try{const e=await P();if(!Array.isArray(e.cases)||e.cases.length===0)throw new Error("no cases");H(e),p.hidden=!1,p.setAttribute("data-ready",""),f.setAttribute("aria-busy","false"),f.textContent="Saved results loaded"}catch{f.setAttribute("aria-busy","false"),f.textContent="",R.hidden=!1}}new ResizeObserver(()=>{L&&z()!==C&&N(...L)}).observe(p);document.querySelector("#retry").addEventListener("click",()=>{B()});B();
