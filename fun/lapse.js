// ===== Comet Time-lapse (Greg, 2026-12-30): his own reported comets, one per visit, as a real time-lapse that explains itself =====
// Five steps: the whole view, close up, the Sun's glow removed, following the dot while the pictures add up, and what it all means.
// Pictures and numbers: `lapse` in each report of stream.json, made by ONS_SOHOHUNTER scripts/report_media.py. A report without it is skipped. Never rebuild the page for a new report.
// Test: ?scene=lapse&mw=day (&lppart=0..4 holds one step, &lpi=0.. picks the comet)
const LP_LEN=[13,15,18,20,18];let lpTm=null;
const lpL=()=>csL().filter(x=>x.lapse&&x.lapse.t&&x.lapse.t.length>3),lpOK=()=>lpL().length>0;
const lpMi=L=>432288/L.rsun;   // miles per picture dot at the Sun's distance, from the Sun's own size in the picture
const lpFar=L=>L.x.reduce((a,x,i)=>i?a+Math.hypot(x-L.x[i-1],L.y[i]-L.y[i-1]):0,0)*lpMi(L);
const lpHrs=L=>(new Date(L.t[L.t.length-1])-new Date(L.t[0]))/36e5,lpMph=L=>Math.round(lpFar(L)/lpHrs(L)/1e4)*1e4;
const lpSpan=L=>{const m=Math.round(lpHrs(L)*60),h=Math.floor(m/60),r=m%60;return [h?`${h} ${h===1?'hour':'hours'}`:'',r?`${r} minutes`:''].filter(Boolean).join(' and ')};
const lpM=v=>v>=1e6?`${(v/1e6).toFixed(1)} million`:(Math.round(v/1e4)*1e4).toLocaleString('en-US');
const LP_FAM={Kreutz:['Kreutz family','Pieces of one giant comet that broke apart long ago. They all dive at the Sun on nearly the same path.'],
  Meyer:['Meyer family','Small comets that share one path around the Sun. Nobody knows which comet they came from.'],
  Marsden:['Marsden family','Small comets that share one path around the Sun and may come back every few years.'],Kracht:['Kracht family','Small comets that share one path around the Sun and may come back every few years.']};
function lpPanel(s,h,p,rows,x,y){$('lpK').textContent=`Comet time-lapse · step ${s+1} of 5`;$('lpH').textContent=h;$('lpP').innerHTML=p;$('lpR').innerHTML=rows.map(r=>`<div>${r}</div>`).join('');$('lpX').textContent=x;$('lpX').style.color='';$('lpY').textContent=y}
function lpStop(){clearInterval(lpTm);lpTm=null}
// one picture out of a sheet
const lpTile=(g,im,i,cols,w,h,x,y,W,H)=>g.drawImage(im,i%cols*w,Math.floor(i/cols)*h,w,h,x,y,W,H);
// clock and a tick for every picture, in its own strip under the 540 px picture (some comets come in at the very bottom), so it is clear that hours go by
function lpClock(g,L,k){const n=L.t.length,a=+new Date(L.t[0]),z=+new Date(L.t[n-1]),X=i=>300+(new Date(L.t[i])-a)/(z-a)*716;g.fillStyle='rgba(4,8,20,.86)';g.fillRect(0,540,1056,54);phText(g,`${tFmtU(L.t[k])} UTC`,28,577,30,'#ffd27f','left',700);
  g.fillStyle='rgba(159,195,255,.35)';g.fillRect(300,565,716,4);g.fillStyle='#7fe3d0';g.fillRect(300,565,X(k)-300,4);for(let i=0;i<n;i++){g.fillStyle=i<=k?'#7fe3d0':'#5b6b8c';g.beginPath();g.arc(X(i),567,i===k?10:5,0,7);g.fill()}}
