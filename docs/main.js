import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import * as build from './scenes.js';
import { grade } from './grade.js';


const evidence = await fetch('evidence.json').then(r => r.json());
const { ease } = build, $ = s => document.querySelector(s), n = x => x.toLocaleString('en'), pc = x => Math.round(100 * x) + '%';
const E = evidence, one = E.primary, S = E.sens, L = E.labels, part = E.part === 'pilot' ? ' in the pilot' : '';
const ci = e => `${pc(e.p)} (95% CI ${Math.round(100 * e.lo)} to ${Math.round(100 * e.hi)})`;

const CHAPTERS = [
  { id: 'bay', name: 'The bay', seconds: 8, html: `<h2>The machine says <em>infarct</em></h2><p>A twelve-lead ECG prints its own reading before any doctor has seen it. Few lines in an emergency department move people faster.</p>` },
  { id: 'chest', name: 'Electrodes', seconds: 8, html: `<h2>Ten electrodes, one <em>opinion</em></h2><p>Six sit across the chest and four on the limbs. A program measures their signals against fixed limits and writes sentences.</p>` },
  { id: 'heart', name: 'The heart', seconds: 8, html: `<h2>What it listens to is a <em>wave</em></h2><p>With every beat a front of excitation sweeps through the muscle. Injured muscle bends the segment that follows, sometimes by less than a millimetre on paper.</p>` },
  { id: 'channel', name: 'The channel', seconds: 8, html: `<h2>And the wave is <em>ions</em></h2><p>Sodium entering through millions of channels is where the signal begins. Breathing, posture and a shifted electrode all change how it looks from the skin.</p>` },
  { id: 'sheets', name: 'Two ECGs', seconds: 9, html: `<h2>So we read the <em>next</em> one</h2><p>Among ${n(E.n.ecg)} ECGs from ${n(E.n.patients)} patients${part}, we took pairs recorded within ten minutes of each other and compared what the machine wrote.</p>` },
  { id: 'patients', name: 'The answer', seconds: 9, html: `<h2>The statement was gone in <em>${pc(one.p)}</em></h2><p>Each gem is a patient whose first ECG named an acute infarct. The ones that turn to dust had no such line on the next recording. The interval runs from ${pc(one.lo)} to ${pc(one.hi)}.</p>` },
  { id: 'fate', name: 'Its fate', seconds: 9, html: `<h2>${E.fate.none.k * 2 > one.k ? 'Most did not fade, they <em>vanished</em>' : 'Some faded, some <em>vanished</em>'}</h2><p>Some second ECGs still mentioned injury or an older infarct. In ${pc(E.fate.none.p)} of patients nothing about infarction or ischaemia was left.</p>` },
  { id: 'checks', name: 'The checks', seconds: 8, html: `<h2>A steady trace helps, <em>partly</em></h2><p>With no quality remark and with axis, rate and QRS width unchanged, the loss was ${ci(S.stable)}. The pale shelf stands at 25%, the bar we set before opening the data.</p>` },
  { id: 'minutes', name: 'The clock', seconds: 8, html: `<h2>Waiting <em>longer</em> loses more</h2><p>Up to half an hour the length of the gap mattered little. After hours, disease and treatment have had time to change the heart itself.</p>` },
  { id: 'others', name: 'The company', seconds: 8, html: `<h2>Other lines <em>flip</em> too</h2><p>Right bundle branch block, a plain change of shape, was lost in ${pc(L.rbbb.p)}. A lost statement is inconsistent. It was not necessarily wrong, since these data hold no final diagnosis.</p><form><input placeholder="Type what your machine wrote" aria-label="Type what your machine wrote" autocomplete="off" spellcheck="false"><output></output></form>` },
];
const capture = location.search.includes('capture');

