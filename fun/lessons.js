// ===== Greg & Sam Explain (Greg, 2026-12-29): the acted-out lesson of the day, once an hour from 7 AM until dark. Test: ?scene=lesson&mw=day =====
// lessons/feed.js sets window.ONS_LESSONS = newest first [{date,title,at,sec,clip,...}] (made by lessons/publish.py), read again every 10 minutes: a new lesson never needs a page build.
// The clip is silent on purpose: the stream's sound comes from the server, and every word of a lesson is on screen.
const lsL=(t=Date.now())=>(window.ONS_LESSONS||[]).filter(x=>x.clip&&(qs.get('scene')==='lesson'||x.at<=t));let lsBad=0,lsCur=null,lsN=store.get('ons_lsn')||0;
// newest, an older one, newest, the next older one...
const lsPick=()=>{const L=lsL();return !L.length?null:lsN%2&&L.length>1?L[1+(lsN>>1)%(L.length-1)]:L[0]},lsLen=()=>((lsPick()||{}).sec||80)*1000/F+2500;
const lsOK=()=>lsL().length>0&&Date.now()-lsBad>30*6e4,lsDue=(t=Date.now())=>MODE==='stream'&&lsOK()&&ewOn()&&funET().h>=7&&curScene!=='lesson'&&t-(store.get('ons_ls')||0)>58*6e4&&(curScene||'')!=='';
function lsStart(){funStop();const x=lsPick(),v=$('lsV');if(!x)return;lsCur=x;lsN++;store.set('ons_lsn',lsN);$('lsT').textContent=x.title;$('lsS').textContent=(x===lsL()[0]?"Today's lesson":'From our lesson shelf')+' · watch with sound: live.ournightsky.us/lessons';
  v.onerror=()=>{lsBad=Date.now();if(curScene==='lesson'){clearTimeout(sceneT);scene()}};v.src='lessons/video/'+x.clip;v.currentTime=0;v.playbackRate=1;v.play().catch(()=>{});
  const w=setInterval(()=>{if(curScene!=='lesson'){v.pause();v.removeAttribute('src');v.load();clearInterval(w)}},1000)}
SUB.lesson='Greg & Sam Explain: one idea, acted out';
Object.assign(FUN_START,{lesson:lsStart});Object.assign(fun2Can,{lesson:lsOK});
if(MODE!=='short'){const ld=()=>{const s=document.createElement('script');s.src='lessons/feed.js?t='+Date.now();s.onload=s.onerror=()=>s.remove();document.head.appendChild(s)};ld();setInterval(ld,10*6e4);}
