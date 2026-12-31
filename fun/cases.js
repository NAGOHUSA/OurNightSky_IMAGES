// ===== Comet Case Files (Greg, 2026-12-29): the "Reported" and "Watching" lists of comets.ournightsky.us/detections.html as a daily show =====
// Data: the public summary stream.json: `reports` through repFeed, `next` and `comets` through psFeed. It changes by itself: never rebuild the page for new results.
// On air: noon and 7:30 PM Eastern every day, once per cycle, and right away when a report's status changes. Test: ?scene=cases (&cspart=0..2 holds one part, &csfake=confirmed|new makes a pretend change)
const CS_LEN=[27,27,24],CS_AT=[720,1170],CS_ST=['Spotted','Reported','Endorsed','Confirmed'];let csTm=null,csNews=store.get('ons_csn')||null,csGo=false;
// his reported positions on the 1024 px track picture; a report without an entry shows the whole picture and then the close-up
const CS_XY=Object.assign({report_gh_20261228101013:[[890,249],[887,235],[885,222],[882,209],[880,196],[877,183],[874,171],[871,158],[868,146],[864,134],[861,123],[857,111],[842,68],[833,45],[828,36],[824,26],[819,16],[815,7]],
  report_gh_20261228102242:[[1009,136],[928,70],[840,11]],report_gh_20261228102257:[[1007,135],[942,67],[869,8]],
  report_gh_20261229201548:[[813,1016],[813,994],[812,986],[812,978],[812,971],[811,963],[811,955],[810,947],[810,939],[809,931],[809,923],[808,915],[808,906],[807,898],[806,889],[806,881]],
  report_gh_20261229202246:[[915,313],[905,299],[894,286],[860,247],[848,234],[837,221],[825,209],[813,196],[801,184],[789,172],[776,160],[764,148],[751,137],[738,125],[725,114],[712,102],[699,91],[685,80]],
  report_gh_20261230083706:[[171,946],[169,936],[167,923],[165,911],[164,898],[162,885],[160,873],[159,860],[157,847],[156,834],[155,821],[153,808],[152,795],[151,782],[150,768],[149,755],[148,742]],
  report_gh_20261230083817:[[190,118],[194,107],[197,96],[201,85],[204,75],[208,64],[212,54],[220,34],[225,24],[229,14]]},RPX);
const csL=()=>(RP.list||[]).slice().sort((a,b)=>a.last<b.last?1:-1),csStep=x=>x.status==='confirmed'?3:x.status==='endorsed'?2:1;
// same colors as the comet site (Greg, 2026-12-30): violet = reported, teal = endorsed by another hunter; confirmed is gold here
const CS_CO=['','#c792ea','#7fe3d0','#ffd27f'],csCo=x=>CS_CO[csStep(x)];
// his positions: from the time-lapse data, so a new report needs nothing here; CS_XY is the older hand-kept list
const csXY=x=>CS_XY[x.id]||(x.lapse&&(x.lapse.filed||[]).length>1?x.lapse.filed.map(p=>[p[1],p[2]]):undefined);
const csSent=x=>{const m=/_(\d{4})(\d\d)(\d\d)(\d\d)(\d\d)\d\d$/.exec(x.id);return m?Date.UTC(+m[1],m[2]-1,+m[3],+m[4]+5,+m[5]):0};   // the id is in Eastern time
const csName=x=>`${x.status==='confirmed'?'Comet':'Possible comet'} of ${rpDay(x.first)}`,csDays=x=>Math.max(1,Math.floor((Date.now()-csSent(x))/864e5)+1);
const csNew=x=>csNews&&csNews.id===x.id&&Date.now()-csNews.at<864e5;
// what changed since the page last looked: a card in the corner, a NEW mark for a day, and the show comes on next
function csLook(){const L=csL();if(!L.length)return;const was=store.get('ons_cs'),now={};L.forEach(x=>now[x.id]=x.status+'|'+(x.endorsed_by||[]).length);store.set('ons_cs',now);if(!was)return;
  for(const x of L){if(was[x.id]===now[x.id])continue;const fresh=!was[x.id],ok=x.status==='confirmed',up=!fresh&&csStep(x)>=({submitted:1,endorsed:2,confirmed:3}[was[x.id].split('|')[0]]||0);if(!fresh&&!up)continue;
    csNews={id:x.id,at:Date.now(),t:ok?'Confirmed!':fresh?'New case':'New endorsement'};store.set('ons_csn',csNews);csGo=true;
    if(chatQ.length<6)chatQ.push({k:'msg',kick:'☄️ Comet Case Files',title:ok?'A comet is CONFIRMED!':fresh?'Greg opened a new case':'A case just moved forward',sub:`${csName(x)}: ${ok?'the Sungrazer Project says it is real.':fresh?'sent to the experts today.':'another comet hunter endorsed it.'}`});if(ok)break}}
