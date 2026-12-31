const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{
let h=fs.readFileSync(process.argv[2]||path.resolve(__dirname,'../index.html'),'utf8');
h=h.replace("runStep();\n});","window.__T={G,startBoss,spawnBurst};runStep();\n});");
fs.writeFileSync('tests/.tmp_b.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});const errs=[];
p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/shader error|TypeError|ReferenceError/.test(m.text()))errs.push(m.text().slice(0,300))});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:path.resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+path.resolve('tests/.tmp_b.html'));await p.waitForTimeout(5000);
await p.getByText('СТАРТ',{exact:true}).first().click();
const info=await p.evaluate(async()=>{const T=window.__T,G=T.G;while(G.mode!=='run')await new Promise(r=>setTimeout(r,100));
  G.invuln=0;T.startBoss(5);const seen={};let t0=performance.now();
  while(performance.now()-t0<60000&&G.boss&&G.boss.phase!=='dying'){G.invuln=999;G.boss.gap=Math.min(G.boss.gap,.2);
    if(G.boss.hp>G.boss.hpMax/2+0&&G.boss.t>6)G.boss.hp=Math.floor(G.boss.hpMax/2)+1; /* ускоряем до ярости */
    for(const a of G.boss.active)seen[a.k]=1;
    if(Object.keys(seen).length<3&&G.boss.phase==='fight')G.boss.hp=Math.max(1,Math.floor(G.boss.hpMax/2)); /* дредноут не погибает, пока не увидим три вида атак */await new Promise(r=>setTimeout(r,60));}
  return {seen:Object.keys(seen),enr:G.boss?G.boss.enr:'done',hp:G.boss?G.boss.hp:0,mode:G.mode};});
console.log(JSON.stringify(info),errs.join('|')||'NO ERRORS');
if(errs.length||info.seen.length<3){console.log('FAIL: boss');process.exitCode=1;}else console.log('OK: boss');await b.close();})();
