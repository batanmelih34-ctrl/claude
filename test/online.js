// İki ayrı tarayıcıyla gerçek MQTT sunucusu üzerinden oda kurma, katılma ve vuruş testi.
// Kullanım: node test/online.js wss://broker.emqx.io:8084/mqtt
//       ya da canlı site (oyunun kendi sunucu seçimiyle): node test/online.js https://.../
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const url = process.argv[2], live = /^https?:/.test(url);
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const until = async (what, f, ms) => {
  const t = Date.now();
  while (Date.now() - t < ms) { if (await f()) return console.log('PASS', what, Date.now() - t + ' ms'); await sleep(200); }
  throw new Error('FAIL ' + what);
};
(async () => {
  const srv = http.createServer((q, r) => { r.setHeader('content-type', 'text/html; charset=utf-8'); r.end(html); });
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const base = live ? url : `http://127.0.0.1:${srv.address().port}/`;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const open = async hash => {
    const c = await b.newContext({ viewport: { width: 390, height: 700 } });
    if (!live) await c.addInitScript(u => { window.CC_BROKERS = [u]; }, url);
    const p = await c.newPage();
    p.on('console', m => { if (/WebSocket/.test(m.text())) console.log(m.text()); });
    await p.goto(base + hash);
    await p.waitForSelector('#splash', { state: 'detached' });
    return p;
  };
  const state = p => p.evaluate(() => JSON.parse(sessionStorage.getItem('cc3d_room')).game);
  const ready = p => p.evaluate(() => { const c = document.getElementById('controls'); return !c.hidden && !c.classList.contains('off'); });
  const A = await open('');
  await A.click('#create');
  await until('sunucuya bağlandı, oda açıldı', async () => /bekleniyor/.test(await A.textContent('#lobbyState')), live ? 25000 : 6500);
  const code = await A.textContent('#roomCode');
  console.log('oda', code);
  const B = await open('#oda-' + code);
  await B.click('#join');
  await until('konuk katıldı', async () => await A.isVisible('#topbar') && await B.isVisible('#topbar') && await ready(A), 15000);
  const r = await A.locator('#power').boundingBox(), x = r.x + r.width / 2, y = r.y + 20;
  await A.mouse.move(x, y); await A.mouse.down(); await A.mouse.move(x, y + 100, { steps: 3 }); await A.mouse.up();
  await until('vuruş iki tarafta aynı', async () => { const a = await state(A), c = await state(B); return a && c && a.seq === 2 && JSON.stringify(a) === JSON.stringify(c); }, 15000);
  process.exit(0);
})().catch(e => { console.error(e.message); process.exit(1); });
