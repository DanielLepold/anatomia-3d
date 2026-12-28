import * as THREE from 'three';
import {OrbitControls} from 'three/orbit';
import {GLTFLoader} from 'three/gltf';
const $=i=>document.getElementById(i), h=(t,o={},...c)=>{const e=Object.assign(document.createElement(t),o);e.append(...c);return e};
const BE=window.BEAGYAZVA; // az egyfájlos változatban minden adat a lapban van
const {csop,elem}=BE?BE.adat:await (await fetch('adat.json')).json();
const G=Object.fromEntries(csop.map(g=>[g.id,{...g,gy:[],el:[]}])), E=Object.fromEntries(elem.map(e=>[e.id,{...e,mesh:[]}]));
for(const g of Object.values(G)) if(g.szulo) G[g.szulo].gy.push(g);
for(const e of Object.values(E)) G[e.g].el.push(e);
const alatt=g=>[...g.el,...g.gy.flatMap(alatt)], ut=e=>{const r=[];let g=G[e.g??e.szulo];while(g){r.unshift(g);g=G[g.szulo]}return r};
const izom=e=>e.r==='kas'&&e.szin!=='in', S0=['csontok','izuletek','izmok','idegek','szervek','egyeb'];
// ---------- állapot
let be=new Set(Object.values(E).filter(e=>e.alap!==0).map(e=>e.id)), izolalt=null, kijel=null, oldal='', atlatszo=false, kapcs=false, elozmeny=[], reszek=null, magatol=false;
const ment=()=>{elozmeny.push([new Set(be),izolalt&&new Set(izolalt),kapcs]);if(elozmeny.length>50)elozmeny.shift();$('vissza').disabled=false};
// ---------- színtér
const vaszon=$('v'), R=new THREE.WebGLRenderer({canvas:vaszon,antialias:true}), szinter=new THREE.Scene(), kam=new THREE.PerspectiveCamera(30,1,.01,30);
R.setPixelRatio(Math.min(devicePixelRatio,2)); R.toneMapping=THREE.NeutralToneMapping; szinter.background=new THREE.Color('#e9edec');
szinter.add(new THREE.HemisphereLight('#ffffff','#b9a99c',1.7)); const feny=new THREE.DirectionalLight('#fff6ea',2.3), feny2=new THREE.DirectionalLight('#dfeaff',.7); feny.position.set(-.6,.9,1); feny2.position.set(1,.1,.4); kam.add(feny,feny2,feny.target,feny2.target); feny.target.position.set(0,0,-1); feny2.target.position.set(0,0,-1); szinter.add(kam);
const O=new OrbitControls(kam,vaszon); O.enableDamping=true; O.dampingFactor=.12; O.minDistance=.08; O.maxDistance=9; O.zoomToCursor=true;
let kell=true, anim=null; O.addEventListener('change',()=>kell=true);
const meret=()=>{const w=$('ter').clientWidth,m=$('ter').clientHeight;R.setSize(w,m,false);kam.aspect=w/m;kam.updateProjectionMatrix();kell=true}; new ResizeObserver(meret).observe($('ter'));
R.setAnimationLoop(t=>{if(anim){anim.t0??=t;const k=Math.min(1,(t-anim.t0)/450),s=k*k*(3-2*k);O.target.lerpVectors(anim.c0,anim.c1,s);const d=anim.d0.clone().lerp(anim.d1,s);if(d.lengthSq()<1e-6)d.set(1,0,0);d.setLength(anim.l0+(anim.l1-anim.l0)*s);kam.position.copy(O.target).add(d);kell=true;if(k===1)anim=null}O.update();if(kell){kell=false;R.render(szinter,kam);felirat()}});
vaszon.addEventListener('pointerdown',()=>anim=null);
const IR={elol:[0,.02,1],hatul:[0,.02,-1],jobb:[-1,.02,0],bal:[1,.02,0]};
let fok=null; // amire legutóbb ráközelítettünk: a nézőpontgombok ezt tartják középen
function repul(ms,ir,kozel){const dob=kozel||doboz(ms);if(dob.isEmpty())return;fok=ms;const g=dob.getBoundingSphere(new THREE.Sphere()),v=dob.getSize(new THREE.Vector3()),f=Math.tan(kam.fov*Math.PI/360);
  const w=Math.hypot(v.x,v.z),l=Math.max(Math.max(v.y/2,w/2/kam.aspect)/f*(reszek?1.32:1.15)+w/2,reszek?.1:.22),d0=kam.position.clone().sub(O.target);
  anim={c0:O.target.clone(),c1:g.center,d0:d0.clone().normalize(),d1:ir?new THREE.Vector3(...ir).normalize():d0.clone().normalize(),l0:d0.length(),l1:l};
  if(matchMedia('(prefers-reduced-motion:reduce)').matches)anim.t0=-1e9;kell=true}
