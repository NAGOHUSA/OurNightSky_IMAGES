
/* Calm layout, the normal look since 2026-12-27 (?calm=0 shows the old one). One card at a time: a fact, a verse, a fact, a QR code.
   ONE timer for that card (Greg, 2026-12-28: "rotates too fast... jumpy between tiles"). Facts, verses and codes only change here, when their turn comes, never while they are being read.
   Viewers' messages, Greg & Sam's lines, votes and trivia ask cardHold() first and wait. After any of them a fresh card starts with its full time. ?calmlog=1 prints every change. */
if(calmOn){const B=document.body.classList,BIG=new Set(['windows','gallery','meteor','metcam','scope','lesson']),C=['one-f','one-v','one-f','one-q'],only=qs.get('calmcard');B.add('calm');
  let sw=0,i=-1,own='',since=0,need=0,want='';
  const card=()=>{let k=only||want||C[++i%C.length];want='';if(k==='one-f'){const f=ltFacts();if(f.length)ltTick();else k='one-v'}if(k==='one-v')verse();if(k==='one-q')qcard();
    // a code changes behind an empty card (qcard fades for 0.8 s), so the old one never flashes up
    B.remove('one-f','one-v','one-q');clearTimeout(sw);sw=setTimeout(()=>B.add(k),k==='one-q'?900:250);need=k==='one-q'?30e3:k==='one-v'?readMs($('vq').textContent,25,40):22e3;since=Date.now();if(qs.has('calmlog'))console.log('card',k,need)};
  const look=()=>{const o=B.contains('chat-on')?'chat':B.contains('camtalk')?'cam':B.contains('game-on')&&!B.contains('quiz-on')?'game':'idle';
    if(o!==own){own=o;since=Date.now();need=o==='game'?45e3:0;if(o==='idle')card();else{clearTimeout(sw);B.remove('one-f','one-v','one-q');if(qs.has('calmlog'))console.log('card',o)}}else if(o==='idle'&&Date.now()-since>=need&&!chatQ.length)card()};
  cardHold=()=>{if(!up)return 2000;look();return own==='game'||own==='idle'?Math.max(0,need-(Date.now()-since)):0};cardVerse=()=>{want='one-v'};
  const tick=()=>{B.toggle('cbig',BIG.has(curScene)&&!B.contains('duo'));B.toggle('skc',B.contains('mw-on')&&!['duo','met-on','find-on','brk-on'].some(x=>B.contains(x))&&!(B.contains('scope-live')&&!B.contains('scope-on')&&!B.contains('quiz-on')));if(up)look()};let up=false;tick();setInterval(tick,250);
  setTimeout(()=>{up=true;look()},1500)}   // not sooner: the rest of the page's script has not run yet
