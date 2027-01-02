import fs from 'fs'; import {buildSync} from 'esbuild';
const r=buildSync({entryPoints:['demo.js'],bundle:true,format:'esm',minify:true,write:false,target:'es2022'}).outputFiles[0].text.replaceAll('</script','<\\/script');
const u=['linea-mobil.glb','linea-mobil-lod1.glb','linea-mobil-lod2.glb'].map(f=>gom(fs.readFileSync('out/'+f)));
fs.writeFileSync('out/surus-testi-mobil.html',fs.readFileSync('demo.html','utf8').replace('<!--JS-->',()=>`<script>window.LINEA_GLB=${JSON.stringify(u)}</script><script type="module">${r}</script>`)); console.log((fs.statSync('out/surus-testi-mobil.html').size/1024|0)+'KB');

// GLB icindeki dokulari data: URI yap (blob: gerekmesin)
function gom(b){const n=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+n)),bin=b.subarray(28+n);
 for(const i of j.images??[]){const v=j.bufferViews[i.bufferView],o=v.byteOffset??0;i.uri='data:'+i.mimeType+';base64,'+bin.subarray(o,o+v.byteLength).toString('base64');delete i.bufferView;delete i.mimeType}
 let t=Buffer.from(JSON.stringify(j));t=Buffer.concat([t,Buffer.alloc((4-t.length%4)%4,32)]);const h=Buffer.alloc(20);b.copy(h,0,0,12);h.writeUInt32LE(28+t.length+bin.length,8);h.writeUInt32LE(t.length,12);h.writeUInt32LE(0x4E4F534A,16);return Buffer.concat([h,t,b.subarray(20+n)]).toString('base64')}
