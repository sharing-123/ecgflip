// Each scene is a pure function of u in [0, 1), so every loop can be recorded frame by frame.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const TAU = Math.PI * 2, FLOOR = -3;
const V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const clamp = x => Math.min(1, Math.max(0, x));
export const ease = (u, a, b) => { const x = clamp((u - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10); };
const mix = THREE.MathUtils.lerp, hash = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const during = (a, b, w = 0.04) => u => ease(u, a, a + w) * (1 - ease(u, b - w, b));
const wrap = u => ease(u, 0, 0.14) * (1 - ease(u, 0.94, 1));
const PEARL = new THREE.Color(0xf1e7d8), GOLD = new THREE.Color(0xe2a184), RUBY = new THREE.Color(0xa30d30), SAPPHIRE = new THREE.Color(0xf3e6d3);

const phys = o => new THREE.MeshPhysicalMaterial(o);
const gold = o => phys({ color: 0xd8957c, metalness: 1, roughness: 0.2, clearcoat: 0.7, clearcoatRoughness: 0.15, ...o });
const pearl = o => phys({ color: 0xeee6da, roughness: 0.24, clearcoat: 1, clearcoatRoughness: 0.05, iridescence: 0.7, iridescenceIOR: 1.5, iridescenceThicknessRange: [180, 420], ...o });
const ruby = o => phys({ color: 0x8e0a28, roughness: 0.14, clearcoat: 1, emissive: 0x5c0318, emissiveIntensity: 0.55, ...o });
const bead = o => phys({ roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.06, iridescence: 0.35, ...o });
// Real refraction. Whatever stands behind the glass is bent by it, and dispersion splits the light.
const glass = o => phys({ color: 0xffffff, transmission: 1, roughness: 0.03, ior: 1.46, thickness: 0.5, dispersion: 5, attenuationColor: 0xffe3dc, attenuationDistance: 8, ...o });

function mesh(geometry, material, at, shadow = true) {
  const m = new THREE.Mesh(geometry, material);
  if (at) m.position.copy(at);
  m.castShadow = shadow; m.receiveShadow = shadow;
  return m;
}
const ring = (r, w, m = gold()) => mesh(new THREE.TorusGeometry(r, w, 18, 240), m);
const flat = (r, w, y, m) => { const x = ring(r, w, m); x.rotation.x = Math.PI / 2; x.position.y = y; return x; };
const rod = (r, h, m, at) => mesh(new THREE.CylinderGeometry(r, r, h, 40), m, at);
const ball = (r, m, at) => mesh(new THREE.SphereGeometry(r, 64, 48), m, at);
function many(count, geometry, material) {
  const it = new THREE.InstancedMesh(geometry, material, count), o = new THREE.Object3D();
  it.frustumCulled = false; it.castShadow = true;
  for (let i = 0; i < count; i++) it.setColorAt(i, PEARL);
  it.put = (i, p, s, c, r) => { o.position.copy(p); typeof s === 'number' ? o.scale.setScalar(Math.max(s, 1e-4)) : o.scale.copy(s); r ? o.rotation.set(r.x, r.y, r.z) : o.rotation.set(0, 0, 0); o.updateMatrix(); it.setMatrixAt(i, o.matrix); if (c) it.setColorAt(i, c); };
  it.done = () => { it.instanceMatrix.needsUpdate = true; it.instanceColor.needsUpdate = true; };
  return it;
}
function plinth(g, r = 1.5, y = FLOOR) {
  const p = [[0, 0], [r, 0], [r, 0.07], [r * 0.965, 0.1], [r * 0.965, 0.2], [r * 0.9, 0.24], [r * 0.88, 0.3], [0, 0.3]].map(([a, b]) => new THREE.Vector2(a, b));
  g.add(mesh(new THREE.LatheGeometry(p, 120), phys({ color: 0x1c0a10, metalness: 0.5, roughness: 0.2, clearcoat: 0.6, envMapIntensity: 0.4 }), V(0, y)), flat(r * 0.965, 0.022, y + 0.2), flat(r * 0.88, 0.014, y + 0.3), flat(r, 0.02, y + 0.05));
}
// A graduated circle, the frame that every scene of this hall shares.
function dial(r, count = 120, long = 10) {
  const g = new THREE.Group(), t = many(count, new THREE.BoxGeometry(0.012, 1, 0.02), gold());
  for (let i = 0; i < count; i++) { const a = i / count * TAU, h = i % long ? 0.09 : 0.24; t.put(i, V(Math.cos(a) * (r + 0.07 + h / 2), Math.sin(a) * (r + 0.07 + h / 2)), V(1, h, 1), new THREE.Color(1, 1, 1), { x: 0, y: 0, z: a - Math.PI / 2 }); }
  g.add(ring(r, 0.018), t); return g;
}

const roseTube = (pts, r, m = gold({ roughness: 0.28 })) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 90, r, 12), m);
const box = (w, h, d, m, at) => mesh(new THREE.BoxGeometry(w, h, d), m, at);
const holo = (colour, base, rim, flow = 0) => new THREE.ShaderMaterial({
  vertexShader: 'varying vec3 n; varying vec3 e; varying vec3 w; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); n = normalize(normalMatrix * normal); e = -mv.xyz; w = position; gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'uniform vec3 colour; uniform float base; uniform float rim; varying vec3 n; varying vec3 e; varying vec3 w; void main(){ float f = pow(1.0 - abs(dot(normalize(n), normalize(e))), 2.1); gl_FragColor = vec4(colour * (base + rim * f), 1.0); }',
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  uniforms: { colour: { value: new THREE.Color(colour) }, base: { value: base }, rim: { value: rim } } });
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const [skin, heartModel] = await Promise.all(['skin', 'heart'].map(n => loader.loadAsync(`models/${n}.glb`).then(m => (m.scene.updateMatrixWorld(true), m.scene))));

