// ===== Automatic growth cards (2026-12-31). Static scenes, rare fetches, no canvas loops. Tests: ?scene=watch|sdo|ask|bingo|skies
// Event list: verified dates only. Times stored as UTC ms. Southern note is for mid-southern viewers.
const GW_EV=[
 {id:'quad',k:'meteor',at:Date.UTC(2027,0,4,3,25),day:'2027-01-03',t:'Quadrantid meteor shower',s:'Peak about 10:25 PM Eastern on Jan 3. IMO: 03:25 UT Jan 4, give or take about 2.5 hours. Thin Moon. Best in the Northern Hemisphere; poorly seen from the south.',src:'IMO 2027 calendar'},
 {id:'party',k:'party',at:Date.UTC(2027,0,4,3,25),day:'2027-01-03',t:'Discord watch party',s:'Sun Jan 3, about 10:25 PM Eastern, Watch Party Stage. Family-friendly, ages 13+. discord.gg/MkpgCucFbf',src:'Our Night Sky Discord'},
 {id:'venus',k:'elong',at:Date.UTC(2027,0,3,17,54),day:'2027-01-03',t:'Venus at greatest morning stretch',s:'Venus stands farthest west of the Sun, about 47 degrees. Look east before sunrise. A morning planet from both hemispheres.',src:'NAOJ / IAA RAS 2027'},
 {id:'fm1',k:'moon',at:Date.UTC(2027,0,22,12,17),day:'2027-01-22',t:'Full Moon',s:'Full at 7:17 AM Eastern. It rises around sunset that evening. A full Moon looks full from the south too, high in the northern sky there.',src:'USNO'},
 {id:'mj1',k:'conj',at:Date.UTC(2027,0,24,0,24),day:'2027-01-23',t:'Moon meets Jupiter',s:'About 7:24 PM Eastern on Jan 23. Jupiter sits about 1 degree from the Moon. Southern viewers see the pair too, with north and south flipped.',src:'IAA RAS 2027 almanac'},
 {id:'ecl',k:'eclipse',at:Date.UTC(2027,1,6,16,0),day:'2027-02-06',t:'Annular solar eclipse',s:'Greatest eclipse about 11:00 AM Eastern. Not visible from the US. The ring path crosses Chile, Argentina, Uruguay, Brazil and West Africa. Never look at the Sun without a proper solar filter.',src:'NASA GSFC'},
 {id:'jup',k:'opp',at:Date.UTC(2027,1,11,0,29),day:'2027-02-10',t:'Jupiter at opposition',s:'About 7:29 PM Eastern on Feb 10. Up all night in Leo, magnitude about -2.6. From the south it still shines all night, lower in the northern sky.',src:'NAOJ / JPL'},
 {id:'mars',k:'opp',at:Date.UTC(2027,1,19,15,51),day:'2027-02-19',t:'Mars at opposition',s:'About 10:51 AM Eastern (NAOJ). Look that night: Mars rises at sunset. A small opposition, about 13.8 arcseconds. Southern nights work well too.',src:'NAOJ'},
 {id:'fm2',k:'moon',at:Date.UTC(2027,1,20,23,23),day:'2027-02-20',t:'Full Moon and a penumbral eclipse',s:'Full Moon 6:23 PM Eastern. NASA: penumbral eclipse greatest at 6:13 PM Eastern. The shading is gentle. From the US the Moon is up; from the south it is up too.',src:'USNO / NASA GSFC'},
 {id:'mj2',k:'conj',at:Date.UTC(2027,1,20,5,42),day:'2027-02-20',t:'Moon meets Jupiter again',s:'About 12:42 AM Eastern on Feb 20. Jupiter about 1 degree from the full Moon. Some places see the Moon cover Jupiter. Check a local sky app.',src:'IAA RAS 2027 almanac'}];
const gwNow=()=>typeof funNow==='function'?funNow():Date.now();
const gwET=(ms=gwNow())=>{const e=new Date(new Date(ms).toLocaleString('en-US',{timeZone:'America/New_York'}));return {y:e.getFullYear(),mo:e.getMonth()+1,d:e.getDate(),h:e.getHours()+e.getMinutes()/60,wd:e.getDay(),day:`${e.getFullYear()}-${String(e.getMonth()+1).padStart(2,'0')}-${String(e.getDate()).padStart(2,'0')}`}};
const gwDay=ms=>gwET(ms).day;
const gwWhen=ms=>new Date(ms).toLocaleString('en-US',{timeZone:'America/New_York',weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})+' ET';
const gwLeft=ms=>{const s=ms-gwNow();if(s<=0)return 'Happening now';const d=Math.floor(s/864e5),h=Math.floor(s%864e5/36e5);return d?`In ${d} day${d>1?'s':''}`:h?`In ${h} hour${h>1?'s':''}`:`In ${Math.max(1,Math.round(s/6e4))} min`};
function gwList(){const t=gwNow(),end=t+56*864e5,L=GW_EV.filter(x=>x.at>t-18*36e5&&x.at<end).map(x=>({...x}));
  try{if(typeof issPass==='object'&&issPass&&issPass.start){const a=+issPass.start;if(a>t-36e5&&a<t+36*36e5)L.push({id:'iss',k:'iss',at:a,day:gwDay(a),t:'Space station pass',s:`A bright pass for the city on the sky map: ${typeof passText==='function'?passText():'look for a steady moving light'}. From the south, check your own city.`,src:'Orbit data already on this page'})}}catch(e){}
  return L.sort((a,b)=>a.at-b.at)}
