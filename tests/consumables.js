const {chromium}=require('playwright');const fs=require('fs');const S=__dirname+'/';
(async()=>{
let h=fs.readFileSync((process.argv[2]||require('path').resolve(__dirname,'../index.html')),'utf8');
h=h.replace("runStep();\n});","window.__T={G,MON,setCr:v=>{credits=v;LS.set('hl3_credits',v);updateMenuChips();}};runStep();\n});");
h=h.replace(/src="models\//g,'src="../models/'); /* копия лежит в tests/ */
fs.writeFileSync(S+'.tmp_cons.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});const errs=[];
p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/ERR_TUNNEL/.test(m.text()))errs.push('CON '+m.text())});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:require('path').resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+S+'.tmp_cons.html');await p.waitForFunction(()=>window.__T&&!document.getElementById('btnStart').disabled,null,{timeout:120000});
await p.evaluate(()=>window.__T.setCr(1000));
await p.click('[data-b=shield]');await p.click('[data-b=hull]');await p.click('[data-b=boost]');
const inv0=await p.evaluate(()=>JSON.stringify(window.__T.MON.s.inv));
await p.click('[data-a=magnet]');await p.waitForTimeout(4500);
await p.screenshot({path:S+'.tmp_cons.png'});
const maxH0=await p.evaluate(()=>window.__T.G.maxHull);
await p.getByText('СТАРТ',{exact:true}).first().click();await p.waitForTimeout(3000);
const r=await p.evaluate(()=>{const T=window.__T;return {shield:T.G.shield,hull:T.G.hull,maxHull:T.G.maxHull,boost:T.G.boost,magnet:T.G.magnet,inv:JSON.stringify(T.MON.s.inv)}});
console.log(inv0,JSON.stringify(r));
const ok=r.shield&&r.maxHull>=3&&r.boost>=90&&r.magnet>0&&!errs.length;
console.log(errs.join('|')||'NO ERRORS');if(!ok){console.log('FAIL: расходники');process.exitCode=1;}else console.log('OK: расходники');
await b.close();})();
