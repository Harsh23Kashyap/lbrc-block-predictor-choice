import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

interface Case {
  family: "mixed" | "smooth";
  seed: number;
  tau: number;
  bytes: { lorenzo: number; identity: number; select: number; pca: number };
  choices: string;
}
type Data = StudyData & { cases: Case[] };

const PREFS_KEY = "lbrc-blockselect-prefs";
const TAUS: [number, string][] = [[1e-4, "1e-4"], [1e-5, "1e-5"], [1e-6, "1e-6"]];
const tauLabel = (t: number) => TAUS.find(([v]) => v === t)?.[1] ?? String(t);

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const claimText = (d: Data, id: string) => esc(d.claims.find((c) => c.id === id)?.text ?? "");
const fmtInt = (n: number) => n.toLocaleString("en-US");
const pct = (x: number, digits = 2) => `${(x * 100).toFixed(digits)}%`;

const control = (c: Case) => Math.min(c.bytes.lorenzo, c.bytes.identity) + 1;
const saving = (c: Case) => 1 - c.bytes.select / control(c);
// Noisy half: first index below 32, which is the first 32 of the 64 blocks in i, j, k order.
const noisy = (b: number) => Math.floor(b / 16) < 2;
const agreement = (c: Case) => [...c.choices].filter((ch, b) => (ch === "0") === noisy(b)).length / 64;

