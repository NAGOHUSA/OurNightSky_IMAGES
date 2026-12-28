// ===== Planet Hunter (Greg, 2026-12-27): the daily search of NASA TESS starlight for planets around other stars =====
// Feed: comets.ournightsky.us/data/public/planets.json, the one file there that needs no sign-in (repo ONS_SOHOHUNTER, pipeline/planets). Read every 20 minutes.
// Test: ?scene=planets (&planets=40 changes the length, &phfeed=<url> another feed, &phpart=0..3 holds one part)
const PH_U=qs.get('phfeed')||CB+'public/planets.json',PH_LEN=[26,18,20,16];
let phD=store.get('ons_ph'),phTm=null,phAt=0;
async function phFeed(){try{const d=await j(PH_U);if(d&&d.totals&&d.days){phD=d;store.set('ons_ph',d)}}catch(e){}}
const phOK=()=>!!phD&&Date.now()-Date.parse(phD.last_scan)<3*864e5&&phD.totals.stars>0;       // older than 3 days: teach, but claim no "today"
const phN=v=>Number(v||0).toLocaleString('en-US'),phS=(n,a,b)=>`${phN(n)} ${n===1?a:b||a+'s'}`;
const phDay=()=>{const e=Object.entries(phD.days).filter(x=>x[1].stars>0).pop();if(!e)return null;const f=t=>new Date(t).toLocaleDateString('en-CA',{timeZone:'America/New_York'});return {w:e[0]===f(Date.now())?'today':e[0]===f(Date.now()-864e5)?'yesterday':'on '+new Date(e[0]+'T12:00:00').toLocaleDateString('en-US',{month:'long',day:'numeric'}),d:e[1]}};
const phBad=d=>(d.double||0)+(d.impostor||0)+(d.spill||0);
const phEvery=p=>p<2?`${Math.round(p*24)} hours`:`${p.toFixed(1)} days`;
const phSize=r=>!r?'':r<1.25?'about as big as Earth':r<2?'a bit bigger than Earth':r<6?'smaller than Neptune, or about its size':r<9?'between Neptune and Saturn':'a giant like Jupiter';
const PH_FT='Outfit,sans-serif';
function phText(g,s,x,y,z=26,c='#dfe7f3',al='left',w=500){g.font=`${w} ${z}px ${PH_FT}`;g.fillStyle=c;g.textAlign=al;g.fillText(s,x,y)}
function phStar(g,x,y,r,c=['#fff6e0','#ffd58a','#ff9f3d']){const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c[0]);q.addColorStop(.6,c[1]);q.addColorStop(1,c[2]);g.fillStyle=q;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
function phClear(g){g.fillStyle='#060a18';g.fillRect(0,0,1056,594);g.fillStyle='rgba(255,255,255,.35)';for(let i=0;i<70;i++)g.fillRect((i*379)%1056,(i*223)%594,2,2)}
// share of the star's face that a planet at distance d hides (sizes R and r)
function phHide(d,R,r){if(d>=R+r)return 0;if(d<=R-r)return (r/R)**2;const a=Math.acos((d*d+r*r-R*R)/(2*d*r)),b=Math.acos((d*d+R*R-r*r)/(2*d*R));return (r*r*(a-Math.sin(2*a)/2)+R*R*(b-Math.sin(2*b)/2))/(Math.PI*R*R)}
function phPanel(k,h,p,rows,x,y,num){$('phK').textContent=k;$('phH').textContent=h;$('phP').textContent=p;$('phR').className=num?'n':'';$('phR').innerHTML=rows.map(r=>`<div>${r}</div>`).join('');$('phX').textContent=x;$('phY').textContent=y}

