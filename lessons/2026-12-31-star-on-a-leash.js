const LESSON={title:'The Star on a Leash',
about:'Greg is the star, Sam is the planet, and the leash is gravity. A slippery way to see how a wobble gives away a hidden world.',
idea:'A planet does not simply circle its star. Both circle a shared balance point, and because the star is far heavier, its own circle is tiny. We usually cannot see the planet in the glare, but we can measure the star moving toward us and away from us, because its light shifts very slightly bluer and then redder. In 1995 Michel Mayor and Didier Queloz used this to find 51 Pegasi b, the first planet known around another Sun-like star. It swings its star back and forth at up to about 125 miles an hour, once every 4.2 days.',
tryit:'Push a big lump of modeling clay on one end of a pencil and a small lump on the other. Tie a string around the pencil and slide it until the pencil hangs level, then twist the string and let go. The small lump swings around a big circle, and the big lump makes a little one. The string marks the balance point.',
thumb:{t:47,words:["Who's","pulling?"],y:70,size:172,align:'right',front:true},
beats:[
 {at:'title',who:'s',text:"Greg, that star can't hold still. I can relate."},
 {at:'wobble',who:'g',text:"Something we can't see is pulling on it, Sam."},
 {at:'wobble',who:'s',text:'Something invisible put a leash on a star?'},
 {at:'skate',who:'g',text:"Pretty much! Let's skate it. I'm the star, and you're the planet."},
 {at:'skate',who:'s',text:"Finally, a walk where I'm in charge."},
 {at:'skate',who:'g',text:'Whoa! You make a big circle, but you drag me around a little one!'},
 {at:'skate',who:'s',text:"You're heavier, so you move less. That's physics, not an insult."},
 {at:'skate',who:'g',text:"Now hide Sam. You can tell he's still there, because I'm still wobbling!"},
 {at:'space',who:'g',text:"Most planets are lost in their star's glare, so we watch the star instead."},
 {at:'space',who:'g',text:'Coming toward us, its light shifts a hair bluer. Going away, a hair redder.'},
 {at:'space',who:'g',text:'In 1995, the star 51 Pegasi was caught swinging back and forth at 125 miles an hour.'},
 {at:'space',who:'g',text:'The culprit was a giant planet. Its whole year lasts 4.2 days!'},
 {at:'space',who:'s',text:"A birthday every four days? I'm moving there."},
 {ask:'q',at:'space',sec:9},
 {ask:'a',at:'space',who:'g',text:'A tortoise! About 0.2 miles an hour. Small planets are hard to catch this way.'},
 {at:'bye',who:'s',text:'Try it: a big and a small lump of clay on a pencil. Hang it and spin!',happy:true},
 {at:'bye',who:'g',text:'Watch the big one wobble. Keep looking up!',happy:true}],
ask:{q:'Earth tugs on the Sun too. How fast does that make the Sun move?',options:['A race car','A tortoise','A city bus'],right:1},
scene({t,u,n,at,ask,since,c,f}){
 const waist=G=>{const r=(G.lean||0)*Math.PI/180,x=0,y=-262*G.s;return[G.x+x*Math.cos(r)-y*Math.sin(r),G.y+x*Math.sin(r)+y*Math.cos(r)]};
 if(window.TH){K.sky(c,t,'#12041f','#4b1546');
  const sx=560,sy=560,r=430;K.ball(c,sx,sy,r,'#ffb52e',.45);c.save();c.beginPath();c.arc(sx,sy,r,0,7);c.clip();c.globalAlpha=.35;for(const[a,b,q]of[[330,330,70],[700,300,46],[420,760,90],[760,850,60],[240,560,40]]){c.fillStyle='#ff7a1a';c.beginPath();c.arc(a,b,q,0,7);c.fill()};c.globalAlpha=1;c.strokeStyle='#5d1512';c.lineWidth=92;c.beginPath();c.ellipse(sx,sy-20,r+20,150,0,-.35,Math.PI+.35);c.stroke();c.strokeStyle='#ff4a3d';c.lineWidth=74;c.stroke();c.restore();
  K.ball(f,sx+330,sy+92,44,'#ffe07a');K.leash(f,sx+372,sy+95,1505,705,0,'#ff4a3d',24);K.ball(c,1600,1090,215,'#4a3f7a');
  return{sam:{x:1600,y:905,s:1,lean:14}}}
 if(at==='title'||at==='wobble'){K.sky(c,t,'#0a0826','#3a2f78');K.rink(c,t,640);
  const w=t*2.6,X=960,Y=at==='title'?330:290;K.ring(c,X,Y,46,18,'rgba(255,255,255,.5)',4,[10,10]);K.ball(c,X+Math.cos(w)*46,Y+Math.sin(w)*18,at==='title'?40:52,'#ffd98a',1.4);
  if(at==='wobble'){K.text(c,'wobble',X-190,Y,46,'#ffd27f');K.text(c,'wobble',X+190,Y,46,'#ffd27f');if(n>=2){const a=X-Math.cos(w)*46,q=X+Math.cos(w)*46;K.text(c,'?',960-Math.cos(w)*300,Y+130-Math.sin(w)*20,90,'#ff8f7a')}}
  return{greg:{x:440,y:836,s:.64},sam:{x:1470,y:840,s:.92}}}
 if(at==='skate'){const s=since('skate'),go=ease((s-3.2)/2.5),w=2.75-Math.max(0,s-3.2)*1.25*(.4+.6*go),cx=960,cy=715;K.sky(c,t,'#0a0826','#3a2f78');K.rink(c,t,560);
  K.ring(c,cx,cy,600,92,'rgba(30,70,130,.55)',6);K.ring(c,cx,cy,150,26,'rgba(200,60,40,.85)',7,[12,12]);
  c.strokeStyle='#17305e';c.lineWidth=8;c.beginPath();c.moveTo(cx-16,cy-9);c.lineTo(cx+16,cy+9);c.moveTo(cx+16,cy-9);c.lineTo(cx-16,cy+9);c.stroke();
  const C=Math.cos(w),D=Math.sin(w),S={x:cx+C*600,y:cy+D*92+20,s:.72*(1+.16*D),z:D>0?5:1,lean:C*8*go},G={x:cx-C*150,y:cy-D*26+20,s:.6,z:3,still:true,lean:-C*13*go};
  const [hx,hy]=waist(G),hid=n===7?ease(u/1):0,px=S.x-C*75*S.s,py=S.y-185*S.s,F=Math.abs(S.x-G.x)>300;
  K.leash(D>0&&F?f:c,hx,hy,px,py,70*(1-go)+6);if(D<=0||F){f.save();f.translate(hx,hy);f.rotate(G.lean*Math.PI/180);f.fillStyle='#5d1512';f.fillRect(-73*G.s,-15*G.s,146*G.s,30*G.s);f.fillStyle='#ff5a4e';f.fillRect(-70*G.s,-11*G.s,140*G.s,22*G.s);f.restore()}
  if(hid){S.a=1-hid;f.globalAlpha=hid;f.strokeStyle='#17305e';f.lineWidth=6;f.setLineDash([14,14]);f.beginPath();f.arc(px,py,62,0,7);f.stroke();f.setLineDash([]);f.globalAlpha=1;K.text(f,'?',px,py+4,84,'#ffd27f')}
  if(n>=5&&n<7){K.text(f,'planet: big circle',300,236,46,'#bfe0ff');K.text(f,'star: little circle',1610,236,46,'#ffb8a8')}
  if(n===7)K.text(f,'still wobbling!',1600,236,50,'#ffb8a8');
  return{greg:G,sam:S}}
 if(at==='space'){const s=since('space'),w=s*1.25,big=1-ease((s-5.6)/.6),cx=960,cy=285+130*big,C=Math.cos(w),D=Math.sin(w);K.sky(c,t,'#03061a','#1b1145');
  // the star comes toward us while C > 0 (its depth grows), and moves away while C < 0
  const mix=(a,b,k)=>a.map((v,i)=>Math.round(lerp(v,b[i],k))),col=`rgb(${mix([255,214,110],C>0?[150,195,255]:[255,120,80],Math.abs(C)*(n>=9?.75:0))})`;
  K.ring(c,cx,cy,520,86,'rgba(255,255,255,.22)',4);
  const star=()=>K.ball(c,cx+C*42,cy+D*12,104+50*big,col,1.1),pl=()=>K.ball(c,cx-C*520,cy-D*86,(30+8*big)*(1-.15*D),n>=11?'#e08a5a':'#4a4468');if(D<0){star();pl()}else{pl();star()}
  if(ask)return{};
  if(n===8&&Math.abs(C)>.5){K.text(c,"planet, lost in the glare",cx-C*520,cy-D*86+(D<0?78:-74),38,'#b7b0dc');}
  if(n===9){c.fillStyle='rgba(6,12,36,.88)';c.beginPath();c.roundRect(360,510,1200,280,30);c.fill();K.text(c,"The star's light, spread into colors",400,552,38,'#c9d6f2','left');K.spectrum(c,420,618,1080,96,-C*30);
   K.text(c,C>0?'toward us: bluer':'away from us: redder',1520,552,40,C>0?'#9cc8ff':'#ff9d7a','right');K.text(c,'Shift greatly exaggerated. Not to scale.',400,756,28,'#9fb0d8','left')}
  if(n>=10){c.fillStyle='rgba(6,12,36,.88)';c.beginPath();c.roundRect(360,470,1200,320,30);c.fill();K.text(c,'51 Pegasi, about 50 light-years away',400,510,38,'#c9d6f2','left');
   const Y=v=>665-Math.cos(v)*66,X0=600,X1=1500,span=12.5;c.strokeStyle='rgba(255,255,255,.25)';c.lineWidth=3;c.beginPath();c.moveTo(X0,665);c.lineTo(X1,665);c.stroke();K.text(c,'toward us',X0-24,604,34,'#9cc8ff','right');K.text(c,'away',X0-24,728,34,'#ff9d7a','right');
   c.strokeStyle='#ffd27f';c.lineWidth=9;c.lineJoin='round';c.beginPath();for(let x=X0;x<=X1;x+=5){const v=w-(X1-x)/(X1-X0)*span;x>X0?c.lineTo(x,Y(v)):c.moveTo(x,Y(v))}c.stroke();K.ball(c,X1,Y(w),15,'#fff');
   if(n===10)K.text(c,'125 miles an hour',1520,510,42,'#ffd27f','right');
   else{const m=Math.floor(w/(2*Math.PI))*2*Math.PI,xx=v=>X1-(w-v)/span*(X1-X0),b=xx(m),a=xx(m-2*Math.PI);if(a>X0){c.strokeStyle='#7fe3d0';c.lineWidth=5;c.beginPath();c.moveTo(a,592);c.lineTo(a,576);c.lineTo(b,576);c.lineTo(b,592);c.stroke()}K.text(c,'one lap: 4.2 days',1520,510,42,'#7fe3d0','right')}
   K.text(c,'Not to scale',1520,758,28,'#9fb0d8','right')}
  return n===12?{sam:{x:215,y:838,s:.68}}:{}}
 // bye: the clay and pencil spinner, hanging from its string
 K.sky(c,t,'#0a0826','#3a2f78');K.rink(c,t,640);const w=t*2.2,C=Math.cos(w),D=Math.sin(w),X=960,Y=430;c.strokeStyle='#fff';c.lineWidth=6;c.beginPath();c.moveTo(X,120);c.lineTo(X,Y);c.stroke();K.ring(c,X,Y,270,40,'rgba(255,255,255,.35)',4);K.ring(c,X,Y,70,11,'rgba(255,184,168,.8)',4,[8,8]);
 const big=()=>K.ball(c,X-C*70,Y-D*11,62,'#ff8f5a'),sm=()=>K.ball(c,X+C*270,Y+D*40,27,'#7fe3d0'),pen=()=>{c.strokeStyle='#f2c14e';c.lineWidth=20;c.lineCap='round';c.beginPath();c.moveTo(X-C*70,Y-D*11);c.lineTo(X+C*270,Y+D*40);c.stroke()};if(D>0){big();pen();sm()}else{sm();pen();big()}
 K.text(c,'the string marks the balance point',X,Y+130,38,'#ffd27f');
 return{greg:{x:400,y:836,s:.66},sam:{x:1530,y:842,s:.95}}}};