function render(d: Data): void {
  app.innerHTML = `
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
        <p class="lead-num">${claimText(d, "C1")}</p>
        <p class="control-line">Control, on 30 smooth fields with no noise: ${claimText(d, "C3")}</p>
      </article>
    </div>
    <div class="example" id="example"></div>
  </section>

  <section aria-labelledby="paper-h">
    <h2 id="paper-h">The paper: residual coding after a learned base</h2>
    <div class="stack-grid">
      <div><h3>What it set out to do</h3><p>Learned compressors for scientific data leave a residual that must still be coded to meet a per-block error bound. The paper proposes LBRC, a coder that needs no training, and compares it with GAE and NGLR.</p></div>
      <div><h3>Method in plain terms</h3><p>Each block of the residual is quantized with the largest step that keeps its NRMSE at the target, predicted from its neighbours with the 3D Lorenzo stencil, mapped to unsigned integers, split into bit planes and coded losslessly.</p></div>
      <div><h3>What we reproduced, on synthetic fields with a Fourier base</h3><p>${claimText(d, "C5")}</p><p class="muted">Our base is a Fourier low-pass, not the paper's learned CAESAR-V base, and GAE is replaced by a field-level PCA stand-in. The gap in size may come from these differences in setup; that was not tested.</p></div>
    </div>
  </section>

  <section aria-labelledby="ext-h">
    <h2 id="ext-h">Our extension: one predictor choice per block</h2>
    <p>Lorenzo prediction helps where the residual is correlated and hurts where it is close to white, because it multiplies the variance of a decorrelated integer residual. The extension picks, for each of the 64 blocks of 16 cubed, the smaller of Lorenzo and no prediction, and pays 1 flag byte per block. The control picks one predictor for the whole field.</p>
    <h3>On the mixed family (noise in one half)</h3>
    <ul class="facts">
      <li>${claimText(d, "C1")}</li>
      <li>${claimText(d, "C2")}</li>
      <li>${claimText(d, "C4")}</li>
    </ul>
    <h3>On the smooth family (no noise)</h3>
    <p>${claimText(d, "C3")}</p>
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
        <label>NRMSE target <select id="tau">${TAUS.map(([v, l]) => `<option value="${v}">${l}</option>`).join("")}</select></label>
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
      <ul><li>${claimText(d, "C6")}</li><li>${claimText(d, "C7")}</li><li>${claimText(d, "C8")}</li></ul>
      <p class="muted small">Data hash <code class="hash">${esc(d.data_sha256)}</code></p>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Zhu, Ranka, Rangarajan, "Residual Modeling for High-Fidelity Learned Compression of Scientific Data", <a href="https://arxiv.org/abs/2606.05389">arXiv 2606.05389v2</a>, arXiv non-exclusive distribution license.</li>
        <li>No code was released with the paper; LBRC and the PCA stand-in were reimplemented in NumPy.</li>
        <li>Design review checklist adapted from Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;

  const prefs = readPrefs(PREFS_KEY, { family: "mixed", seed: 0, tau: 1e-5 });
  const fam = app.querySelector<HTMLSelectElement>("#family")!;
  const seed = app.querySelector<HTMLSelectElement>("#seed")!;
  const tau = app.querySelector<HTMLSelectElement>("#tau")!;
  seed.innerHTML = [...new Set(d.cases.map((c) => c.seed))].map((s) => `<option value="${s}">${s}</option>`).join("");
  fam.value = prefs.family === "smooth" ? "smooth" : "mixed";
  seed.value = String(d.cases.some((c) => c.seed === prefs.seed) ? prefs.seed : 0);
  tau.value = String(TAUS.some(([v]) => v === prefs.tau) ? prefs.tau : 1e-5);

  const current = (): Case => d.cases.find((c) => c.family === fam.value && c.seed === Number(seed.value) && c.tau === Number(tau.value))!;
  const update = () => {
    const c = current();
    writePrefs(PREFS_KEY, { family: c.family, seed: c.seed, tau: c.tau });
    drawLattice(c);
    drawLedger(c);
    drawChart(d, c);
  };
  [fam, seed, tau].forEach((el) => el.addEventListener("change", update));
  app.querySelector("#export")!.addEventListener("click", () => {
    const c = current();
    downloadJson(`lbrc-blockselect-${c.family}-seed${c.seed}-tau${tauLabel(c.tau)}.json`,
      { case: c, control_bytes: control(c), saving_g: saving(c), agreement: agreement(c) }, d, ["C1", "C2", "C3"]);
  });

  const ex = d.cases.find((c) => c.family === "mixed" && c.seed === 0 && c.tau === 1e-5)!;
  app.querySelector("#example")!.innerHTML = `<p><span class="tag">Saved example</span> Mixed field, seed ${ex.seed}, NRMSE ${tauLabel(ex.tau)}: per-block selection coded <b class="num">${fmtInt(ex.bytes.select)}</b> bytes against <b class="num">${fmtInt(control(ex))}</b> for the per-field control, a saving of ${pct(saving(ex))}.</p><a class="action" href="#inspector">Inspect this field block by block</a>`;
  update();
}

function drawLattice(c: Case): void {
  const fam = c.family === "mixed" ? "Mixed field (noise in one half)" : "Smooth field (no noise)";
  document.querySelector("#lattice-h")!.textContent = `${fam}, seed ${c.seed}, NRMSE ${tauLabel(c.tau)}: chosen predictor per block`;
  const mixed = c.family === "mixed";
  const slices = [0, 1, 2, 3].map((i) => {
    const cells = Array.from({ length: 16 }, (_, k) => {
      const b = i * 16 + k;
      const ch = c.choices[b];
      return `<span class="cell ${ch === "L" ? "L" : "z"}${mixed && noisy(b) ? " hatch" : ""}" role="img" aria-label="block ${b}: ${ch === "L" ? "Lorenzo" : "no prediction"}${mixed && noisy(b) ? ", noisy half" : ""}">${ch === "L" ? "L" : ""}</span>`;
    }).join("");
    return `<div class="slice"><p class="slice-label">first index ${i}</p><div class="slice-grid">${cells}</div></div>`;
  }).join("");
  document.querySelector("#lattice")!.innerHTML = slices;
  const none = [...c.choices].filter((x) => x === "0").length;
  document.querySelector("#agree")!.textContent = mixed
    ? `${none} of 64 blocks chose no prediction; ${Math.round(agreement(c) * 64)} of 64 blocks match the noisy-half mask.`
    : `${none} of 64 blocks chose no prediction. Smooth fields have no noisy half, so there is no mask to match.`;
}

function drawLedger(c: Case): void {
  const rows: [string, number][] = [
    ["Per-block selection", c.bytes.select],
    ["Control (better single predictor + 1 byte)", control(c)],
    ["Lorenzo on every block", c.bytes.lorenzo],
    ["No prediction on every block", c.bytes.identity],
    ["PCA stand-in for GAE", c.bytes.pca],
  ];
  document.querySelector("#ledger")!.innerHTML = rows.map(([k, v], i) => `<dt${i === 0 ? ' class="sel"' : ""}>${k}</dt><dd class="num">${fmtInt(v)}</dd>`).join("");
  const g = saving(c);
  const lbrc = Math.min(c.bytes.lorenzo, c.bytes.identity);
  document.querySelector("#ledger-note")!.textContent = `Saving g for this field: ${pct(g)} (${g > 0 ? "selection smaller" : "selection larger"} than the control). Better LBRC predictor over the PCA stand-in: ${(c.bytes.pca / lbrc).toFixed(3)} times the compression ratio.`;
}

let chartArgs: [Data, Case] | null = null;
let chartWidth = 0;

function chartBoxWidth(): number {
  const el = document.querySelector<HTMLElement>("#chart");
  const w = el ? Math.floor(el.clientWidth) : 0;
  return w > 0 ? Math.min(640, Math.max(280, w)) : 640;
}

function drawChart(d: Data, sel: Case): void {
  chartArgs = [d, sel];
  chartWidth = chartBoxWidth();
  const rows = (["mixed", "smooth"] as const).map((f) => d.cases.filter((c) => c.family === f && c.tau === sel.tau));
  const all = rows.flat().map(saving);
  const lo = Math.min(-0.01, ...all), hi = Math.max(0.01, ...all) * 1.08;
  const W = chartWidth, H = 168, L = W < 480 ? 64 : 96, R = 16;
  const x = (v: number) => L + ((v - lo) / (hi - lo)) * (W - L - R);
  const ys = [56, 116];
  const ticks: number[] = [];
  for (let t = Math.ceil(lo * 100); t <= Math.floor(hi * 100); t++) ticks.push(t / 100);
  const dots = rows.map((list, ri) => list.map((c) => {
    const isSel = c.family === sel.family && c.seed === sel.seed;
    return `<circle cx="${x(saving(c)).toFixed(1)}" cy="${ys[ri]}" r="${isSel ? 6 : 3.5}" class="${isSel ? "dot sel" : "dot " + c.family}"><title>${c.family} seed ${c.seed}: ${pct(saving(c))}</title></circle>`;
  }).join("")).join("");
  document.querySelector("#chart-cap")!.textContent = `Saving g per field at NRMSE ${tauLabel(sel.tau)}, 30 mixed and 30 smooth fields. Band: the 0.5% tie margin. Ringed: the field in the inspector.`;
  document.querySelector("#chart")!.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Dot chart of per-field saving at NRMSE ${tauLabel(sel.tau)}">
    <rect x="${x(-0.005)}" y="28" width="${x(0.005) - x(-0.005)}" height="112" class="band"/>
    ${ticks.map((t) => `<line x1="${x(t)}" x2="${x(t)}" y1="28" y2="140" class="${t === 0 ? "zero" : "grid"}"/><text x="${x(t)}" y="158" class="tick">${(t * 100).toFixed(0)}%</text>`).join("")}
    <text x="8" y="${ys[0] + 4}" class="row-label">mixed</text><text x="8" y="${ys[1] + 4}" class="row-label">smooth</text>
    ${dots}
  </svg>`;
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cases) || data.cases.length === 0) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

new ResizeObserver(() => {
  if (chartArgs && chartBoxWidth() !== chartWidth) drawChart(...chartArgs);
}).observe(app);

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