// One beat, drawn by hand. `st` raises the segment that the machine measures.
const beat = (x, st) => { const b = (c, w, h) => h * Math.exp(-(((x - c) / w) ** 2)); return b(0.2, 0.03, 0.13) - b(0.345, 0.009, 0.16) + b(0.37, 0.012, 1.1) - b(0.396, 0.009, 0.2) + st * ease(x, 0.39, 0.42) * (1 - ease(x, 0.5, 0.72)) + b(0.57, 0.055, 0.24); };
function trace(width, beats, st, r, m, height = 0.8) { const p = []; for (let i = 0; i <= 900; i++) { const t = i / 900; p.push(V((t - 0.5) * width, beat(t * beats % 1, st) * height)); } return mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 1800, r, 8), m); }
const lit = (c, k = 1.6) => new THREE.MeshStandardMaterial({ color: 0x120206, emissive: c, emissiveIntensity: k, roughness: 0.4 });
function fit(model, height, material) { const m = model.clone(true); m.traverse(o => { if (o.isMesh) o.material = material(o); }); const b = new THREE.Box3().setFromObject(m), s = height / b.getSize(V(0, 0)).y, g = new THREE.Group(); b.getCenter(m.position).multiplyScalar(-1); g.add(m); g.scale.setScalar(s); return g; }

