// Internet nélkül is működjön: a modell a gyorsítótárból jön, minden más előbb a hálózatról. Modellcsere után növeld a számot.
const V='anatomia-3', LISTA=['./','stilus.css','app.js','adat.json','manifest.webmanifest','docs/ikon-192.png','three/three.module.min.js','three/OrbitControls.js','three/GLTFLoader.js','three/BufferGeometryUtils.js',...['iskelet','kas','eklem','sinir','szerv','er','nyirok','vese'].map(r=>`modell/${r}.glb`)];
addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(LISTA)).then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('anatomia-')&&x!==V).map(x=>caches.delete(x)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||!r.url.startsWith(registration.scope))return;
  const tar=()=>caches.match(r,{ignoreSearch:true}), hal=()=>fetch(r).then(v=>{if(v.ok){const m=v.clone();e.waitUntil(caches.open(V).then(c=>c.put(r,m)))}return v});
  e.respondWith(r.url.endsWith('.glb')?tar().then(v=>v||hal()):hal().catch(()=>tar().then(v=>v||Response.error())))});
