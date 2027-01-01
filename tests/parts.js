const {chromium}=require('playwright');const fs=require('fs');const S=__dirname+'/';
(async()=>{
let h=fs.readFileSync((process.argv[2]||require('path').resolve(__dirname,'../index.html')),'utf8');
h=h.replace("runStep();\n});","window.__T={G,MON,get hullMat(){return hullMat},get accentMat(){return accentMat},get credits(){return credits},setCr:v=>{credits=v;LS.set('hl3_credits',v);updateMenuChips();}};runStep();\n});");
h=h.replace(/src="models\//g,'src="../models/'); /* копия лежит в tests/ */
fs.writeFileSync(S+'.tmp_parts.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});const errs=[];
p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/ERR_TUNNEL/.test(m.text()))errs.push('CON '+m.text())});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:require('path').resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+S+'.tmp_parts.html');await p.waitForTimeout(6000);
await p.evaluate(()=>{window.__T.setCr(9000);window.__T.MON.s.xp=100000;});
await p.click('#mTabs button[data-t=parts]');await p.waitForTimeout(500);
await p.click('[data-pb="engine:2"]');await p.click('[data-pb="plating:1"]');await p.click('#pbBuy');await p.waitForTimeout(400);
await p.click('#mTabs button[data-t=shop]');await p.waitForTimeout(500);
await p.click('[data-tk=liv][data-ti="1"]');await p.click('[data-tk=glw][data-ti="3"]');await p.waitForTimeout(1500);await p.screenshot({path:S+'.tmp_parts.png',fullPage:false});
const r=await p.evaluate(()=>{const M=window.__T.MON;return {hull:M&&window.__T.hullMat.color.getHex(),acc:window.__T.accentMat.color.getHex(),eng:M.pmod('engine'),pl:M.pmod('plating'),parts:Object.keys(M.s.parts).length,cr:window.__T.credits}});
console.log(JSON.stringify(r),errs.join('|')||'NO ERRORS');
const ok=r.hull===0x7a1d12&&r.acc===0xff2d95&&r.eng===.25&&r.pl===.10&&r.parts>=2&&!errs.length;
if(!ok){console.log('FAIL: детали');process.exitCode=1;}else console.log('OK: детали');await b.close();})();