// Part 1: a planet crosses its star, and the graph draws itself underneath
function phHow(){phPanel('Planet Hunter · how it works','Finding a planet you can\'t see','The planet is too small and faint to see. So we watch its star instead.',
    ['<b>1.</b> NASA\'s TESS telescope stares at a star','<b>2.</b> A planet passes in front: a tiny dip','<b>3.</b> Around it goes, and the dip comes back'],'🐶 Sam says','A bug on a porch light, seen from miles away. Sniff sniff... planet!');
  const g=$('phC').getContext('2d'),cx=528,cy=186,R=140,r=25,py=212,A=130,B=926,gy=432,t0=performance.now(),X=u=>A+(B-A)*u,Y=u=>gy+phHide(Math.hypot(X(u)-cx,py-cy),R,r)*2700,D=8500;
  const draw=()=>{const t=((performance.now()-t0)%D)/D;phClear(g);phStar(g,cx,cy,R);g.fillStyle='#070b16';g.strokeStyle='#9fc3ff';g.lineWidth=2;g.beginPath();g.arc(X(t),py,r,0,7);g.fill();g.stroke();
    if(Math.abs(X(t)-cx)>R+r)phText(g,'planet',X(t),py-40,26,'#9fc3ff','center');
    g.fillStyle='rgba(10,18,40,.92)';g.fillRect(40,368,976,206);phText(g,'How bright the star looks',64,402,26,'#dfe7f3');
    g.strokeStyle='rgba(159,195,255,.25)';g.lineWidth=3;g.beginPath();for(let i=0;i<=160;i++)g.lineTo(X(i/160),Y(i/160));g.stroke();
    g.strokeStyle='#ffd27f';g.lineWidth=6;g.lineJoin='round';g.beginPath();for(let i=0;i<=160*t;i++)g.lineTo(X(i/160),Y(i/160));g.stroke();g.fillStyle='#ffd27f';g.beginPath();g.arc(X(t),Y(t),10,0,7);g.fill();
    if(t>.62)phText(g,'the dip = a planet passing by',cx,560,28,'#ffd27f','center',600)};
  draw();phTm=setInterval(draw,100)}

// Part 2: today's report, one dot for every few stars
function phReport(){const {w,d}=phDay(),T=phD.totals,per=Math.max(1,Math.ceil(d.stars/520)),n=Math.round(d.stars/per),g=$('phC').getContext('2d'),bad=phBad(d),W=w[0].toUpperCase()+w.slice(1),known=(d.planet||0)+(d.candidate||0);
  phPanel(`Planet Hunter · ${w==='today'?"today's":'latest'} report`,d.lead?`${phS(d.lead,'new lead')} ${w}!`:`${phS(d.stars,'star')} checked ${w}`,
    d.lead?'It passed all 14 checks and is on no list. A lead, not a discovery.':known?`We also re-found ${phS(known,'planet or candidate','planets and candidates')} that astronomers already list.`:'No planets in this batch. That is normal: most stars show us nothing.',
    [`<b>${phN(T.stars)}</b>stars checked so far`,`<b>${phN(T.planet)}</b>real planets re-found`,`<b>${phN(phBad(T))}</b>impostors caught`,`<b>${phN(phD.now.lead)}</b>new ${phD.now.lead===1?'lead':'leads'} right now`],'Next','New stars are checked four times a day',true);
  const cols=40,cell=24.6,x0=(1056-cols*cell)/2+cell/2,marks=[];const put=(c,k)=>{for(let i=0;i<k;i++)marks.push(c)};put('#8ff0b0',d.lead||0);put('#ffd27f',Math.min(60,known));put('#ff8a80',Math.min(90,bad));
  const spots=[...Array(n).keys()].map(i=>[Math.abs(Math.sin(i*127.1+n)*43758.5)%1,i]).sort((a,b)=>a[0]-b[0]),at=new Map(marks.slice(0,n).map((c,i)=>[spots[i][1],c]));let k=0;phClear(g);phText(g,`Each blue dot is ${per===1?'one star':per+' stars'} we checked ${w}`,x0-8,52,30,'#fff','left',600);
  const step=()=>{for(let e=Math.min(n,k+Math.ceil(n/45));k<e;k++){const c=at.get(k),x=x0+(k%cols)*cell,y=92+Math.floor(k/cols)*cell;g.fillStyle=c||'#5b76a8';g.beginPath();g.arc(x,y,c?9.5:5,0,7);g.fill()}if(k>=n){clearInterval(phTm);phTm=null}};
  phTm=setInterval(step,100);let kx=x0;[['#ffd27f',`${phN(known)} already known`],['#ff8a80',phS(bad,'impostor')],['#8ff0b0',phS(d.lead||0,'new lead')]].forEach(([c,s])=>{g.fillStyle=c;g.beginPath();g.arc(kx+4,540,11,0,7);g.fill();phText(g,s,kx+26,549,28);kx+=g.measureText(s).width+90})}

