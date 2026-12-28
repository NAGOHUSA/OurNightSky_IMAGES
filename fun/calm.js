
/* Calm layout (preview): ?calm=1. One card at a time: a fact, a verse, a fact, a QR code. */
if(qs.get('calm')&&MODE==='stream'){const B=document.body.classList,BIG=new Set(['windows','gallery','meteor','metcam','scope']),C=['one-f','one-v','one-f','one-q'];B.add('calm');
  const t0=Date.now(),only=qs.get('calmcard');
  const tick=()=>{B.toggle('cbig',BIG.has(curScene));const k=only||C[Math.floor((Date.now()-t0)/40000)%C.length];['one-f','one-v','one-q'].forEach(x=>B.toggle(x,x===k))};tick();setInterval(tick,250)}
