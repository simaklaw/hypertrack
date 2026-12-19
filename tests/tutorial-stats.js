const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{
let h=fs.readFileSync(process.argv[2]||path.resolve(__dirname,'../index.html'),'utf8');
h=h.replace("runStep();\n});","window.__T={G};runStep();\n});");fs.writeFileSync('tests/.tmp_t.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});const errs=[];
p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/shader error|TypeError|ReferenceError/.test(m.text()))errs.push(m.text().slice(0,300))});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:path.resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+path.resolve('tests/.tmp_t.html'));await p.waitForTimeout(5000);
await p.click('button[data-t="ach"]');const st=await p.evaluate(()=>document.getElementById('statBox').innerText);
await p.click('button[data-t="fly"]');await p.getByText('СТАРТ',{exact:true}).first().click();
const t=await p.evaluate(async()=>{const G=window.__T.G;while(G.mode!=='run')await new Promise(r=>setTimeout(r,100));G.invuln=999;const o=[];
  for(const d of [30,120]){G.dist=d;await new Promise(r=>setTimeout(r,400));o.push(document.getElementById('toast').textContent);}return o;});
console.log(JSON.stringify({st:st.slice(0,40),t}),errs.join('|')||'NO ERRORS');
const ok=!errs.length&&/Забегов/.test(st)&&/СМЕНА ПОЛОСЫ/.test(t[0])&&/ПРЫЖОК/.test(t[1]);
console.log(ok?'OK: tutorial-stats':'FAIL: tutorial-stats');if(!ok)process.exitCode=1;await b.close();})();
