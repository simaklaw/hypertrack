const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{
let h=fs.readFileSync(process.argv[2]||path.resolve(__dirname,'../index.html'),'utf8');
h=h.replace("runStep();\n});","window.__T={G,bests};runStep();\n});");
fs.writeFileSync('tests/.tmp_l.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});const errs=[];
p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/shader error|TypeError|ReferenceError/.test(m.text()))errs.push(m.text().slice(0,300))});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:path.resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.addInitScript(()=>{try{localStorage.setItem('hl3_loc','"yard"')}catch(e){}});
await p.goto('file://'+path.resolve('tests/.tmp_l.html'));await p.waitForTimeout(5000);
await p.getByText('СТАРТ',{exact:true}).first().click();
const info=await p.evaluate(async()=>{const G=window.__T.G;while(G.mode!=='run')await new Promise(r=>setTimeout(r,100));G.invuln=999;await new Promise(r=>setTimeout(r,2500));return {biome:G.biome,sector:G.sector,best:G.best}});
console.log(JSON.stringify(info),errs.join('|')||'NO ERRORS');
if(errs.length||info.biome!=='yard'||info.sector!==3){console.log('FAIL: start-location');process.exitCode=1;}else console.log('OK: start-location');await b.close();})();