const csOK=()=>csL().length>0;
const csSlot=t=>{const e=new Date(new Date(t).toLocaleString('en-US',{timeZone:'America/New_York'})),m=e.getHours()*60+e.getMinutes(),a=CS_AT.find(x=>m>=x&&m<x+25);return a?`${e.getMonth()+1}-${e.getDate()}-${a}`:''};
const csDue=(t=Date.now())=>MODE==='stream'&&csOK()&&!['cases','prayer','quiz'].includes(curScene)&&(csGo||(!!csSlot(t)&&store.get('ons_cst')!==csSlot(t)));
const csMark=()=>{csGo=false;const k=csSlot(Date.now());if(k)store.set('ons_cst',k)};
function csPanel(k,h,p,rows,x,y,num){$('csK').textContent=k;$('csH').textContent=h;$('csP').textContent=p;$('csR').className=num?'n':'';$('csR').innerHTML=rows.map(r=>`<div>${r}</div>`).join('');$('csX').textContent=x;$('csY').textContent=y}
// a little comet flying toward a, tail behind it
function csComet(g,x,y,a,s,c='#ffd27f',t=0){g.save();g.translate(x,y);g.rotate(a);const L=s*(6.5+Math.sin(t*5)*.5),q=g.createLinearGradient(0,0,-L,0);q.addColorStop(0,c);q.addColorStop(1,'rgba(127,227,208,0)');g.fillStyle=q;g.beginPath();g.moveTo(0,-s*.8);g.lineTo(-L,-s*.15);g.lineTo(-L,s*.15);g.lineTo(0,s*.8);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(0,0,s*.8,0,7);g.fill();g.restore()}
const csEase=v=>v<=0?0:v>=1?1:1-(1-v)**3;
const csDisc=(g,im,x,y,r,c)=>{g.save();g.beginPath();g.arc(x,y,r,0,7);g.fillStyle='#0c142c';g.fill();g.clip();if(im)g.drawImage(im,im.width*.22,im.height*.22,im.width*.56,im.height*.56,x-r,y-r,r*2,r*2);g.restore();g.strokeStyle=c;g.lineWidth=3;g.beginPath();g.arc(x,y,r,0,7);g.stroke()};