// ------------------------------------------------ 1. the bay
export function bay() {
  const g = new THREE.Group(), velvet = phys({ color: 0x2a0b14, roughness: 0.75, sheen: 1, sheenColor: new THREE.Color(0xa04058), sheenRoughness: 0.5 });
  g.add(box(5.5, 0.34, 1.75, phys({ color: 0x8f6a62, roughness: 0.8 }), V(-0.25, -1.45)), box(5.7, 0.12, 1.9, gold({ roughness: 0.32 }), V(-0.25, -1.72)));
  const pillow = mesh(new THREE.SphereGeometry(0.55, 48, 32), phys({ color: 0xb39086, roughness: 0.8 }), V(-2.55, -1.18)); pillow.scale.set(0.85, 0.32, 1.25); g.add(pillow);
  for (const x of [-2.7, 2.2]) for (const z of [-0.75, 0.75]) g.add(rod(0.045, 1.2, gold(), V(x, -2.35, z)), ball(0.11, velvet, V(x, -2.9, z)));
  for (const z of [-0.92, 0.92]) g.add(roseTube([V(-1.3, -1.35, z), V(-1.25, -0.98, z), V(-0.9, -0.92, z), V(0.9, -0.92, z), V(1.25, -0.98, z), V(1.3, -1.35, z)], 0.028));
  const body = fit(skin, 5.0, () => holo(0xffc9b4, 0.05, 0.85)); body.rotation.set(-Math.PI / 2, 0, Math.PI / 2); body.position.set(-0.15, -0.95, 0); g.add(body);
  // The cart that writes the statement.
  const cart = new THREE.Group(); cart.position.set(2.95, 0, -1.35); cart.rotation.y = -0.42; g.add(cart);
  cart.add(rod(0.06, 2.7, gold(), V(0, -1.6)), box(1.0, 0.1, 0.7, velvet, V(0, -2.85)), box(2.15, 1.42, 0.12, phys({ color: 0x14060a, roughness: 0.25, clearcoat: 1 }), V(0, 0.55)), mesh(new THREE.TorusGeometry(0.01, 0.01, 4, 4), gold(), V(0, -9)));
  for (const [w, h, x, y] of [[2.23, 0.03, 0, 1.27], [2.23, 0.03, 0, -0.17], [0.03, 1.46, -1.1, 0.55], [0.03, 1.46, 1.1, 0.55]]) cart.add(box(w, h, 0.17, gold(), V(x, y)));
  const lines = [0.92, 0.5, 0.08].map((y, i) => { const t = trace(1.9, 3, 0.36, 0.011, lit([0xffb9a2, 0xff3c62, 0xffb9a2][i], 2.2), 0.24); t.position.set(0, y, 0.08); t.castShadow = false; cart.add(t); return t; });
  const wipe = box(0.16, 1.3, 0.01, new THREE.MeshBasicMaterial({ color: 0x14060a }), V(0, 0.55, 0.115)); wipe.castShadow = false; cart.add(wipe);
  // A curtain of ribbed glass, and the lamp above the bed.
  for (let i = 0; i < 15; i++) { const c = mesh(new THREE.CylinderGeometry(0.24, 0.24, 4.7, 32), glass({ thickness: 0.35, attenuationColor: 0xffc4b4, attenuationDistance: 3 }), V(-4.6 + i * 0.42, -0.45, -2.5)); c.castShadow = false; if (i < 12) g.add(c); }
  g.add(rod(0.03, 6.6, gold(), V(-1.9, 2.0, -2.5))); g.children.at(-1).rotation.z = Math.PI / 2;
  const lamp = flat(0.82, 0.055, 2.35, lit(0xffe2cc, 3.2)); lamp.castShadow = false; g.add(lamp, flat(1.0, 0.045, 2.38), rod(0.03, 1.6, gold(), V(0, 3.2)));
  const tags = [{ text: 'the machine', cls: 'gold', at: V(2.9, 1.62, -1.2), show: during(0.1, 0.95) }];
  return { group: g, tags, z: 13.2, mid: -0.35, lift: 0.7, small: 1.12, portal: V(-1.35, -0.55, 0.1), update(u) { wipe.position.x = mix(-0.95, 0.95, u); body.scale.z = body.scale.x * (1 + 0.02 * Math.sin(u * TAU * 2)); lines[1].material.emissiveIntensity = 2 + Math.sin(u * TAU * 6) * 0.35; g.rotation.y = Math.sin(u * TAU) * 0.05; } };
}