let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas: $('#gl'), antialias: false, preserveDrawingBuffer: capture, powerPreference: 'high-performance' }); } catch { document.body.className = 'plain'; $('#panel').innerHTML = CHAPTERS.map(c => `<section>${c.html}</section>`).join(''); throw new Error('WebGL is unavailable, so the page shows its text only'); }
await Promise.all(['500 40px "Cormorant"', 'italic 500 40px "Cormorant"', '600 40px "Instrument Sans"', '500 20px "Instrument Sans"'].map(f => document.fonts.load(f)));
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.02;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(31, 1, 0.1, 200);
scene.fog = new THREE.Fog(0x14060b, 17, 60);
const sky = new THREE.Mesh(new THREE.SphereGeometry(90, 48, 32), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: 'varying vec3 p; void main(){ p = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `varying vec3 p; float n(vec2 q){ return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ float h = p.y + 0.02, a = p.x; vec3 c = vec3(0.0090, 0.0024, 0.0042) + vec3(0.115, 0.018, 0.036) * exp(-h * h * 26.0) * (0.55 + 0.45 * exp(-a * a * 7.0)) + vec3(0.085, 0.040, 0.024) * exp(-h * h * 160.0) * exp(-a * a * 10.0);
      gl_FragColor = vec4(c + (n(gl_FragCoord.xy) - 0.5) * 0.004, 1.0); }` })); scene.add(sky);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.55;

const key = new THREE.SpotLight(0xffe2d2, 640, 40, 0.62, 0.8), rim = new THREE.SpotLight(0xff7f86, 360, 40, 0.9, 1), fill = new THREE.PointLight(0xffd2b8, 24, 30), rig = new THREE.Group();
key.position.set(5.5, 9.5, 7.5); rim.position.set(-8, 4, -7); fill.position.set(-6, 2, 7);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 9; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.camera.near = 4; key.shadow.camera.far = 24;
rig.add(key, rim, fill, key.target, rim.target); scene.add(rig);

// A polished floor. The mirror is dimmed with distance, and a second sheet carries the soft shadows.
const mirror = new Reflector(new THREE.PlaneGeometry(400, 90), { textureWidth: 1280, textureHeight: 640, clipBias: 0.002, multisample: 4 });
mirror.material.fragmentShader = `uniform vec3 color; uniform float on; uniform sampler2D tDiffuse; varying vec4 vUv; varying vec3 at;
  void main(){ vec2 q = vUv.xy / vUv.w; vec3 c = vec3(0.0); float w = 0.0; for (int i = -3; i <= 3; i++) for (int j = -1; j <= 1; j++) { float k = exp(-float(i * i) * 0.18); c += texture2D(tDiffuse, q + vec2(float(j) * 0.0012, float(i) * 0.0028)).rgb * k; w += k; }
  float far = length(vUv.w); gl_FragColor = vec4(c / w * 0.34 + vec3(0.0090, 0.0026, 0.0044), on * (1.0 - smoothstep(13.0, 40.0, far))); }`;
mirror.material.vertexShader = `uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 at; void main(){ vUv = textureMatrix * vec4(position, 1.0); at = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
mirror.material.uniforms.on = { value: 1 }; mirror.material.transparent = true; mirror.rotation.x = -Math.PI / 2; mirror.position.y = -3.01; scene.add(mirror);
// Reflector assumes a centred picture. Ours is shifted beside the text, and a mirror image has to shift the other way.
const reflect = mirror.onBeforeRender;
mirror.onBeforeRender = (r, s, c) => { c.projectionMatrix.elements[8] *= -1; reflect(r, s, c); c.projectionMatrix.elements[8] *= -1; };
const shade = new THREE.Mesh(new THREE.PlaneGeometry(400, 90), new THREE.ShadowMaterial({ opacity: 0.55 })); shade.rotation.x = -Math.PI / 2; shade.position.y = -3.0; shade.receiveShadow = true; scene.add(shade);
// Soft lamps far behind the scenes, out of focus.
const glow = (() => { const c = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), x = c.getContext('2d'), r = x.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, '#ffffffc0'); r.addColorStop(0.75, '#ffffff66'); r.addColorStop(1, '#ffffff00'); x.fillStyle = r; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const random = i => { const x = Math.sin(i * 91.7) * 43758.5; return x - Math.floor(x); };
for (let i = 0; i < 60; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, color: [0xe0997a, 0x9a1838, 0xf0cdb0][i % 3], transparent: true, opacity: 0.05 + 0.1 * random(i + 9), depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); s.position.set(-19 + random(i) * 38, -1.5 + random(i + 3) * 11, -15 - random(i + 5) * 9); s.scale.setScalar(0.5 + random(i + 7) * 1.7); scene.add(s); }

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera)); composer.addPass(new UnrealBloomPass(new THREE.Vector2(1, 1), 0.34, 0.6, 0.9)); composer.addPass(new OutputPass());
const small = () => innerWidth <= 820;
function size() { const r = Math.min(devicePixelRatio, 2); renderer.setPixelRatio(r); composer.setPixelRatio(r); renderer.setSize(innerWidth, innerHeight, false); composer.setSize(innerWidth, innerHeight); scene.fog.near = small() ? 40 : 17; scene.fog.far = small() ? 110 : 60; }
addEventListener('resize', size); size();