// Part 1: the board. Every case is a comet flying along its own line, from Spotted to Confirmed
// four rows at a time; with more cases the board turns its pages (up to 3) inside its own 27 seconds, a case with news first.
// More than 12: each visit carries on where the last one stopped (ons_csb), so every case comes round
function csBoard(){const A=csL(),sk=A.length>12?(+store.get('ons_csb')||0)%A.length:0,R=A.filter(csNew).concat(A.slice(sk).concat(A.slice(0,sk)).filter(x=>!csNew(x))),NP=Math.min(3,Math.ceil(R.length/4)),per=CS_LEN[0]/NP,ok=A.filter(x=>x.status==='confirmed').length,w=A.filter(x=>x.status!=='confirmed'),n=w.length,news=A.find(csNew),old=w.length?Math.max(...w.map(csDays)):0,g=$('csC').getContext('2d'),t0=performance.now(),X=[340,540,740,945];
  csPanel('Comet Case Files · today',ok&&news&&news.status==='confirmed'?'We found a comet!':n?`${n} ${n===1?'case':'cases'}, waiting for a yes`:'Every case is closed!',
    news?`News: ${csName(news)}. ${csNews.t}${/!$/.test(csNews.t)?'':'.'}`:'No change since the last check. The experts have a long line of reports to look at.',
    [`<b>${A.length}</b>sent in by Greg`,`<b>${A.filter(x=>csStep(x)>=2).length}</b>backed by other hunters`,`<b>${ok}</b>confirmed so far`,n?`<b>Day ${old}</b>of the longest wait`:'<b>0</b>still waiting'],'We look for news every hour','Will one be a real comet? Come back and see!',true);
  if(A.length>12)store.set('ons_csb',(sk+12-A.filter(csNew).length+A.length)%A.length);
  const I={};R.slice(0,NP*4).forEach(x=>loadPic(RPB+x.image).then(im=>I[x.id]=im));
  const draw=()=>{const T=(performance.now()-t0)/1000,pg=NP>1?Math.floor(T/per)%NP:0,t=NP>1?T%per:T,L=R.slice(pg*4,pg*4+4);phClear(g);if(NP>1)phText(g,`${pg+1} of ${NP}`,130,50,26,'#c9d3e3','left',600);X.forEach((x,i)=>phText(g,CS_ST[i],x,50,28,i===3?'#ffd27f':'#9fc3ff','center',600));
    const H=Math.min(130,520/L.length);L.forEach((x,k)=>{const y=80+H*k+H/2,s=csStep(x),go=csEase((t-.6-k*.7)/3),cx=X[0]+(X[s]-X[0])*go,done=s===3,isN=csNew(x);
      if(isN){g.fillStyle=`rgba(255,210,127,${.1+.07*Math.sin(t*4)})`;g.fillRect(14,y-H/2+4,1028,H-8)}
      csDisc(g,I[x.id],70,y,44,done?'#ffd27f':'#7fe3d0');g.lineWidth=2;g.strokeStyle='rgba(255,255,255,.75)';g.beginPath();g.arc(70,y,15+3*Math.sin(t*3+k),0,7);g.stroke();
      phText(g,rpDay(x.first),130,y-2,32,'#fff','left',600);phText(g,isN?csNews.t:x.group?x.group+' family':x.camera,130,y+30,24,isN?'#ffd27f':'#c9d3e3');
      g.setLineDash([4,12]);g.lineWidth=4;g.strokeStyle='rgba(159,195,255,.4)';g.beginPath();g.moveTo(X[0],y);g.lineTo(X[3],y);g.stroke();g.setLineDash([]);g.strokeStyle=csCo(x);g.lineWidth=5;g.beginPath();g.moveTo(X[0],y);g.lineTo(cx,y);g.stroke();
      X.forEach((px,i)=>{const on=cx>=px-2;g.beginPath();g.arc(px,y,on?13:11,0,7);g.fillStyle=on?(i===3?'#ffd27f':csCo(x)):'#0c142c';g.fill();g.lineWidth=3;g.strokeStyle=i===3?'#ffd27f':'rgba(159,195,255,.7)';g.stroke()});
      if(!done){const p=(t*.6+k*.25)%1;g.strokeStyle=`rgba(255,210,127,${.8*(1-p)})`;g.lineWidth=3;g.beginPath();g.arc(X[3],y,13+22*p,0,7);g.stroke();phText(g,'?',X[3],y+9,26,'#ffd27f','center',700)}
      else for(let i=0;i<10;i++){const a=i*.63+t,r=20+((t*30+i*9)%34);g.fillStyle=['#ffd27f','#7fe3d0','#ff8a80'][i%3];g.fillRect(X[3]+Math.cos(a)*r,y+Math.sin(a)*r*.8,6,6)}
      csComet(g,cx+(done?0:Math.sin(t*1.6+k)*5),y,0,13,csCo(x),t+k)})};
  draw();csTm=setInterval(draw,100)}

