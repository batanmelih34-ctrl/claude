import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { loadLinea, OLCU } from './linea-mobil.js';
const $ = (k) => document.getElementById(k), q = new URLSearchParams(location.search);
let oran = 1; const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio((oran = Math.min(devicePixelRatio, 1.5)));
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05; document.body.prepend(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xa9c3d6); scene.fog = new THREE.Fog(0xa9c3d6, 70, 210);
const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.55;
const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 400);
const gunes = new THREE.DirectionalLight(0xfff1dc, 2.6); 
scene.add(gunes, gunes.target, new THREE.HemisphereLight(0xcfe3f2, 0x5b6152, 0.9));
// zemin: otopark
const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#4c4f52'; x.fillRect(0, 0, 512, 512);
for (let i = 0; i < 9000; i++) { const g = 66 + Math.random() * 28; x.fillStyle = `rgb(${g},${g + 2},${g + 4})`; x.fillRect(Math.random() * 512, Math.random() * 512, 2, 2); }
const zt = new THREE.CanvasTexture(c); zt.wrapS = zt.wrapT = THREE.RepeatWrapping; zt.repeat.set(110, 110); zt.colorSpace = THREE.SRGBColorSpace; zt.anisotropy = 8;
const zemin = new THREE.Mesh(new THREE.PlaneGeometry(500, 500), new THREE.MeshStandardMaterial({ map: zt, roughness: 0.95 })); zemin.rotation.x = -Math.PI / 2; scene.add(zemin);
// GOMULU: modeller sayfanın içinde; ağ isteği (fetch) kullanmadan bellekten açılır
window.createImageBitmap = undefined; // dokular <img> ile yüklensin
const gomulu = { loadAsync: (b64) => new GLTFLoader().parseAsync(Uint8Array.from(atob(b64), (h) => h.charCodeAt(0)).buffer, '') };
const fabrika = await loadLinea('./', { loader: gomulu, urls: window.LINEA_GLB });
const renkler = [0x85070f, 0x0d2f6b, 0xd9dadb, 0x15171a, 0x8c9196, 0x0f5a3c, 0xc77a10]; let ri = 0;
const araba = fabrika.create({ renk: renkler[0] }); scene.add(araba.object);
const park = [], cizgi = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.12, 5), new THREE.MeshBasicMaterial({ color: 0xd8d8d2 }), 44), M = new THREE.Object3D();
for (let i = 0; i < 40; i++) {
  const sag = i % 2 ? 1 : -1, z = Math.floor(i / 2) * 2.9 - 10; M.position.set(sag * 11, 0.012, z - 1.45); M.rotation.set(-Math.PI / 2, 0, Math.PI / 2); M.updateMatrix(); cizgi.setMatrixAt(i, M.matrix);
  if (i % 5 === 3) continue;
  const a = fabrika.create({ renk: renkler[(i * 3 + 1) % 7] }); a.object.position.set(sag * 11, 0, z); a.object.rotation.y = sag > 0 ? -Math.PI / 2 : Math.PI / 2; scene.add(a.object); park.push(a);
}
cizgi.count = 40; scene.add(cizgi);
// kontrol
const tus = {}; const ad = { KeyW: 'i', ArrowUp: 'i', KeyS: 'g', ArrowDown: 'g', KeyA: 'sol', ArrowLeft: 'sol', KeyD: 'sag', ArrowRight: 'sag', Space: 'f' };
addEventListener('keydown', (e) => { if (ad[e.code]) { tus[ad[e.code]] = 1; e.preventDefault(); } if (e.repeat) return; if (e.code === 'KeyR') renk(); if (e.code === 'KeyL') far(); });
addEventListener('keyup', (e) => { if (ad[e.code]) tus[ad[e.code]] = 0; }); addEventListener('blur', () => { for (const k in tus) tus[k] = 0; });
document.querySelectorAll('[data-t]').forEach((b) => { const s = (v) => (e) => { e.preventDefault(); tus[b.dataset.t] = v; }; b.addEventListener('pointerdown', s(1)); for (const o of ['pointerup', 'pointerleave', 'pointercancel']) b.addEventListener(o, s(0)); });
const renk = () => araba.setRenk(renkler[(ri = (ri + 1) % 7)]); let fa = false; const far = () => araba.setFar((fa = !fa)); $('renk').onclick = renk; $('far').onclick = far;
let yaw = 2.55, pitch = 0.2, uz = 6.6, surukle = null, serbest = true;
renderer.domElement.addEventListener('pointerdown', (e) => { surukle = [e.clientX, e.clientY]; });
addEventListener('pointerup', () => (surukle = null)); addEventListener('pointermove', (e) => { if (!surukle) return; serbest = true; yaw -= (e.clientX - surukle[0]) * 0.006; pitch = Math.min(1.3, Math.max(0.03, pitch + (e.clientY - surukle[1]) * 0.005)); surukle = [e.clientX, e.clientY]; });
addEventListener('wheel', (e) => { uz = Math.min(60, Math.max(3.4, uz * (1 + e.deltaY * 0.001))); });
const durum = { hiz: 0, dir: 0, yon: 0 }, p = araba.object.position, hedef = new THREE.Vector3();
function adim(dt) {
  const gaz = (tus.i || 0) - (tus.g || 0), fren = tus.f || (gaz * durum.hiz < -0.3);
  if (fren) durum.hiz -= Math.sign(durum.hiz) * Math.min(Math.abs(durum.hiz), 11 * dt); else durum.hiz += gaz * (gaz > 0 ? 5 : 3.5) * dt;
  durum.hiz *= Math.exp(-0.18 * dt); durum.hiz = Math.min(30, Math.max(-7, durum.hiz)); if (!gaz && Math.abs(durum.hiz) < 0.05) durum.hiz = 0;
  const dh = ((tus.sol || 0) - (tus.sag || 0)) * 0.58 / (1 + Math.abs(durum.hiz) * 0.07); durum.dir += (dh - durum.dir) * (1 - Math.exp(-7 * dt));
  durum.yon += (durum.hiz * Math.tan(durum.dir) / OLCU.dingil) * dt; araba.object.rotation.y = durum.yon; p.x += Math.sin(durum.yon) * durum.hiz * dt; p.z += Math.cos(durum.yon) * durum.hiz * dt;
  araba.setFren(!!fren || (gaz < 0 && durum.hiz > 0)); if (Math.abs(durum.hiz) > 1.5 && !surukle) { serbest = false; }
  if (!serbest) { const h = Math.PI; yaw += Math.atan2(Math.sin(h - yaw), Math.cos(h - yaw)) * (1 - Math.exp(-2 * dt)); pitch += (0.22 - pitch) * (1 - Math.exp(-2 * dt)); }
  const a = durum.yon + yaw; hedef.set(p.x, 0.75, p.z); camera.position.set(hedef.x + Math.sin(a) * Math.cos(pitch) * uz, 0.75 + Math.sin(pitch) * uz, hedef.z + Math.cos(a) * Math.cos(pitch) * uz); camera.lookAt(hedef);
  gunes.target.position.copy(hedef); gunes.position.copy(hedef).add(M.position.set(14, 24, 10));
  araba.update(dt, camera, { hiz: durum.hiz, direksiyon: durum.dir }); for (const o of park) o.update(0, camera);
}
function boyut() { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.fov = camera.aspect < 1 ? 68 : 50; camera.updateProjectionMatrix(); } addEventListener('resize', boyut); boyut();
let son = performance.now(), say = 0, sure = 0; $('yuk').remove();
// kare hızı düşerse çözünürlüğü azalt, toparlarsa geri artır
let iyi = 0; function uyarla(fps) { const tam = Math.min(devicePixelRatio, 1.5); let y = oran; if (fps < 45) { y = Math.max(0.75, oran * 0.85); iyi = 0; } else if (fps > 57 && ++iyi > 6) { y = Math.min(tam, oran * 1.1); iyi = 0; } if (Math.abs(y - oran) > 0.01) { oran = y; renderer.setPixelRatio(oran); } }
function kare(t) { const dt = Math.min(0.05, (t - son) / 1000); sure += t - son; son = t; say++; adim(dt); renderer.render(scene, camera); $('hiz').textContent = Math.round(Math.abs(durum.hiz) * 3.6);
  if (sure > 500) { $('bilgi').textContent = `${Math.round(say * 1000 / sure)} fps · ${renderer.info.render.triangles.toLocaleString('tr')} üçgen · ${renderer.info.render.calls} çizim · ${park.length + 1} araba`; uyarla(say * 1000 / sure); say = sure = 0; } }
if (!q.has('test')) renderer.setAnimationLoop(kare);
window.T = { THREE, scene, camera, renderer, araba, park, durum, tus, adim, ciz: () => renderer.render(scene, camera), kam: (y, pi, u) => { yaw = y; pitch = pi; uz = u; serbest = true; } };