const gwNext=()=>gwList()[0]||null;
const gwSoon=()=>{const x=gwNext();if(!x)return false;const d=(x.at-gwNow())/864e5;return d<=7||gwDay(x.at)===gwET().day};
function waStart(){const L=gwList(),x=L[0];if(!x){$('waH').textContent='Quiet skies for a bit';$('waP').textContent='No big watch-along in the next eight weeks. Meteor Watch still runs on clear nights.';$('waN').textContent='';$('waL').innerHTML='';return}
  const today=gwDay(x.at)===gwET().day||x.at-gwNow()<0&&x.at>gwNow()-12*36e5;
  $('waK').textContent=today?'Tonight':'Watch along';
  $('waH').textContent=today?`Tonight: ${x.t}`:x.t;
  $('waP').textContent=x.s;
  $('waN').textContent=today?'Look up with us tonight':gwLeft(x.at)+' · '+gwWhen(x.at);
  $('waS').textContent=x.src;
  $('waL').innerHTML=L.slice(0,4).map(e=>`<div class="ei"><div>${esc(gwDay(e.at)===gwET().day?'Tonight':new Date(e.at).toLocaleDateString('en-US',{timeZone:'America/New_York',month:'short',day:'numeric'}))}</div><div><b>${esc(e.t)}</b><small>${esc(e.s.split('.')[0])}</small></div></div>`).join('')}

// Sun Today: NASA SDO, public domain. Fetch at most every 20 minutes. Caption uses SWPC numbers the page already reads.
const SD_U='https://sdo.gsfc.nasa.gov/assets/img/latest/latest_1024_HMIIF.jpg';
let sdAt=0,sdOk=0;
function sdPaint(){if(!$('suI'))return;if(sdOk)$('suI').src=SD_U+'?t='+Math.floor(sdOk/12e5);$('suP').textContent=sdCap();$('suH').textContent='Our star, in pictures NASA shares freely';$('suN').textContent=sdOk?'Latest picture from NASA/SDO':'Picture loading from NASA/SDO';$('suC').textContent='NASA/SDO · HMI continuum'}
function sdLoad(){if(Date.now()-sdAt<20*6e4&&sdOk){sdPaint();return}sdAt=Date.now();const im=new Image();im.onload=()=>{sdOk=Date.now();sdPaint()};im.onerror=()=>{};im.src=SD_U+'?t='+Math.floor(Date.now()/12e5)}
if(MODE==='stream'){setTimeout(sdLoad,qs.get('scene')==='sdo'?200:45e3);setInterval(sdLoad,20*6e4)}
const sdoOK=()=>typeof mwDark==='function'&&!mwDark()&&(qs.get('scene')==='sdo'||sdOk||Date.now()-sdAt<25*6e4);
function sdCap(){const xr=typeof sw==='object'&&sw&&sw.xr?sw.xr:'',kp=typeof sw==='object'&&sw&&sw.kp;
  let p='This is the Sun in visible light from NASA\'s Solar Dynamics Observatory. Dark spots are sunspots: cooler patches where magnetism is extra strong.';
  if(xr){const c=xr[0];p+=c==='X'||c==='M'?` Space weather right now: a ${xr} flare class on NOAA's X-ray scale.`:c==='C'?` Right now NOAA reads ${xr}: a small flare, common on busy days.`:` Right now NOAA reads ${xr}: quiet to modest X-rays.`}
  if(kp!=null&&!isNaN(kp))p+=` Earth's magnetic meter is Kp ${(+kp).toFixed(1)}.`;
  return p}
function sdStart(){sdLoad();sdPaint();setTimeout(sdPaint,4000)}

