// Fiat Linea (mobil) - three.js oyun modeli yükleyicisi
// Araba başına 2 çizim çağrısı (gövde + 4 tekerlek), leke gölgeyle 3.
// İleri yön +Z, yukarı +Y, birim metre, orijin iki aksın ortasında zeminde.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export const OLCU = { uzunluk: 4.58, genislik: 1.95, yukseklik: 1.53, dingil: 2.803, tekerYaricap: 0.328 };
const DOSYA = ['linea-mobil.glb', 'linea-mobil-lod1.glb', 'linea-mobil-lod2.glb'];
const SAG = new THREE.Vector3(1, 0, 0), UST = new THREE.Vector3(0, 1, 0);
const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _m = new THREE.Matrix4(), _bir = new THREE.Vector3(1, 1, 1), _v = new THREE.Vector3();

/** Modeli bir kez yükler; dönen fabrikanın create() işlevi istediğin kadar araba üretir. */
export async function loadLinea(klasor = './', { loader = new GLTFLoader(), urls } = {}) {
  const gltf = await Promise.all((urls ?? DOSYA.map((d) => klasor + d)).map((u) => loader.loadAsync(u)));
  const seviyeler = gltf.map(({ scene }) => {
    scene.updateMatrixWorld(true);
    const s = { teker: [] };
    scene.traverse((o) => {
      if (!o.isMesh) return;
      if (o.name.startsWith('Jant_')) {
        const yon = o.parent.parent;
        s.tekerGeo = o.geometry;
        s.teker.push({ konum: yon.position.clone(), on: yon.name.includes('_On_'), yerel: o.matrix.clone() });
      } else s.govde = { geo: o.geometry, matris: o.matrixWorld.clone(), malzeme: o.material };
    });
    return s;
  });
  const ortak = { seviyeler, malzeme: seviyeler[0].govde.malzeme, ...lekeGolge() };
  return { create: (secenek) => new Linea(ortak, secenek) };
}

export class Linea {
  /** golge: 'leke' (ucuz, varsayılan) | 'gercek' (ışığın gölge haritası) | false */
  constructor(ortak, { renk = 0x85070f, lodMesafe = [12, 32], golge = 'leke' } = {}) {
    this.object = new THREE.Group();
    this.object.name = 'FiatLinea';
    this.lodMesafe = lodMesafe;
    this.lod = -1;
    this._seviye = ortak.seviyeler;
    this._donus = this._yon = 0;
    this._u = { uBoya: { value: new THREE.Color(renk) }, uFren: { value: 0 }, uFar: { value: 0 } };
    this.malzeme = govdeMalzemesi(ortak.malzeme, this._u);

    const [ilk] = this._seviye;
    this.govde = new THREE.Mesh(ilk.govde.geo, this.malzeme);
    this.govde.matrixAutoUpdate = false;
    this.teker = new THREE.InstancedMesh(ilk.tekerGeo, ortak.malzeme, 4);
    this.govde.castShadow = this.teker.castShadow = golge === 'gercek';
    this.object.add(this.govde, this.teker);
    if (golge === 'leke') {
      const g = new THREE.Mesh(ortak.lekeGeo, ortak.lekeMat);
      g.position.y = 0.015;
      g.renderOrder = -1;
      this.object.add(g);
    }
    this._lodSec(0);
  }

  /** Her karede çağır. hiz: m/sn (geri giderken eksi), direksiyon: radyan (+ sol). */
  update(dt, camera, { hiz = 0, direksiyon = 0 } = {}) {
    let degisti = false;
    if (camera) {
      const m = this.object.getWorldPosition(_v).distanceTo(camera.position) / (camera.zoom || 1);
      const [a, b] = this.lodMesafe;
      const pay = (sinir, seviye) => sinir * (this.lod >= seviye ? 0.92 : 1); // sınırda titremeyi önler
      degisti = this._lodSec(m > pay(b, 2) ? 2 : m > pay(a, 1) ? 1 : 0);
    }
    if (degisti || (hiz && dt) || direksiyon !== this._yon) {
      this._donus = (this._donus + (hiz * dt) / OLCU.tekerYaricap) % (Math.PI * 2);
      this._yon = direksiyon;
      this._tekerYaz(); // duran arabalar GPU'ya veri göndermez
    }
  }

  setRenk(renk) { this._u.uBoya.value.set(renk); }
  setFren(acik) { this._u.uFren.value = acik ? 1 : 0; }
  setFar(acik) { this._u.uFar.value = acik ? 1 : 0; }

  /** Arabayı sahneden kaldırır; ortak geometri ve dokulara dokunmaz. */
  dispose() {
    this.object.removeFromParent();
    this.teker.dispose();
    this.malzeme.dispose();
  }

  _lodSec(i) {
    if (i === this.lod) return false;
    const s = this._seviye[(this.lod = i)];
    this.govde.geometry = s.govde.geo;
    this.govde.matrix.copy(s.govde.matris);
    this.govde.matrixWorldNeedsUpdate = true;
    this.teker.geometry = s.tekerGeo;
    this._tekerYaz();
    this.teker.computeBoundingSphere();
    return true;
  }

  _tekerYaz() {
    _q2.setFromAxisAngle(SAG, this._donus);
    this._seviye[this.lod].teker.forEach((t, i) => {
      _q.identity();
      if (t.on) _q.setFromAxisAngle(UST, this._yon);
      this.teker.setMatrixAt(i, _m.compose(t.konum, _q.multiply(_q2), _bir).multiply(t.yerel));
    });
    this.teker.instanceMatrix.needsUpdate = true;
  }
}

// Dokunun alfa kanalı parça kodudur: 0.25 boya, 0.50 stop, 0.75 far, 1 diğer.
function govdeMalzemesi(kaynak, u) {
  const m = kaynak.clone();
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform vec3 uBoya; uniform float uFren, uFar;')
      .replace('#include <map_fragment>', '#include <map_fragment>\nfloat kod = sampledDiffuseColor.a; if (kod < 0.37) diffuseColor.rgb = uBoya;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nif (kod > 0.37 && kod < 0.62) totalEmissiveRadiance += uFren * vec3(1.1, 0.0, 0.0); else if (kod > 0.62 && kod < 0.87) totalEmissiveRadiance += uFar * vec3(1.6, 1.45, 1.15);');
  };
  m.customProgramCacheKey = () => 'linea-mobil'; // bütün arabalar tek shader programını paylaşır
  return m;
}

function lekeGolge() {
  const c = document.createElement('canvas');
  c.width = 64; c.height = 128;
  const x = c.getContext('2d'), v = x.createImageData(64, 128);
  for (let j = 0; j < 128; j++) for (let i = 0; i < 64; i++) {
    const dx = Math.max(0, Math.abs(i - 31.5) / 32 - 0.56) / 0.44, dy = Math.max(0, Math.abs(j - 63.5) / 64 - 0.74) / 0.26;
    const t = Math.max(0, 1 - Math.hypot(dx, dy));
    v.data[(j * 64 + i) * 4 + 3] = 165 * t * t * (3 - 2 * t);
  }
  x.putImageData(v, 0, 0);
  return {
    lekeGeo: new THREE.PlaneGeometry(2.5, 5.25).rotateX(-Math.PI / 2),
    lekeMat: new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }),
  };
}