const doboz=ms=>{const b=new THREE.Box3();ms.forEach(m=>b.expandByObject(m));return b}, latszik=()=>osszes.filter(m=>m.visible);
// ---------- modell
const osszes=[], SZ={csont:'#e9dec3',porc:'#a8c8d2',szalag:'#d3d6bf',in:'#e6dcc6',ideg:'#e3b81f',izom:'#94473f'}, KI='#28a86b',ER='#d8453a',TA='#3b74d1',EGY='#8c53b8';
const inSzin=new THREE.Color('#e4d6bd');
function anyag(inas){const m=new THREE.MeshStandardMaterial({roughness:.62});if(inas){m.onBeforeCompile=s=>{s.uniforms.inSz={value:inSzin};
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float inas;varying float vIn;').replace('#include <begin_vertex>','#include <begin_vertex>\nvIn=inas;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vIn;uniform vec3 inSz;').replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb=mix(diffuseColor.rgb,inSz,vIn*.85);')};m.customProgramCacheKey=()=>'inas'}return m}
// Az inas végek halványak: ahol az izom a hossztengelye mentén elvékonyodik.
const LAPOS=new Set(['trapezius','glutmax','pecmaj','diaphragma']);
function inas(geo,lapos){const p=geo.attributes.position,n=p.count,out=new Float32Array(n);geo.setAttribute('inas',new THREE.BufferAttribute(out,1));if(n<30||lapos)return;
  const c=new THREE.Vector3(),q=new THREE.Vector3();for(let i=0;i<n;i++)c.add(q.fromBufferAttribute(p,i));c.divideScalar(n);
  let xx=0,yy=0,zz=0,xy=0,xz=0,yz=0;for(let i=0;i<n;i++){q.fromBufferAttribute(p,i).sub(c);xx+=q.x*q.x;yy+=q.y*q.y;zz+=q.z*q.z;xy+=q.x*q.y;xz+=q.x*q.z;yz+=q.y*q.z}
  const a=new THREE.Vector3(1,1.3,.7);for(let i=0;i<40;i++)a.set(xx*a.x+xy*a.y+xz*a.z,xy*a.x+yy*a.y+yz*a.z,xz*a.x+yz*a.y+zz*a.z).normalize();
  const t=new Float32Array(n);let lo=1e9,hi=-1e9;for(let i=0;i<n;i++){t[i]=q.fromBufferAttribute(p,i).sub(c).dot(a);lo=Math.min(lo,t[i]);hi=Math.max(hi,t[i])}
  const B=28,H=hi-lo||1,k=Array.from({length:B},()=>new THREE.Vector3()),db=new Float32Array(B),su=new Float32Array(B),ix=i=>Math.min(B-1,(t[i]-lo)/H*B|0);
  for(let i=0;i<n;i++){k[ix(i)].add(q.fromBufferAttribute(p,i));db[ix(i)]++}k.forEach((v,i)=>db[i]&&v.divideScalar(db[i]));
  for(let i=0;i<n;i++)su[ix(i)]+=q.fromBufferAttribute(p,i).distanceTo(k[ix(i)]);for(let i=0;i<B;i++)su[i]=db[i]?su[i]/db[i]:0;
  const mx=[...su].sort((x,y)=>y-x)[2]||1;if(mx/H>.2)return; // széles, lapos izomnál nincs értelme
  const er=su.map(s=>1-THREE.MathUtils.smoothstep(s/mx,.3,.62));for(let i=0;i<n;i++){const f=(t[i]-lo)/H*B-.5,j=Math.max(0,Math.min(B-1,Math.floor(f))),w=THREE.MathUtils.clamp(f-j,0,1);out[i]=er[j]*(1-w)+er[Math.min(B-1,j+1)]*w}}
const kulcs={};for(const e of Object.values(E))for(const [n,f] of e.da)kulcs[e.r+'|'+n]=[e,f];
const L=new GLTFLoader(), hash=s=>[...s].reduce((a,c)=>(a*31+c.charCodeAt(0))>>>0,7);
async function betolt(r){const g=BE?await L.parseAsync(await (await fetch(BE[r])).arrayBuffer(),''):await L.loadAsync(`modell/${r}.glb`), J=g.parser.json.nodes; g.scene.updateMatrixWorld(true);
  const uj=[];g.scene.traverse(o=>{if(!o.isMesh)return;let i=g.parser.associations.get(o)?.nodes;if(i===undefined)i=g.parser.associations.get(o.parent)?.nodes;const k=kulcs[r+'|'+J[i]?.name];if(k)uj.push([o,J[i].name,...k])});
  for(let [o,nev,e,f] of uj){
    // Közös alakzatú bal–jobb pároknál a betöltő mindkettőnek ugyanazt a nevet adja, ezért az oldalt a helyzet dönti el (jobb oldal: x<0).
    if(/\.[lr]$/.test(nev))nev=nev.slice(0,-1)+(new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3()).x<0?'r':'l');
    const im=izom(e);if(im&&!o.geometry.attributes.inas)inas(o.geometry,LAPOS.has(e.id));if(!o.geometry.attributes.normal)o.geometry.computeVertexNormals();
    const m=new THREE.Mesh(o.geometry,anyag(im));m.matrixAutoUpdate=false;m.matrix.copy(o.matrixWorld);m.updateMatrixWorld(true);
    const alap=new THREE.Color(SZ[e.szin||(im?'izom':'csont')]||e.szin);if(e.id==='sziv'&&f.startsWith('Jobb'))alap.set('#6373ad');if(im)alap.offsetHSL(0,0,((hash(e.id+f)%100)/100-.5)*.09);
    m.userData={e,f,nev,old:/\.r$/.test(nev)?'r':/\.l$/.test(nev)?'l':'',alap};e.mesh.push(m);osszes.push(m);szinter.add(m)}}
// ---------- mi látszik, milyen színnel
const csSzin={};{const gs=csop.filter(g=>Object.values(E).some(e=>e.g===g.id));gs.forEach((g,i)=>csSzin[g.id]=new THREE.Color().setHSL((i*.381966)%1,.52,.52))}
// csoportnál az alapból kikapcsolt darabok (pl. ízületi tok) kimaradnak, mert eltakarnák a többit
const csopEl=g=>{const l=alatt(g),a=l.filter(e=>e.alap!==0);return (a.length?a:l).map(e=>e.id)};
const reszei=k=>!k?new Set():new Set(k.e?[k.e.id]:csopEl(k.g));
function kapcsolt(k){const er=new Set(),ta=new Set(),egy=new Set();if(!k)return{er,ta,egy};
  for(const id of reszei(k)){const e=E[id];(e.er||[]).forEach(x=>er.add(x));(e.ta||[]).forEach(x=>ta.add(x));(e.csontok||[]).forEach(x=>egy.add(x))}
  (k.g?.csontok||[]).forEach(x=>egy.add(x));return{er,ta,egy}}
function rajzol(){const ki=reszei(kijel),ka=kapcs?kapcsolt(kijel):null,ret=+$('reteg').value,ko=$('kot').checked,csz=$('szin').checked;
  // magában álló csoportnál vagy szervnél nincs mitől megkülönböztetni: a saját színek maradnak
  const termeszetes=izolalt&&!kapcs&&kijel&&(kijel.g||kijel.e.szin?.[0]==='#');
  for(const m of osszes){const {e,old,alap,f}=m.userData,k=ki.has(e.id);let v;
    if(izolalt)v=izolalt.has(e.id);else v=be.has(e.id)&&(k||!izom(e)||((e.reteg||1)>=ret&&(!ko||e.kot)));
    m.visible=reszek?reszek.ms.has(m):v&&(!oldal||!old||old===oldal);
    const M=m.material;M.color.copy(csz?csSzin[e.g]:alap);M.emissive.set(0);
    const sajat=k&&(!kijel.old||!old||old===kijel.old);
    if(reszek?.szin)M.color.set(reszek.szin.get(m)||alap);else if(reszek||termeszetes);else if(sajat){M.color.set(ka&&kijel.g&&e.szin==='porc'?'#4f9fc4':KI);if(kijel.f&&e.da.length>2&&f===kijel.f)M.emissive.set('#0c5a34')}
    else if(ka&&e.r==='iskelet'&&(!kijel.old||!old||old===kijel.old)){const a=ka.er.has(e.id),b=ka.ta.has(e.id);if(a||b)M.color.set(a&&b?EGY:a?ER:TA)}
    const at=!reszek&&atlatszo&&kijel&&!sajat&&!(ka&&(ka.er.has(e.id)||ka.ta.has(e.id)||ka.egy.has(e.id)))||(e.tok&&!sajat), at0=M.transparent;
    M.transparent=at;M.opacity=at?(e.tok&&!atlatszo?.4:.13):1;M.depthWrite=!at;if(at0!==at)M.needsUpdate=true;m.renderOrder=at?1:0}
  kell=true;faFriss()}
// ---------- bal oldali fa
const sorok=[];
function sor(x,g){const cb=h('input',{type:'checkbox','ariaLabel':x.nev+' látszik'}),ids=g?alatt(x).map(e=>e.id):[x.id];
  cb.onchange=()=>{reszek=null;ment();if(izolalt){be=new Set(izolalt);izolalt=null;kapcs=false}ids.forEach(i=>cb.checked?be.add(i):be.delete(i));rajzol();panel()};
  const n=h('button',{className:'n',textContent:x.nev,title:x.lat||''}); n.onclick=()=>valaszt(g?{g:x}:{e:x},true);
  const d=h('div',{className:'s'+(g?' gy':'')}); let bel=null;
  if(g){const ny=h('button',{className:'ny',ariaLabel:x.nev+' kinyitása',textContent:'▸'});bel=h('div',{className:'g',hidden:true});
    x.nyit=v=>{bel.hidden=!v;ny.textContent=v?'▾':'▸';ny.ariaExpanded=v};ny.onclick=()=>x.nyit(bel.hidden);d.append(ny)}
  else d.append(h('span',{className:'ny'}));
  d.append(cb,n);if(!g){const i=h('i');i.style.background='#'+csSzin[x.g].getHexString();i.className='pt';d.append(i)}
  sorok.push({x,g,cb,ids,d});const w=h('div',{},d);if(g){[...x.gy.map(y=>sor(y,true)),...x.el.map(y=>sor(y,false))].forEach(c=>bel.append(c));w.append(bel)}return w}
S0.forEach(i=>$('fa').append(sor(G[i],true)));['izmok','csontok','izuletek'].forEach(i=>G[i].nyit(true));
function faFriss(){const l=izolalt||be;for(const s of sorok){const n=s.ids.filter(i=>l.has(i)).length;s.cb.checked=n===s.ids.length&&n>0;s.cb.indeterminate=n>0&&n<s.ids.length;
  s.d.classList.toggle('ki',!!kijel&&(s.g?kijel.g===s.x:kijel.e===s.x));const p=s.d.querySelector('.pt');if(p)p.hidden=!$('szin').checked}}
// ---------- kijelölés és jobb oldali panel
function valaszt(k,kozel){reszek=null;kijel=k;kapcs=false;
  // a listából választott szerv az izmok és bordák mögött lenne, ezért a környezete magától átlátszó lesz
  if(magatol){atlatszo=magatol=false}if(k&&kozel&&!atlatszo&&!izolalt&&[k.e||k.g,...ut(k.e||k.g)].some(g=>g.id==='szervek'))atlatszo=magatol=true;
  if(k){const ids=reszei(k);
    if(kozel){let uj=false;for(const i of ids){const e=E[i];if(izolalt){if(!izolalt.has(i)){if(!uj)ment();uj=true;izolalt.add(i)}}else if(!be.has(i)&&(k.e||e.alap!==0||![...ids].some(j=>be.has(j)))){if(!uj)ment();uj=true;be.add(i)}}}
    ut(k.e||k.g).forEach(g=>g.nyit(true))}
  rajzol();panel();if(k){const s=sorok.find(s=>s.x===(k.e||k.g));s?.d.scrollIntoView({block:'nearest'})}
  if(k&&kozel)repul(latszik().filter(m=>reszei(k).has(m.userData.e.id)));if(!k)fok=null;history.replaceState(0,'','#'+(k?(k.e||k.g).id:''))}
const link=(x,g)=>{const b=h('button',{textContent:x.nev});b.onclick=()=>valaszt(g?{g:x}:{e:x},true);return b};
const csontLista=(ids,szin)=>h('ul',{className:'lista'},...[...ids].map(i=>{const j=h('span',{className:'jel'});if(szin)j.style.background=szin;return h('li',{},...(szin?[j]:[]),link(E[i]))}));
function panel(){const p=$('jobb');p.replaceChildren();p.hidden=!kijel;if(!kijel)return;const x=kijel.e||kijel.g,cim=(t,...c)=>p.append(h('h3',{textContent:t}),...c);
  const z=h('button',{id:'x',textContent:'Bezárás'});z.onclick=()=>valaszt(null);p.append(z);
  const u=h('div',{className:'ut'});ut(x).forEach((g,i)=>u.append(...(i?[' › ']:[]),link(g,true)));if(u.childNodes.length)p.append(h('div',{className:'ut',textContent:'Minek a része?'}),u);
  p.append(h('h2',{textContent:x.nev}));if(x.lat)p.append(h('p',{className:'lat',textContent:x.lat}));
  const c=h('div',{className:'cimkek'});if(x.kot)c.append(h('span',{className:'kot',textContent:'kötelező'}));if(izom(x)&&x.reteg&&!x.nincs)c.append(h('span',{textContent:['','felületes','középső réteg','mély'][x.reteg]}));(x.tag||[]).forEach(t=>c.append(h('span',{textContent:t})));if(x.nincs)c.append(h('span',{textContent:'nincs a tananyagban'}));p.append(c);
  if(kijel.e&&(kijel.f||kijel.old)){const o={r:'jobb oldali',l:'bal oldali'}[kijel.old];p.append(h('div',{className:'resz',textContent:'Kattintott rész: '+[kijel.f||x.nev,o].filter(Boolean).join(', ')}))}
  if(x.leir)p.append(h('p',{innerHTML:x.leir}));if(x.megj)p.append(h('p',{innerHTML:x.megj}));
  const k=kapcsolt(kijel),van=k.er.size+k.ta.size+k.egy.size>0||tapado(x).length>0,b=h('div',{className:'gombok'});
  for(const [t,f,a] of [...(kijel.e&&vanResz(x)?[['Részei a csonton',reszKi,!!reszek&&!reszek.szin]]:[]),['Elrejtés',rejt],['Csak ez',csakez,!!izolalt&&!kapcs],...(van?[['Kapcsolódások',kapcsol,kapcs]]:[]),['Átlátszó környezet',atl,atlatszo],['Ráközelítés',kozelit]]){const g=h('button',{textContent:t,className:a?'be':''});if(a!==undefined)g.ariaPressed=a;g.onclick=f;b.append(g)}p.append(b);
  if(reszek&&!reszek.szin){const l=(c,v)=>v.length&&cim(c,h('ul',{className:'lista'},...v.map(q=>{const b=h('button',{textContent:q.nev,className:reszek.ez===q?'ez':''});b.onclick=()=>reszre(q);return h('li',{},b,...(q.lat?[' ',h('small',{textContent:q.lat})]:[]))})));
    l('Fontos részei',reszek.p.filter(q=>q.fo));l('Izmok eredési, tapadási helyei és más részek',reszek.p.filter(q=>!q.fo));if(reszek.megj)p.append(h('p',{className:'forras',textContent:reszek.megj}))}
  if(x.sor?.length){const d=h('dl');x.sor.forEach(([a,t])=>{const dd=h('dd',{innerHTML:t});d.append(h('dt',{textContent:a}),dd);if(a!=='Mivel ízesül?'||!x.szom)return;
    const be=!!reszek?.szin,g=h('button',{id:'szomGomb',textContent:'Mutasd',className:'kicsi'+(be?' be':''),ariaPressed:be});g.onclick=szomKi;dd.append(' ',g);
    if(be){const s=(c,t)=>{const j=h('span',{className:'jel'});j.style.background=c;return h('li',{},j,t)};
      dd.append(h('ul',{className:'lista'},s(KI,x.nev+' (kijelölve)'),...reszek.p.map(q=>{const b=h('button',{textContent:q.nev,className:reszek.ez===q?'ez':''});b.onclick=()=>reszre(q);return s(q.sz,b)})),h('p',{className:'forras',textContent:'Kattints egy csontra a listában: odaközelít a kapcsolathoz.'}))}});p.append(d)}
  if(kijel.e&&k.er.size)cim('Innen ered',csontLista(k.er,ER));if(kijel.e&&k.ta.size)cim('Ide tapad',csontLista(k.ta,TA));if(k.egy.size)cim('Érintett csontok',csontLista(k.egy));
  if(x.r==='iskelet'){const er=Object.values(E).filter(e=>e.er?.includes(x.id)),ta=Object.values(E).filter(e=>e.ta?.includes(x.id)),iz=Object.values(G).filter(g=>g.csontok?.includes(x.id));
    const l=(v,g)=>h('ul',{className:'lista'},...v.map(e=>h('li',{},link(e,g))));if(iz.length)cim('Ízületei',l(iz,true));if(er.length)cim('Innen eredő izmok',l(er));if(ta.length)cim('Ide tapadó izmok',l(ta))}
  if(kijel.g)cim('Részei',h('ul',{className:'lista'},...x.gy.map(g=>h('li',{},link(g,true))),...x.el.map(e=>h('li',{},link(e)))));
  else{const r=[...new Set(x.da.map(d=>d[1]).filter(Boolean))];if(r.length>1&&r.length<25)cim('Darabjai a modellben',h('ul',{className:'lista'},...r.map(t=>h('li',{textContent:t}))))}
  if(x.dia)p.append(h('p',{className:'forras',textContent:'Előadás/dia: '+x.dia}))}
const tapado=x=>x.r==='iskelet'?Object.values(E).filter(e=>e.er?.includes(x.id)||e.ta?.includes(x.id)):[];
function rejt(){if(!kijel)return;reszek=null;ment();const l=izolalt||be;(kijel.g?alatt(kijel.g).map(e=>e.id):[kijel.e.id]).forEach(i=>l.delete(i));kapcs=false;valaszt(null)}
function csakez(){if(!kijel)return;reszek=null;ment();if(izolalt&&!kapcs)izolalt=null;else izolalt=reszei(kijel);kapcs=false;rajzol();panel();kozelit()}
function kapcsol(){if(!kijel)return;reszek=null;ment();if(kapcs){kapcs=false;izolalt=null}else{const k=kapcsolt(kijel),x=kijel.e;kapcs=true;izolalt=new Set([...reszei(kijel),...k.er,...k.ta,...k.egy,...(x?tapado(x).map(e=>e.id):[])]);
    if(izolalt.has('borda')&&(izolalt.has('sternum')||k.ta.has('bordaporc')))izolalt.add('bordaporc');if(k.ta.has('calcaneus')&&x?.g==='a-ts')izolalt.add('achilles')}
  rajzol();panel();const iz=kijel.g?.csontok||E[x?.id]?.r==='eklem';repul(latszik().filter(m=>iz&&kapcs?reszei(kijel).has(m.userData.e.id):true))}
function atl(){reszek=null;magatol=false;atlatszo=!atlatszo;rajzol();panel()}
function kozelit(){if(kijel)repul(latszik().filter(m=>reszei(kijel).has(m.userData.e.id)&&(!kijel.old||!m.userData.old||m.userData.old===kijel.old)))}
function vissza(){if(reszek){reszBe();return}const e=elozmeny.pop();if(!e)return;[be,izolalt,kapcs]=e;$('vissza').disabled=!elozmeny.length;rajzol();panel()}
// ---------- a csont részei, kivezetett feliratokkal
const vanResz=e=>e.pont||e.r==='iskelet'&&new Set(e.da.map(d=>d[1]).filter(Boolean)).size>1;
function reszBe(){reszek=null;$('vissza').disabled=!elozmeny.length;rajzol();panel();kozelit()}
// ---------- mivel ízesül: a csont és szomszédai, feliratokkal az érintkezési pontokon
const SZOMSZ=['#e0873a','#4a86d0','#a565c0','#cfa92a','#c9566b'];
function erint(A,B){ // két darabhalmaz legközelebbi helye
  const cs=(m,db)=>{const p=m.geometry.attributes.position,l=Math.max(1,Math.floor(p.count/db)),r=[];for(let i=0;i<p.count;i+=l)r.push(new THREE.Vector3().fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld));return r};
  const tav=(a,b)=>Math.hypot(...['x','y','z'].map(k=>Math.max(0,a.min[k]-b.max[k],b.min[k]-a.max[k]))),par=A.flatMap(a=>B.map(b=>[a,b,tav(doboz([a]),doboz([b]))])).sort((x,y)=>x[2]-y[2]);
  let jo=1e9,ki=null;for(const [a,b,t] of par){if(t>=jo)break;const pa=cs(a,900),pb=cs(b,900);let d=1e9;for(const u of pa)for(const v of pb){const x=u.distanceToSquared(v);if(x<d)d=x}d=Math.sqrt(d);if(d<jo){jo=d;ki=[pa,pb]}}
  const [pa,pb]=ki,c=new THREE.Vector3();let n=0;for(const v of pb){let d=1e9;for(const u of pa)d=Math.min(d,u.distanceToSquared(v));if(Math.sqrt(d)<=jo+.0025){c.add(v);n++}}return c.divideScalar(n)}
function szomKi(){const e=kijel?.e;if(!e?.szom)return;if(reszek?.szin){reszBe();return}
  const o=kijel.old||'r',sajat=e.mesh.filter(m=>!m.userData.old||m.userData.old===o),paros=sajat.some(m=>m.userData.old)&&!sajat.some(m=>!m.userData.old)&&e.id!=='borda',szin=new Map(sajat.map(m=>[m,KI])),p=[];
  e.szom.forEach(([ids,nev,szu,mas],i)=>{const ms=ids.flatMap(id=>E[id].mesh).filter(m=>(!szu||new RegExp(szu).test(m.userData.f))&&(!m.userData.old||(mas?m.userData.old!==o:!paros&&e.id!=='borda'||m.userData.old===o)));
    ms.forEach(m=>szin.set(m,SZOMSZ[i]));const ol=['r','l'].map(s=>ms.filter(m=>m.userData.old===s)),ket=ol.every(l=>l.length===1);
    for(const [l,t] of ket?[[ol[0],' (jobb)'],[ol[1],' (bal)']]:[[ms,'']])p.push({nev:nev+t,lat:'',fo:1,c:erint(sajat,l),n:null,sz:SZOMSZ[i],tur:.03})});
  reszek={ms:new Set(szin.keys()),p,megj:'',ez:null,szin};$('vissza').disabled=false;rajzol();panel();$('szomGomb').scrollIntoView({block:'nearest'});
  // kis csontnál a hosszú szomszédok helyett a kapcsolat környékét mutatja
  const b=doboz(sajat),s=b.getSize(new THREE.Vector3()).length(),kis=doboz([...reszek.ms]).getSize(new THREE.Vector3()).length()>s*3.5;p.forEach(q=>b.expandByPoint(q.c));
  repul([...reszek.ms],e.g==='cs-lab'?[-.6,.45,.8]:/^(sacrum|coccyx)$/.test(e.id)?IR.hatul:e.g==='cs-gerinc'?[-.7,.15,-1]:IR.elol,kis?b.expandByScalar(s*.45):null)}
function reszKi(){const e=kijel?.e;if(!e||!vanResz(e))return;if(reszek&&!reszek.szin){reszBe();return}
  const o=kijel.old||'r',jo=e.mesh.filter(m=>!m.userData.old||m.userData.old===o);let ms,p,megj='';
  if(e.pont){const v=e.pont.filter(q=>!/\.[lr]$/.test(q[0])||q[0].endsWith('.'+o)),n=new Set(v.map(q=>q[0]));ms=jo.filter(m=>n.has(m.userData.nev));if(ms.length<jo.length)megj='Példacsont: '+ms[0].userData.f+'. A többi hasonló felépítésű.';
    p=v.map(q=>({nev:q[1],lat:q[2],fo:q[3],c:new THREE.Vector3(q[4],q[5],q[6]),n:new THREE.Vector3(q[7],q[8],q[9])}))}
  else{const s=e.da.map(d=>d[1]);ms=jo.sort((a,b)=>s.indexOf(a.userData.f)-s.indexOf(b.userData.f));const volt=new Set();p=[];for(const m of ms){const f=m.userData.f;if(!f||volt.has(f))continue;volt.add(f);const c=doboz([m]).getCenter(new THREE.Vector3());p.push({nev:f,lat:'',fo:1,c,n:null,m})}}
  reszek={ms:new Set(ms),p,megj,ez:null};$('vissza').disabled=false;rajzol();panel();$('jobb').scrollTop=0;
  // induló nézet: ahonnan a legtöbb fontos rész látszik; a láb csontjai felülről
  repul(ms,e.g==='cs-lab'?[0,1,.25]:e.pont&&p.reduce((s,q)=>s+(q.fo?q.n.z:q.n.z*.3),0)<0?IR.hatul:IR.elol)}
function reszre(q){if(!reszek)return;if(reszek.szin&&reszek.ez===q){reszek.ez=null;panel();repul([...reszek.ms]);return}reszek.ez=q;panel();if(reszek.szin){$('szomGomb').scrollIntoView({block:'nearest'});const r=/cs-(lab|kez)$/.test(kijel.e.g)?.022:.05;repul([...reszek.ms],null,new THREE.Box3().setFromCenterAndSize(q.c,new THREE.Vector3(r,r,r).multiplyScalar(2)))}
  if(q.n){const d=kam.position.clone().sub(O.target).normalize();if(d.dot(q.n)<.45){const i=q.n.clone();i.y=THREE.MathUtils.clamp(i.y,-.75,.85);if(Math.hypot(i.x,i.z)<.15)i.add(new THREE.Vector3(d.x,0,d.z).setLength(.5));repul([...reszek.ms],i.normalize().toArray())}}kell=true}
const fv=new THREE.Vector3(),fr=new THREE.Raycaster(),NS='http://www.w3.org/2000/svg';let fKi=null;
function felirat(){const sv=$('vonal'),fl=$('feliratok');if(fKi!==reszek){fKi=reszek;sv.replaceChildren();fl.replaceChildren();
    if(reszek)for(const q of reszek.p){q.b=h('button',{textContent:q.nev,title:q.lat});q.b.onclick=()=>reszre(q);fl.append(q.b);q.g=document.createElementNS(NS,'g');q.v=document.createElementNS(NS,'line');q.k=document.createElementNS(NS,'circle');q.k.setAttribute('r',q.sz?5:4);if(q.sz){q.k.style.fill=q.sz;q.b.style.borderLeft='5px solid '+q.sz}q.g.append(q.v,q.k);sv.append(q.g);q.w=q.b.offsetWidth;q.mg=q.b.offsetHeight}}
  if(!reszek)return;const W=$('ter').clientWidth,H=$('ter').clientHeight,ms=[...reszek.ms];let x0=1e9,x1=-1e9;
  const b=doboz(ms);for(let i=0;i<8;i++){fv.set(i&1?b.max.x:b.min.x,i&2?b.max.y:b.min.y,i&4?b.max.z:b.min.z).project(kam);const x=(fv.x+1)/2*W;x0=Math.min(x0,x);x1=Math.max(x1,x)}
  for(const q of reszek.p){fv.copy(q.c).project(kam);q.x=(fv.x+1)/2*W;q.y=(1-fv.y)/2*H;const d=fv.copy(q.c).sub(kam.position),l=d.length();fr.set(kam.position,d.normalize());fr.far=l-(q.tur||.003);
    q.hat=fr.intersectObjects(q.m?ms.filter(m=>m!==q.m):ms,false).length>0}
  const s=[...reszek.p].sort((a,c)=>a.x-c.x),fel=Math.ceil(s.length/2),teteje=W<700?56:100,alja=H-62;
  for(const [bal,l] of [[1,s.slice(0,fel)],[0,s.slice(fel)]]){l.sort((a,c)=>a.y-c.y);const r=Math.min((l[0]?.mg||24)+5,(alja-teteje)/Math.max(1,l.length));let y=teteje;for(const q of l){q.fy=Math.max(y,q.y);y=q.fy+r}
    y=alja;for(const q of [...l].reverse()){q.fy=Math.min(y,q.fy);y=q.fy-r}
    for(const q of l){const x=bal?Math.max(8,Math.min(x0-34,W/2)-q.w):Math.min(W-8-q.w,Math.max(x1+34,W/2));q.b.style.transform=`translate(${x}px,${q.fy-q.mg/2}px)`;const c=(q.hat?'hat':'')+(reszek.ez===q?' ez':'');q.b.className=c;q.g.setAttribute('class',c);
      for(const [a,z] of [['x1',bal?x+q.w:x],['y1',q.fy],['x2',q.x],['y2',q.y]])q.v.setAttribute(a,z);q.k.setAttribute('cx',q.x);q.k.setAttribute('cy',q.y)}}}
// ---------- kattintás, rámutatás
const sug=new THREE.Raycaster();
function mi(ev){const r=vaszon.getBoundingClientRect();sug.setFromCamera(new THREE.Vector2((ev.clientX-r.left)/r.width*2-1,1-(ev.clientY-r.top)/r.height*2),kam);
  const t=sug.intersectObjects(latszik().filter(m=>!m.material.transparent),false);return (t[0]||sug.intersectObjects(latszik(),false)[0])?.object}
let le=null,varo=0;vaszon.addEventListener('pointerdown',e=>{le=[e.clientX,e.clientY];$('cimke').hidden=true});
vaszon.addEventListener('pointerup',e=>{if(e.button||!le||Math.hypot(e.clientX-le[0],e.clientY-le[1])>5){le=null;return}le=null;if(reszek)return;const m=mi(e);valaszt(m?{e:m.userData.e,f:m.userData.f,old:m.userData.old}:null)});
vaszon.addEventListener('pointermove',e=>{if(e.buttons||varo)return;varo=setTimeout(()=>{varo=0;if(le)return;const m=mi(e),c=$('cimke');c.hidden=!m;vaszon.style.cursor=m?'pointer':'';if(m){const u=m.userData;c.textContent=u.e.nev+(u.f&&u.f!==u.e.nev?': '+u.f:'');const r=$('ter').getBoundingClientRect();c.style.left=Math.min(e.clientX-r.left+14,r.width-c.offsetWidth-6)+'px';c.style.top=e.clientY-r.top+16+'px'}},45)});
vaszon.addEventListener('pointerleave',()=>{clearTimeout(varo);varo=0;$('cimke').hidden=true});
// ---------- gyors nézetek és kapcsolók
const alapja=(...g)=>g.flatMap(i=>alatt(G[i])).filter(e=>e.alap!==0).map(e=>e.id);
const GY=[['Csontok és izmok',()=>alapja('csontok','izuletek','izmok')],['Csak csontok',()=>alapja('csontok')],['Csontok és ízületek',()=>alapja('csontok','izuletek')],['Csak izmok',()=>alapja('izmok')],['Csontok és idegek',()=>[...alapja('csontok'),...alatt(G.idegek).map(e=>e.id)]],['Csontok és szervek',()=>[...alapja('csontok'),...alatt(G.szervek).map(e=>e.id)]],['Csak szervek',()=>alatt(G.szervek).map(e=>e.id)]];
GY.forEach(([n,f])=>{const b=h('button',{textContent:n});b.onclick=()=>{reszek=null;ment();be=new Set(f());izolalt=null;kapcs=false;$('reteg').value='1';$('kot').checked=false;rajzol();panel();if(!kijel)repul(latszik())};$('gyors').append(b)});
$('nezet').onclick=e=>{const n=e.target.dataset.n;if(n)repul(fok?.some(m=>m.visible)?fok.filter(m=>m.visible):latszik(),IR[n])};
$('oldal').onclick=e=>{if(e.target.dataset.o===undefined)return;reszek=null;oldal=e.target.dataset.o;[...$('oldal').children].forEach(b=>b.classList.toggle('be',b===e.target));rajzol()};
for(const i of['reteg','kot','szin'])$(i).onchange=()=>{if(reszek){reszek=null;panel()}rajzol()};
$('vissza').onclick=vissza;$('mind').onclick=()=>{ment();be=new Set(alapja('csontok','izuletek','izmok'));izolalt=null;atlatszo=false;oldal='';$('reteg').value='1';$('kot').checked=$('szin').checked=false;[...$('oldal').children].forEach((b,i)=>b.classList.toggle('be',!i));valaszt(null);repul(latszik(),IR.elol)};
$('menu').onclick=()=>document.body.classList.toggle('nyitva');vaszon.addEventListener('pointerdown',()=>document.body.classList.remove('nyitva'));
if(!BE&&'serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
$('info').onclick=()=>$('sugo').showModal();
const sima=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
$('keres').oninput=()=>{const q=sima($('keres').value.trim()),t=$('talalat');t.hidden=!q;$('fa').hidden=!!q;t.replaceChildren();if(!q)return;
  const r=[...Object.values(G).map(x=>[x,1]),...Object.values(E).map(x=>[x,0])].filter(([x])=>sima([x.nev,x.lat,...(x.da||[]).map(d=>d[1]),...(x.tag||[])].join(' ')).includes(q)).sort((a,b)=>sima(b[0].nev).startsWith(q)-sima(a[0].nev).startsWith(q)||!!a[0].nincs-!!b[0].nincs).slice(0,40);
  r.forEach(([x,g])=>{const b=h('button',{className:'talal'},x.nev,h('small',{textContent:[x.lat,ut(x).map(y=>y.nev).at(-1)].filter(Boolean).join(', ')}));b.onclick=()=>{$('keres').value='';$('keres').oninput();valaszt(g?{g:x}:{e:x},true)};t.append(b)});if(!r.length)t.textContent='Nincs találat.'};
addEventListener('keydown',e=>{if(e.target.matches('input[type=search],select')||e.metaKey||e.ctrlKey||e.altKey||$('sugo').open)return;const f={h:rejt,i:csakez,k:()=>kijel&&($('jobb').textContent.includes('Kapcsolódások'))&&kapcsol(),x:atl,r:reszKi,f:kozelit,z:vissza,escape:()=>valaszt(null)}[e.key.toLowerCase()];if(f)f()});
// ---------- indulás
try{meret();let kesz=0;const R4=[...new Set(elem.map(e=>e.r))];await Promise.all(R4.map(async r=>{await betolt(r);$('tolt').textContent=`Modell betöltése… ${++kesz}/${R4.length}`}));
  rajzol();O.target.set(0,.88,0);kam.position.set(0,.9,4.2);const t=location.hash.slice(1);$('tolt').hidden=true;if(E[t])valaszt({e:E[t]},true);else if(G[t])valaszt({g:G[t]},true);else repul(latszik(),IR.elol);
  window.A={reszKi,szomKi,reszre,repul,get reszek(){return reszek},E,G,valaszt,kapcsol,csakez,atl,rejt,vissza,latszik,mi,kam,O,ures:Object.values(E).filter(e=>e.mesh.length!==e.da.length).map(e=>e.id),kesz:true}}
catch(x){$('tolt').textContent='Nem sikerült betölteni a modellt: '+x.message;console.error(x)}
