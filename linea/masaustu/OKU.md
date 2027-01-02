# Fiat Linea: three.js oyun modeli

| Dosya | Üçgen | Çizim çağrısı | Kullanım |
|---|---|---|---|
| `linea.glb` | 29.239 | 9 | yakın |
| `linea-lod1.glb` | 7.853 | 8 | orta (18 m sonrası) |
| `linea-lod2.glb` | 2.007 | 8 | uzak (50 m sonrası) |

three.js r188 ile denendi. Ek çözücü (Draco, Meshopt) gerekmez. Dört dosyayı aynı klasöre koy.

```js
import { loadLinea } from './linea.js';

const fabrika = await loadLinea('/modeller/linea/');     // bir kez yükle
const araba = fabrika.create({ renk: 0x85070f });        // istediğin kadar üret
scene.add(araba.object);

// her karede:
araba.update(dt, camera, { hiz, direksiyon });           // m/sn, radyan (+ sol)

araba.setRenk(0x0d2f6b);
araba.setFren(true);
araba.setFar(true);
araba.dispose();
```

- İleri yön **+Z**, yukarı **+Y**, birim metre. Orijin iki aksın ortasında, zeminde.
- Konum ve yön için `araba.object.position` ve `araba.object.rotation.y` kullan.
- Ölçüler `OLCU` sabitinde: çarpışma kutusu ve tekerlek fiziği için.
- Sahnede `scene.environment` olmalı, yoksa boya ve krom koyu görünür.
- `setFar` yalnızca lambayı parlatır. Yolu aydınlatmak için ayrıca `SpotLight` ekle.
- `linea.js` kullanmadan da `linea.glb` tek başına `GLTFLoader` ile açılır.

Düğümler: `Govde`, `Teker_On_Sol` / `Teker_On_Sag` (direksiyon, rotation.y), `Donus_*` (dönüş, rotation.x).