// One zoom without a cut. Each scene grows out of a point inside the one before it.
const ZOOM = 6.5, stands = CHAPTERS.map(c => { const s = build[c.id]({ evidence }); scene.add(s.group); return s; });
const box = $('#tags'), v = new THREE.Vector3(), eye = new THREE.Vector3(), goal = new THREE.Vector3(), pointer = { x: 0, y: 0 };
stands.forEach(s => { s.nodes = s.tags.map(t => { const d = document.createElement('div'); d.textContent = t.text; d.className = 't ' + (t.cls || ''); return box.appendChild(d); }); });
const pose = i => { const s = stands[i], far = small() ? 1.8 : Math.max(1, 1.95 / (innerWidth / innerHeight)); return { eye: new THREE.Vector3(0, (s.lift || 0) + 0.5, s.z * 1.16 * far * (small() ? s.small || 1 : 1)), goal: new THREE.Vector3(0, s.mid || 0, 0), side: i % 2 ? -0.215 : 0.215 }; };
function place(j, d) {
  const g = stands[j].group; g.visible = d > -0.999 && d < 0.86; if (!g.visible) return false;
  if (d >= 0) { const k = ZOOM ** d; g.scale.setScalar(k); g.position.copy(stands[j].portal).multiplyScalar(-k * ease(d, 0, 0.8)); }
  else { const born = ease(d, -0.96, -0.55), k = ZOOM ** d; g.scale.setScalar(Math.max(1e-4, k * born)); g.position.copy(stands[j - 1].portal).multiplyScalar(ZOOM ** (d + 1) * (1 - ease(d + 1, 0, 0.8))); }
  return true;
}
// `s` is the depth of the zoom. Whole numbers rest on a scene, anything between is on the way in.
function draw(s, us, label = 1, side) {
  const i = Math.min(stands.length - 1, Math.floor(s)), k = Math.min(stands.length - 1, i + 1), f = s - i, a = pose(i), b = pose(k), w = innerWidth, h = innerHeight, m = ease(f, 0, 1);
  eye.lerpVectors(a.eye, b.eye, m); goal.lerpVectors(a.goal, b.goal, m);
  const u = us[f > 0.5 ? k : i]; eye.x += Math.sin(u * 6.2832) * 0.35 + pointer.x * 0.9; eye.y += pointer.y * 0.45;
  const shift = small() ? 0 : side ?? THREE.MathUtils.lerp(a.side, b.side, m);
  camera.aspect = w / h; camera.position.copy(eye); camera.lookAt(goal); camera.setViewOffset(w, h, -shift * w, small() ? h * 0.2 : 0, w, h); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  sky.position.set(eye.x, 0, eye.z);
  const still = 1 - Math.min(1, ease(f, 0.02, 0.3)) * (1 - ease(f, 0.72, 0.99)); mirror.material.uniforms.on.value = still; shade.material.opacity = 0.55 * still; mirror.visible = shade.visible = still > 0.01;
  stands.forEach((stand, j) => {
    if (stand.fixed ? !(stand.group.visible = stand.fixed !== 'off') : !place(j, s - j)) { stand.nodes.forEach(x => { x.style.opacity = 0; }); return; }
    stand.update(us[j]); const near = label * (1 - ease(Math.abs(j - s), 0.03, 0.16)); stand.group.updateWorldMatrix(true, false);
    stand.tags.forEach((t, q) => { const o = near * t.show(us[j]); stand.nodes[q].style.opacity = o; if (o > 0) { v.copy(t.at).applyMatrix4(stand.group.matrixWorld).project(camera); const half = stand.nodes[q].offsetWidth / 2 + 14, x = Math.min(w - half, Math.max(half, (v.x + 1) / 2 * w)); stand.nodes[q].style.transform = `translate(${x.toFixed(1)}px, ${Math.min(h - 30, Math.max(small() && x - half < 125 ? 72 : small() ? 50 : 30, (1 - v.y) / 2 * h)).toFixed(1)}px) ${small() && t.tilt ? 'translate(-92%, -30%) rotate(-42deg)' : 'translate(-50%, -50%)'}`; } });
  });
  composer.render();
}
const panel = $('#panel');
let shown = '';
function write(html, cls, opacity = 1) { if (html !== shown) { panel.innerHTML = html; shown = html; } panel.className = cls; panel.style.opacity = opacity; }
function travel(s, us) { const i = Math.round(s); draw(s, us); write(CHAPTERS[i].html, i % 2 ? 'right' : 'left', 1 - ease(Math.abs(s - i), 0.04, 0.26)); $('footer').hidden = i !== 0 && i !== 2; }
// Linger at each scene, then sink into the next.
const pace = t => { const x = t * (CHAPTERS.length - 1), i = Math.floor(x); return i + ease(x - i, 0.3, 1); };

