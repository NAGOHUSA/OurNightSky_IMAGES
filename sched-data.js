// What's on: ONE schedule for the stream (scene `sched`) and live.ournightsky.us (copied by its src/build.py --sync). All times Eastern.
// The iPhone app reads the same facts from data/channel-schedule.json in ONSLIVE: change both together.
// Quiz nights come from SHOW_SETS (games-data.js), so a Saturday without questions is never promised.
var SCHED_LAT=32.46,SCHED_LON=-83.73;
// one-time events: [start (UTC), end (UTC), emoji, title, line]. Past ones drop off by themselves.
var SCHED_SPECIAL=[
 ['2026-12-30T21:00:00Z','2026-12-30T22:00:00Z','🎬','New video: the Quadrantid meteors','The one night to watch, with Greg & Sam'],
 ['2026-12-31T10:00:00Z','2027-01-01T12:00:00Z','🎆','New Year around the world','Fireworks at all 38 midnights on Earth'],
 ['2027-01-03T17:54:00Z','2027-01-03T20:00:00Z','♀️','Venus at greatest morning stretch','Look east before sunrise'],
 ['2027-01-04T01:00:00Z','2027-01-04T10:00:00Z','☄️','Quadrantid meteors: peak night','Watch for them live on the sky camera'],
 ['2027-01-22T12:17:00Z','2027-01-23T04:00:00Z','🌕','Full Moon','Rises around sunset'],
 ['2027-01-24T00:24:00Z','2027-01-24T04:00:00Z','🪐','Moon meets Jupiter','About 1 degree apart, evening of Jan 23 Eastern'],
 ['2027-02-06T15:00:00Z','2027-02-06T19:00:00Z','🌑','Annular solar eclipse','Not visible from the US. Never look at the Sun unprotected'],
 ['2027-02-11T00:29:00Z','2027-02-11T12:00:00Z','🪐','Jupiter at opposition','Up all night, brightest of the year'],
 ['2027-02-19T15:51:00Z','2027-02-20T12:00:00Z','♂️','Mars at opposition','Look that night: it rises at sunset'],
 ['2027-02-20T23:13:00Z','2027-02-21T04:00:00Z','🌕','Full Moon and penumbral eclipse','Gentle shading on the full Moon'],
 ['2027-04-23T01:00:00Z','2027-04-23T10:00:00Z','☄️','Lyrid meteors: peak night','Watch for them live on the sky camera'],
 ['2027-05-06T01:00:00Z','2027-05-06T10:00:00Z','☄️','Eta Aquariid meteors: peak night','Watch for them live on the sky camera'],
 ['2027-08-13T01:00:00Z','2027-08-13T10:00:00Z','☄️','Perseid meteors: peak night','Watch for them live on the sky camera'],
 ['2027-12-14T02:00:00Z','2027-12-14T11:00:00Z','☄️','Geminid meteors: peak night','Watch for them live on the sky camera']];
var SCHED_FMT=null;
function schedEt(ms){SCHED_FMT=SCHED_FMT||new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit',weekday:'short',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'});
  var o={};SCHED_FMT.formatToParts(new Date(ms)).forEach(function(p){o[p.type]=p.value});return {day:o.year+'-'+o.month+'-'+o.day,wd:o.weekday,m:(+o.hour%24)*60+(+o.minute)}}
// minutes after midnight Eastern when the Sun is 8 degrees down in the evening (dark enough for the sky camera), to the nearest 5
function schedDark(ms){var r=Math.PI/180,e=schedEt(ms),t=Date.parse(e.day+'T12:00:00Z'),n=(t-Date.UTC(+e.day.slice(0,4),0,0))/864e5,g=2*Math.PI/365*(n-1),
  q=229.18*(.000075+.001868*Math.cos(g)-.032077*Math.sin(g)-.014615*Math.cos(2*g)-.040849*Math.sin(2*g)),
  d=.006918-.399912*Math.cos(g)+.070257*Math.sin(g)-.006758*Math.cos(2*g)+.000907*Math.sin(2*g)-.002697*Math.cos(3*g)+.00148*Math.sin(3*g),
  h=Math.acos((Math.sin(-8*r)-Math.sin(SCHED_LAT*r)*Math.sin(d))/(Math.cos(SCHED_LAT*r)*Math.cos(d)))/r,utc=720-4*SCHED_LON-q+4*h,off=Math.round((t-Date.parse(e.day+'T'+String(Math.floor(schedEt(t).m/60)).padStart(2,'0')+':00:00Z'))/6e4);
  return Math.round((utc-off)/5)*5}
