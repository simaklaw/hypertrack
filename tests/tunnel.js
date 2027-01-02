/* Тоннель между локациями и гибель корабля: вход заранее, смена мира внутри, свободная от препятствий зона, эффект взрыва */
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const S=__dirname+'/';
(async()=>{
let h=fs.readFileSync(process.argv[2]||path.resolve(__dirname,'../index.html'),'utf8');
h=h.replace("runStep();\n});","window.__T={G,TRK,TUN,BOOM,obstacles,biomeOf};runStep();\n});");
h=h.replace(/src="models\//g,'src="../models/').replace("sc.src='models/'","sc.src='../models/'"); /* копия лежит в tests/ */
fs.writeFileSync(S+'.tmp_tunnel.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});const errs=[];
p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/ERR_/.test(m.text()))errs.push('CON '+m.text())});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:path.resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
const ok=[],check=(n,v)=>{ok.push(!!v);console.log((v?'OK  ':'FAIL')+' '+n)};
await p.goto('file://'+S+'.tmp_tunnel.html');await p.waitForFunction(()=>window.__T&&!document.getElementById('btnStart').disabled,null,{timeout:180000});
await p.click('#btnStart',{timeout:30000});await p.waitForFunction(()=>__T.G.mode==='run',null,{timeout:90000});
check('космос — основная локация',await p.evaluate(()=>{let n=0;for(let k=1;k<=20;k++)if(__T.biomeOf(k)==='lane')n++;return n>=12&&__T.G.biome==='lane';}));
const spec=await p.evaluate(()=>{const s=__T.TUN.spec(3);return {A:s.A,B:s.B,to:s.to,next:__T.TRK.secStart(3)}});
check('тоннель стоит перед границей сектора',spec.to!=='lane'&&spec.B<spec.next&&spec.B-spec.A>=200);
/* едем с 330 м до тоннеля и до выхода, физика настоящая; корабль неуязвим только для теста */
await p.evaluate(A=>{const G=__T.G;G.sector=2;G.dist=A-330;for(const o of __T.obstacles){o.active=false;o.g.visible=false;}},spec.A);
let seenFar=false,switched=null,blocked=0,inside=false;
for(let i=0;i<2000;i++){
  const st=await p.evaluate(async([A,B])=>{const G=__T.G;await new Promise(r=>requestAnimationFrame(r));G.invuln=1;G.hull=G.maxHull=99;G.speed=Math.max(G.speed,60);
    const s=G.dist-G.bossSkip;
    return {s,b:G.biome,vis:!!(__T.TUN.g&&__T.TUN.g.visible),bad:__T.obstacles.filter(o=>o.active&&s-o.g.position.z>A&&s-o.g.position.z<B).length}},[spec.A,spec.B]);
  if(st.vis&&st.s<spec.A-150)seenFar=true;
  if(st.s>spec.A&&st.s<spec.B){inside=true;blocked+=st.bad;}
  if(switched===null&&st.b===spec.to)switched=st.s;
  if(st.s>spec.next+20)break;
}
check('вход виден издалека',seenFar);
check('проехали сквозь тоннель',inside);
check('мир сменился внутри тоннеля: '+Math.round(switched-spec.A)+' м от входа',switched!==null&&switched>spec.A+20&&switched<spec.B-100);
check('в тоннеле нет препятствий',inside&&blocked===0);
/* гибель */
await p.evaluate(()=>{const G=__T.G;G.invuln=0;G.shield=false;G.hull=1;});
await p.waitForFunction(()=>__T.G.mode==='run');
await p.evaluate(async()=>{const G=__T.G,o=__T.obstacles;for(let i=0;i<600&&G.mode==='run';i++){G.invuln=0;G.shield=false;G.hull=1;
  const w=o.find(q=>q.active&&q.g.position.z<0);if(w){w.g.position.set(G.x,w.g.position.y,0);}await new Promise(r=>requestAnimationFrame(r));}});
check('взрыв и баннер',await p.evaluate(()=>__T.BOOM.active&&document.getElementById('crit').classList.contains('on')&&document.getElementById('speed').textContent==='0'));
await p.waitForFunction(()=>__T.G.mode==='over'||document.getElementById('monRevNo'),null,{timeout:120000});
if(await p.$('#monRevNo'))await p.click('#monRevNo');
await p.waitForFunction(()=>__T.G.mode==='over',null,{timeout:30000});
await p.click('#btnAgain',{timeout:30000});await p.waitForFunction(()=>__T.G.mode!=='over',null,{timeout:30000});
check('после рестарта эффект убран',await p.evaluate(()=>!__T.BOOM.active&&!document.getElementById('crit').classList.contains('on')));
check('без ошибок в консоли',!errs.length);if(errs.length)console.log(errs.slice(0,5).join('\n'));
await b.close();fs.unlinkSync(S+'.tmp_tunnel.html');process.exit(ok.every(Boolean)?0:1);})();
