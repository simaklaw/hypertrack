/* Камера во время гонки: на виражах дорога всегда в кадре, корабль там же, где его хитбокс, без замедлений и толчков;
   заезд на старте заканчивается камерой погони. См. CAMERA.md */
const {chromium}=require('playwright');const fs=require('fs');
const S=__dirname+'/';/* three r128 лежит в ./node_modules (npm i three@0.128.0 playwright) */
(async()=>{
const file=process.argv[2]||require('path').resolve(__dirname,'../index.html');
let h=fs.readFileSync(file,'utf8');
h=h.replace("runStep();\n});","window.__T={G,HL,HX,CINE,TRK,camera,THREE,get ship(){return shipG}};runStep();\n});");
const TMP=S+'.camtest_copy.html';fs.writeFileSync(TMP,h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:require('path').resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+TMP);await p.waitForTimeout(5000);
await p.getByText('СТАРТ',{exact:true}).first().click();
await p.waitForFunction(()=>window.__T.G.mode==='run',null,{timeout:60000});
const res=await p.evaluate(async()=>{
 const T=window.__T,G=T.G,V=new T.THREE.Vector3(),o=[0,0,0];
 const frame=()=>new Promise(r=>requestAnimationFrame(r));
 const inView=(x,y,z)=>{T.HL.roadNB(x,y,z,o);V.set(o[0],o[1],o[2]).project(T.camera);return V.z<1&&Math.abs(V.x)<1.02&&Math.abs(V.y)<1.02;};
 const turns=[];for(let s=200;s<9000&&turns.length<4;s+=20){const t=T.TRK.turnNear(s);if(t&&!turns.some(q=>q.S0===t.S0))turns.push({S0:t.S0,S1:t.S1});}
 const out=[];
 for(const t of turns){
  G.sector=999;G.gatePend=0;G.dist=t.S0-40;G.invuln=999;for(let i=0;i<20;i++){await frame();G.invuln=999;}
  let n=0,noRoad=0,noShip=0,offs=0,minTs=1;const t0=performance.now();
  while(G.dist<t.S1&&performance.now()-t0<20000){
   await frame();n++;G.invuln=999;
   if(![14,28,45].some(L=>inView(G.x,.4,-L)))noRoad++;
   if(!inView(G.x,G.y,0))noShip++;
   offs=Math.max(offs,Math.abs(T.ship.position.x-G.x));minTs=Math.min(minTs,T.HX.ts);
  }
  out.push({S0:t.S0|0,frames:n,noRoad,noShip,offs:+offs.toFixed(3),minTs});
 }
 return out;});
for(const r of res)console.log(JSON.stringify(r));
console.log(errs.join('|')||'NO ERRORS');
const fail=res.length<3||errs.length||res.some(r=>r.frames<5||r.noRoad||r.noShip||r.offs>.01||r.minTs<1);
if(fail){console.log('FAIL: камера или корабль на виражах');process.exitCode=1;}else console.log('OK: дорога и корабль в кадре на всех виражах');
await b.close();})();