function schedClock(m){m=(m+1440)%1440;var h=Math.floor(m/60),x=m%60;return (h%12||12)+(x?':'+String(x).padStart(2,'0'):'')+(h<12?' AM':' PM')}
// today's programs: {id,i,t,s,from,to,when,on}. from/to are minutes after midnight Eastern; to may run past 1440.
function schedDay(ms){var e=schedEt(ms),dk=schedDark(ms),quiz=typeof SHOW_SETS==='object'&&SHOW_SETS&&SHOW_SETS[e.day],L=[
  {id:'earth',i:'🌎',t:'Earth Watch',s:'Quakes, storms, volcanoes and oceans, live',from:300,to:dk,when:'5 AM to dark'},
  {id:'myst',i:'🔍',t:'Mystery Object of the Day',s:'It zooms out every hour. Type !guess in chat',from:540,to:1200,when:'9 AM to 8 PM'},
  {id:'cases',i:'☄️',t:'Comet Case Files',s:"News on Greg's possible comets, and again at 7:30 PM if the telescope is off",from:720,to:723,when:'Noon'},
  {id:'joke',i:'😂',t:'Joke of the Day',s:'A new Greg & Sam Short on YouTube',from:900,to:915,when:'3 PM'},
  {id:'meteor',i:'☄️',t:'Meteor Watch',s:"Greg's sky camera, whenever the stars are out",from:dk,to:1740,when:'Dark ('+schedClock(dk)+') to 5 AM'},
  {id:'scope',i:'🔭',t:"Live through Greg's telescope",s:'Clear evenings only, weather permitting',from:Math.max(1110,dk),to:0,when:'About '+schedClock(Math.max(1110,Math.ceil(dk/30)*30))},
  {id:'answer',i:'💡',t:'Mystery Object: the answer',s:'Did you guess it?',from:quiz?1251:1245,to:quiz?1254:1250,when:quiz?'8:51 PM':'8:45 PM'},
  {id:'prayer',i:'🙏',t:'Evening prayer',s:"With today's prayer requests from chat",from:1260,to:1265,when:'9 PM'}];
  if(e.day>='2026-12-30')L.push({id:'lesson',i:'🏮',t:'Greg & Sam Explain',s:'A new lesson each morning, then every hour',from:420,to:dk,when:'7 AM to dark'});
  if(quiz)L.push({id:'quiz',i:'✨',t:'Cosmic Quiz Show',s:quiz.title+': family trivia, live',from:1200,to:1250,when:'8 PM'});
  if(e.wd==='Sun')L.push({id:'week',i:'🎬',t:"This Week's Night Sky",s:'The best of the last seven nights',from:990,to:1005,when:'4:30 PM'});
  L.sort(function(a,b){return a.from-b.from});L.forEach(function(x){x.on=x.to>x.from&&(e.m>=x.from&&e.m<x.to||x.to>1440&&e.m<x.to-1440);x.past=!x.on&&e.m>=Math.max(x.from+5,x.to)&&x.to<=1440&&!(x.id==='scope')});return L}
// what is special in the next `days` days, quiz nights included: {i,t,s,at (ms),on}
function schedSoon(ms,days){var L=[],end=ms+(days||9)*864e5;SCHED_SPECIAL.forEach(function(x){var a=Date.parse(x[0]),b=Date.parse(x[1]);if(b>ms&&a<end)L.push({i:x[2],t:x[3],s:x[4],at:a,on:a<=ms})});
  if(typeof SHOW_SETS==='object'&&SHOW_SETS)for(var k in SHOW_SETS){var a=Date.parse(k+'T20:00:00-05:00');a+=(1200-schedEt(a).m)*6e4;if(a+3e6>ms&&a<end)L.push({i:'✨',t:'Cosmic Quiz Show',s:SHOW_SETS[k].title+': family trivia night',at:a,on:a<=ms})}
  return L.sort(function(a,b){return a.at-b.at})}