// Part 3: one real world the search found again, in its own starlight
function phWorld(){const L=phD.refound||[],i=(store.get('ons_phi')||0)%L.length;store.set('ons_phi',i+1);const c=L[i],g=$('phC').getContext('2d'),F=c.fold,ys=F.map(p=>p[1]),lo=Math.min(...ys),hi=Math.max(...ys),xm=Math.max(...F.map(p=>Math.abs(p[0]))),X=v=>90+(v+xm)/(2*xm)*876,Y=v=>140+(hi-v)/(hi-lo||1)*330,pl=c.class==='planet',rad=c.star_rad;
  const pc=c.depth_ppm/1e4,hot=c.period<5;
  phPanel(pl?'Planet Hunter · a real planet we re-found':'Planet Hunter · a possible planet we re-found',c.name,pl?'Our software found it by itself, without being told it was there.':'Other astronomers spotted it first and are still checking it.',
    [`One year there lasts <b>${phEvery(c.period)}</b>`,c.rp?`<b>${c.rp.toFixed(1)}×</b> as wide as Earth: ${phSize(c.rp)}`:'Its size is not known yet',`Its star dims by just <b>${pc<.1?pc.toFixed(2):pc.toFixed(1)}%</b>`],'🐶 Sam says',hot?`A birthday every ${phEvery(c.period)}? That is a lot of cake!`:'I would like to sniff that one up close.');
  let k=1;const draw=()=>{phClear(g);phText(g,'Real starlight from NASA\'s TESS telescope',40,52,30,'#fff','left',600);phText(g,`${c.dips} dips, stacked on top of each other`,40,90,26);
    g.strokeStyle='rgba(159,195,255,.3)';g.lineWidth=2;g.beginPath();g.moveTo(90,Y(0));g.lineTo(966,Y(0));g.stroke();
    g.strokeStyle='#ffd27f';g.lineWidth=4;g.lineJoin='round';g.beginPath();F.slice(0,k).forEach(p=>g.lineTo(X(p[0]),Y(p[1])));g.stroke();g.fillStyle='#9fc3ff';F.slice(0,k).forEach(p=>{g.beginPath();g.arc(X(p[0]),Y(p[1]),6,0,7);g.fill()});
    phText(g,`${xm.toFixed(0)} hours before`,60,566,26);phText(g,'middle of the dip',528,566,26,'#ffd27f','center',600);phText(g,`${xm.toFixed(0)} hours after`,996,566,26,'#dfe7f3','right');
    phStar(g,956,66,50,c.teff&&c.teff<3900?['#ffd9b8','#ff9d5c','#e0602c']:c.teff>6000?['#ffffff','#fff3da','#ffe1a6']:undefined);g.fillStyle='#070b16';g.beginPath();g.arc(967,75,Math.max(1.6,50*Math.sqrt(c.depth_ppm/1e6)),0,7);g.fill();phText(g,'to scale',890,54,24,'#c9d3e3','right');
    if(k>=F.length){clearInterval(phTm);phTm=null}k++};draw();phTm=setInterval(draw,110)}