// ------------------------------------------------ 2. ten electrodes
export function chest() {
  const g = new THREE.Group(), H = 14.5, body = fit(skin, H, () => holo(0xffbfa8, 0.035, 0.8)), inner = new THREE.Group(); inner.add(body); inner.position.y = -3.35; g.add(inner); g.updateMatrixWorld(true);
  const solid = []; body.traverse(o => { if (o.isMesh) { o.material.side = THREE.DoubleSide; solid.push(o); } });
  const ray = new THREE.Raycaster(), on = (x, y) => { ray.set(V(x * H, (y - 0.5) * H - 3.35, 9), V(0, 0, -1)); const h = ray.intersectObjects(solid)[0]; return h ? h.point : V(x * H, (y - 0.5) * H - 3.35, 0.6); };
  const sites = [['V1', -0.017, 0.748], ['V2', 0.015, 0.748], ['V3', 0.034, 0.727], ['V4', 0.054, 0.708], ['V5', 0.073, 0.707], ['V6', 0.089, 0.708], ['RA', -0.07, 0.805], ['LA', 0.07, 0.805], ['RL', -0.055, 0.625], ['LL', 0.055, 0.625]].map(([n, x, y]) => [n, on(x, y)]);
  const pads = sites.map(([n, p], i) => { const d = new THREE.Group(), a = rod(0.15, 0.05, i < 6 ? ruby() : pearl()), b = ring(0.15, 0.018), c = ball(0.055, gold()); a.rotation.x = Math.PI / 2; c.position.z = 0.07; d.add(a, b, c); d.position.copy(p).add(V(0, 0, 0.06)); g.add(d);
    const side = i < 6 ? 1 : Math.sign(p.x), end = V(side * (3.3 + i * 0.06), -2.6 + i * 0.05, 1.4), m = lit(i < 6 ? 0x9c1636 : 0xc98a72, 0.55); g.add(roseTube([p.clone().add(V(0, 0, 0.14)), p.clone().add(V(side * 0.25, -0.12, 0.75)), V(mix(p.x, end.x, 0.55), mix(p.y, end.y, 0.45) - 0.2, 1.7), end], 0.022, m)); return { d, m, i }; });
  const back = dial(3.05); back.position.set(0, 0.25, -1.9); g.add(back);
  const tags = sites.slice(0, 6).map(([n, p], i) => ({ text: n, cls: 'small gold', at: p.clone().add(i < 3 ? V(0.02, 0.36, 0.2) : V([0, 0.02, 0.32][i - 3], [-0.36, 0.42, 0.12][i - 3], 0.2)), show: during(0.06 + i * 0.05, 0.96) }));
  return { group: g, tags, z: 12.4, mid: 0.1, lift: 0, small: 1.05, portal: V(0.45, 0.05, 0.9), update(u) { pads.forEach(({ d, m, i }) => { const w = Math.pow(0.5 + 0.5 * Math.cos((u * 3 - i * 0.055) * TAU), 8); d.scale.setScalar(1 + 0.16 * w); m.emissiveIntensity = 0.45 + w * 2.6; }); back.rotation.z = u * TAU / 12; g.rotation.y = Math.sin(u * TAU) * 0.16; } };
}