function lpRing(g,x,y,r,t,c='#ffd27f'){g.strokeStyle=c;g.lineWidth=4;g.beginPath();g.arc(x,y,r+3*Math.sin(t*5),0,7);g.stroke()}
function lpStart(){funStop();lpStop();repFeed().then(()=>{const A=lpL();if(curScene!=='lapse'||!A.length)return;
  const i=+(qs.get('lpi')||store.get('ons_lpi')||0)%A.length;store.set('ons_lpi',i+1);const x=A.find(y=>csNew(y)&&store.get('ons_lpn')!==y.id+csNews.at)||A[i];if(csNew(x))store.set('ons_lpn',x.id+csNews.at);
  const L=x.lapse,n=L.t.length,B=RPB+L.base,g=$('lpC').getContext('2d'),[bx,by,bw,bh]=L.box,Q=k=>[48+(L.x[k]-bx)/bw*960,(L.y[k]-by)/bh*540];
  const yr=new Date(L.t[0]).getUTCFullYear(),day=`${rpDay(L.t[0])}, ${yr}`,ok=x.status==='confirmed',what=ok?'comet':'possible comet',sig=Math.round(L.signal[n-1]),mph=lpMph(L).toLocaleString('en-US'),fam=LP_FAM[x.group],gone=csSent(x)-new Date(L.t[0])>14*864e5,names=(x.endorsed_by||[]).map(z=>z.split(' ')[0]);
  phClear(g);phText(g,'Loading the pictures from SOHO...',528,300,30,'#c9d3e3','center');lpPanel(0,`The ${what} of ${rpDay(L.t[0])}`,'',[],'','');
  Promise.all(['wide','raw','clean','add'].map(k=>loadPic(`${B}-${k}.webp`))).then(I=>{if(curScene!=='lapse'||I.some(z=>!z))return;const [W,R,C,D]=I;
    // plays through once in about `s` seconds, rests on the last picture, starts again
    const fr=(t,s)=>{const q=t%(s+1.2);return Math.min(n-1,Math.floor(q/s*n))};
    const step=[
      {in:()=>lpPanel(0,`The ${what} of ${rpDay(L.t[0])}`,`Real pictures from <b>SOHO</b>, a spacecraft about a million miles from Earth that watches the Sun day and night.`,
          [`<b>${n} pictures</b>, one about every 12 minutes`,`<b>${lpSpan(L)}</b> squeezed into 5 seconds`,'A disk blocks the Sun. The white ring is its real size'],'What are those streaks?','The Sun is always blowing hot gas into space. You are watching it move.'),
       draw:t=>{const k=fr(t,5);g.fillStyle='#04060c';g.fillRect(0,0,1056,594);lpTile(g,W,k,5,440,440,258,0,540,540);const s=540/1024;phText(g,'the Sun',258+L.sun[0]*s,L.sun[1]*s+9,26,'#fff','center',600);
         if(t>6){g.strokeStyle='#ffd27f';g.lineWidth=4;g.strokeRect(258+bx*s,by*s,bw*s,bh*s);phText(g,'We zoom',116,90,28,'#ffd27f','center',600);phText(g,'in here',116,124,28,'#ffd27f','center',600)}
         phText(g,day,940,90,28,'#fff','center',600);lpClock(g,L,k)}},
      {in:()=>lpPanel(1,'Can you spot it?',`The same pictures, close up. Something moves through here in all <b>${n}</b> of them.`,
          ['Dots that drift together are <b>stars</b>','Specks that blink once are <b>particles</b> hitting the camera','A comet <b>keeps moving on its own path</b>'],'Look closely!','Keep your eyes on the picture. The answer comes in a moment.'),
       draw:t=>{const k=fr(t,6);g.fillStyle='#04060c';g.fillRect(0,0,1056,594);lpTile(g,R,k,3,528,297,48,0,960,540);if(t>9){const [px,py]=Q(k);lpRing(g,px,py,34,t);csCap(g,'It is inside the circle, but very faint',true)}lpClock(g,L,k)}},
      {in:()=>lpPanel(2,'Take away the glow',"The computer removes the Sun's steady glow. What is left: stars, specks, grain, and one faint dot that moves.",
          ['The <b>gold circle</b> follows the path Greg reported','In one picture, the dot is <b>too faint to trust</b>','So we need a trick: <b>add them up</b>'],'🐶 Sam says','I would chase it, but it is much faster than a tennis ball.'),
       draw:t=>{const k=fr(t,7);g.fillStyle='#04060c';g.fillRect(0,0,1056,594);lpTile(g,C,k,3,528,297,48,0,960,540);g.strokeStyle='rgba(255,210,127,.55)';g.lineWidth=2;g.setLineDash([3,9]);g.beginPath();for(let i=0;i<=k;i++){const [a,b]=Q(i);i?g.lineTo(a,b):g.moveTo(a,b)}g.stroke();g.setLineDash([]);const [px,py]=Q(k);lpRing(g,px,py,30,t);lpClock(g,L,k)}},
      {in:()=>lpPanel(3,'Follow it, add it up','Now every picture is shifted so the moving dot stays in the middle, and they are added together.',
          ['Random grain <b>fades away</b>','Something real <b>stays and stands out</b>',`After ${n} pictures: about <b>${sig} times</b> stronger than the noise`],'Why this matters','Luck can make a faint dot, but we tried made-up paths too, and none came close.'),
       draw:t=>{const k=Math.min(n-1,Math.max(0,Math.floor((t-1)/11*n))),S=L.signal,top=Math.max(8,...S)*1.12,X=i=>640+i/(n-1)*370,Y=v=>470-v/top*330;g.fillStyle='#04060c';g.fillRect(0,0,1056,594);lpTile(g,D,k,6,164,164,40,50,480,480);g.strokeStyle='rgba(159,195,255,.45)';g.lineWidth=2;g.strokeRect(40,50,480,480);lpRing(g,280,290,46,t);
         phText(g,`${k+1} ${k?'pictures':'picture'} added`,280,574,30,'#fff','center',600);phText(g,'How strong is the dot?',825,78,30,'#fff','center',600);
         g.strokeStyle='rgba(159,195,255,.5)';g.beginPath();g.moveTo(640,130);g.lineTo(640,470);g.lineTo(1016,470);g.stroke();
         g.setLineDash([8,8]);g.strokeStyle='#ff8a80';g.beginPath();g.moveTo(640,Y(5));g.lineTo(1016,Y(5));g.stroke();g.setLineDash([]);phText(g,'luck can reach this',1012,Y(5)+30,24,'#ff8a80','right');
         g.strokeStyle='#7fe3d0';g.lineWidth=6;g.lineJoin='round';g.beginPath();for(let i=0;i<=k;i++)i?g.lineTo(X(i),Y(S[i])):g.moveTo(X(i),Y(S[i]));g.stroke();g.fillStyle='#ffd27f';g.beginPath();g.arc(X(k),Y(S[k]),11,0,7);g.fill();
         phText(g,'more pictures →',825,508,24,'#c9d3e3','center');phText(g,`${S[k].toFixed(1)}×`,825,564,46,'#ffd27f','center',700)}},
      {in:()=>{lpPanel(4,ok?'A real comet!':'So, what is it?',fam?`It moves like the <b>${fam[0]}</b>. ${fam[1]}`:'It moves like a small comet passing close to the Sun.',
          [`Speed: at least <b>${mph} mph</b>`,`It crossed at least <b>${lpM(lpFar(L))} miles</b> while SOHO watched`,`At least <b>${lpM(L.near*432288)} miles</b> from the Sun`],
          ok?'Confirmed!':x.status==='endorsed'?`Endorsed by ${names.length>2?names.length+' comet hunters':names.join(' and ')}`:'Reported to the Sungrazer Project',ok?'The Sungrazer Project says it is real, and Greg gets the credit.':gone?'Greg found it in old pictures. Now the experts decide.':'Now the experts decide if it is really a comet.');$('lpX').style.color=csCo(x)},
       draw:t=>{const s=540/1024,u=Math.min(1,Math.max(0,(t-1.5)/7)),v=u*(n-1),a=Math.min(n-2,Math.floor(v)),f=v-a,P=i=>[258+L.x[i]*s,L.y[i]*s],p0=P(a),p1=P(a+1),px=p0[0]+(p1[0]-p0[0])*f,py=p0[1]+(p1[1]-p0[1])*f,sx=258+L.sun[0]*s,sy=L.sun[1]*s;g.fillStyle='#04060c';g.fillRect(0,0,1056,594);lpTile(g,W,Math.min(n-1,Math.round(v)),5,440,440,258,0,540,540);
         g.strokeStyle='#ffd27f';g.lineWidth=4;g.beginPath();for(let i=0;i<=a;i++){const q=P(i);i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1])}g.lineTo(px,py);g.stroke();csComet(g,px,py,Math.atan2(p1[1]-p0[1],p1[0]-p0[0]),9,'#fff2c9',t);
         g.fillStyle='#ffd27f';g.beginPath();g.arc(sx,sy,L.rsun*s,0,7);g.fill();phText(g,'Sun',sx,sy+9,26,'#04060c','center',700);
         // Earth to scale beside the Sun: 1/109 of its width
         if(t>9){g.fillStyle='#9fc3ff';g.beginPath();g.arc(940,300,Math.max(1.2,L.rsun*s/109),0,7);g.fill();g.strokeStyle='#9fc3ff';g.lineWidth=2;g.beginPath();g.arc(940,300,15,0,7);g.stroke();phText(g,'Earth would be',940,256,24,'#c9d3e3','center');phText(g,'this tiny dot',940,346,24,'#c9d3e3','center')}
         phText(g,rpDay(L.t[0]),116,90,30,'#fff','center',600);phText(g,`${yr}`,116,124,26,'#c9d3e3','center');lpClock(g,L,Math.round(v))}}];
    const run=k=>{lpStop();if(curScene!=='lapse')return;step[k].in();const t0=performance.now(),d=()=>{try{step[k].draw((performance.now()-t0)/1000)}catch(e){console.log('lapse',e&&e.message);lpStop()}};d();lpTm=setInterval(d,100)};
    const one=qs.get('lppart');if(one!=null){run(+one);return}
    const len=(SCN.find(z=>z[0]==='lapse')||[0,84])[1]*1000,sum=LP_LEN.reduce((a,b)=>a+b,0);let at=0;LP_LEN.forEach((s,k)=>{at?funAt(at,()=>run(k)):run(k);at+=s/sum*len})})})}
Object.assign(FUN_START,{lapse:lpStart});Object.assign(fun2Can,{lapse:lpOK});
