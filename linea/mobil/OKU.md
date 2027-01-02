# Fiat Linea: three.js mobil oyun modeli

| Dosya | Üçgen | Kullanım |
|---|---|---|
| `linea-mobil.glb` | 13.242 | yakın |
| `linea-mobil-lod1.glb` | 3.640 | orta (12 m sonrası) |
| `linea-mobil-lod2.glb` | 982 | uzak (32 m sonrası) |

Araba başına 2 çizim çağrısı (gövde, 4 tekerlek) ve leke gölge için 1. three.js r188 ile denendi, ek çözücü gerekmez.

```js
import { loadLinea } from './linea-mobil.js';

const fabrika = await loadLinea('/modeller/linea/');
const araba = fabrika.create({ renk: 0x85070f });       // golge: 'leke' | 'gercek' | false
scene.add(araba.object);

// her karede:
araba.update(dt, camera, { hiz, direksiyon });          // m/sn, radyan (+ sol)
araba.setRenk(0x0d2f6b); araba.setFren(true); araba.setFar(true);
```

İşlevler büyük sürümdeki `linea.js` ile aynıdır: yalnızca import satırı değişir. İleri yön +Z, birim metre.

Telefonda hız için:
- `renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5))`
- Gerçek zamanlı gölge yerine varsayılan leke gölge
- Sahnede `scene.environment` (RoomEnvironment yeterli), az sayıda ışık