// Part 2: one case, a different one each visit: the real SOHO picture, zoom to the path, then all frames added together
function csCase(){const A=csL(),i=+(qs.get('csi')||store.get('ons_csi')||0)%A.length;store.set('ons_csi',i+1);const x=A.find(csNew)||A[i],P=csXY(x),g=$('csC').getContext('2d'),t0=performance.now(),who=(x.endorsed_by||[]).join(' and '),s=csStep(x),mph=x.lapse?lpMph(x.lapse):/C2/.test(x.camera)&&x.speed?Math.round(x.speed*8290/1.609344/1e4)*1e4:0;
  csPanel(`Comet Case Files · case ${A.length-A.indexOf(x)} of ${A.length}`,csName(x),`A faint dot in ${x.frames} pictures from SOHO, a spacecraft that watches the Sun.`,
    [mph?`Moving about <b>${mph.toLocaleString('en-US')} mph</b> across the view`:'',x.group==='Kreutz'?'May be a crumb of <b>a giant comet</b> that broke apart long ago':x.group?`It moves like the <b>${esc(x.group)} family</b> of comets`:'',s===3?'<b>Confirmed</b> by the Sungrazer Project':who?`<span style="color:${CS_CO[2]}">✓ Endorsed</span> by <b>${esc(who)}</b>`:'Waiting for another hunter to back it'].filter(Boolean),
    s===3?'Case closed!':`Day ${csDays(x)} of the wait`,s===3?'It is a real comet, and Greg gets the credit.':'If it is confirmed, Greg gets the credit for finding it.');
  Promise.all([loadPic(RPB+(x.track||x.image)),loadPic(RPB+x.image)]).then(([tr,st])=>{if(!tr||curScene!=='cases'||csPartNow!==1)return;const N=tr.width;
    const at=u=>{const v=u*(P.length-1),k=Math.min(P.length-2,Math.floor(v)),f=v-k;return [P[k][0]+(P[k+1][0]-P[k][0])*f,P[k][1]+(P[k+1][1]-P[k][1])*f,Math.atan2(P[k+1][1]-P[k][1],P[k+1][0]-P[k][0])]};
    const mid=P?[(Math.min(...P.map(p=>p[0]))+Math.max(...P.map(p=>p[0])))/2,(Math.min(...P.map(p=>p[1]))+Math.max(...P.map(p=>p[1])))/2]:[N/2,N/2];
    const draw=()=>{const t=(performance.now()-t0)/1000;g.fillStyle='#04060c';g.fillRect(0,0,1056,594);
      if(t<16||!st){const z=P?csEase((t-4)/4):0,w=N+(420-N)*z,h=w*594/1056>N?N:w*594/1056,W=h*1056/594;   // whole picture first (black bars at the sides), then closer and closer
        const vw=z?Math.min(N,W):N,vh=z?vw*594/1056:N,sc=z?1056/vw:594/N,ox=z?0:(1056-594)/2;let sx=mid[0]-vw/2,sy=mid[1]-vh/2;sx=Math.max(0,Math.min(N-vw,sx));sy=Math.max(0,Math.min(N-vh,sy));
        g.drawImage(tr,sx,sy,vw,vh,ox,0,vw*sc,vh*sc);const q=p=>[ox+(p[0]-sx)*sc,(p[1]-sy)*sc];
        if(!z){g.fillStyle='rgba(4,8,20,.8)';phText(g,'the Sun',528,304,26,'#fff','center',600)}
        if(P){const u=((t*.22)%1),p=at(u),[px,py]=q(p);if(z)csComet(g,px,py,p[2],z>.5?14:9,'#fff2c9',t);else{const [mx,my]=q(mid);g.strokeStyle='#ffd27f';g.lineWidth=5;g.beginPath();g.arc(mx,my,60+7*Math.sin(t*5),0,7);g.stroke()}}
        csCap(g,z?'The blue circles mark where it was seen':'The dark disk blocks the Sun. See the circle?',P&&mid[1]>N/2)}
      else{const k=Math.min(x.frames,1+Math.floor((t-16)*2.2)),r=250;g.save();g.beginPath();g.rect(231,0,594,594);g.clip();g.globalAlpha=.25+.75*k/x.frames;g.drawImage(st,231,0,594,594);g.restore();
        g.strokeStyle='#ffd27f';g.lineWidth=5;g.beginPath();g.arc(528,297,58+6*Math.sin(t*5),0,7);g.stroke();for(let i=0;i<x.frames;i++){g.fillStyle=i<k?'#7fe3d0':'rgba(159,195,255,.25)';g.fillRect(60,60+i*24,110,16)}phText(g,`${k}`,908,300,110,'#ffd27f','center',700);phText(g,k===1?'picture':'pictures',908,345,30,'#fff','center',600);
        csCap(g,k<x.frames?'Adding the pictures together...':'Added together, the dot stands out from the noise')}};
    clearInterval(csTm);draw();csTm=setInterval(draw,100)})}
