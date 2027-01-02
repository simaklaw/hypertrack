const {chromium}=require('playwright');const fs=require('fs');const S=__dirname+'/';
(async()=>{
let h=fs.readFileSync((process.argv[2]||require('path').resolve(__dirname,'../index.html')),'utf8');
h=h.replace("runStep();\n});","window.__T={G,obstacles,spawnOb,LANES,DIFFS};runStep();\n});");
fs.writeFileSync(S+'.tmp_hit.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:require('path').resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+S+'.tmp_hit.html');await p.waitForTimeout(5000);
await p.getByText('СТАРТ',{exact:true}).first().click();await p.waitForTimeout(8000);
const r=await p.evaluate(async()=>{const T=window.__T,G=T.G;const res=[];const w0=performance.now();while(G.mode!=='run'&&performance.now()-w0<20000)await new Promise(r=>setTimeout(r,200));res.push('mode:'+G.mode);
 for(const type of ['wall','wall','wall','wall','wall','rock','rock','hurdle','hurdle']){
  G.sector=99; /* без смены сектора посреди замера: ворота и переход прерывают удар */
  G.invuln=0;G.shield=false;G.ghost=0;G.hull=5;G.maxHull=5;G.boosting=false;G.boost=60;
  const h0=G.hull;T.spawnOb(type,G.lane,-60);
  const t0=performance.now();while(performance.now()-t0<4500){await new Promise(r=>requestAnimationFrame(r));if(G.mode!=='run')break;G.boost=60;G.boosting=false;}
  res.push({type,lane:G.lane,hullLoss:h0-G.hull,mode:G.mode,speed:+G.effSpeed.toFixed(0)});
  if(G.mode!=='run')break;}
 return res;});
console.log(JSON.stringify(r),errs.join('|'));const hits=r.filter(x=>x.type);const miss=hits.slice(1).filter(x=>x.hullLoss<1).length;if(errs.length||miss>1){console.log('FAIL: удары не засчитываются (бессмертие)');process.exitCode=1;}else console.log('OK: удары засчитываются');await b.close();})();
