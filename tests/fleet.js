/* Флот и модули: обмен кристаллов на золото, покупки, ролики, донат выключен, основной корабль, сохранение */
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const S=__dirname+'/';
(async()=>{
let h=fs.readFileSync(process.argv[2]||path.resolve(__dirname,'../index.html'),'utf8');
h=h.replace("runStep();\n});","window.__T={G,FLEET,MON,MDL,setCr:v=>{credits=v;LS.set('hl3_credits',v)},get credits(){return credits}};runStep();\n});");
h=h.replace(/src="models\//g,'src="../models/'); /* копия лежит в tests/ */
h=h.replace("sc.src='models/'","sc.src='../models/'");
fs.writeFileSync(S+'.tmp_fleet.html',h);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});const errs=[];
p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/ERR_TUNNEL/.test(m.text()))errs.push('CON '+m.text())});
await p.route(/three(\.min)?\.js|three@|r128/,r=>r.fulfill({path:path.resolve('node_modules/three/build/three.min.js'),contentType:'application/javascript'}));
const ready=()=>p.waitForFunction(()=>window.__T&&!document.getElementById('btnStart').disabled,null,{timeout:180000});
const ok=[],check=(n,v)=>{ok.push(v);console.log((v?'OK  ':'FAIL')+' '+n)};
const ev=f=>p.evaluate(f);
await p.goto('file://'+S+'.tmp_fleet.html');await ready();
await ev(()=>__T.setCr(100000));
await p.click('#mTabs button[data-t=shop]');await p.waitForTimeout(800);
check('12 кораблей + основной',await ev(()=>document.querySelectorAll('#fleetShop .fCard').length===13));
check('кнопки доната выключены',await ev(()=>[...document.querySelectorAll('#fleetShop .don')].every(b=>b.disabled)));
check('без золота не купить',await ev(()=>!__T.FLEET.buy('ship_small')&&!__T.FLEET.S.own.ship_small));
check('чужое не надеть',await ev(()=>!__T.FLEET.equip('ship_red')));
for(let i=0;i<3;i++)await p.click('#fleetShop [data-x="10"]');
check('обмен 500 ⚡ = 1 🪙',await ev(()=>__T.FLEET.S.gold===30&&__T.credits===85000));
await p.click('#fleetShop [data-b=ship_small]');await p.waitForFunction(()=>__T.MDL.pending===0&&__T.FLEET.S.ship==='ship_small',null,{timeout:60000});
check('корабль куплен и выбран',await ev(()=>__T.FLEET.S.gold===10&&!!__T.FLEET.S.own.ship_small));
await p.click('#fleetShop [data-v=mods]');await p.waitForTimeout(300);
check('12 модулей',await ev(()=>document.querySelectorAll('#fleetShop .fCard').length===12));
check('без роликов за кристаллы не купить',await ev(()=>!__T.FLEET.buy('spoiler')));
for(let i=0;i<3;i++){await p.click('#fleetShop [data-a=spoiler]');await p.waitForFunction(n=>__T.FLEET.S.ads.spoiler===n,i+1,{timeout:30000});await p.waitForTimeout(500);}
await p.click('#fleetShop [data-b=spoiler]');
check('после 3 роликов — за 1500 ⚡',await ev(()=>__T.FLEET.S.mods.tail==='spoiler'&&__T.credits===83500));
check('модуль даёт бонус',await ev(()=>__T.MON.pmod('wings')>=.15));
await p.click('#fleetShop [data-b=fin]');
check('в слоте один модуль',await ev(()=>__T.FLEET.S.mods.tail==='fin'&&__T.FLEET.S.gold===2));
await p.click('#fleetShop [data-e=fin]');
check('модуль снимается',await ev(()=>!__T.FLEET.S.mods.tail));
await p.click('#fleetShop [data-e=spoiler]');
await p.reload();await ready();await p.waitForFunction(()=>__T.MDL.pending===0,null,{timeout:60000});
check('покупки сохраняются',await ev(()=>__T.FLEET.S.ship==='ship_small'&&__T.FLEET.S.mods.tail==='spoiler'&&__T.FLEET.S.gold===2&&!!__T.FLEET.S.own.fin));
await p.click('#mTabs button[data-t=shop]');await p.waitForTimeout(500);
await p.click('#fleetShop [data-e=main]');
check('можно вернуть основной корабль',await ev(()=>__T.FLEET.S.ship===null));
await p.click('#mTabs button[data-t=fly]');await p.waitForTimeout(500);
await p.click('#btnStart');await p.waitForFunction(()=>__T.G.mode==='run',null,{timeout:90000});await p.waitForTimeout(1500);
check('нет ошибок',!errs.length);if(errs.length)console.log(errs.slice(0,6).join('\n'));
await b.close();const bad=ok.filter(v=>!v).length;console.log(bad?'ПРОВАЛЕНО: '+bad:'ВСЁ ПРОШЛО');process.exit(bad?1:0);
})().catch(e=>{console.log(e.message);process.exit(1)});
