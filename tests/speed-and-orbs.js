const {chromium}=require('playwright');const fs=require('fs');const S=__dirname+'/';
(async()=>{
let h=fs.readFileSync((process.argv[2]||require('path').resolve(__dirname,'../index.html')),'utf8');
h=h.replace("runStep();\n});","window.__T={G,HX,orbs,spawnOrb,LANES,RC};runStep();\n});");
fs.writeFileSync(S+'.tmp_spd.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:require('path').resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
await p.goto('file://'+S+'.tmp_spd.html');await p.waitForTimeout(5000);
await p.getByText('СТАРТ',{exact:true}).first().click();
const r=await p.evaluate(async()=>{const T=window.__T,G=T.G;
 const w0=performance.now();while(G.mode!=='run'&&performance.now()-w0<20000)await new Promise(r=>setTimeout(r,100));
 G.invuln=999;
 // speed per sim: sample
 let ts=[],n=0,last=performance.now(),d0=G.dist,t0=last,dts=[];
 while(performance.now()-t0<6000){await new Promise(r=>requestAnimationFrame(r));const now=performance.now();dts.push(now-last);last=now;ts.push(T.HX.ts);G.invuln=999;}
 const out={speed:+G.speed.toFixed(1),eff:+G.effSpeed.toFixed(1),dist:+(G.dist-d0).toFixed(1),realSec:6,avgDtMs:+(dts.reduce((a,b)=>a+b)/dts.length).toFixed(0),minHXts:+Math.min(...ts).toFixed(2),Gts:G.ts,slow:G.slow,magnet:G.magnet,boosting:G.boosting};
 // orb pull test: orb two lanes away
 const L=T.LANES;const lane=G.lane===0?2:0;
 T.spawnOrb(L[lane],1.2,-45);const o=T.orbs.find(o=>o.active&&Math.abs(o.g.position.z+45)<3);
 const track=[];let c=0;while(o&&o.active&&c<400){await new Promise(r=>requestAnimationFrame(r));c++;G.invuln=999;if(c%6==0)track.push([+o.g.position.z.toFixed(0),+o.g.position.x.toFixed(1)]);if(o.g.position.z>3)break;}
 out.orbLaneX=L[lane];out.shipX=+G.x.toFixed(1);out.orbTrack=track.slice(0,40);
 return out;});
console.log(JSON.stringify(r),errs.join('|'));const tr=r.orbTrack||[];const early=tr.length&&Math.abs(tr[0][1]-r.orbLaneX)>.01;if(errs.length||early||r.minHXts<.6||r.eff<24||r.dist<60){console.log('FAIL: скорость/притяжение орбов');process.exitCode=1;}else console.log('OK: скорость и орбы');await b.close();})();
