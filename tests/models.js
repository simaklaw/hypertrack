/* 3D-модели: все загружаются из models/*.js, препятствия и босс собраны из них, ошибок в консоли нет */
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const S=path.join(__dirname,'..')+'/';
let h=fs.readFileSync(S+'index.html','utf8').replace("runStep();\n});","window.__T={MDL,obstacles,world};runStep();\n});");
const TMP=S+'.tmp_models.html';fs.writeFileSync(TMP,h);
(async()=>{
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:378,height:800}});const errs=[];
p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&!/ERR_/.test(m.text()))errs.push(m.text().slice(0,200));});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:S+'node_modules/three/build/three.min.js',contentType:'application/javascript'}));
await p.goto('file://'+TMP);
await p.waitForFunction(()=>{const b=document.getElementById('btnStart');return b&&!b.disabled;},null,{timeout:120000});
const r=await p.evaluate(()=>{const T=window.__T,names=Object.keys(window.MODELS||{});
  const uses=n=>{const g=T.MDL.get(n).geo;return T.obstacles.filter(o=>{let f=false;o.g.traverse(m=>{if(m.geometry===g)f=true;});return f;}).length;};
  return {n:names.length,pending:T.MDL.pending,ready:names.every(n=>{const m=T.MDL.get(n).mat;return m.map.image&&m.map.image.width>0;}),
    wall:uses('wall'),rock:uses('asteroid'),hurdle:uses('hurdle'),pylon:uses('pylon'),ring:uses('ring')};});
await b.close();fs.unlinkSync(TMP);
console.log(JSON.stringify(r),errs.join(' | ')||'без ошибок');
if(errs.length||r.n<11||r.pending||!r.ready||!r.wall||!r.rock||!r.hurdle||!r.pylon||!r.ring){console.log('FAIL');process.exit(1);}
console.log('OK');
})();