const VERDICT = ['no mention of infarction or ischaemia', 'older infarct or ischaemia', 'injury or recent infarct', 'names an acute infarct'];
const judge = input => { const g = grade(input.value); panel.querySelector('output').innerHTML = input.value.trim() ? `<b class="${g === 3 ? 'ruby' : 'gold'}">Grade ${g}</b><span>${VERDICT[g]}</span>` : ''; };
panel.addEventListener('input', e => judge(e.target)); panel.addEventListener('submit', e => e.preventDefault());
const typed = u => { const lines = ['Consider acute inferior infarct', 'Nonspecific ST abnormality'], k = u < 0.5 ? 0 : 1, v = (u * 2) % 1, i = panel.querySelector('input'); if (i) { i.value = lines[k].slice(0, Math.round(Math.min(1, v / 0.55) * lines[k].length)); judge(i); } };

window.shot = {
  chapters: CHAPTERS.map(({ id, seconds }) => ({ id, seconds })),
  clip(id, u) { const i = CHAPTERS.findIndex(c => c.id === id); pointer.x = Math.sin(u * 6.2832) * 0.5; travel(i, CHAPTERS.map(() => u)); if (id === 'others') typed(u); },
  at(s, u = 0.6) { travel(s, CHAPTERS.map(() => u)); },
  journey(t) { const x = Math.min(1, t * 1.045) * (CHAPTERS.length - 1); travel(pace(Math.min(1, t * 1.045)), CHAPTERS.map((_, i) => Math.min(0.93, Math.max(0, 0.66 + (x - i) * 0.4)))); },
  banner(u) {
    document.body.className = 'banner'; camera.fov = 25; const at = { patients: [-7.2, 0.45, 0.76], heart: [0, 0.35, 0.92], sheets: [7.15, 0.45, 0.7] };
    stands.forEach((s, i) => { const p = at[CHAPTERS[i].id]; s.fixed = p ? 'on' : 'off'; if (p) { s.group.position.set(p[0], p[1] * 0.4, -0.8); s.group.scale.setScalar(p[2]); } });
    const old = stands[0]; stands[0] = { ...old, z: 15.2, mid: -0.85, lift: 0.3, fixed: 'off' }; draw(0, CHAPTERS.map(c => c.id === 'patients' ? (u + 0.35) % 1 : u), 0, 0);
    write('<h1>ecg<em>flip</em></h1><p>Which ECG machine statements vanish on the next recording?</p>', ''); $('footer').hidden = true;
  },
};
if (!capture) {
  $('#scroll').style.height = CHAPTERS.length * 170 + 'vh';
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches, want = { x: 0, y: 0 };
  if (!still) addEventListener('pointermove', e => { want.x = e.clientX / innerWidth * 2 - 1; want.y = 1 - e.clientY / innerHeight * 2; });
  let at = 0;
  const tick = now => {
    const to = pace(scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight));
    at += (to - at) * (still ? 1 : 0.09); pointer.x += (want.x - pointer.x) * 0.05; pointer.y += (want.y - pointer.y) * 0.05;
    travel(still ? Math.round(at) : at, CHAPTERS.map(c => still ? 0.7 : now / 1000 / c.seconds % 1)); requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
  const rail = $('#rail'), stops = CHAPTERS.map((c, i) => { const b = document.createElement('button'); b.innerHTML = `<i></i><span>${c.name}</span>`; b.onclick = () => scrollTo({ top: (i + 0.1) / (CHAPTERS.length - 1) * (document.documentElement.scrollHeight - innerHeight), behavior: still ? 'auto' : 'smooth' }); return rail.appendChild(b); });
  setInterval(() => stops.forEach((b, i) => { b.classList.toggle('on', i === Math.round(at)); b.setAttribute('aria-current', i === Math.round(at)); }), 150);
}
window.ready = true;
