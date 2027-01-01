const {chromium}=require('playwright');const fs=require('fs');const S=__dirname+'/';
(async()=>{
let h=fs.readFileSync((process.argv[2]||require('path').resolve(__dirname,'../index.html')),'utf8');
h=h.replace("runStep();\n});","window.__T={G,MON,die,get credits(){return credits},obstacles,diffSet:k=>{diffKey=k}};runStep();\n});");
h=h.replace(/src="models\//g,'src="../models/'); /* копия лежит в tests/ */
fs.writeFileSync(S+'.tmp_mon.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});const errs=[];
p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/ERR_TUNNEL/.test(m.text()))errs.push('CON '+m.text())});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:require('path').resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+S+'.tmp_mon.html');await p.waitForTimeout(6000);
await p.click('#mTabs button[data-t=shop]');await p.waitForTimeout(600);
await p.screenshot({path:S+'.tmp_mon.png'});
const c0=await p.evaluate(()=>window.__T.credits);
await p.click('.msDay.next');await p.waitForTimeout(300);
const c1=await p.evaluate(()=>window.__T.credits);
await p.click('[data-buy=e_s]');await p.waitForTimeout(400);
const c2=await p.evaluate(()=>window.__T.credits);
await p.screenshot({path:S+'.tmp_mon.png'});
await p.evaluate(()=>{document.querySelector('#mTabs button[data-t=fly]').click();});
await p.getByText('СТАРТ',{exact:true}).first().click();
const r=await p.evaluate(async()=>{const T=window.__T,G=T.G;const w=ms=>new Promise(r=>setTimeout(r,ms));
 const w0=performance.now();while(G.mode!=='run'&&performance.now()-w0<20000)await w(100);
 G.sector=99;G.dist=500;G.invuln=0;G.shield=false;G.hull=1;T.die();
 {const t=performance.now();while(!document.getElementById('monRev')&&performance.now()-t<25000)await w(200);}const rev=!!document.getElementById('monRev');
 document.getElementById('monRevYes').click();await w(6000);
 const afterMode=G.mode,hull=G.hull;
 G.invuln=0;G.hull=1;T.die();{const t=performance.now();while(!document.getElementById('monRev')&&G.mode!=='over'&&performance.now()-t<25000)await w(200);}
 const rev2=!!document.getElementById('monRev');
 return {rev,afterMode,hull,rev2,mode:G.mode};});
console.log(JSON.stringify({c0,c1,c2,r}));
await p.screenshot({path:S+'.tmp_mon.png'});
await p.evaluate(()=>{const n=document.getElementById('monRevNo');if(n)n.click();});await p.waitForTimeout(1500);
const ov=await p.evaluate(()=>({mode:window.__T.G.mode,x2:!!document.getElementById('monX2'),share:!!document.getElementById('monShare')}));
console.log(JSON.stringify(ov));await p.screenshot({path:S+'.tmp_mon.png'});
const c3=await p.evaluate(()=>window.__T.credits);
await p.click('#monX2');await p.waitForTimeout(4500);
console.log('rank',await p.evaluate(()=>(document.getElementById('rankLine')||{}).textContent),await p.evaluate(()=>window.__T.MON.s.xp));console.log('x2 credits',c3,await p.evaluate(()=>window.__T.credits));
console.log(errs.join('|')||'NO ERRORS');const xpok=await p.evaluate(()=>window.__T.MON.s.xp>0);if(errs.length||!xpok){process.exitCode=1;}else console.log('OK: монетизация');await b.close();})();