// Part 4: what can fool us, one impostor a visit
const PH_F=[['Two stars pretending to be a planet','Some stars come in pairs. When they pass each other we see a big dip, then a smaller one.','A planet has no light of its own, so it makes only one kind of dip. Two kinds? Impostor!',
   (g,t)=>{const a=(t+.75)*2*Math.PI,x=528+230*Math.sin(a),f=Math.cos(a)>0;const s2=()=>phStar(g,x,190,62,['#ffe0c2','#ff9d5c','#e0602c']),s1=()=>phStar(g,528-60*Math.sin(a),190,104);f?(s1(),s2()):(s2(),s1())},v=>{const u=(v+.75)%1,d=Math.min(u,1-u),e=Math.abs(u-.5);return d<.07?.95*Math.min(1,(.07-d)/.025):e<.07?.42*Math.min(1,(.07-e)/.025):0}],
  ['A star with spots','Stars have dark spots, like our Sun. As the star spins, the spots turn in and out of view.','Spots make slow, gentle waves. A planet makes a short, sharp dip. We can tell them apart.',
   (g,t)=>{phStar(g,528,190,130);const p=(o,y,r)=>{const a=(t+o)*2*Math.PI;if(Math.cos(a)>0){g.fillStyle='rgba(120,55,10,.8)';g.beginPath();g.ellipse(528+118*Math.sin(a),y,r*Math.max(.15,Math.cos(a)),r,0,0,7);g.fill()}};p(0,160,24);p(.06,222,16)},u=>.35+.35*Math.cos(2*Math.PI*(u-.0))],
  ['The star next door','TESS sees a blurry sky. A dip may come from another star hiding in the same blur.','We check whether the light slides sideways during the dip. If it does, we have the wrong star.',
   (g,t)=>{phStar(g,480,196,100);const d=Math.abs(t-.5)<.09;phStar(g,640,120,30,d?['#7a4a30','#5c3522','#40231a']:['#ffe0c2','#ff9d5c','#e0602c']);g.strokeStyle='rgba(159,195,255,.7)';g.setLineDash([10,10]);g.lineWidth=3;g.beginPath();g.arc(540,176,168,0,7);g.stroke();g.setLineDash([])},u=>Math.abs(u-.5)<.09?.4:0]];
function phFool(){const i=(store.get('ons_phf')||0)%PH_F.length;store.set('ons_phf',i+1);const [h,p,q,pic,cur]=PH_F[i],n=phD?phBad(phD.totals):0;
  phPanel('Planet Hunter · what can fool us?',h,p,[q,n?`Impostors caught so far: <b>${phN(n)}</b>`:'Every dip must pass <b>14 checks</b>'],'See every star','comets.ournightsky.us · Planet Hunter, free with a sign-in');
  const g=$('phC').getContext('2d'),t0=performance.now(),D=7500,X=u=>90+876*u,Y=u=>440+cur(u)*110;
  const draw=()=>{const t=((performance.now()-t0)%D)/D;phClear(g);pic(g,t);g.fillStyle='rgba(10,18,40,.92)';g.fillRect(40,370,976,204);phText(g,'How bright it looks',64,404,26);g.strokeStyle='rgba(159,195,255,.25)';g.lineWidth=3;g.beginPath();for(let k=0;k<=200;k++)g.lineTo(X(k/200),Y(k/200));g.stroke();
    g.strokeStyle='#ff8a80';g.lineWidth=6;g.lineJoin='round';g.beginPath();for(let k=0;k<=200*t;k++)g.lineTo(X(k/200),Y(k/200));g.stroke();g.fillStyle='#ff8a80';g.beginPath();g.arc(X(t),Y(t),10,0,7);g.fill()};
  draw();phTm=setInterval(draw,100)}

function phStop(){clearInterval(phTm);phTm=null}
function phStart(){funStop();phStop();const ok=phOK()&&phDay(),P=[[phHow,PH_LEN[0]],ok&&[phReport,PH_LEN[1]],ok&&(phD.refound||[]).length&&[phWorld,PH_LEN[2]],[phFool,PH_LEN[3]]].filter(Boolean),one=qs.get('phpart');
  if(one!=null){[phHow,phReport,phWorld,phFool][+one]();return}
  const len=(SCN.find(x=>x[0]==='planets')||[0,80])[1]*1000,sum=P.reduce((a,x)=>a+x[1],0);let at=0;P.forEach(([f,s],i)=>{const go=()=>{phStop();if(curScene==='planets')try{f()}catch(e){console.log('planets',e&&e.message)}};i?funAt(at,go):f();at+=s/sum*len})}
Object.assign(FUN_START,{planets:phStart});Object.assign(fun2Can,{planets:()=>true});
const phFacts=()=>{if(!phOK())return [];const x=phDay();if(!x)return [];const {w,d}=x,f=[`🪐 Planet Hunter checked ${phS(d.stars,'star')} ${w} for hidden planets`];if(phD.now.lead)f.push(`🪐 Planet Hunter has ${phS(phD.now.lead,'new lead')}. Astronomers must confirm it`);else if(phD.totals.planet)f.push(`🪐 Planet Hunter has re-found ${phS(phD.totals.planet,'real planet')} around other stars`);return f};
if(MODE==='stream'){setTimeout(phFeed,qs.get('scene')?50:12000/F);setInterval(phFeed,20*6e4)}
