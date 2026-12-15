const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{
let h=fs.readFileSync(process.argv[2]||path.resolve(__dirname,'../index.html'),'utf8');
h=h.replace("runStep();\n});","window.__T={G,applyBiome,setTheme,themeFor,world};runStep();\n});");
fs.writeFileSync('tests/.tmp_y.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});const errs=[];
p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/shader error|TypeError|ReferenceError/.test(m.text()))errs.push(m.text().slice(0,300))});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:path.resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+path.resolve('tests/.tmp_y.html'));await p.waitForTimeout(5000);
await p.getByText('СТАРТ',{exact:true}).first().click();
await p.evaluate(async()=>{const T=window.__T,G=T.G;while(G.mode!=='run')await new Promise(r=>setTimeout(r,100));G.invuln=999;T.applyBiome('yard');T.setTheme(8,true);});
for(let i=0;i<2;i++){await p.waitForTimeout(3000);await p.evaluate(()=>{window.__T.G.invuln=999;});await p.screenshot({path:'tests/.tmp_y'+i+'.png'});}
const info=await p.evaluate(()=>({mode:window.__T.G.mode,hull:window.__T.G.hull,vis:window.__T.world.sideYard.filter(x=>x.visible).length,biome:window.__T.G.biome}));
console.log(JSON.stringify(info),errs.join('|')||'NO ERRORS');if(errs.length||info.vis<5||info.biome!=='yard'){console.log('FAIL: yard');process.exitCode=1;}else console.log('OK: yard');await b.close();})();
