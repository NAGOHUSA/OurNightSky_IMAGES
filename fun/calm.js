
/* Calm layout, the normal look since 2026-12-27 (?calm=0 shows the old one). One card at a time: a fact, a verse, a fact, a QR code. */
if(qs.get('calm')!=='0'&&MODE==='stream'){const B=document.body.classList,BIG=new Set(['windows','gallery','meteor','metcam','scope']),C=['one-f','one-v','one-f','one-q'];B.add('calm');
  const t0=Date.now(),only=qs.get('calmcard');
  const tick=()=>{B.toggle('cbig',BIG.has(curScene)&&!B.contains('duo'));B.toggle('skc',B.contains('mw-on')&&!['duo','met-on','find-on','brk-on'].some(x=>B.contains(x))&&!(B.contains('scope-live')&&!B.contains('scope-on')&&!B.contains('quiz-on')));const k=only||C[Math.floor((Date.now()-t0)/40000)%C.length];['one-f','one-v','one-q'].forEach(x=>B.toggle(x,x===k))};tick();setInterval(tick,250)}
