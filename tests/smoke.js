const {chromium}=require('playwright');
const S=__dirname+'/';
(async()=>{
const file=process.argv[2]||require('path').resolve(__dirname,'../index.html'),tag=process.argv[3]||'x';
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});
const errs=[];
p.on('pageerror',e=>errs.push('PAGEERR '+e.message));
p.on('console',m=>{if(m.type()==='error'&&!/ERR_TUNNEL/.test(m.text()))errs.push('CONSOLE '+m.text())});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:require('path').resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+file);
await p.waitForTimeout(6000);
const compat=await p.evaluate(()=>document.compatMode);
await p.getByText('СТАРТ',{exact:true}).first().click().catch(e=>errs.push('noclick '+e.message));
await p.waitForTimeout(9000);
await p.screenshot({path:S+'.tmp_sm.png'});
const info=await p.evaluate(()=>({compat:document.compatMode,chip:!!document.getElementById('ht-chip')}));
console.log(tag,JSON.stringify(info),errs.slice(0,8).join(' | ')||'NO ERRORS');
if(errs.length)process.exitCode=1;else console.log('OK: smoke');await b.close();})();
