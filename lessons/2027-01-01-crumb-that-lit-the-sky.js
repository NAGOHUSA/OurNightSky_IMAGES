const LESSON={title:'The Crumb That Lit the Sky',
about:'Sam is a crumb on a sled, Greg is the air in his way. A snowy crash course in what a shooting star really is.',
idea:'A shooting star is not a star. It is a small bit of rock or dust, often no bigger than a grain of sand, that hits our air at tremendous speed. The air in front cannot get out of the way, so it is squeezed and heated to thousands of degrees. The crumb boils away, and the hot gas glows about 60 miles up. Every early January, Earth crosses crumbs linked to an asteroid called 2003 EH1, which may be a burned-out comet. Those are the Quadrantid meteors, and they arrive at about 25 miles a second.',
tryit:'Feel the bottom of a bicycle hand pump, then pump up a tire with 20 or 30 quick strokes and touch it again, briefly. It is warmer. Rubbing inside the pump adds a little of that heat, but most of it comes from squeezing the air. A shooting star does the same thing, far faster.',
thumb:{t:62,words:['Not a','star'],y:60,size:215,align:'left',front:true},
beats:[
 {at:'title',who:'s',text:'Greg! A star just fell off! Should we tell someone?'},
 {at:'size',who:'g',text:'No star fell, Sam. That was a crumb, often no bigger than a grain of sand.'},
 {at:'size',who:'s',text:'All that drama from a crumb? I respect that.'},
 {at:'sled',who:'g',text:"Let's act it out. You're the crumb, and I'm the air, minding my own business."},
 {at:'sled',who:'s',text:'Crumb coming through! Move!'},
 {at:'sled',who:'g',text:"I can't! You're too fast! So the air in front gets squeezed."},
 {at:'sled',who:'g',text:'Squeezed air heats up, to thousands of degrees. The crumb boils away, glowing!'},
 {at:'sled',who:'s',text:"So it's mostly squeezing, not rubbing. Like a hug from your aunt."},
 {at:'space',who:'g',text:'Comets and a few asteroids leave trails of crumbs, and Earth plows right through.'},
 {at:'space',who:'g',text:'Every early January, we cross crumbs linked to an asteroid called 2003 EH1.'},
 {at:'map',who:'g',text:'They hit at 25 miles a second. New York to Los Angeles in under two minutes!'},
 {at:'map',who:'s',text:"I'd need longer. There's a hydrant in Kansas."},
 {ask:'q',at:'high',sec:9},
 {ask:'a',at:'high',who:'g',text:'About 60 miles! Passenger jets cruise at around 7. That glow is at the edge of space.'},
 {at:'bye',who:'s',text:'Try it: pump up a bike tire, then feel the pump. Squeezed air gets warm!',happy:true},
 {at:'bye',who:'g',text:'Then lie back and watch for crumbs. Keep looking up!',happy:true}],
ask:{q:'How high is a shooting star when it glows?',options:['7 miles','60 miles','6,000 miles'],right:1},
scene({t,u,n,k,at,ask,since,c,f}){
 const night=()=>K.sky(c,t,'#081033','#3b5aa6'),streak=(x,y,p,l=420,w=11)=>{if(p>0&&p<1){c.globalAlpha=Math.min(1,(1-p)*3);K.meteor(c,x+p*620,y+p*200,.31,l*Math.min(1,p*3),w);c.globalAlpha=1}};
 if(window.TH){K.sky(c,t,'#050a26','#27408c');K.meteor(c,1080,610,Math.PI-.52,1750,150,'255,150,60');
  // the squeezed, glowing air in front of the crumb
  c.save();c.translate(1080,610);c.rotate(Math.PI-.52);for(const[R,k]of[[330,'rgba(255,90,30,.45)'],[290,'rgba(255,150,50,.75)'],[245,'#ffe9b0']]){c.fillStyle=k;c.beginPath();c.arc(-20,0,R,-1.35,1.35);c.quadraticCurveTo(R*.95,0,-20+R*Math.cos(1.35),-R*Math.sin(1.35));c.fill()}
  c.fillStyle='#4b3a38';c.beginPath();[[-150,-60],[-70,-150],[50,-140],[140,-60],[150,50],[60,140],[-60,130],[-160,50]].forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.fill();c.fillStyle='#ffb35a';c.beginPath();c.moveTo(50,-140);c.lineTo(140,-60);c.lineTo(150,50);c.lineTo(60,140);c.lineTo(95,40);c.lineTo(80,-60);c.fill();c.fillStyle='#33262a';for(const[a,b,r]of[[-70,-50,30],[-20,60,38],[10,-60,18]]){c.beginPath();c.arc(a,b,r,0,7);c.fill()}c.restore();
  return{greg:{x:190,y:1085,s:.5},sam:{x:480,y:1085,s:.72}}}
 if(at==='title'){night();streak(520,300,((t-.1)%2.6)/1.3);K.snow(c,t,720);return{greg:{x:420,y:838,s:.64},sam:{x:1500,y:842,s:.92}}}
 if(at==='size'){night();K.snow(c,t,720);const e=ease(u/.5)*(n===1?1:0)+(n===1?0:1),X=960,Y=430;c.save();c.translate(X,Y);c.scale(e,e);c.fillStyle='#0b1436';c.strokeStyle='#ffd27f';c.lineWidth=12;c.beginPath();c.arc(0,0,275,0,7);c.fill();c.stroke();
   K.ball(c,-85,10,126,'#b9c2d2');c.strokeStyle='#8d97ab';c.lineWidth=6;c.beginPath();c.arc(-85,10,108,0,7);c.stroke();K.text(c,'10¢',-85,14,70,'#56617a');K.text(c,'a dime',-85,176,42);
   K.ball(c,140,10,8,'#ffcf7a',1.2);K.text(c,'the crumb',138,-104,38,'#ffd27f');K.arrow(c,142,-76,141,-14,'#ffd27f',7);c.restore();return{greg:{x:350,y:838,s:.64},sam:{x:1570,y:842,s:.92}}}
 if(at==='sled'){const V=1500,s5=n>=5?t-SP.beats[5].t0:0,stop=n===7?Math.min(u,1.1):0,run=n<5?0:n===7?s5-u+stop-stop*stop/2.2:s5,sc=run*V,heat=n<6?0:n===6?ease(u/1.6):1-ease(u/1.4),moving=n===5||n===6||(n===7&&u<1.1);
  night();if(n===6||n===5)for(let i=0;i<9;i++){const y=130+i*62,x=W-((t*2300+i*487)%2600);c.strokeStyle='rgba(210,230,255,.28)';c.lineWidth=5;c.beginPath();c.moveTo(x,y);c.lineTo(x+240,y);c.stroke()}
  K.snow(c,t,700,sc);const base=800,hillY=x=>base-250*(1-ease((x-330)/560));if(sc<1400){c.fillStyle='#f3f8ff';c.beginPath();c.moveTo(-10-sc,H);for(let x=0;x<=900;x+=20)c.lineTo(x-sc,hillY(x)+6);c.bezierCurveTo(1010-sc,812,1120-sc,840,1330-sc,H);c.fill();}
  let sx=270,gx=1260;if(n===4)sx=lerp(270,970,Math.pow(k,1.7));if(n>=5){sx=lerp(970,650,ease(u+(n>5?9:0)));gx=lerp(1260,950,ease(u+(n>5?9:0)))}
  const sy=n<5?hillY(sx):base,tilt=n===4?(Math.atan2(hillY(sx+20)-hillY(sx-20),40)*180/Math.PI):0,settled=n===7?ease((u-.5)/.7):0,G={x:gx,y:base+20,s:.6,z:3,lean:n>=5?-15*(1-settled):0},S={x:sx,y:sy-46,s:.74,z:2,lean:tilt};
  // the air: loose blue dots, then a crowded, hot bow in front of the crumb
  const mix=(a,b,k)=>a.map((v,i)=>Math.round(lerp(v,b[i],k))),col=mix([170,215,255],[255,150,60],heat);for(let i=0;i<110;i++){const r1=(i*.618)%1,r2=(i*.7548)%1,r3=(i*.5698)%1;let x,y,a=.9;
    if(n<5){x=1010+r1*860+10*Math.sin(t*1.5+i);y=250+r2*560+10*Math.cos(t*1.3+i)}
    else if(!moving){continue}
    else{const p=(t*(.55+.25*r3)+r1)%1,y0=300+r2*500,bx=1240-Math.pow((y0-620)/300,2)*170;if(p<.35){x=lerp(1960,bx,p/.35);y=y0}else{const q=(p-.35)/.65;x=bx-q*q*760+18*Math.sin(i);y=y0-(q*q)*210*(.5+r3);a=.95*(1-q*q)}}
    c.globalAlpha=a;c.fillStyle=`rgb(${col})`;c.beginPath();c.arc(x,y,9,0,7);c.fill()}c.globalAlpha=1;
  if(moving&&n<7||heat>.02){const A=(n===5?ease(u/1.2):n===7?1-ease(u):1);for(const[w,al]of[[120,.18],[64,.3],[20,.75]]){c.strokeStyle=`rgba(${col},${al*A})`;c.lineWidth=w;c.lineCap='round';c.beginPath();for(let y=300;y<=800;y+=20){const x=1240-Math.pow((y-620)/300,2)*170;y===300?c.moveTo(x,y):c.lineTo(x,y)}c.stroke()}}
  if(heat>.02){const q=c.createRadialGradient(1010,600,40,1010,600,470);q.addColorStop(0,`rgba(255,190,90,${.75*heat})`);q.addColorStop(1,'rgba(255,110,30,0)');c.fillStyle=q;c.fillRect(450,120,1100,740);for(let i=0;i<26;i++){const p=(t*1.5+i*.381)%1;c.globalAlpha=heat*(1-p);c.fillStyle=i%2?'#ffd27f':'#ff7a3a';c.beginPath();c.arc(500-p*560,770-((i*37)%190)-p*60,11*(1-p)+3,0,7);c.fill()}c.globalAlpha=1}
  // sled, tipped with the slope, and the snow it throws up
  f.save();f.translate(sx,sy);f.rotate(tilt*Math.PI/180);K.sled(f,0,8,.95);f.restore();
  if(moving)for(let i=0;i<22;i++){const p=(t*2.4+i*.27)%1;f.globalAlpha=1-p;f.fillStyle='#fff';f.beginPath();f.arc(gx+90+p*160*((i%3)-.6),825-Math.sin(p*3.1)*((i*29)%100),8+6*(1-p),0,7);f.fill()}f.globalAlpha=1;
  if(settled>0){f.fillStyle='#f3f8ff';f.globalAlpha=1;f.beginPath();f.moveTo(gx-250,H);f.bezierCurveTo(gx-200,H-430*settled,gx-60,H-400*settled,gx+20,H-410*settled);f.bezierCurveTo(gx+160,H-420*settled,gx+330,H-300*settled,gx+420,H);f.fill();G.x=gx+40;G.y=base+20+130*settled}
  if(n===3||n===4){K.text(f,'the air',gx,236,46,'#bfe0ff');if(n===3)K.text(f,'the crumb',sx+270,sy-290,46,'#ffd27f')}
  if(n===5)K.text(f,'squeezed air',1420,300,50,'#bfe0ff');if(n===6)K.text(f,'thousands of degrees',1480,300,50,'#ffb35a');
  return{greg:G,sam:S}}
 if(at==='space'){const s=since('space');K.sky(c,t,'#03061a','#101a4a');const cx=820,cy=460,E=a=>[cx+Math.cos(a)*400,cy+Math.sin(a)*190],Tr=a=>{const x=Math.cos(a)*500+290,y=Math.sin(a)*160,r=-.27;return[cx+x*Math.cos(r)-y*Math.sin(r),cy+x*Math.sin(r)+y*Math.cos(r)]};
  // where the crumb trail crosses Earth's path
  let hit=0,best=1e9,ta=0;
  if(!this.X){for(let a=0;a<1.9;a+=.01){const p=E(a);for(let b=0;b<6.28;b+=.01){const q=Tr(b),d=Math.hypot(p[0]-q[0],p[1]-q[1]);if(d<best){best=d;hit=a;ta=b}}}this.X=[hit,ta]}hit=this.X[0];
  K.ring(c,cx,cy,400,190,'rgba(140,190,255,.5)',5);for(let i=0;i<230;i++){const p=Tr(i*.02732+s*.05),j=((i*73)%29)-14;c.fillStyle=i%3?'#d9b98a':'#ffe0a8';c.beginPath();c.arc(p[0]+j,p[1]+((i*41)%25)-12,2.5+(i%4),0,7);c.fill()}
  K.ball(c,cx,cy,58,'#ffcf5a',1.3);const a=hit-1.5+Math.min(1.5,s*.34)+Math.max(0,s-4.4)*.03,p=E(a),near=Math.max(0,1-Math.abs(a-hit)/.32);
  const h=Tr(5.75+s*.04);c.fillStyle='#8d7a72';c.beginPath();for(let i=0;i<8;i++){const q=i*.785+s*.3,r=26+((i*7)%4)*5;c.lineTo(h[0]+Math.cos(q)*r,h[1]+Math.sin(q)*r)}c.fill();
  K.ball(c,p[0],p[1],42,'#3f8cff',.5);c.fillStyle='#58c07a';c.beginPath();c.ellipse(p[0]-8,p[1]+4,17,12,.5,0,7);c.ellipse(p[0]+18,p[1]-14,10,7,.2,0,7);c.fill();
  if(near>0)for(let i=0;i<6;i++){const q=(t*1.3+i/6)%1,g=i*1.05+.3;c.globalAlpha=near*(1-q);K.meteor(c,p[0]+Math.cos(g)*(80-34*q),p[1]+Math.sin(g)*(80-34*q),g+Math.PI,46,5);c.globalAlpha=1}
  K.text(c,'Sun',cx,cy+96,36,'#ffe0a0');K.text(c,'Earth',p[0],p[1]+82,38,'#bfe0ff');if(n===9)K.text(c,'2003 EH1',h[0]+56,h[1],46,'#ffd27f','left');K.text(c,'Not to scale',1840,764,28,'#9fb0d8','right');return{}}
 if(at==='map'){const s=since('map'),p=clamp(s/5.6);K.sky(c,t,'#050a26','#27408c');c.fillStyle='#1f5a4a';c.beginPath();c.moveTo(0,H);c.lineTo(0,730);c.quadraticCurveTo(960,560,W,730);c.lineTo(W,H);c.fill();c.strokeStyle='#7fd8ff';c.lineWidth=7;c.beginPath();c.moveTo(0,726);c.quadraticCurveTo(960,556,W,726);c.stroke();
  const city=(x,y,l,hs)=>{hs.forEach((h,i)=>{c.fillStyle='#0c1838';c.fillRect(x-80+i*33,y-h,30,h+20);c.fillStyle='#ffd98a';for(let j=0;j<h/26-1;j++)c.fillRect(x-74+i*33+(j%2)*10,y-h+10+j*26,8,10)});K.text(c,l,x,y+62,44)};city(230,712,'Los Angeles',[60,95,130,80,55]);city(1690,712,'New York',[90,150,210,170,110]);
  const x=lerp(1700,230,p),y=400-Math.sin(p*Math.PI)*110,a=Math.atan2(-Math.cos(p*Math.PI)*110*Math.PI,-1470);if(p<1)K.meteor(c,x,y,a,60+440*Math.min(1,p*3),20);const sec=Math.round(p*98);K.text(c,`${Math.floor(sec/60)}:${String(sec%60).padStart(2,'0')}`,960,190,120,p<1?'#fff':'#ffd27f');K.text(c,'25 miles a second',960,p<1?430:300,50,'#ffd27f');
  if(n===11){K.hydrant(c,1090,800,1);return{sam:{x:880,y:834,s:.72}}}return{}}
 if(at==='high'){K.sky(c,t,'#050a26','#27408c');c.fillStyle='#1f5a4a';c.beginPath();c.moveTo(0,H);c.lineTo(0,1000);c.quadraticCurveTo(960,860,W,1000);c.lineTo(W,H);c.fill();const p=(t%3)/1.4;if(p<1){c.globalAlpha=1-p*p;K.meteor(c,200+p*1200,740+p*70,.06,360,10);c.globalAlpha=1}return{}}
 night();K.snow(c,t,720);streak(1000,150,((t+.6)%3.4)/1.2,300,8);const q=.5-.5*Math.cos(t*7);K.pump(c,760,800,q,ease(u/2+(n===15?1:0)));K.text(c,'warm!',610,735,44,'#ffb35a');
 return{greg:{x:380,y:838,s:.64},sam:{x:1560,y:842,s:.95}}}};