function csCap(g,s,top){const y=top?18:526;g.font='600 28px Outfit,sans-serif';const w=g.measureText(s).width+48;g.fillStyle='rgba(4,8,20,.88)';g.beginPath();g.roundRect(528-w/2,y,w,50,25);g.fill();phText(g,s,528,y+35,28,'#fff','center',600)}

// Part 3: what the software is still watching. A radar with one blinking dot per spot; their real places are never shown
function csWatch(){const d=PS.d,c=d&&d.comets,W=((d&&d.next&&d.next.steps)||[]).filter(s=>s.owner==='auto'),you=((d&&d.next&&d.next.steps)||[]).filter(s=>s.owner==='you').reduce((a,s)=>a+s.count,0),n=W.reduce((a,s)=>a+s.count,0),g=$('csC').getContext('2d'),t0=performance.now(),N=Math.min(60,n);
  const nm={comets:'near the Sun',deepsky:'in old star photos',planets:'in starlight'},by={};W.forEach(s=>by[s.program]=(by[s.program]||0)+s.count);
  csPanel('Comet Case Files · still watching',n?`${phN(n)} ${n===1?'spot':'spots'} we can't explain yet`:'All clear right now',n?'They could be something, or nothing. The software keeps them until there is proof.':'Every spot has been checked and explained. New pictures arrive all day.',
    [...Object.entries(by).map(([k,v])=>`<b>${phN(v)}</b> ${nm[k]||k}`),you?`<b>${phN(you)}</b> passed every check: Greg is looking!`:'<b>0</b> passed every check today',c?`<b>${phN(c.ruled_out)}</b> of ${phN(c.checked)} comet leads ruled out in ${Math.round(c.days)} days`:''].filter(Boolean),'🐶 Sam says','I sniffed them all. Twice. One smells like a comet... or cheese.');
  const D=[...Array(N)].map((_,i)=>{const a=i*2.39996+1,r=60+190*Math.sqrt((i+.5)/Math.max(1,N));return {a:a%(2*Math.PI),r}}),cx=310,cy=290,V=[['checked',c?c.checked:0,'#9fc3ff'],['ruled out',c?c.ruled_out:0,'#8a97ad'],['already known',c?c.known:0,'#7fe3d0'],['sent in by Greg',csL().length,'#ffd27f']];
  const draw=()=>{const t=(performance.now()-t0)/1000,sw=(t*1.1)%(2*Math.PI);phClear(g);g.lineWidth=2;for(const r of [90,170,255]){g.strokeStyle='rgba(127,227,208,.35)';g.beginPath();g.arc(cx,cy,r,0,7);g.stroke()}
    for(let i=0;i<14;i++){g.fillStyle=`rgba(127,227,208,${.2*(1-i/14)})`;g.beginPath();g.moveTo(cx,cy);g.arc(cx,cy,255,sw-(i+1)*.06,sw-i*.06);g.fill()}g.strokeStyle='#7fe3d0';g.lineWidth=4;g.beginPath();g.moveTo(cx,cy);g.lineTo(cx+255*Math.cos(sw),cy+255*Math.sin(sw));g.stroke();
    D.forEach(o=>{const x=cx+o.r*Math.cos(o.a),y=cy+o.r*Math.sin(o.a),b=(sw-o.a+4*Math.PI)%(2*Math.PI),l=t<5.8&&t*1.1<o.a?0:Math.max(.35,1-b/3.5);g.globalAlpha=l;g.fillStyle='#ffd27f';g.beginPath();g.arc(x,y,6+5*Math.max(0,1-b),0,7);g.fill();g.globalAlpha=1});
    phText(g,'One dot for each spot, not its real place',cx,578,24,'#c9d3e3','center');
    if(c){phText(g,'Comet leads, last 30 days'.replace('30',Math.round(c.days)),640,58,28,'#fff','left',600);V.forEach(([l,v,co],i)=>{const y=100+i*116,u=csEase((t-.5-i*.9)/2.2);g.fillStyle='rgba(18,29,60,.95)';g.beginPath();g.roundRect(640,y,376,98,16);g.fill();phText(g,phN(Math.round(v*u)),662,y+50,46,co,'left',700);phText(g,l,662,y+82,25,'#dfe7f3');
      g.fillStyle='rgba(159,195,255,.16)';g.fillRect(860,y+30,134,14);g.fillStyle=co;g.fillRect(860,y+30,Math.max(v?5:0,134*u*v/Math.max(1,c.checked)),14)})}};
  draw();csTm=setInterval(draw,100)}

