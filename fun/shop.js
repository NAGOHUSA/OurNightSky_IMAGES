// ===== Greg & Sam's shop (Greg, 2026-12-30: "showcased in the live stream, maybe once an hour"). Test: ?scene=shop&mw=day, card: ?shopcard=1 =====
// shop/shop.js sets window.ONS_SHOP = newest first [{id,t,k:'shirt|hat|sticker|art',p,pmax}], pictures shop/<id>.jpg; made by ONSLIVE scripts/update_shop.py --stream. Read again every hour: a new product never needs a page build.
const SH_LEN=48e3,SH_SETS=[['shirt','Shirts from Greg & Sam','Soft cotton tees, straight from the stream.'],['hat','Stitched, not printed','For sunny days and cold, clear nights.'],['sticker','Did you spot Sam?','For your laptop, notebook or toolbox.']];
const shL=k=>(window.ONS_SHOP||[]).filter(x=>x.k===k),shOK=()=>SH_SETS.every(s=>shL(s[0]).length>2),shRest=(t=Date.now())=>t-(store.get('ons_shop')||0)>58*6e4;
// in the normal rotation: this screen. While the sky camera or the telescope has the screen after dark: only a small card, so the real sky is never interrupted.
const shDue=(t=Date.now())=>MODE==='stream'&&shOK()&&shRest(t)&&!!curScene&&!['shop','lesson'].includes(curScene)&&!ewCalm();
let shN=store.get('ons_shn')||0,shAt=0;
function shStart(){funStop();$('shQ').innerHTML=QR.shop;const n=shN++;store.set('ons_shn',shN);
  // three products of a kind, starting one further on each visit, so all of them take turns
  const page=i=>{const [k,h,p]=SH_SETS[i],L=shL(k),G=$('shG');shAt=i;$('shH').textContent=h;$('shP').textContent=p;
    G.innerHTML=[0,1,2].map(j=>L[(n*3+j)%L.length]).map(x=>`<div><img src="shop/${x.id}.jpg" alt=""><b>${esc(x.t.replace(/, (Psalm|Hebrews).*$/,''))}</b><i>${x.pmax>x.p?'From ':''}$${x.p.toFixed(2)}</i></div>`).join('');G.classList.remove('off')};
  page(0);[1,2].forEach(i=>{const at=SH_LEN/F/3*i;funAt(at-700/F,()=>$('shG').classList.add('off'));funAt(at,()=>page(i))})}
SUB.shop="Greg & Sam's shop: shirts, hats and stickers";NX.shop="something from Greg & Sam's shop 👕";
Object.assign(FUN_START,{shop:shStart});Object.assign(fun2Can,{shop:shOK});
if(MODE==='stream'){const ld=()=>{const s=document.createElement('script');s.src='shop/shop.js?t='+Date.now();s.onload=s.onerror=()=>s.remove();document.head.appendChild(s)};ld();setInterval(ld,36e5);
  setInterval(()=>{const test=qs.has('shopcard')&&!shAt;if(!test&&!(['metcam','scope'].includes(curScene)&&shOK()&&shRest()&&!ewCalm())||chatQ.length>3)return;shAt=1;store.set('ons_shop',Date.now());
    chatQ.push({k:'msg',qr:'shop',kick:"👕 Greg & Sam's shop",title:'Wear the night sky',sub:'Scan for shirts, hats and stickers.'})},2e4)}
