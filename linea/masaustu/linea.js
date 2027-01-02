// Fiat Linea - three.js oyun modeli yükleyicisi
// İleri yön +Z, yukarı +Y, birim metre, orijin iki aksın ortasında zeminde.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export const OLCU = { uzunluk: 4.58, genislik: 1.95, yukseklik: 1.53, dingil: 2.803, tekerYaricap: 0.328 };
const DOSYA = ['linea.glb', 'linea-lod1.glb', 'linea-lod2.glb'];

/** Modeli bir kez yükler; dönen fabrikanın create() işlevi istediğin kadar araba üretir. */
export async function loadLinea(klasor = './', { loader = new GLTFLoader(), urls } = {}) {
  const adres = urls ?? DOSYA.map((d) => klasor + d);
  const seviyeler = (await Promise.all(adres.map((u) => loader.loadAsync(u)))).map((g) => g.scene);
  const ortak = {};
  seviyeler[0].traverse((o) => { if (o.isMesh) ortak[o.material.name] ??= o.material; });
  ortak.Cam.depthWrite = false;
  return { create: (secenek) => new Linea(seviyeler, ortak, secenek) };
}

export class Linea {
  constructor(seviyeler, ortak, { renk = 0x85070f, lodMesafe = [18, 50], golge = true } = {}) {
    this.object = new THREE.Group();
    this.object.name = 'FiatLinea';
    this.lodMesafe = lodMesafe;
    this.lod = -1;
    this._donus = 0;
    this._v = new THREE.Vector3();
    // Boya, stop ve far her arabada ayrı; kalan malzemeler ve tüm geometri ortak kullanılır.
    this.malzeme = { ...ortak, Boya: ortak.Boya.clone(), Stop: ortak.Stop.clone(), Far: ortak.Far.clone() };
    this.malzeme.Boya.color.set(renk);

    this._seviye = seviyeler.map((kaynak) => {
      const kok = kaynak.clone(true);
      const s = { kok, yon: [], don: [] };
      kok.traverse((o) => {
        if (o.isMesh) {
          o.material = this.malzeme[o.material.name] ?? o.material;
          o.castShadow = golge && o.material.name !== 'Cam';
          o.receiveShadow = golge;
        }
        if (o.name.startsWith('Teker_On_')) s.yon.push(o);
        if (o.name.startsWith('Donus_')) s.don.push(o);
      });
      kok.visible = false;
      this.object.add(kok);
      return s;
    });
    this._lodSec(0);
  }

  /** Her karede çağır. hiz: m/sn (geri giderken eksi), direksiyon: radyan (+ sol). */
  update(dt, camera, { hiz = 0, direksiyon = 0 } = {}) {
    if (camera) {
      this.object.getWorldPosition(this._v);
      const m = this._v.distanceTo(camera.position) / (camera.zoom || 1);
      const [a, b] = this.lodMesafe;
      const pay = (sinir, seviye) => sinir * (this.lod >= seviye ? 0.92 : 1); // sınırda titremeyi önler
      this._lodSec(m > pay(b, 2) ? 2 : m > pay(a, 1) ? 1 : 0);
    }
    this._donus = (this._donus + (hiz * dt) / OLCU.tekerYaricap) % (Math.PI * 2);
    const s = this._seviye[this.lod];
    for (const t of s.don) t.rotation.x = this._donus;
    for (const t of s.yon) t.rotation.y = direksiyon;
  }

  setRenk(renk) { this.malzeme.Boya.color.set(renk); }
  setFren(acik) { this._isik(this.malzeme.Stop, 0xff0000, acik ? 1.1 : 0); }
  setFar(acik) { this._isik(this.malzeme.Far, 0xfff2d8, acik ? 1.6 : 0); }

  /** Arabayı sahneden kaldırır; ortak geometri ve dokulara dokunmaz. */
  dispose() {
    this.object.removeFromParent();
    for (const ad of ['Boya', 'Stop', 'Far']) this.malzeme[ad].dispose();
  }

  _isik(m, renk, guc) { m.emissive.set(guc ? renk : 0x000000); m.emissiveIntensity = guc || 1; }
  _lodSec(i) {
    if (i === this.lod) return;
    if (this.lod >= 0) this._seviye[this.lod].kok.visible = false;
    this._seviye[(this.lod = i)].kok.visible = true;
  }
}