let csPartNow=0;
function csStop(){clearInterval(csTm);csTm=null}
function csStart(){funStop();csStop();csMark();const f=[csBoard,csCase,csWatch],one=qs.get('cspart'),run=i=>{csStop();csPartNow=i;if(curScene==='cases')try{f[i]()}catch(e){console.log('cases',e&&e.message)}};
  Promise.all([repFeed(),psFeed().catch(()=>0)]).then(()=>{if(curScene!=='cases'||!csOK())return;if(one!=null){run(+one);return}
    const P=PS.d?[0,1,2]:[0,1],len=(SCN.find(x=>x[0]==='cases')||[0,78])[1]*1000,sum=P.reduce((a,i)=>a+CS_LEN[i],0);let at=0;P.forEach(i=>{const go=()=>run(i);at?funAt(at,go):go();at+=CS_LEN[i]/sum*len})})}
Object.assign(FUN_START,{cases:csStart});Object.assign(fun2Can,{cases:csOK});
const csFacts=()=>{const L=csL();if(!L.length)return [];const w=L.filter(x=>x.status!=='confirmed').length,ok=L.length-w,f=[];if(w)f.push(`☄️ ${w} possible ${w===1?'comet':'comets'} from Greg ${w===1?'waits':'wait'} for the experts. Type !cases for news`);if(ok)f.push(`☄️ ${ok} of Greg's comet reports ${ok===1?'is':'are'} confirmed!`);f.push('Comet Case Files: the status of every report, daily at noon Eastern');return f};
function csChat(lc,name){if(!/^!(cases?|reports?)\b/.test(lc))return false;const L=csL(),ok=L.filter(x=>x.status==='confirmed').length;if(L.length&&chatQ.length<6)chatQ.push({k:'msg',kick:'☄️ Comet Case Files',title:`${name}, here is the latest`,sub:`${L.length} sent in, ${L.filter(x=>csStep(x)>=2).length} endorsed, ${ok} confirmed. We look for new endorsements every hour.`});return true}
if(MODE==='stream'){setInterval(csLook,60e3);setTimeout(csLook,20e3);if(qs.has('csfake'))setTimeout(()=>{const x=RP.list[0];if(!x)return;csLook();if(qs.get('csfake')==='confirmed')x.status='confirmed';else x.endorsed_by=[...(x.endorsed_by||[]),'Test Hunter'];csLook()},4000)}
