// Coming Up in the Sky. Static screen; renders only when shown or when its view changes.
// Preview: ?scene=skycal&skyview=week or &skyview=month
(function(){
 const D=ONS_SKY_EVENTS,box=document.getElementById('skycal');
 if(!box)return;
 const $=id=>document.getElementById(id);
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const fmt=(o,tz='UTC')=>new Intl.DateTimeFormat('en-US',Object.assign({timeZone:tz},o));
 const dayFmt=new Intl.DateTimeFormat('en-CA',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit'});
 const clockFmt=fmt({hour:'numeric',minute:'2-digit'},'America/New_York');
 const h24=fmt({hour:'2-digit',minute:'2-digit',hourCycle:'h23'},'America/New_York');
 const labelFmt=fmt({month:'short',day:'numeric'}),weekFmt=fmt({weekday:'short'}),monthFmt=fmt({month:'short'});
 const dt=d=>new Date(d+'T12:00:00Z');
 function add(d,n){const x=dt(d);x.setUTCDate(x.getUTCDate()+n);return x.toISOString().slice(0,10)}
 function today(ms=+NOW()){const p={};dayFmt.formatToParts(new Date(ms)).forEach(x=>p[x.type]=x.value);return p.year+'-'+p.month+'-'+p.day}
 const label=d=>labelFmt.format(dt(d));
 const start=e=>e.utc?today(Date.parse(e.utc)):e.date;
 const finish=e=>e.end||start(e);
 const clock24=s=>h24.format(new Date(s)).replace(':','');
 const paths={
  meteor:'<path d="M4 20 16 8M10 21 21 10M3 13 11 5"/><circle cx="17.5" cy="6.5" r="3"/>',
  planet:'<circle cx="12" cy="12" r="6"/><path d="M7 9C-1 13 2 19 9 17c6-2 14-8 12-11-1-2-5-1-8 0"/>',
  eclipse:'<circle cx="12" cy="12" r="8"/><circle cx="15" cy="10" r="6" fill="#0c142c"/>',
  comet:'<circle cx="8" cy="16" r="4"/><path d="M6 12 15 2M10 13l11-9M12 17l9-5"/>',
  launch:'<path d="M9 15c-1-5 3-11 11-12-1 8-7 12-12 11ZM9 15l-3 3 0 3 3 0 3-3M8 9H4l-2 5 5 1M15 16v4l-5 2-1-5"/>',
  mission:'<rect x="9" y="8" width="6" height="8" rx="1"/><path d="M2 8h5v8H2zM17 8h5v8h-5zM7 12h10M12 8V4m-2 0h4"/>',
  spacewalk:'<circle cx="12" cy="7" r="4"/><path d="M8 12h8l3 5M8 12l-4 4m5-3-1 8m7-9 1 9"/>',
  astro:'<path d="m12 3 2.7 5.8 6.3.8-4.6 4.4 1.2 6.3L12 17.2l-5.6 3.1 1.2-6.3L3 9.6l6.3-.8Z"/>',
  club:'<path d="m4 15 13-8 3 5-13 8zM12 12l-3 9m3-9 5 9"/>'
 };
 function icon(e){
  let p=paths[e.type]||paths.astro;
  if(e.type==='moon'){
   const fill=e.phase==='full'?'<circle cx="12" cy="12" r="9" fill="#ffe7a6"/>':
    e.phase==='first'?'<path d="M12 3a9 9 0 0 1 0 18Z" fill="#ffe7a6"/>':
    e.phase==='last'?'<path d="M12 3a9 9 0 0 0 0 18Z" fill="#ffe7a6"/>':'';
   p='<circle cx="12" cy="12" r="9"/>'+fill;
  }
  return '<svg class="skcIcon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+p+'</svg>';
 }
 const rank=(a,b)=>(b.priority||0)-(a.priority||0)||start(a).localeCompare(start(b));
 function order(e){return e.utc?clock24(e.utc):/Before dawn|Before sunrise/.test(e.when||'')?'0600':/After midnight/.test(e.when||'')?'0000':'1800'}
 function chrono(a,b){return (a._day||start(a)).localeCompare(b._day||start(b))||order(a).localeCompare(order(b))||rank(a,b)}
 function when(e){
  if(e.monthOnly)return 'NET';
  let s=e.when||(e.utc?clockFmt.format(new Date(e.utc)):'');
  if(e.type==='launch')s='NET'+(s?' '+s:'');
  return s;
 }
 const active=t=>D.events.filter(e=>finish(e)>=t);
 function highlight(t,ms){
  const h=+clock24(new Date(ms).toISOString()).slice(0,2);
  const L=D.events.filter(e=>!e.monthOnly&&start(e)<=t&&finish(e)>=t);
  if(h<5){
   const early=L.filter(e=>/Before dawn|Before sunrise|After midnight/.test(e.when||'')).sort(rank);
   if(early.length)return {e:early[0],day:t,tag:'THIS MORNING'};
  }
  const night=L.filter(e=>e.night).sort(rank);
  if(night.length)return {e:night[0],day:t,tag:'TONIGHT'};
  return null;
 }
 function fallback(t){
  const m=+t.slice(5,7);
  if(m===12||m<=2)return 'Find Orion after dark.';
  if(m===3)return 'Look for Jupiter and Mars after dark.';
  return 'Look up at the stars after dark.';
 }
 function item(e,h,monthly){
  const hi=h&&h.e===e,time=when(e);
  return '<div class="'+(monthly?'skcMonthItem':'skcItem')+' skc-'+esc(e.type)+(hi?' skcHi':'')+'">'+
   (monthly?'<div class="skcMonthDate">'+esc(e.monthOnly?monthFmt.format(dt(e.date)):label(e._day))+'</div>':'')+
   icon(e)+'<div class="skcLine"><b>'+esc(e.title)+'</b>'+(time?'<time>'+esc(time)+'</time>':'')+
   '<span>'+esc(e.detail)+'</span>'+(hi&&!monthly?'<em class="skcBadge">'+h.tag+'</em>':'')+'</div></div>';
 }
 let view='week',timer=0,midnight=0;
 function render(v){
  view=v;
  const ms=+NOW(),t=today(ms),L=active(t),h=highlight(t,ms),days=v==='week'?7:60;
  $('skcWeekTab').classList.toggle('skcOn',v==='week');
  $('skcMonthTab').classList.toggle('skcOn',v==='month');
  $('skcRange').textContent=label(t)+' to '+label(add(t,days-1))+' · All times ET';
  const body=$('skcBody');
  if(v==='week'){
   const list=[];
   for(let i=0;i<7;i++){
    const d=add(t,i),all=L.filter(e=>!e.monthOnly&&(start(e)<t?t:start(e))===d).sort(rank);
    if(h&&h.day===d){const k=all.indexOf(h.e);if(k>0){all.splice(k,1);all.unshift(h.e)}}
    list.push({d:d,all:all,n:all.length?1:0});
   }
   let used=7;
   while(used<14){
    let best=-1;
    for(let i=0;i<7;i++){
     const x=list[i];
     if(x.n<Math.min(3,x.all.length)&&(best<0||(x.all[x.n].priority||0)>(list[best].all[list[best].n].priority||0)))best=i;
    }
    if(best<0)break;
    list[best].n++;used++;
   }
   body.className='skcWeek';
   body.innerHTML=list.map((x,i)=>{
    const shown=x.all.slice(0,x.n).sort((a,b)=>order(a).localeCompare(order(b))),more=x.all.length-shown.length;
    const extra=[i===0?'Today':'',more?'+'+more+' more':''].filter(Boolean).join(' ');
    return '<div class="skcDay'+(h&&h.day===x.d?' skcDayHi':'')+'" style="flex:'+Math.max(1,shown.length)+' 1 0"><div class="skcDayDate"><b>'+
     esc(weekFmt.format(dt(x.d))+' '+label(x.d))+'</b>'+(extra?'<small>'+esc(extra)+'</small>':'')+'</div><div class="skcDayEvents">'+
     (shown.length?shown.map(e=>item(e,h,false)).join(''):'<div class="skcQuiet">No major event listed <span>· Enjoy the night sky after dark</span></div>')+'</div></div>';
   }).join('');
  }else{
   const end=add(t,59);
   const range=L.filter(e=>(start(e)<t?t:start(e))<=end&&!e.weeklyOnly);
   const moons=range.filter(e=>e.type==='moon').sort(chrono);
   const groups=[[],[]];
   range.filter(e=>e.type!=='moon').forEach(e=>{const d=start(e)<t?t:start(e);groups[d<add(t,30)?0:1].push(Object.assign({},e,{_day:d,_orig:e}))});
   groups.forEach(g=>g.sort(rank));
   const counts=[Math.min(11,groups[0].length),Math.min(11,groups[1].length)];
   while(counts[0]+counts[1]<22){
    const c=counts[0]<groups[0].length&&counts[0]<12?0:counts[1]<groups[1].length&&counts[1]<12?1:-1;
    if(c<0)break;
    counts[c]++;
   }
   const names={new:'New Moon',first:'First quarter',full:'Full Moon',last:'Last quarter'};
   let html='<div class="skcMoons" style="grid-template-columns:repeat('+Math.max(1,moons.length)+',minmax(0,1fr))">'+
    (moons.length?moons.map(e=>'<div class="skcMoon skc-moon'+(h&&h.e===e?' skcHi':'')+'"><div class="skcMoonTop">'+icon(e)+'<span>'+esc(names[e.phase]||e.title)+'</span></div><div class="skcMoonBottom"><b>'+esc(label(start(e)))+'</b><time>'+esc(when(e))+'</time></div></div>').join(''):'<div class="skcQuiet">No Moon phases listed yet.</div>')+
    '</div><div class="skcPeriods">';
   for(let c=0;c<2;c++){
    const picked=groups[c].slice(0,counts[c]).sort(chrono),more=groups[c].length-picked.length;
    html+='<div class="skcPeriod"><div class="skcPeriodHead"><b>'+esc(label(add(t,c*30))+' to '+label(add(t,c*30+29)))+'</b>'+
     (more?'<span>+'+more+' more events</span>':'')+'</div><div class="skcPeriodList">'+
     (picked.length?picked.map(e=>item(e,h&&h.e===e._orig?{e:e,tag:h.tag}:null,true)).join(''):'<div class="skcQuiet">No major events listed yet.</div>')+'</div></div>';
   }
   body.className='skcMonth';body.innerHTML=html+'</div>';
  }
  $('skcHighlight').innerHTML=h?'<b>'+h.tag+': '+esc(h.e.title)+'</b>':'<b>TONIGHT:</b> '+esc(fallback(t));
  const end=add(t,days-1);
  $('skcNote').textContent=(end>D.through?'Calendar checked through '+label(D.through)+' · ':'')+'NET = no earlier than · Sky viewing, weather permitting';
 }
 function stop(){clearTimeout(timer);clearTimeout(midnight);timer=midnight=0}
 function showView(n){
  stop();
  if(n!=='skycal')return;
  const forced=qs.get('skyview');
  render(forced==='month'?'month':'week');
  if(forced!=='week'&&forced!=='month'){
   const len=(SCN.find(x=>x[0]==='skycal')||['skycal',56])[1];
   timer=setTimeout(()=>{if(curScene==='skycal')render('month')},len*500);
  }
  const t=today(),ms=+NOW();let lo=ms,hi=ms+26*3600e3;
  while(hi-lo>1000){const mid=Math.floor((lo+hi)/2);if(today(mid)===t)lo=mid;else hi=mid}
  if(hi-ms<120000)midnight=setTimeout(()=>{if(curScene==='skycal')render(view)},hi-ms+100);
 }
 window.skycalShow=showView;
 window.skycalOK=()=>active(today()).length>0;
})();
