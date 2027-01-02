const LESSON={title:'So Close, So Cold',
about:"In early January, Earth is closest to the Sun. So why is Sam's beach frozen? Greg puts on a swim ring, leans over and becomes the Earth.",
idea:"Seasons come from Earth's lean, not from our distance to the Sun. Earth tips by about 23 degrees and keeps pointing the same way all year, so for months the northern half leans away from the Sun while the southern half leans toward it. Leaning away means shorter days and low sunlight that is spread thin over the ground. In early January we are actually about 3 million miles closer to the Sun than in early July, and sunlight reaching Earth is about 7 percent stronger. Even so, the planet as a whole is about 4 degrees Fahrenheit warmer in July, because the northern half has most of the land, and land heats up faster than sea.",
tryit:"Lay a sheet of graph paper on a table in a dim room. Hold a flashlight about a foot above it, pointing straight down, and count the squares in the bright spot. Now keep the same distance but tip the flashlight so the light comes in low. The spot stretches, covers more squares, and each square gets less light. That is winter sunshine.",
thumb:{t:2,words:['Why','winter?'],y:722,size:172,align:'center',front:true},
beats:[
 {at:'title',who:'s',text:"Greg! We're as close to the Sun as we get all year! Why is my beach frozen?"},
 {at:'beach',who:'g',text:"You're right, Sam. In early January we're 3 million miles closer than in July."},
 {at:'beach',who:'s',text:"Three million miles, and I can't feel my nose."},
 {at:'act',who:'g',text:"Let's act it out. You're the Sun. I'm Earth, and this ring is my equator."},
 {at:'act',who:'s',text:'Center of the solar system. Finally, some recognition.'},
 {at:'act',who:'g',text:'Now, Earth leans about 23 degrees. And it leans the same way all year.'},
 {at:'act',who:'g',text:'Over here, my head tips away from you. Winter up north. My feet get summer!'},
 {at:'act',who:'g',text:'Half a lap later, same lean, but now my head tips toward you. Northern summer!'},
 {at:'act',who:'s',text:'So the seasons are just bad posture?'},
 {at:'toast',who:'g',text:'Pretty much! Low winter sunlight is spread thin. Same scoop, twice the toast.'},
 {at:'toast',who:'s',text:'Half the peanut butter per bite? Winter is a crime.'},
 {at:'space',who:'g',text:'Being closer does help: sunlight is 7 percent stronger. But the lean easily wins.'},
 {ask:'q',at:'globe',sec:9},
 {ask:'a',at:'globe',who:'g',text:'July, when we are farthest! The north has most of the land, and land heats up fast.'},
 {at:'bye',who:'s',text:'Try it: shine a flashlight straight down on graph paper. Then tip it!',happy:true},
 {at:'bye',who:'g',text:'Same light, more squares. That is winter. Keep looking up!',happy:true}],
ask:{q:"Which month is Earth's warmest overall?",options:['January','April','July'],right:2},
scene({t,u,n,k,at,ask,since,c,f}){
 const L=23.4;K.wear('greg',...(at==='act'||window.TH?['ring','ringb']:[]));K.wear('sam',...(at==='act'?['sun']:at==='title'||at==='beach'||window.TH?['shades']:[]));
 const ice=(g,x,y,w,h)=>{const q=g.createLinearGradient(0,y,0,y+h);q.addColorStop(0,'#f4fbff');q.addColorStop(1,'#8fd0f5');g.fillStyle=q;g.beginPath();g.moveTo(x-w,y);g.quadraticCurveTo(x-w*.2,y+h*.4,x,y+h);g.quadraticCurveTo(x+w*.2,y+h*.4,x+w,y);g.fill()};
 if(window.TH){K.beach(c,t);const X=960,Y=205,r=400;const q=c.createRadialGradient(X,Y,r*.8,X,Y,r*1.9);q.addColorStop(0,'rgba(255,210,90,.95)');q.addColorStop(1,'rgba(255,200,90,0)');c.fillStyle=q;c.fillRect(0,0,W,760);K.ball(c,X,Y,r,'#ffc02e');
  for(const[a,h]of[[-340,170],[-265,110],[-190,170],[-110,100],[-30,130],[55,95],[130,160],[215,120],[290,190],[350,110]]){const y=Y+Math.sqrt(Math.max(0,r*r-a*a))-26;ice(c,X+a,y,34,h)}
  c.fillStyle='#f4fbff';c.beginPath();for(let i=0;i<=120;i++){const a=i/120*Math.PI;c.lineTo(X+Math.cos(a)*(r+10),Y+Math.sin(a)*(r+10))}for(let i=120;i>=0;i--){const a=i/120*Math.PI;c.lineTo(X+Math.cos(a)*(r-26-16*Math.sin(i*.43)),Y+Math.sin(a)*(r-26-16*Math.sin(i*.43)))}c.fill();
  c.fillStyle='#17305e';c.beginPath();c.roundRect(1420,944,470,112,30);c.fill();K.flakes(c,t);return{greg:{x:280,y:1075,s:.72},sam:{x:1640,y:945,s:.95}}}
 if(at==='title'||at==='beach'){K.beach(c,t);if(at==='beach'){const s=ease(u/.6)*(n===1?1:0)+(n>1?1:0);const q=c.createRadialGradient(960,250,80,960,250,300);q.addColorStop(0,'rgba(255,225,120,.9)');q.addColorStop(1,'rgba(255,225,120,0)');c.fillStyle=q;c.fillRect(640,0,640,560);K.ball(c,960,250,70+34*s,'#ffd24a');if(n===1){c.globalAlpha=s;K.text(c,'early January: 91.4 million miles',960,420,46);K.text(c,'early July: 94.5 million miles',960,482,46,'#dff0ff');c.globalAlpha=1}}
  K.snowman(c,1130,770,.8);K.umbrella(c,1662,800,.92);K.flakes(c,t);const sh=n===2?Math.sin(t*46)*5:0;return{greg:{x:420,y:838,s:.64},sam:{x:1500+sh,y:842,s:.9}}}
 if(at==='act'){K.beach(c,t);const lp=n===7?ease((u-.4)/3):n>7?1:0,a=lp*Math.PI,cx=960,C=Math.cos(a),D=-Math.sin(a),fall=n===8?ease((u-1.5)/.55):0,ln=n<5?0:n===5?L*ease((u-.3)/1.2):L;
  const G={x:cx+C*540-130*fall,y:800+D*88-45*fall,s:.6*(1+.1*D),z:D<-.05?1:3,lean:ln+fall*62,still:n>=5},S={x:cx,y:806,s:.74,z:2};
  // the Sun's glow and the year's path
  K.ring(c,cx,790,540,88,'rgba(40,80,140,.55)',6);const q=c.createRadialGradient(cx,600,90,cx,600,430);q.addColorStop(0,'rgba(255,215,90,.85)');q.addColorStop(1,'rgba(255,215,90,0)');c.fillStyle=q;c.fillRect(cx-440,160,880,880);
  if((n===5||n===6)||(n>=7&&lp>.97&&fall<.05)||(n===7&&lp<.03)){const d=C>0?1:-1;for(let i=0;i<4;i++){const y=420+i*92,o=(t*80+i*23)%46;const z=d<0?150:190;K.arrow(c,cx+d*(z+o),y,cx+d*(z+100+o),y,'#ffcf3a',12)}}
  // Earth's axis, through Greg
  if(n>=5&&!fall){const r=ln*Math.PI/180,top=600*G.s/.6;c.strokeStyle='#ffd27f';c.lineWidth=12;c.lineCap='round';c.beginPath();c.moveTo(G.x+Math.sin(r)*400,G.y-Math.cos(r)*400);c.lineTo(G.x+Math.sin(r)*top,G.y-Math.cos(r)*top);c.stroke();
   if(n===5){c.setLineDash([16,16]);c.strokeStyle='#17305e';c.lineWidth=7;c.beginPath();c.moveTo(G.x,G.y);c.lineTo(G.x,G.y-600);c.stroke();c.setLineDash([]);K.text(c,'23°',G.x+112,G.y-590,58,'#ffd27f')}}
  if(n===3)K.text(f,'equator',1290,640,46,'#ffb0a8','right'),K.text(f,'Sun',cx,300,52,'#ffe07a'),K.text(f,'Earth',1500,232,52);
  if(n===6){K.text(f,'north: winter',1560,190,50);K.text(f,'south:',1805,636,44,'#ffe07a');K.text(f,'summer',1805,686,44,'#ffe07a');K.text(f,'January',cx,190,64,'#fff')}
  if(n===7&&lp>.97){K.text(f,'north: summer',400,190,50,'#ffe07a');K.text(f,'south:',225,636,44);K.text(f,'winter',225,686,44);K.text(f,'July',cx,190,64,'#fff')}
  if(fall>.75&&u<4){const p=clamp((u-1.95)/.9);for(let i=0;i<26;i++){const x=330+i*19,h=Math.sin(p*3.14)*(50+(i*37)%90);f.globalAlpha=1-p;f.fillStyle='#fff';f.beginPath();f.arc(x,850-h,10+(i%3)*5,0,7);f.fill()}f.globalAlpha=1}
  K.flakes(c,t,40);return{greg:G,sam:S}}
 if(at==='toast'){const Y=690,wl=c.createLinearGradient(0,0,0,Y);wl.addColorStop(0,'#2c2a6b');wl.addColorStop(1,'#5f4f9f');c.fillStyle=wl;c.fillRect(0,0,W,Y);c.fillStyle='rgba(255,255,255,.04)';for(let x=0;x<W;x+=160)c.fillRect(x,0,80,Y);c.fillStyle='#6b4431';c.fillRect(0,Y,W,H);c.fillStyle='#8a5a3e';c.fillRect(0,Y,W,24);
  const beam=(x0,w,alt,len,col)=>{const r=alt*Math.PI/180,dx=-Math.cos(r)*len,dy=-Math.sin(r)*len,y=Y-54;const q=c.createLinearGradient(x0+dx,y+dy,x0,y);q.addColorStop(0,'rgba(255,225,120,.9)');q.addColorStop(1,col);c.fillStyle=q;c.beginPath();c.moveTo(x0,y);c.lineTo(x0+w,y);const nx=Math.sin(r),ny=-Math.cos(r),b=w*Math.sin(r);/* square end of the beam */c.lineTo(x0+w+dx+0,y+dy);c.lineTo(x0+dx,y+dy);c.fill()};
  const g1=ease(u/.8+(n===10?1:0)),g2=ease((u-1.2)/.8+(n===10?2:0));
  c.save();c.beginPath();c.rect(90,232,520,Y-232);c.clip();c.globalAlpha=g1;beam(250,209,73.4,640,'rgba(255,225,120,.75)');c.restore();
  c.save();c.beginPath();c.rect(690,232,760,Y-232);c.clip();c.globalAlpha=g2;beam(960,446,26.6,1200,'rgba(255,225,120,.34)');c.restore();
  K.toast(c,250,Y,209,58*g1);K.toast(c,960,Y,219,27*g2);K.toast(c,1187,Y,219,27*g2);
  K.text(c,'June noon',355,146,48,'#ffe07a');K.text(c,'high Sun',355,200,38);K.text(c,'December noon',1070,146,48,'#bfe0ff');K.text(c,'low Sun, same beam',1070,200,38);
  K.text(c,'at 40 degrees north',1060,770,34,'#e9dcff');
  return n===9?{greg:{x:1690,y:842,s:.62}}:{sam:{x:1680,y:842,s:.84}}}
 if(at==='space'){K.sky(c,t,'#03061a','#101a4a');const cx=960,cy=400;K.ring(c,cx,cy,600,120,'rgba(140,190,255,.5)',5);K.ball(c,cx+14,cy,110,'#ffcf5a',1.1);K.text(c,'Sun',cx+14,cy+150,44,'#ffe0a0');
  const J=1530,Q=390;for(const[x,d]of[[J,1],[Q,-1]])for(let i=0;i<3;i++){const o=(t*70+i*20)%50;K.arrow(c,cx+d*(190+o)+10,cy-60+i*60,cx+d*(330+o)+10,cy-60+i*60,'#ffd98a',9)}
  K.globe(c,J,cy,92,L,-1,t*.25);K.globe(c,Q,cy,92,L,1,t*.25);K.text(c,'early January',J,190,48,'#bfe0ff');K.text(c,'early July',Q,190,48,'#ffe07a');K.text(c,'91.4 million miles',J,576,42);K.text(c,'94.5 million miles',Q,576,42);
  const e=ease((u-.4)/1);for(const[x,w,l]of[[Q,300,'sunlight'],[J,321,'sunlight: 7% stronger']]){c.fillStyle='#26345e';c.beginPath();c.roundRect(x-165,640,330,34,17);c.fill();c.fillStyle=x===J?'#ffd24a':'#d9a83a';c.beginPath();c.roundRect(x-165,640,Math.max(34,w*e),34,17);c.fill();K.text(c,l,x,712,38,'#ffe0a0')}
  K.text(c,'same lean, all year',cx,620,42,'#ffd27f');K.text(c,'Not to scale',cx,772,28,'#9fb0d8');return{}}
 if(at==='globe'){K.sky(c,t,'#050a26','#27408c');if(ask==='q')K.globe(c,960,880,150,L,-1,t*.5);else{K.globe(c,330,735,46,L,-1,t*.4);K.globe(c,1590,735,46,L,1,t*.4);K.text(c,'whole-Earth average:',960,702,42);K.text(c,'July is about 4°F warmer than January',960,758,48,'#ffd27f')}return{}}
 // bye: a flashlight over graph paper on a beach table
 K.beach(c,t,true);const s=since('bye'),a=(90-60*(.5-.5*Math.cos(s*1.25)))*Math.PI/180,X=960,Y=640,d=300,rx=84/Math.sin(a),lx=X-Math.cos(a)*d,ly=Y-Math.sin(a)*d;
 c.fillStyle='#5b3a2b';c.fillRect(600,Y+20,26,190);c.fillRect(1294,Y+20,26,190);c.fillStyle='#8a5a3e';c.beginPath();c.moveTo(600,Y-62);c.lineTo(1320,Y-62);c.lineTo(1385,Y+70);c.lineTo(535,Y+70);c.fill();c.fillStyle='#6b4431';c.fillRect(535,Y+70,850,24);
 const P=(i,j)=>{const v=j/5,y=Y-46+100*v,h=300+38*v;return[X-h+2*h*i/16,y]};c.fillStyle='#e6ecf7';c.beginPath();c.moveTo(...P(0,0));c.lineTo(...P(16,0));c.lineTo(...P(16,5));c.lineTo(...P(0,5));c.fill();
 c.fillStyle=`rgba(255,214,70,${.95*Math.sin(a)})`;c.beginPath();c.ellipse(X,Y+2,rx,34,0,0,7);c.fill();c.strokeStyle='rgba(50,90,160,.6)';c.lineWidth=2.5;for(let i=0;i<=16;i++){c.beginPath();c.moveTo(...P(i,0));c.lineTo(...P(i,5));c.stroke()}for(let j=0;j<=5;j++){c.beginPath();c.moveTo(...P(0,j));c.lineTo(...P(16,j));c.stroke()}
 const nx=-Math.sin(a)*40,ny=Math.cos(a)*40;c.fillStyle=`rgba(255,235,150,${.2+.25*Math.sin(a)})`;c.beginPath();c.moveTo(lx+nx,ly+ny);c.lineTo(X-rx,Y+2);c.lineTo(X+rx,Y+2);c.lineTo(lx-nx,ly-ny);c.fill();K.torch(c,lx,ly,a,.9);
 const lo=a<.95;K.text(c,lo?'low light: stretched and dim':'straight down: small and bright',X,125,48,lo?'#bfe0ff':'#ffe07a');
 return{greg:{x:330,y:838,s:.64},sam:{x:1620,y:842,s:.92}}}};
