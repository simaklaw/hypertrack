const {chromium}=require('playwright');const fs=require('fs');const S=__dirname+'/';
(async()=>{
let h=fs.readFileSync((process.argv[2]||require('path').resolve(__dirname,'../index.html')),'utf8');
h=h.replace("runStep();\n});","window.__T={G,orbs,spawnOrb,LANES};runStep();\n});");
fs.writeFileSync(S+'.tmp_mag.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:require('path').resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+S+'.tmp_mag.html');await p.waitForTimeout(5000);
await p.getByText('СТАРТ',{exact:true}).first().click();
const r=await p.evaluate(async()=>{const T=window.__T,G=T.G;
 const w0=performance.now();while(G.mode!=='run'&&performance.now()-w0<20000)await new Promise(r=>setTimeout(r,100));
 const out={},Z=[];
 for(const mag of [false,true]){let got=0,N=0;
  for(let rep=0;rep<6;rep++){
   G.invuln=999;G.sector=99;G.boosting=true;G.boost=90;G.magnet=mag?30:0; /* sector=99: ворота не останавливают мир посреди замера */
   const before=new Set(T.orbs.filter(o=>o.active));
   for(let i=0;i<5;i++)T.spawnOrb(T.LANES[rep%3],1.2,-30-i*5);
   const mine=T.orbs.filter(o=>o.active&&!before.has(o));N+=mine.length;const lastZ=new Map(mine.map(o=>[o,-99]));const done=new Set();
   const t0=performance.now();while(performance.now()-t0<3000){await new Promise(r=>requestAnimationFrame(r));G.boost=90;G.boosting=true;G.invuln=999;G.magnet=mag?30:0;
     for(const o of mine){if(done.has(o))continue;if(o.active)lastZ.set(o,o.g.position.z);else{done.add(o);got++;Z.push(+lastZ.get(o).toFixed(0));}}}
  }
  out[mag?'magnet':'plain']={got,N,Z:Z.slice(-30).join(',')};Z.length=0;}
 return out;});
console.log(JSON.stringify(r),errs.join('|'));if(errs.length||r.magnet.Z.split(',').filter(z=>+z<5).length<r.magnet.N*.9){console.log('FAIL: магнит не собирает кристаллы');process.exitCode=1;}else console.log('OK: магнит собирает');await b.close();})();