// ------------------------------------------------ 3. the heart
export function heart() {
  const g = new THREE.Group(), U = { t: { value: 0 } }, wall = phys({ color: 0x7c0b22, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.18, emissive: 0x2a020a, side: THREE.DoubleSide });
  // The front of excitation runs from the septum outwards. The path is schematic.
  wall.onBeforeCompile = s => { s.uniforms.t = U.t; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 q;').replace('#include <begin_vertex>', '#include <begin_vertex>\nq = (modelMatrix * vec4(position, 1.0)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 q; uniform float t;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nfloat far = length(q - vec3(0.1, 0.3, 0.5)); float front = exp(-pow((far - t * 5.0) * 2.6, 2.0)); totalEmissiveRadiance += vec3(1.0, 0.36, 0.24) * front * 1.25;'); };
  const h = fit(heartModel, 4.3, () => wall), turn = new THREE.Group(); turn.add(h); turn.position.y = 0.2; g.add(turn); plinth(g, 1.5);
  const shell = mesh(new THREE.SphereGeometry(2.72, 96, 64), glass({ thickness: 0.25, ior: 1.12, attenuationDistance: 30, dispersion: 8 }), V(0, 0.2)); shell.castShadow = false; g.add(shell);
  const a = ring(2.78, 0.03), b = ring(2.78, 0.018); b.rotation.y = Math.PI / 2; a.position.y = b.position.y = 0.2; g.add(a, b);
  return { group: g, tags: [{ text: 'schematic wave', cls: 'small', at: V(0, -2.42, 2.4), show: () => 0.8 }], z: 13.2, small: 1.0, portal: V(0.55, 0.0, 1.7), update(u) { const v = u * 4 % 1; U.t.value = v; const s = 1 - 0.035 * Math.sin(Math.min(1, v * 2.2) * Math.PI); turn.scale.set(s, 1 - (1 - s) * 0.6, s); turn.rotation.y = Math.sin(u * TAU) * 0.35; b.rotation.y = Math.PI / 2 + u * Math.PI; } };
}

// ------------------------------------------------ 4. one ion channel
export function channel() {
  const g = new THREE.Group(), rows = []; for (let x = -8; x <= 8; x++) for (let z = -7; z <= 3; z++) { const px = (x + (z & 1) * 0.5) * 0.36, pz = z * 0.32; if (Math.hypot(px, pz) > 1.22) rows.push([px, pz]); }
  const heads = many(rows.length * 2, new THREE.SphereGeometry(0.17, 28, 20), pearl({ color: 0xffffff })), tails = many(rows.length * 4, new THREE.CapsuleGeometry(0.03, 0.62, 4, 8), phys({ color: 0xffffff, roughness: 0.35, clearcoat: 0.8 })); g.add(heads, tails);
  const helix = (m, r = 0.17) => { const p = []; for (let i = 0; i <= 140; i++) { const t = i / 140; p.push(V(Math.cos(t * TAU * 6) * r, (t - 0.5) * 2.9, Math.sin(t * TAU * 6) * r)); } return mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 420, 0.062, 10), m); };
  const domains = [0, 1, 2, 3].map(k => { const d = new THREE.Group(); for (let i = 0; i < 6; i++) { const m = i < 2 ? ruby({ emissiveIntensity: 0.7 }) : gold({ roughness: 0.26 }), h = helix(m), a = (i < 2 ? (i - 0.5) * 0.5 : (i - 3.5) * 0.36), r = i < 2 ? 0.55 : 1.02; h.position.set(Math.cos(a) * r, 0, Math.sin(a) * r); h.rotation.z = 0.09 * (i % 2 ? 1 : -1); d.add(h); } const w = new THREE.Group(); w.rotation.y = k * TAU / 4 + Math.PI / 4; w.add(d); g.add(w); return d; });
  const ION = 26, ions = many(ION, new THREE.SphereGeometry(0.115, 32, 24), phys({ color: 0xffffff, roughness: 0.12, clearcoat: 1, emissive: 0xff5a48, emissiveIntensity: 1.1 })); g.add(ions);
  const p = V(0, 0), wine = new THREE.Color(0xc9637a), blush = new THREE.Color(0xffd8c8);
  const tags = [{ text: 'sodium', cls: 'big gold', at: V(1.05, 2.45, 0.6), show: during(0.1, 0.94) }, { text: 'cell membrane', cls: '', at: V(-2.0, -1.5, 1), show: during(0.16, 0.94) }];
  return { group: g, tags, z: 12.2, lift: 0.8, small: 0.95, portal: V(0, 0.1, 1.2), update(u) {
    rows.forEach(([x, z], i) => { const y = Math.sin(u * TAU + x * 0.9 + z) * 0.06; for (const s of [1, -1]) { const k = i * 2 + (s > 0 ? 0 : 1); heads.put(k, p.set(x, s * 0.92 + y, z), 1, wine); for (const t of [0, 1]) tails.put(k * 2 + t, p.set(x + (t - 0.5) * 0.13, s * 0.46 + y, z), 1, blush, { x: 0, y: 0, z: Math.sin(i + t + u * TAU) * 0.12 }); } }); heads.done(); tails.done();
    domains.forEach(d => { d.position.x = 0.05 + 0.09 * (0.5 + 0.5 * Math.sin(u * TAU * 2)); });
    for (let i = 0; i < ION; i++) { const t = (i / ION + u) % 1, wide = Math.pow(Math.abs(t - 0.5) * 2, 3), a = hash(i, 2) * TAU + u * TAU; ions.put(i, p.set(Math.cos(a) * wide * 1.9 * hash(i, 5), mix(2.9, -2.6, t), Math.sin(a) * wide * 1.1 + 0.05), ease(t, 0, 0.08) * (1 - ease(t, 0.92, 1)), GOLD); } ions.done(); g.rotation.y = Math.sin(u * TAU) * 0.12; g.rotation.x = 0.06;
  } };
}

