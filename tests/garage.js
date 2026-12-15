const {chromium}=require('playwright');const path=require('path');
(async()=>{
const file=process.argv[2]||path.resolve(__dirname,'../index.html'),out=process.argv[3]||__dirname+'/.tmp_garage';
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780},deviceScaleFactor:2,hasTouch:true});
const errs=[];
p.on('pageerror',e=>errs.push('PAGEERR '+e.message));
p.on('console',m=>{if(m.type()==='error'&&(!/ERR_TUNNEL|403|Failed to load resource/.test(m.text())||/shader error/.test(m.text())))errs.push('CONSOLE '+m.text())});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:path.resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+file);await p.waitForTimeout(6000);
for(const t of ['hangar','parts']){
  await p.evaluate(t=>{const e=document.querySelector('[data-t="'+t+'"]');e&&e.click();},t);
  await p.waitForTimeout(5000);
  await p.screenshot({path:out+'_'+t+'.png'});
}
await p.evaluate(()=>{const e=document.querySelector('[data-t="hangar"]');e&&e.click();});await p.waitForTimeout(1500);await p.mouse.move(195,150);for(let i=0;i<14;i++){await p.mouse.wheel(0,-300);await p.waitForTimeout(120);}await p.waitForTimeout(2500);await p.screenshot({path:out+'_zoom.png'});
const hid=await p.evaluate(()=>({tag:(document.getElementById('hgTag')||{style:{}}).style.display}));
await p.evaluate(()=>{const e=document.querySelector('[data-t="fly"]')||document.querySelector('[data-t]');e&&e.click();});
await p.waitForTimeout(3000);
console.log(JSON.stringify(hid),errs.slice(0,6).join(' | ')||'NO ERRORS');
if(errs.length)process.exitCode=1;else console.log('OK: garage');await b.close();})();