// Classroom question, school days 9 AM to 3 PM Eastern. Teachers only. Ties to Greg & Sam Explain.
let lsAsk=null,lsAskAt=0;
async function lsAskLoad(){if(Date.now()-lsAskAt<10*6e4&&lsAsk)return;lsAskAt=Date.now();
  try{const r=await fetch('lessons/feed.json?t='+Math.floor(Date.now()/6e5));const j=await r.json();lsAsk=j}catch(e){}}
if(MODE!=='short'){setTimeout(lsAskLoad,qs.get('scene')==='ask'?100:8e3);setInterval(lsAskLoad,10*6e4)}
const askOK=()=>{if(qs.get('scene')==='ask'||qs.has('ask'))return true;const e=gwET();return e.wd>=1&&e.wd<=5&&e.h>=9&&e.h<15};
function askPick(){const day=gwET().day,L=(lsAsk&&lsAsk.lessons)||[],x=L.find(z=>z.date===day)||L[0];
  if(x&&x.ask&&x.ask.q)return {title:x.title,about:x.about||'',q:x.ask.q,opts:x.ask.options||[]};
  const q=typeof classQ==='function'?classQ(Date.now()):{q:'Why do stars twinkle?',a:'Starlight bends in moving air.',talk:''};
  return {title:'Today\'s sky question',about:q.talk||'',q:q.q,opts:[]}}
async function akStart(){await lsAskLoad();const x=askPick();$('akH').textContent=x.q;$('akP').textContent=x.opts.length?'Choices for the class: '+x.opts.map((o,i)=>'ABC'[i]+') '+o).join('  '):'Give the class a minute to think, then share ideas.';
  $('akN').textContent='Teachers: ask this out loud. Answers stay in your room.';$('akT').textContent=x.title;$('akA').textContent=x.about||'Today\'s Greg & Sam Explain lesson is the companion to this question.'}

// Sky Bingo: static card on air. Chat and phones mark squares. 2 stars once per square per person per day. Never tied to likes.
const BN=[['plane','Plane'],['bird','Bird'],['sat','Satellite'],['moon','Moon'],['cloud','Cloud'],['trail','Contrail'],['bug','Bug'],['kite','Kite'],['free','Look up']];
const bnKey=()=>'ons_bn_'+gwET().day;
const bnGet=()=>{const v=store.get(bnKey());return v&&v.d===gwET().day?v:{d:gwET().day,on:{},by:{}}};
function bnMark(id,name,sq){sq=String(sq||'').toLowerCase().replace(/satellite/,'sat').replace(/contrail/,'trail');if(!BN.some(x=>x[0]===sq)||sq==='free')return false;
  const b=bnGet();b.on[sq]=(b.on[sq]||0)+1;const k=id+'|'+sq;if(!b.by[k]){b.by[k]=1;if(typeof addPts==='function')addPts(id,name,2)}store.set(bnKey(),b);if(curScene==='bingo')bnDraw();
  if(typeof funSay==='function')funSay('🎯 Sky Bingo',`${name} spotted a ${BN.find(x=>x[0]===sq)[1].toLowerCase()}!`,'Type !bingo and what you see: plane, bird, satellite, moon, cloud, contrail, bug or kite.');return true}
function bnDraw(){const b=bnGet();$('bnG').innerHTML=BN.map(([k,n])=>`<div class="${k==='free'||b.on[k]?'on':''}"><b>${esc(n)}</b><span>${k==='free'?'Free square':b.on[k]?b.on[k]+' spotted':'Open'}</span></div>`).join('');
  const n=BN.filter(x=>x[0]!=='free'&&b.on[x[0]]).length;$('bnN').textContent=n?`${n} square${n>1?'s':''} marked today`:'No marks yet. Be the first!'}
function bnStart(){bnDraw()}
const bingoOK=()=>typeof mwDark==='function'&&!mwDark()||qs.get('scene')==='bingo';
function growChat(text,lc,name,id){const m=lc.match(/^!bingo\b\s*(.*)$/);if(!m)return false;const w=(m[1]||'').replace(/[^a-z]/g,'');
  if(!w){funSay('🎯 Sky Bingo',`Pick a square, ${name}`,'Type !bingo plane, bird, satellite, moon, cloud, contrail, bug or kite.');return true}
  if(!bnMark(id,name,w))funSay('🎯 Sky Bingo',`Try another word, ${name}`,'Squares: plane, bird, satellite, moon, cloud, contrail, bug, kite.');return true}
function growPhone(a){if(!a||a.k!=='bingo')return;bnMark('p:'+a.voter,a.name&&typeof cleanName==='function'?cleanName(a.name)||'a friend':'a friend',a.v)}

