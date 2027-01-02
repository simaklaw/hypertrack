/* Трасса с первых секунд, короткий прыжок и быстрый «вниз», таран на форсаже, скорости не складываются, контрольные ворота */
const {chromium}=require('playwright');const fs=require('fs');
const S=__dirname+'/';
(async()=>{
let h=fs.readFileSync(require('path').resolve(__dirname,'../index.html'),'utf8');
h=h.replace("runStep();\n});","window.__T={G,DIFFS,obstacles,orbs,spawnOb,openGate,pickMod,runSim,jump,slide,toggleBoost,LANES};runStep();\n});");
const TMP=S+'.tmp_phys.html';fs.writeFileSync(TMP,h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:require('path').resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.addInitScript(()=>{localStorage.setItem('hl3_mods2','true')});await p.goto('file://'+TMP);await p.waitForTimeout(5000);
await p.getByText('СТАРТ',{exact:true}).first().click();
const start=await p.evaluate(()=>{const T=window.__T;return {mode:T.G.mode,orbs:T.orbs.filter(o=>o.active).length,near:Math.max(...T.orbs.filter(o=>o.active).map(o=>o.g.position.z))};});
await p.waitForFunction(()=>window.__T.G.mode==='run',null,{timeout:60000});
/* всё в одном вызове: кадры игры не вмешиваются, шаг симуляции фиксированный */
const r=await p.evaluate(()=>{
 const T=window.__T,G=T.G,dt=1/60,out={};
 const clear=()=>{T.obstacles.forEach(o=>{o.active=false;o.g.visible=false;});};
 const step=()=>{G.sector=999;G.gatePend=0;G.nextGap=1e9;T.runSim(dt);};
 const settle=()=>{clear();G.boosting=false;G.surge=0;G.invuln=999;for(let i=0;i<120;i++)step();};
 const air=(dist,dive)=>{G.dist=dist;settle();T.jump();let t=0,top=0,down=null;while(!G.grounded&&t<3){step();t+=dt;top=Math.max(top,G.y);if(dive&&down===null&&G.y>2.4){T.slide();down=t;}}return {air:+t.toFixed(2),top:+top.toFixed(2),afterDown:down===null?null:+(t-down).toFixed(2)};};
 out.slow=air(0,false);out.fast=air(6000,false);out.dive=air(6000,true);
 /* скорости: форсаж поверх стрелок не складывается */
 G.dist=6000;settle();const cruise=G.effSpeed;G.surge=9;G.boost=100;T.toggleBoost();for(let i=0;i<60;i++)step();
 out.speed={cruise:+cruise.toFixed(1),both:+G.effSpeed.toFixed(1),max:T.DIFFS.norm.max};
 /* таран */
 clear();G.invuln=0;G.shield=false;G.boost=100;const hull=G.hull=3,n=G.smashed;T.spawnOb('wall',G.lane,-20);
 for(let i=0;i<60;i++)step();out.ram={hull:hull-G.hull,smashed:G.smashed-n};
 /* ворота */
 T.openGate();out.gate={mode:G.mode};G.gateT=1;T.pickMod(0);out.gate.after=G.mode;out.gate.mods=Object.keys(G.mods).length;
 return out;});
console.log(JSON.stringify(start),JSON.stringify(r));console.log(errs.join('|')||'NO ERRORS');
const ok=!errs.length&&start.orbs>0&&start.near>-110&&r.slow.air<=.75&&r.fast.air<r.slow.air&&r.dive.afterDown<=.12&&r.speed.both<=r.speed.cruise+16.5&&r.ram.hull===0&&r.ram.smashed===1&&r.gate.mode==='gate'&&r.gate.after==='run'&&r.gate.mods===1;
if(!ok){console.log('FAIL');process.exitCode=1;}else console.log('OK: старт, прыжок, скорость, таран, ворота');
await b.close();})();
