// Картинки товаров для магазина: models/*.js → models/thumbs.js. Запуск: node art/thumbs.js (после art/models.py)
const {chromium}=require('playwright');const fs=require('fs');const R=require('path').resolve(__dirname,'..')+'/';
const NAMES=['ship_small','ship','ship_pink','ship_white','car','ship_blue','ship_dark','ship_silver','ship_cyan','ship_fighter','ship_purple','ship_red',
  'projector','cockpit_module','turret_small','reactor_core','reactor','turret','booster','engine','cannon','engine_fan','spoiler','fin'];
(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const out={};
/* основной корабль — снимок из самой игры */
{const tmp=R+'.tmp_thumbs.html';fs.writeFileSync(tmp,fs.readFileSync(R+'index.html','utf8').replace('<script src="models/thumbs.js"></script>\n','').replace('runStep();\n});','window.__T={hgThumb,HG};runStep();\n});'));
 const p=await b.newPage({viewport:{width:400,height:800}});await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:R+'node_modules/three/build/three.min.js'}));
 await p.goto('file://'+tmp);await p.waitForFunction(()=>window.__T&&!document.getElementById('btnStart').disabled,null,{timeout:120000});
 out.main=await p.evaluate(()=>{__T.hgThumb('skin',0);return __T.HG.cv['skin:0'].toDataURL('image/webp',.85);});await p.close();fs.unlinkSync(tmp);}
const page=R+'.tmp_thumbs2.html';
fs.writeFileSync(page,'<body><script src="node_modules/three/build/three.min.js"></script>'+NAMES.map(n=>'<script src="models/'+n+'.js"></script>').join('')+'</body>');
const p=await b.newPage();p.on('pageerror',e=>console.log(e.message));await p.goto('file://'+page);
Object.assign(out,await p.evaluate(async names=>{
  const W=256,H=192,rd=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});rd.setSize(W,H);rd.outputEncoding=THREE.sRGBEncoding;
  const buf=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer,res={};
  const tx=(uri,srgb)=>new Promise(ok=>{if(!uri)return ok(null);new THREE.TextureLoader().load(uri,t=>{t.flipY=false;if(srgb)t.encoding=THREE.sRGBEncoding;ok(t);});});
  for(const n of names){const d=MODELS[n],g=new THREE.BufferGeometry();
    g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(buf(d.p)),3));g.setAttribute('normal',new THREE.BufferAttribute(new Int16Array(buf(d.n)),3,true));
    g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(buf(d.u)),2));g.setIndex(new THREE.BufferAttribute(d.i32?new Uint32Array(buf(d.i)):new Uint16Array(buf(d.i)),1));
    const m=new THREE.MeshStandardMaterial({map:await tx(d.map,1),normalMap:await tx(d.nm),emissiveMap:await tx(d.em,1),emissive:0xffffff,roughness:.55,metalness:.15});m.normalScale.set(1,-1);
    const sc=new THREE.Scene();sc.add(new THREE.Mesh(g,m),new THREE.HemisphereLight(0xdfe8ff,0x383050,1.35));
    const l=new THREE.DirectionalLight(0xffffff,1.3);l.position.set(2,3,2);sc.add(l);const l2=new THREE.DirectionalLight(0x40d8ff,.7);l2.position.set(-3,1,-2);sc.add(l2);
    const cam=new THREE.PerspectiveCamera(28,W/H,.01,50),r=Math.hypot(...d.s)/2;
    const dir=/^(ship|car$)/.test(n)?[.75,.75,.65]:[.7,.5,.75];cam.position.set(...dir).normalize().multiplyScalar(r*3.9);cam.lookAt(0,0,0);
    rd.render(sc,cam);res[n]=rd.domElement.toDataURL('image/webp',.85);}
  return res;},NAMES));
fs.unlinkSync(page);
fs.writeFileSync(R+'models/thumbs.js','window.THUMBS='+JSON.stringify(out)+';\n');
console.log('картинок',Object.keys(out).length,Math.round(fs.statSync(R+'models/thumbs.js').size/1024),'КБ');await b.close();})();