// ------------------------------------------------ 5. two sheets of glass
const plaque = (lines, w, h, colour) => { const c = Object.assign(document.createElement('canvas'), { width: 1400, height: Math.round(1400 * h / w) }), x = c.getContext('2d'); x.textAlign = 'center'; x.fillStyle = colour; lines.forEach(([t, f, y]) => { x.font = f; x.fillText(t, 700, y * c.height); }); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, alphaTest: 0.35 })); return m; };
export function sheets() {
  const g = new THREE.Group(), make = (st, first) => { const s = new THREE.Group(), W = 5.0, H = 3.1; const slab = mesh(new THREE.BoxGeometry(W, H, 0.13), glass({ thickness: 0.4, dispersion: 6, attenuationColor: first ? 0xff9a9a : 0xfff0e2, attenuationDistance: first ? 2.2 : 7 })); slab.castShadow = false; s.add(slab);
    for (const [w, h, x, y] of [[W, 0.035, 0, H / 2], [W, 0.035, 0, -H / 2], [0.035, H, W / 2, 0], [0.035, H, -W / 2, 0]]) s.add(box(w, h, 0.17, gold(), V(x, y)));
    const t = trace(4.6, 3, st, 0.02, lit(first ? 0xff5a72 : 0xffe4cf, first ? 1.9 : 1.1), 0.95); t.position.set(0, -0.95, 0.09); s.add(t); return s; };
  const a = make(0.42, true), b = make(0.33, false), alarm = plaque([['CONSIDER ACUTE', '600 118px "Instrument Sans"', 0.42], ['ST ELEVATION MI', '600 118px "Instrument Sans"', 0.86]], 3.9, 0.95, '#ffd9d0'), quiet = plaque([['no such line', 'italic 500 150px Cormorant', 0.62]], 3.2, 0.72, '#f6e3cb'); alarm.position.set(-0.25, 0.98, 0.12); quiet.position.set(0, 0.95, 0.12); a.add(alarm); b.add(quiet); g.add(a, b);
  g.add(box(6.4, 0.16, 1.7, phys({ color: 0x1c0a10, roughness: 0.22, clearcoat: 1 }), V(0, -2.0)), box(6.5, 0.03, 1.8, gold(), V(0, -1.91)), rod(0.09, 0.9, gold(), V(-2.2, -2.5)), rod(0.09, 0.9, gold(), V(2.2, -2.5)));
  const tags = [{ text: 'first ECG', cls: 'gold', at: V(0, 0), show: during(0.04, 0.96) }, { text: 'minutes later', cls: 'gold', at: V(0, 0), show: during(0.04, 0.96) }, { text: 'traces drawn, not measured', cls: 'small', at: V(0, -2.42, 0.9), show: () => 0.75 }];
  return { group: g, tags, z: 14, lift: 0.3, small: 1.12, portal: V(0.3, -0.5, 0.6), update(u) { const k = 0.5 - 0.5 * Math.cos(u * TAU), d = mix(0.55, 1.15, k); a.position.set(-d, -0.15 + d * 0.55, -0.45); b.position.set(d, -0.05 - d * 0.42, 0.5); a.rotation.y = 0.16; b.rotation.y = -0.16; tags[0].at.set(-d - 1.4, 1.72 + d * 0.55, -0.4); tags[1].at.set(d + 1.35, -1.85 - d * 0.02, 0.9); alarm.material.color.setScalar(0.85 + 0.25 * Math.cos(u * TAU * 2)); g.rotation.y = Math.sin(u * TAU) * 0.07; } };
}

