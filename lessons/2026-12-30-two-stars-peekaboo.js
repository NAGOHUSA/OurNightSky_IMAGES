const LESSON={title:'Two Stars Playing Peekaboo',
about:'One star, or two? Greg and Sam grab lanterns to show how a dip in starlight gives away a hidden pair.',
idea:'Some points of light are really two stars circling each other. When one passes in front, the light drops for a while. Astronomers call the pair an eclipsing binary. Our own search flagged one, TIC 49824041: its light dips about every 3.43 days, but the pair takes 6.86 days to go around, so there are two dips every lap. The eclipses are still a candidate, not yet in an official catalog.',
tryit:'Two people walk slowly in a circle in a dim room, each holding a flashlight pointed toward you at chest height. Watch from one side and count how often one light gets blocked in a full lap. Keep the lights out of everyone\'s eyes.',
thumb:{t:45,words:['Not a planet'],y:850,size:165,align:'left',front:true},
beats:[
 {at:'title',who:'s',text:'Greg! That star just winked at me!'},
 {at:'wink',who:'g',text:'Good eye, Sam! Its light drops a tiny bit, again and again.'},
 {at:'wink',who:'s',text:'Is somebody flipping the switch?'},
 {at:'walk',who:'g',text:"Let's act it out! Grab a lantern and walk in a circle with me."},
 {at:'walk',who:'g',text:'From far away you see two lights. Now watch the light bar.'},
 {at:'walk',who:'s',text:'Hey! You walked right in front of my lantern!'},
 {at:'walk',who:'g',text:'Yes! The light drops. Half a lap later, you block mine.'},
 {at:'walk',who:'s',text:"One lap, two dips. I'm great at dips. Especially cheese."},
 {at:'space',who:'g',text:"In space, two stars can do the same dance. It's called an eclipsing binary."},
 {at:'space',who:'g',text:'Our own search flagged one. The light dipped every 3.43 days. A planet?'},
 {at:'space',who:'g',text:'No! One full lap takes 6.86 days, with two dips each time. Two stars!'},
 {ask:'q',at:'space',sec:9},
 {ask:'a',at:'space',who:'g',text:'One! A planet makes no light of its own, so we notice when it crosses in front.'},
 {at:'bye',who:'s',text:'Try it tonight! Two flashlights, two people, one dark room.',happy:true},
 {at:'bye',who:'g',text:'And count the dips! Keep looking up!',happy:true}],
ask:{q:'If a PLANET circles one star, how many big dips do we see each trip?',options:['One','Two','Ten'],right:0},
scene({t,u,n,at,ask,since,c,f}){
 if(at==='title'||at==='wink'){K.sky(c,t);K.ground(c);const d=(t%2.4)<.45?.35:1;K.ball(c,960,at==='title'?500:330,34*(.7+.3*d),d<1?'#8d7a48':'#ffe9a8',1.6*d);if(at==='wink'){if(d<1)K.text(f,'wink!',1090,300,56,'#ffd27f');K.text(f,'Light you see',960,440,44);K.bar(f,700,500,520,40,d<1?.8:1)}
  return{greg:{x:400,y:832,s:.7},sam:{x:1500,y:850,s:.95}}}
 if(at==='walk'){const s=since('walk'),w=s*.95+1.69,cx=960,cy=640,rx=520,ry=70,A=a=>({x:cx+Math.cos(a)*rx,d:Math.sin(a)});K.sky(c,t,'#050920','#16285e');K.ground(c,560,'#17403c','#103230');K.ring(c,cx,cy+110,rx,ry);
  const g=A(w),q=A(w+Math.PI),near=Math.abs(g.x-q.x),hid=near<250,k=hid?1-.5*ease((250-near)/110):1,P=(o,h)=>({x:o.x,y:cy+110+o.d*ry,s:h*(1+.12*o.d),z:o.d>0?5:1,still:false}),G=P(g,.62),S=P(q,.92);
  const lan=(o,off,col)=>K.lantern(f,o.x,o.y-off*o.s,1.05*(1+.12*(o.z===5?1:-1)*.5),col);
  const L=[[g,G,300,'#ffc24d'],[q,S,120,'#9cc8ff']].sort((a,b)=>a[0].d-b[0].d);if(hid&&k<.75)lan(L[1][1],L[1][2],L[1][3]);else L.forEach(l=>lan(l[1],l[2],l[3]));
  if(!window.TH){K.bar(f,760,170,620,48,k,'Light you see');if(k<.75)K.text(f,'DIP!',1500,196,72,'#ff9d5c')}return{greg:G,sam:S}}
 if(window.TH&&at==='space'){K.sky(c,t,'#03061a','#0d1a4a');K.ball(c,1235,330,300,'#9cc8ff',.9);K.ball(c,790,430,365,'#ffc24d',.9);return{sam:{x:1690,y:800,s:.62}}}
 if(at==='space'){const s=since('space'),w=s*1.05+.7;K.sky(c,t,'#03061a','#0d1a4a');const cx=960,cy=300,rx=330,ry=52,r=104,a={x:cx+Math.cos(w)*rx,y:cy+Math.sin(w)*ry,d:Math.sin(w),col:'#ffc24d'},b={x:cx-Math.cos(w)*rx,y:cy-Math.sin(w)*ry,d:-Math.sin(w),col:'#9cc8ff'};
  K.ring(c,cx,cy,rx,ry,'rgba(255,255,255,.2)',4);[a,b].sort((p,q)=>p.d-q.d).forEach(p=>K.ball(c,p.x,p.y,r*(1+.08*p.d),p.col,.8));if(ask)return{};
  const dip=v=>{const D=Math.abs(2*Math.cos(v)*rx);return D<2*r?Math.pow(1-D/(2*r),.8)*110:0};c.fillStyle='rgba(6,12,36,.85)';c.beginPath();c.roundRect(360,480,1200,300,30);c.fill();K.text(c,'Light over time',400,512,38,'#c9d6f2','left');c.strokeStyle='#7fe3d0';c.lineWidth=9;c.lineJoin='round';c.beginPath();for(let x=0;x<=1120;x+=5){const v=w-(1120-x)/1120*9;const y=600+dip(v);x?c.lineTo(400+x,y):c.moveTo(400+x,y)}c.stroke();K.ball(c,1520,600+dip(w),15,'#ffd27f');if(n>=9){const m=n>=10?2:1,q=Math.floor((w-Math.PI/2)/Math.PI),X=j=>400+1120-(w-Math.PI/2-(q-j)*Math.PI)/9*1120,x2=X(0),x1=X(m);if(x1>420){for(const x of[x1,x2]){c.strokeStyle='#ffd27f';c.lineWidth=5;c.beginPath();c.moveTo(x,560);c.lineTo(x,585);c.stroke()}c.beginPath();c.moveTo(x1,572);c.lineTo(x2,572);c.stroke();K.text(c,m===2?'One full lap: 6.86 days':'3.43 days',(x1+x2)/2,532,42,'#ffd27f')}K.text(c,'TIC 49824041, an eclipse candidate',400,750,28,'#9fb0d8','left')}
  K.text(c,'Not to scale',1520,750,28,'#9fb0d8','right');return{}}
 K.sky(c,t);K.ground(c);K.ball(c,1250,300,64,'#ffc24d',1);K.ball(c,1010,300,64,'#9cc8ff',1);
 return{greg:{x:560,y:832,s:.76},sam:{x:1400,y:840,s:1}}}};
