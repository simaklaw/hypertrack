const {chromium}=require('playwright');const fs=require('fs');
const S=__dirname+'/';/* three r128 лежит в ./node_modules (npm i three@0.128.0 playwright) */
(async()=>{
const file=process.argv[2]||require('path').resolve(__dirname,'../index.html');
let h=fs.readFileSync(file,'utf8');
h=h.replace("runStep();\n});","window.__T={RC,G,HL,HX,camera,THREE,TRK};runStep();\n});");
const TMP=S+'.camtest_copy.html';fs.writeFileSync(TMP,h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:require('path').resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+TMP);await p.waitForTimeout(5000);
await p.getByText('СТАРТ',{exact:true}).first().click();await p.waitForTimeout(8000);
const res=await p.evaluate(async()=>{
 const T=window.__T,out={};
 const ids=Object.keys({orbit_whip:1,corkscrew_pass:1,rear_dutch_roll:1,rear_rise:1,crash_zoom:1,door_swipe:1,hero_drift:1,dive_down:1,flip_drop:1,ground_rocket:1,front_push_in:1});
 const V=new T.THREE.Vector3(),o=[0,0,0];
 const vis=()=>{let c=0;const pv=T.G.x+T.HX.shipX;for(const L of [14,28,45]){T.HL.roadNB(pv,.4,-L,o);V.set(o[0],o[1],o[2]).project(T.camera);if(V.z<1&&Math.abs(V.x)<1.05&&V.y>-1.05&&V.y<1.05)c++;}return c;};
 for(const id of ids){
  for(const sd of [1,-1]){
   const role=T.RC.start?null:null;
   T.RC.on=false;T.RC.reset();
   const r=window.__rcRole?0:0;
   const sh=id;const rl=['dive_down','flip_drop','ground_rocket','front_push_in'].includes(id)?'open':'turn';
   T.G.invuln=999;T.G.hull=99;T.G.mode==='run'||0;T.RC.start(rl,{dir:sd},id);
   let n=0,bad=0,badRun=0,maxRun=0,maxAz=0;const t0=performance.now();
   while(T.RC.on&&performance.now()-t0<9000){
     await new Promise(r=>requestAnimationFrame(r));n++;T.G.invuln=999;
     if(vis()===0){bad++;badRun++;maxRun=Math.max(maxRun,badRun);}else badRun=0;
     maxAz=Math.max(maxAz,Math.abs(T.RC.out[0]));
   }
   out[id+(sd>0?'+':'-')]={frames:n,noRoad:bad,maxRun,maxAz:+maxAz.toFixed(0),Ttot:+T.RC.Ttot.toFixed(2)};
  }
 }
 return out;});
for(const k in res)console.log(k.padEnd(18),JSON.stringify(res[k]));
console.log(errs.join('|')||'NO ERRORS');
const fail=Object.entries(res).filter(([k,v])=>v.noRoad>0||(v.frames<20&&!/dive|flip|ground|front/.test(k)));
if(fail.length||errs.length){console.log('FAIL: дорога пропадает из кадра в шотах:',fail.map(f=>f[0]).join(', '));process.exitCode=1;}else console.log('OK: дорога видна во всех шотах');
await b.close();})();