// ------------------------------------------------ 6. one gem per patient
const gem = () => { const p = [[0, 0.62], [0.55, 0.62], [1, 0.18], [0.62, -0.42], [0, -1]].map(([a, b]) => new THREE.Vector2(Math.max(a, 1e-3), b)).reverse(); const q = new THREE.LatheGeometry(p, 8).toNonIndexed(); q.computeVertexNormals(); return q; };
export function patients({ evidence }) {
  const g = new THREE.Group(), { n, k } = evidence.primary, R = 3.0, order = Array.from({ length: n }, (_, i) => i).sort((a, b) => hash(a, 3) - hash(b, 3)), lost = new Set(order.slice(0, k)), size = 0.72 * R * Math.sqrt(1 / n);
  const at = Array.from({ length: n }, (_, i) => { const r = R * 0.97 * Math.sqrt((i + 0.5) / n), a = i * 2.39996; return V(Math.cos(a) * r, Math.sin(a) * r); });
  const stones = many(n, gem(), phys({ color: 0xffffff, roughness: 0.34, clearcoat: 0.35, clearcoatRoughness: 0.3, emissive: 0x5a0418, emissiveIntensity: 0.55, flatShading: true })), D = 14, dust = many(k * D, new THREE.IcosahedronGeometry(0.028, 0), new THREE.MeshBasicMaterial({ color: 0xffffff })); dust.castShadow = false; g.add(stones, dust, dial(R + 0.12)); g.children.at(-1).position.z = -0.1;
  const gone = [...lost], p = V(0, 0), c = new THREE.Color(), garnet = new THREE.Color(0xa80c30), ivory = new THREE.Color(0xffd9c2);
  const tags = [{ text: `${k} of ${n} lost the statement`, cls: 'big gold', at: V(0, 3.62, 0), show: during(0.42, 0.95) }];
  return { group: g, tags, z: 14.2, mid: 0.2, small: 1.0, portal: V(0, 0, 0.4), update(u) { const w = 1 - ease(u, 0.93, 1);
    for (let i = 0; i < n; i++) { const b = lost.has(i) ? ease(u, 0.16 + hash(i, 6) * 0.2, 0.22 + hash(i, 6) * 0.2) * w : 0; stones.put(i, at[i], size * (1 - b), garnet, { x: 1.25, y: u * TAU * (i % 2 ? 1 : -1) / 8 + i, z: 0 }); }
    gone.forEach((id, j) => { const s = 0.18 + hash(id, 6) * 0.2, t = ease(u, s, s + 0.5) * w; for (let q = 0; q < D; q++) { const a = hash(j, q) * TAU, r = (0.12 + hash(j, q + 40) * 0.75) * t; dust.put(j * D + q, p.set(at[id].x + Math.cos(a) * r, at[id].y + Math.sin(a) * r + t * t * 0.5, t * 1.4 * hash(j, q + 80)), t > 0.002 ? (0.35 + 0.9 * hash(q, j)) * (1 - t * 0.55) * w : 0, c.copy(ivory).multiplyScalar(1.25 - t * 0.8)); } });
    stones.done(); dust.done(); g.rotation.y = Math.sin(u * TAU) * 0.14; } };
}

// ------------------------------------------------ 7. where the statement went
export function fate({ evidence }) {
  const g = new THREE.Group(), F = evidence.fate, rows = [['kept', 'still an acute infarct', ruby()], ['injury_or_recent', 'injury or recent infarct', gold()], ['other_ischaemia_or_infarct', 'older infarct or ischaemia', gold({ color: 0xe9bda6 })], ['none', 'none of these', pearl()]], total = F.kept.n, tags = [], piles = [];
  const most = Math.max(...rows.map(([k]) => F[k].k)), layer = q => Math.max(3, Math.floor(0.62 * (0.68 / q) ** 2));
  let q = 0.24; while (Math.ceil(most / layer(q)) * q * 1.62 > 3.9) q *= 0.98;
  rows.forEach(([k, label, m], i) => { const x = (i - 1.5) * 1.95, c = F[k].k, jar = mesh(new THREE.CylinderGeometry(0.78, 0.78, 4.4, 64, 1, true), glass({ thickness: 0.12, side: THREE.DoubleSide, attenuationDistance: 20 }), V(x, -0.2)); jar.castShadow = false; g.add(jar, flat(0.78, 0.028, 2.0), flat(0.78, 0.04, -2.4)); g.children.at(-1).position.x = g.children.at(-2).position.x = x; const base = rod(0.92, 0.18, phys({ color: 0x1c0a10, roughness: 0.2, clearcoat: 1 }), V(x, -2.52)); g.add(base);
    const it = many(c, new THREE.SphereGeometry(1, 20, 14), m.clone()), per = layer(q), step = q * 1.62; for (let j = 0; j < c; j++) { const l = Math.floor(j / per), s = j % per, rr = 0.62 * Math.sqrt((s + 0.5) / per), a = s * 2.39996 + l * 1.1; it.put(j, V(x + Math.cos(a) * rr, -2.35 + q + l * step, Math.sin(a) * rr), q, new THREE.Color(1, 1, 1)); } it.material.color.set(m.color); it.done(); g.add(it); piles.push({ it, c });
    tags.push({ text: Math.round(100 * F[k].p) + '%', cls: 'big ' + (i ? 'gold' : 'ruby'), at: V(x, 2.42, 0), show: during(0.15 + i * 0.08, 0.96) }, { text: label, cls: 'small', tilt: true, at: V(x, -2.9 - (i % 2) * 0.36, 0.95), show: during(0.15 + i * 0.08, 0.96) }); });
  return { group: g, tags, z: 14.4, mid: -0.15, lift: 0.5, small: 1.5, portal: V(-2.9, -1.2, 0.8), update(u) { const w = 1 - ease(u, 0.95, 1); piles.forEach(({ it, c }, i) => { it.count = Math.max(1, Math.round(c * ease(u, 0.02 + i * 0.05, 0.5 + i * 0.05) * w)); }); g.rotation.y = Math.sin(u * TAU) * 0.1; } };
}