// Sky report summary: reuse /api/feed events already polled. Scene at most every 10 minutes.
let skyRep={at:0,clear:{},cloudy:{},meteor:0,iss:0,nClear:0,nCloudy:0};
function skyNote(e){if(!e||!e.k)return;const rg=e.region&&!/[^A-Za-z .'-]/.test(e.region)?e.region:'';
  if(e.k==='clear'){skyRep.nClear++;if(rg)skyRep.clear[rg]=1}if(e.k==='cloudy'){skyRep.nCloudy++;if(rg)skyRep.cloudy[rg]=1}if(e.k==='meteor')skyRep.meteor++;if(e.k==='iss')skyRep.iss++}
const skiesOK=()=>{if(qs.get('scene')==='skies')return true;if(Date.now()-(store.get('ons_skies')||0)<10*6e4)return false;return skyRep.nClear+skyRep.nCloudy+skyRep.meteor+skyRep.iss>0||!!(typeof playTot==='object'&&playTot&&(playTot.clear||playTot.cloudy||playTot.meteor))};
function skStart(){store.set('ons_skies',Date.now());const t=typeof playTot==='object'&&playTot||{},cs=Object.keys(skyRep.clear),nC=Math.max(cs.length,0),cl=t.clear||skyRep.nClear,cd=t.cloudy||skyRep.nCloudy,mt=t.meteor||skyRep.meteor;
  $('skH').textContent=nC?`Clear skies reported in ${nC} state${nC>1?'s':''} tonight`:cl?`${cl} clear-sky report${cl>1?'s':''} tonight`:'Viewers are checking in';
  $('skP').textContent=[cl?`${cl} clear`:null,cd?`${cd} cloudy`:null,mt?`${mt} meteor${mt>1?'s':''} reported`:null].filter(Boolean).join(' · ')||'Scan the play code and tell us what your sky is doing.';
  $('skN').textContent='Reported by viewers';
  $('skL').innerHTML=[['Clear',cl],['Cloudy',cd],['Meteors reported',mt],['Space station',t.iss||skyRep.iss]].map(([a,b])=>`<div class="ei"><div>${esc(a)}</div><div><b>${b||0}</b><small>from phones in the last day</small></div></div>`).join('')}

// Meteor count inside Meteor Watch: viewers first, camera streaks labeled as possible.
function gwMeteor(){const box=$('mtM');if(!box)return;const m=typeof mcGet==='function'?mcGet():{c:0},cam=store.get('ons_mxn'),d=typeof funNight==='function'?funNight():'',best=store.get('ons_mxbest');
  const c=cam&&cam.d===d?cam.c:0,b=best&&best.d===d?best:null;
  box.querySelector('p').textContent=(m.c?`${m.c} reported by viewers`:'No viewer reports yet')+(c?` · ${c} possible streak${c>1?'s':''} on our camera`:'')+(b?` · best catch: ${b.flash?'a bright flash':Math.round(b.len)+' px streak'} at ${b.at}`:'')+'. Type METEOR if you see one.'}
function gwMeteorMount(){const b=$('metcam')&&$('metcam').querySelector('.mtB');if(!b||$('mtM'))return;const d=document.createElement('div');d.className='mtM';d.id='mtM';d.innerHTML='<b>Meteor count</b><p></p>';const t=b.querySelector('.mtT');b.insertBefore(d,t);gwMeteor()}
if(MODE!=='short'){gwMeteorMount();setInterval(gwMeteor,6e4)}

const growFacts=()=>{const f=[],x=gwNext();if(x&&((x.at-gwNow())/864e5<=7||gwDay(x.at)===gwET().day))f.push((gwDay(x.at)===gwET().day?'Tonight: ':'Coming up: ')+x.t);
  if(askOK()&&qs.get('scene')!=='sdo')f.push('Teachers: a classroom sky question is on during school hours');
  if(bingoOK())f.push('Sky Bingo: type !bingo and what you see in the sky');
  return f};

SUB.watch='Watch along: the next sky event, with a countdown';
SUB.sdo='Sun Today: NASA\'s latest picture of our star';
SUB.ask='Classroom question for teachers, tied to today\'s lesson';
SUB.bingo='Sky Bingo: spot it, then tell us in chat';
SUB.skies='Sky reports from phones around the map';
Object.assign(FUN_START,{watch:waStart,sdo:sdStart,ask:akStart,bingo:bnStart,skies:skStart});
Object.assign(fun2Can,{watch:gwSoon,sdo:sdoOK,ask:askOK,bingo:bingoOK,skies:skiesOK});
if(typeof NX==='object')Object.assign(NX,{watch:'the next sky event, and when to look up 📅',sdo:"today's Sun, from NASA ☀️",ask:'a classroom question for teachers 🎒',bingo:'Sky Bingo: what can you spot? 🎯',skies:'what phones reported about the sky 📱'});
