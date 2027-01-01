const LESSON={title:'The Moon on a Stick',
about:'A lamp is the Sun, Greg is the Earth, and Sam wears the Moon on his head. A lap around the living room shows why the Moon changes shape.',
idea:"The Moon never really changes shape. Apart from an eclipse, sunlight covers half of it all the time, and as it circles us we see that bright half from different sides. One full set of shapes takes about 29 and a half days. Earth's shadow is not the cause: that is an eclipse, and most months the Moon passes above or below the shadow. The surprise is the brightness. A half Moon gives only about one tenth of the light of a full Moon, because its sunlight comes in low and the rough ground is full of shadows.",
tryit:"Put one lamp with a bare bulb at head height in a dark room. Hold a ball at arm's length, a little above your head, and turn slowly to your left. Keep watching the ball, not the bulb. You will see a thin crescent, then a half, then a full Moon, and then the same shapes in reverse.",
thumb:{t:2,words:['Who','bit it?'],y:130,size:215,align:'right',front:true},
beats:[
 {at:'title',who:'s',text:'Greg! Somebody took a bite out of the Moon!'},
 {at:'window',who:'g',text:'Nobody bit it, Sam. The Sun lights half. We see that half from different angles.'},
 {at:'act',who:'g',text:"Let's act it out. The lamp is the Sun, my head is Earth, you're the Moon."},
 {at:'act',who:'s',text:'A stick on my head. For science. Fine.'},
 {at:'act',who:'g',text:'Near the lamp, your bright half faces away from me. New Moon!'},
 {at:'act',who:'g',text:'A quarter lap, and I see half of the bright half. Half Moon!'},
 {at:'act',who:'s',text:"Hey, it went dark! Your big head is in my light!"},
 {at:'act',who:'g',text:"An eclipse! Most months, the Moon misses our shadow. Lift it! Full Moon!"},
 {at:'act',who:'s',text:"So I didn't change. Just your angle on my bright half."},
 {at:'space',who:'g',text:'Yes! The real Moon runs through every shape in 29 and a half days.'},
 {at:'land',who:'g',text:'Up there, that edge is sunrise. It creeps along at about 10 miles an hour.'},
 {at:'land',who:'s',text:'I can outrun a sunrise? Best walk ever!'},
 {ask:'q',at:'bright',sec:9},
 {ask:'a',at:'bright',who:'g',text:'A tenth! Low sunlight fills a half Moon with shadows. At full, they hide.'},
 {at:'bye',who:'s',text:'Try it: a lamp, a ball, a dark room. Hold the ball up and turn slowly!',happy:true},
 {at:'bye',who:'g',text:'Then find the real Moon and guess where the Sun is. Keep looking up!',happy:true}],
ask:{q:'How bright is a half Moon, next to a full Moon?',options:['Half','A quarter','A tenth'],right:2},
scene({t,u,n,k,at,ask,since,c,f}){
 const TAU=2*Math.PI;
 if(window.TH){K.sky(c,t,'#06122e','#12606b');const X=560,Y=560,r=500;K.moon(c,X,Y,r,.5);
  // the bite: round tooth marks with the sky showing through, and the crumbs
  c.save();c.beginPath();for(const[a,b,q]of[[1000,300,150],[950,515,170],[1000,735,150],[1130,500,260]]){c.moveTo(a+q,b);c.arc(a,b,q,0,7)}c.clip();K.sky(c,t,'#06122e','#12606b');c.restore();
  for(const[a,b,q]of[[905,905,17],[870,990,11],[925,1020,8]]){c.fillStyle='#f3efe2';c.beginPath();c.arc(a,b,q,0,7);c.fill()}
  for(const[a,b,q]of[[1010,905,10],[1122,898,12],[1034,938,7],[1100,942,9],[1066,960,7]]){f.fillStyle='#f3efe2';f.beginPath();f.arc(a,b,q,0,7);f.fill()}
  return{sam:{x:1060,y:1100,s:.98},greg:{x:1330,y:1160,s:.66}}}
 if(at==='title'||at==='window'){K.room(c,t,(x,y)=>{K.ball(c,x,y,86,'rgba(255,240,200,.55)',.7);K.moon(c,x,y,104,.13)});
  if(n===1&&u>2.4){const q=ease((u-2.4)/.5);c.globalAlpha=q;K.text(c,'the rest is still there, just dark',960,222,44,'#ffd27f');K.arrow(c,815,250,905,400,'#ffd27f',8);c.globalAlpha=1}
  return{greg:{x:400,y:836,s:.64},sam:{x:1520,y:842,s:.92}}}
 if(at==='act'){const P=[.0,.0,.0,.25,.5,.5,1][n-2]??0,Q=[.0,.0,.0,.0,.25,.5,.5][n-2]??0,lp=n===8?ease(u/(4.2)):ease(u/1.7),p=lerp(Q,P,lp),a=p*TAU,cx=960,C=Math.cos(a),D=Math.sin(a),B=[190,330];
  const low=n===6?1:n===7?1-ease((u-3.1)/.7):0,up=n===6?0:n===7?ease((u-3.1)/.7):n===8?1-ease((p-.6)/.16):0,ec=(n===6?ease((lp-.9)/.1):low);
  K.room(c,t);c.fillStyle='rgba(10,6,28,.5)';c.fillRect(0,0,W,H);
  K.ring(c,cx,790,430,62,'rgba(255,225,160,.35)',5);
  K.floorlamp(c,B[0],800,B[1]);if(n===2||n===4)K.text(c,'Sun',B[0],440,42,'#ffe0a0');
  const S={x:cx-C*430,y:775+D*62,s:.57+.05*D,z:D<-.05?1:3},top=S.y-402*S.s,g=D<-.05?c:f,bx=S.x,by=lerp(top-58,232,up),br=46;
  // light from the lamp to the ball, and Greg's shadow behind him
  const beam=c.createLinearGradient(B[0],0,bx,0);beam.addColorStop(0,'rgba(255,225,140,.34)');beam.addColorStop(1,'rgba(255,225,140,.16)');if(ec<.5){c.fillStyle=beam;c.beginPath();c.moveTo(B[0],B[1]-50);c.lineTo(bx,by-br);c.lineTo(bx,by+br);c.lineTo(B[0],B[1]+50);c.fill()}
  if(ec>0){c.globalAlpha=ec;c.fillStyle='rgba(5,3,18,.62)';c.beginPath();c.moveTo(970,345);c.lineTo(1560,395);c.lineTo(1560,590);c.lineTo(970,470);c.fill();c.globalAlpha=1;K.text(c,"Earth's shadow",1560,360,40,'#c9b6ee')}
  // footstool, so Earth sits at Moon height
  c.fillStyle='#2f6f78';c.beginPath();c.roundRect(858,712,204,92,16);c.fill();c.fillStyle='#4aa3a8';c.beginPath();c.ellipse(960,714,102,20,0,0,7);c.fill();
  // headband, stick and ball
  g.strokeStyle='#ff5a4e';g.lineWidth=9;g.beginPath();g.arc(bx,top+62*S.s,70*S.s,Math.PI*1.12,Math.PI*1.88);g.stroke();g.strokeStyle='#e9d9bd';g.lineWidth=8;g.beginPath();g.moveTo(bx,top+4);g.lineTo(bx,by+br-4);g.stroke();
  K.moon(g,bx,by,br,.75,'#3a3352',ec>.5?'#5a3a48':'#fff6d8');
  // what Greg sees, as a thought
  for(const[x,y,r]of[[960,308,9],[960,284,13]]){c.fillStyle='#fff';c.beginPath();c.arc(x,y,r,0,7);c.fill()}c.fillStyle='#0a1236';c.strokeStyle='#fff';c.lineWidth=7;c.beginPath();c.arc(960,152,116,0,7);c.fill();c.stroke();
  if(n>=4)K.moon(c,960,152,88,p,ec>.5?'#40283a':'#232a4a',ec>.5?'#5a3a48':'#fff6d8');
  K.text(c,'What Greg',816,140,38,'#bfe0ff','right');K.text(c,'sees',816,184,38,'#bfe0ff','right');
  const nm=n===4?'New Moon':n===5&&lp>.95?'Half Moon':n===6&&ec>.5?'Eclipse!':n===7?(up>.9?'Full Moon':'Eclipse!'):'';if(nm)K.text(c,nm,1104,130,52,'#ffd27f','left');
  if(n===2||n===3){K.text(c,'?',960,156,110,'#ffd27f')}
  if(n===2||n===4)K.text(f,'Earth',1100,420,42,'#bfe0ff','left');
  return{greg:{x:960,y:696,s:.5,z:2,lean:n===7?-4:-C*3},sam:S}}
 if(at==='space'){K.sky(c,t,'#03061a','#101a4a');const p=Math.min(1,u/(SP.beats[n].t1-SP.beats[n].t0-.5)),a=p*TAU,X=800,Y=470,rr=265;
  for(let i=0;i<5;i++){const y=230+i*120,o=(t*90+i*37)%60;K.arrow(c,70+o,y,250+o,y,'#ffd98a',9)}K.text(c,'sunlight',190,166,42,'#ffe0a0');
  K.ring(c,X,Y,rr,rr,'rgba(255,255,255,.3)',4);const half=(x,y,r,col,dk)=>{c.fillStyle=dk;c.beginPath();c.arc(x,y,r,0,7);c.fill();c.fillStyle=col;c.beginPath();c.arc(x,y,r,Math.PI/2,Math.PI*1.5);c.fill()};
  half(X,Y,66,'#4b98ff','#15305f');K.text(c,'Earth',X,Y+100,38,'#bfe0ff');half(X-Math.cos(a)*rr,Y+Math.sin(a)*rr,36,'#fff6d8','#3a4062');
  c.fillStyle='#070c26';c.strokeStyle='#7fe3d0';c.lineWidth=6;c.beginPath();c.roundRect(1250,150,500,620,40);c.fill();c.stroke();K.text(c,'Seen from Earth',1500,206,42,'#7fe3d0');K.moon(c,1500,420,158,p);K.text(c,`Day ${(p*29.5).toFixed(p<1?0:1)}`,1500,676,80,'#ffd27f');K.text(c,'Not to scale',100,772,28,'#9fb0d8','left');return{}}
 if(at==='land'){const s=since('land'),d=SP.beats[10].t1-SP.beats[10].t0,run=n===11,sc=run?u*900:0,edge=run?lerp(930,300,ease(u/2.2)):lerp(430,930,s/d),Yg=x=>690+16*Math.sin((x+sc)/190)+9*Math.sin((x+sc)/71);
  K.sky(c,t,'#02030c','#0a0d1f');const q=c.createRadialGradient(-20,640,20,-20,640,520);q.addColorStop(0,'rgba(255,250,225,1)');q.addColorStop(.12,'rgba(255,240,200,.6)');q.addColorStop(.45,'rgba(255,235,185,.14)');q.addColorStop(1,'rgba(255,230,170,0)');c.fillStyle=q;c.fillRect(0,0,700,H);
  const G=c.createLinearGradient(edge-170,0,edge+150,0);G.addColorStop(0,'#d5d3cc');G.addColorStop(.5,'#8a8a92');G.addColorStop(1,'#272a3a');
  const hill=(dy,sp,am,lw,al)=>{c.beginPath();c.moveTo(0,H);for(let x=0;x<=W;x+=20)c.lineTo(x,690-dy-am*Math.abs(Math.sin((x+sc*sp)/260))-am*.4*Math.sin((x+sc*sp)/97));c.lineTo(W,H);c.fill()};
  c.fillStyle=G;c.globalAlpha=.6;c.save();hill(10,.35,90);c.restore();c.globalAlpha=1;c.fillStyle=G;c.beginPath();c.moveTo(0,H);for(let x=0;x<=W;x+=20)c.lineTo(x,Yg(x));c.lineTo(W,H);c.fill();
  for(let i=0;i<16;i++){const x=((i*173-sc)%2768+2768)%2768-300,y=735+(i*59)%120,r=34+(i*31)%46;c.fillStyle='rgba(10,12,26,.5)';c.beginPath();c.ellipse(x,y,r,r*.28,0,0,7);c.fill();c.strokeStyle=x<edge+40?'rgba(255,252,235,.85)':'rgba(120,125,150,.3)';c.lineWidth=5;c.beginPath();c.ellipse(x,y,r,r*.28,0,-1.3,1.3);c.stroke()}
  c.strokeStyle='#ffd27f';c.lineWidth=7;c.setLineDash([20,16]);c.beginPath();c.moveTo(edge,520);c.lineTo(edge,850);c.stroke();c.setLineDash([]);K.text(c,'sunrise',edge,480,48,'#ffd27f');
  if(!run){K.arrow(c,edge+20,575,edge+170,575,'#ffd27f',11);K.moon(c,1590,300,128,.25);K.text(c,'this edge',1210,250,44,'#ffd27f');K.arrow(c,1325,258,1570,290,'#ffd27f',8);K.text(c,'10 mph at the equator',Math.max(edge,620),416,54,'#fff')}
  const h=run?Math.abs(Math.sin(u*3.1)):0,x=run?lerp(1290,1380,ease(u/2)):1290,y=838-h*170,sm={x,y,s:.66,still:true,z:3,lean:run?9:0};
  f.fillStyle='rgba(0,0,0,.35)';c.fillStyle='rgba(0,0,0,.4)';c.beginPath();c.ellipse(x,838,90*(1-.4*h),14,0,0,7);c.fill();
  const r=sm.lean*Math.PI/180,hx=x+Math.sin(r)*283*.66,hy=y-Math.cos(r)*283*.66;f.fillStyle='rgba(170,215,255,.14)';f.strokeStyle='rgba(225,240,255,.9)';f.lineWidth=7;f.beginPath();f.arc(hx,hy,116,0,7);f.fill();f.stroke();f.strokeStyle='rgba(255,255,255,.75)';f.lineWidth=9;f.beginPath();f.arc(hx,hy,96,-2.5,-1.9);f.stroke();
  if(run&&h<.25)for(let i=0;i<9;i++){f.fillStyle='rgba(215,215,215,.7)';f.beginPath();f.arc(x-70-i*19,842-((i*17)%38),7,0,7);f.fill()}
  return{sam:sm}}
 if(at==='bright'){K.sky(c,t,'#050a26','#27408c');if(ask==='q'){K.moon(c,560,880,150,.25);K.moon(c,1360,880,150,.5);K.text(c,'half',760,880,54,'#fff','left');K.text(c,'full',1560,880,54,'#fff','left')}
  else{K.craters(c,150,648,760,146,true);K.craters(c,1010,648,760,146,false);K.text(c,'half Moon: low Sun, long shadows',530,617,38,'#fff');K.text(c,'full Moon: Sun behind us',1390,617,38,'#fff')}return{}}
 K.room(c,t);c.fillStyle='rgba(10,6,28,.42)';c.fillRect(0,0,W,H);K.floorlamp(c,150,800,300);const s=since('bye'),p=(s*.11+.04)%1;K.moon(c,960,400,170,p,'#3a3352','#fff6d8');K.text(c,'same ball, same lamp',960,160,46,'#ffd27f');
 for(let i=0;i<8;i++)K.moon(c,610+i*100,650,i===Math.round(p*8)%8?42:30,i/8,'#3a3352',i===Math.round(p*8)%8?'#ffd27f':'#cfc8b4');
 return{greg:{x:420,y:838,s:.64},sam:{x:1530,y:842,s:.95}}}};