// ------------------------------------------------ 8. shares with their intervals, as columns of garnet
function columns(items, { max, unit = 'lost', gate }) {
  const g = new THREE.Group(), H = 4.6, y = v => -2.55 + v / max * H, n = items.length, gap = Math.min(1.75, 6.9 / n), tags = [], bars = [];
  items.forEach(([label, e, m], i) => { const x = (i - (n - 1) / 2) * gap, col = mesh(new THREE.CylinderGeometry(gap * 0.25, gap * 0.25, 1, 6), m ?? ruby({ emissiveIntensity: 0.35 })); g.add(col); const shell = mesh(new THREE.CylinderGeometry(gap * 0.34, gap * 0.34, H, 6, 1, true), glass({ thickness: 0.15, attenuationDistance: 25 }), V(x, -2.55 + H / 2)); shell.castShadow = false; g.add(shell, rod(0.018, y(e.hi) - y(e.lo), pearl(), V(x, (y(e.hi) + y(e.lo)) / 2, gap * 0.44))); for (const v of [e.lo, e.hi]) g.add(box(0.2, 0.024, 0.024, pearl(), V(x, y(v), gap * 0.44)));
    g.add(ball(0.07, gold(), V(x, y(e.p), gap * 0.44))); bars.push([col, e, x]); tags.push({ text: Math.round(100 * e.p) + '%', cls: 'big gold', at: V(x, y(e.hi) + 0.32, 0.5), show: during(0.12 + i * 0.05, 0.96) }, { text: label, cls: 'small', tilt: true, at: V(x, -2.86 - ((n > 6 || n === 5) && i % 2) * 0.32, 0.9), show: during(0.08, 0.97) }); });
  g.add(box(n * gap + 0.7, 0.14, 1.5, phys({ color: 0x1c0a10, roughness: 0.2, clearcoat: 1 }), V(0, -2.66)), box(n * gap + 0.78, 0.028, 1.58, gold(), V(0, -2.585)));
  if (gate) { const s = box(n * gap + 0.4, 0.014, 0.9, lit(0xffd9c2, 0.7), V(0, y(gate))); s.castShadow = false; g.add(s); }
  return { group: g, tags, z: 14.2, mid: -0.1, lift: 0.4, small: 1.35, portal: V(0, -0.6, 0.8), update(u) { const w = 1 - ease(u, 0.95, 1); bars.forEach(([c, e, x], i) => { const h = Math.max(0.01, (y(e.p) + 2.55) * ease(u, 0.02 + i * 0.04, 0.3 + i * 0.04) * w); c.scale.y = h; c.position.set(x, -2.55 + h / 2, 0); c.rotation.y = u * TAU / 6; }); g.rotation.y = Math.sin(u * TAU) * 0.12; } };
}
const blush = () => phys({ color: 0xd9927a, roughness: 0.25, metalness: 0.35, clearcoat: 1, emissive: 0x4a1c10, emissiveIntensity: 0.6 });
export const checks = ({ evidence: { primary, sens } }) => columns([['all pairs', primary], ['clean trace', sens.clean], ['stable trace', sens.stable], ['same machine', sens.same_cart], ['red banner', sens.banner_first]], { max: 0.68, gate: 0.25 });
export const minutes = ({ evidence: { sens, longer } }) => columns([['0-2 min', sens.d0_2], ['3-5', sens.d3_5], ['6-10', sens.d6_10], ['10-30', longer['10_30min']], ['30-120', longer['30_120min']], ['2-24 h', longer['2_24h']]], { max: 0.9 });
export const others = ({ evidence: { labels, primary } }) => columns([['acute infarct', primary], ...[['long QT', 'longqt'], ['atrial fib.', 'af'], ['LV hypertrophy', 'lvh'], ['old infarct', 'oldmi'], ['right block', 'rbbb'], ['left block', 'lbbb']].map(([n, k]) => [n, labels[k], blush()])].sort((a, b) => b[1].p - a[1].p), { max: 0.68 });
