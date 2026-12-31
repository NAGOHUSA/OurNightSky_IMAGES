// Our Night Sky play-along relay (Cloudflare Worker + D1, free plan).
// Phones (via the QR code on the stream) light up the viewer map, report their sky, and vote / answer trivia.
// The stream page polls /api/feed every 5 s. Only city-level places are kept; IPs are never stored (only a daily salted hash for rate limits).
// Shared by the stream page (build.py injects it) and the play-along Worker (play-worker/deploy.py injects it).
// Rounds follow the clock, so the stream and phones always agree on the current game without talking to each other.
var VOTE_POOL=[['sun','The Sun and space weather'],['comet','Comet Hunter'],['voyager','Voyager 1 and 2 right now'],['earth','Earth from deep space'],['nasa','NASA picture of the day'],['roman','Roman Space Telescope'],['gallery','Our Night Sky gallery'],['map','The viewer map'],['south','Southern skies']];
var TRIVIA=[
 ['Which planet is the largest in our solar system?',['Saturn','Jupiter','Neptune'],1,'Jupiter is more than 11 times as wide as Earth.'],
 ['How long does sunlight take to reach Earth?',['About 8 minutes','About 8 seconds','About 8 hours'],0,'Light crosses the 93 million miles in about 8 minutes 20 seconds.'],
 ['Which planet has the most famous rings?',['Uranus','Mars','Saturn'],2,'Saturn\'s rings are mostly ice, some pieces as big as houses.'],
 ['What is the closest star to Earth?',['Proxima Centauri','The Sun','Sirius'],1,'The Sun! The next closest is Proxima Centauri, 4.2 light-years away.'],
 ['What is the brightest star in the night sky?',['Polaris','Sirius','Betelgeuse'],1,'Sirius, the Dog Star, in Canis Major.'],
 ['Which star stays almost still while the sky turns around it?',['Polaris','Vega','Rigel'],0,'Polaris sits almost exactly above Earth\'s north pole.'],
 ['Which planet is called the Red Planet?',['Venus','Mars','Mercury'],1,'Iron oxide (rust) in its dust makes Mars look red.'],
 ['Which planet is the hottest?',['Mercury','Venus','Mars'],1,'Venus: its thick clouds trap heat at about 870 °F.'],
 ['How many days does the Moon take to go through all its phases?',['About 29.5','About 14','About 40'],0,'From new moon to new moon takes about 29.5 days.'],
 ['What causes a solar eclipse?',['Earth\'s shadow on the Moon','The Moon passing in front of the Sun','Clouds on the Sun'],1,'The Moon blocks the Sun. Earth\'s shadow on the Moon is a lunar eclipse.'],
 ['What is a shooting star really?',['A falling star','A tiny bit of space dust burning up','A satellite'],1,'Most meteors are specks of dust smaller than a grain of sand.'],
 ['Which meteor shower peaks every mid-December?',['Perseids','Geminids','Leonids'],1,'The Geminids, one of the best showers of the year.'],
 ['Which meteor shower peaks every August?',['Perseids','Orionids','Lyrids'],0,'The Perseids, from comet Swift-Tuttle.'],
 ['How fast does the space station travel?',['About 500 mph','About 5,000 mph','About 17,500 mph'],2,'It circles Earth about every 90 minutes.'],
 ['What are the northern lights made by?',['Moonlight on ice','Particles from the Sun hitting our air','City lights'],1,'Solar particles guided by Earth\'s magnetic field make the air glow.'],
 ['What is our galaxy called?',['Andromeda','The Milky Way','Triangulum'],1,'The Milky Way holds 100 to 400 billion stars.'],
 ['What is the farthest thing you can see with just your eyes?',['The Andromeda Galaxy','Pluto','The Orion Nebula'],0,'Andromeda is about 2.5 million light-years away.'],
 ['Which spacecraft is the farthest from Earth?',['Voyager 1','New Horizons','Voyager 2'],0,'Voyager 1 launched in 1977 and is in interstellar space.'],
 ['Who were the first people to walk on the Moon?',['Armstrong and Aldrin','Glenn and Shepard','Collins and Lovell'],0,'Neil Armstrong and Buzz Aldrin, Apollo 11, July 1969.'],
 ['What is a light-year?',['A unit of time','A distance','A kind of star'],1,'The distance light travels in a year: about 5.9 trillion miles.'],
 ['Which planet spins on its side?',['Uranus','Jupiter','Mercury'],0,'Uranus is tilted about 98 degrees.'],
 ['What shape is Orion\'s Belt?',['Three stars in a row','A square','A circle of seven stars'],0,'Alnitak, Alnilam and Mintaka.'],
 ['What is the Big Dipper part of?',['Orion','Ursa Major, the Great Bear','Cassiopeia'],1,'Its two end stars point to Polaris.'],
 ['What are the Pleiades?',['A cluster of young stars','A comet','A planet\'s moons'],0,'Also called the Seven Sisters, in Taurus.'],
 ['How many moons does Earth have?',['One','Two','None'],0,'Just one, about 239,000 miles away.'],
 ['Which planet has a storm bigger than Earth?',['Jupiter','Mars','Venus'],0,'The Great Red Spot has raged for centuries.'],
 ['What is the Sun mostly made of?',['Hydrogen and helium','Iron','Oxygen'],0,'About 73% hydrogen and 25% helium.'],
 ['Which way does the Sun rise?',['West','East','North'],1,'Earth spins west to east, so the Sun rises in the east.'],
 ['When is the shortest day of the year in the north?',['June solstice','December solstice','March equinox'],1,'The December solstice, around Dec 21.'],
 ['What is a comet\'s tail made of?',['Fire','Gas and dust pushed by the Sun','Ice crystals in our air'],1,'The tail always points away from the Sun.'],
 ['Which planet is closest to the Sun?',['Venus','Mercury','Earth'],1,'Mercury, a year there lasts 88 days.'],
 ['What do we call a full moon that looks extra big and bright?',['Supermoon','Blue moon','Harvest moon'],0,'A supermoon happens when the Moon is near its closest point.'],
 ['What telescope launched in 2021 sees in infrared?',['Hubble','James Webb','Kepler'],1,'The James Webb Space Telescope.'],
 ['"The heavens declare the glory of God" opens which Psalm?',['Psalm 19','Psalm 23','Psalm 8'],0,'Psalm 19:1.'],
 ['Which book of the Bible mentions the Pleiades and Orion?',['Job','Ruth','Jonah'],0,'Job 38:31: "Can you bind the chains of the Pleiades or loose the cords of Orion?"'],
 ['On which day of creation were the Sun, Moon and stars made, in Genesis 1?',['Day 1','Day 4','Day 7'],1,'Genesis 1:14-19.'],
 ['What guided the wise men to Jesus?',['A star','A comet tail','The northern lights'],0,'Matthew 2:9: the star went before them.'],
 ['How long is a day on Mars?',['About 24.6 hours','About 10 hours','About 3 days'],0,'A Mars day, called a sol, is just a bit longer than ours.'],
 ['What is the solar wind?',['Wind on the Sun\'s surface','A stream of particles from the Sun','Air moving toward the Sun'],1,'It flows past Earth at around 250 to 500 miles a second.'],
 ['Which is bigger?',['The Moon','Pluto','They are the same'],0,'Our Moon is about 1.5 times as wide as Pluto.']];
var ROUND_MS=300000,GAME_EPOCH=Date.UTC(2026,0,1);
function gameRng(n){let a=(n*2654435761)>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296}}
// round n: 'vote' (open 60% of the round), 'trivia' (open 50%), 'board' (leaderboard, nothing to answer)
function roundAt(ms){const sh=showAt(ms);if(sh)return sh;const n=Math.floor((ms-GAME_EPOCH)/ROUND_MS),t0=GAME_EPOCH+n*ROUND_MS,k=['vote','trivia','board'][((n%3)+3)%3];
  const r={n,k,t0,close:t0+(k==='vote'?.6:k==='trivia'?.5:0)*ROUND_MS,end:t0+ROUND_MS};
  if(k==='vote'){const p=VOTE_POOL.slice(),rnd=gameRng(n);for(let i=p.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[p[i],p[j]]=[p[j],p[i]]}r.opts=p.slice(0,3)}
  if(k==='trivia'){const T=TRIVIA[((n*7)%TRIVIA.length+TRIVIA.length)%TRIVIA.length];r.q=T[0];r.opts=T[1];r.a=T[2];r.fact=T[3]}
  return r}
// Spot Sam: Greg's pup Sam sneaks onto the stream at random times. Like the game rounds, his schedule follows the clock,
// so the stream, the chat reader and the phone Worker all agree on when he was on screen.
var SAM_SLOT=480000,SAM_SHOW=26000,SAM_ACTS=['peekL','peekR','trot','rocket','hang','duo','peekL','trot'];
// he shows up in about 4 of every 5 eight-minute windows, and never skips two windows in a row (so the longest wait is about 16 minutes)
// Christmas Eve 2026 (Greg): from 11 AM ET until 7 AM on Christmas Day about 7 of every 10 visits are a sleigh ride worth DOUBLE stars. Only the act changes, never the time.
var SLEIGH_FROM=Date.UTC(2026,11,24,16),SLEIGH_TO=Date.UTC(2026,11,25,12);
function samRaw(n){return gameRng(n*97+13)()<=0.8}
function samAt(n){if(!samRaw(n)&&samRaw(n-1))return null;const t0=GAME_EPOCH+n*SAM_SLOT,r=gameRng(n*97+13);r();
  const start=t0+35000+Math.floor(r()*(SAM_SLOT-100000));const a={n,start,end:start+SAM_SHOW,act:SAM_ACTS[Math.floor(r()*SAM_ACTS.length)],v:r()};
  if(start>=SLEIGH_FROM&&start<SLEIGH_TO&&(r()<.6||n%3===0))a.act='sleigh';return a}
function samMul(a){return a&&a.act==='sleigh'?2:1}
// the appearance a spot at time ms belongs to; grace covers stream delay and chat being read once a minute
function samNear(ms,grace){const n=Math.floor((ms-GAME_EPOCH)/SAM_SLOT);for(const k of[n,n-1]){const a=samAt(k);if(a&&ms>=a.start-3000&&ms<=a.end+grace)return a}return null}
// --- Cosmic Quiz Show: family trivia night inside the stream, Saturdays 8:00 to 8:50 PM Eastern ---
// It only runs on a date that has a question set in SHOW_SETS (add a new set each week; an old set never repeats by itself).
// Slots are 150 s: intro, one slot per question (open 105 s, then the answer), live skywatch, winners.
// A question: [round name, question, options (2 or 3), index of the right one, fun fact, extra clues shown one at a time (optional)].
var SHOW_START=72000,SHOW_SLOT=150,SHOW_OPEN=105,SHOW_FORCE=0,SHOW_FORCE_DAY='',SHOW_FMT=null;
var SHOW_SETS={'2026-12-19':{title:'Christmas Sky Edition',
 qs:[
 ['Kids Round','Which planet is famous for its giant rings?',['Mars','Saturn','Venus'],1,'You can see Saturn tonight, shining in the south after sunset.'],
 ['Kids Round','What is a "shooting star" really?',['A falling star','A bit of space dust burning up','A comet'],1,'Most are smaller than a pea. We call them meteors.'],
 ['Kids Round','How many stars are in Orion\'s Belt?',['2','3','7'],1,'Three in a row. Look east tonight!'],
 ['Kids Round','Which star is closest to Earth?',['The North Star','Sirius','The Sun'],2,'Its light takes about 8 minutes to reach us.'],
 ['Kids Round','About how long does the Moon take to circle Earth?',['One day','About one month','One year'],1,'About 27 days. The word "month" comes from "Moon."'],
 ['Myth vs. Fact','Myth or fact? Winter happens because Earth is farther from the Sun.',['Myth','Fact'],0,'Earth is closest to the Sun in early January. Seasons come from Earth\'s tilt.'],
 ['Myth vs. Fact','Myth or fact? The Moon has a dark side that never sees sunlight.',['Myth','Fact'],0,'The far side gets just as much sunlight. We simply never see it from Earth.'],
 ['Myth vs. Fact','Myth or fact? On Venus, a day is longer than a year.',['Myth','Fact'],1,'Venus spins once in about 243 Earth days and orbits the Sun in about 225.'],
 ['Myth vs. Fact','Myth or fact? Astronauts on the Space Station see about 16 sunrises every day.',['Myth','Fact'],1,'They circle Earth roughly every 90 minutes.'],
 ['Myth vs. Fact','Myth or fact? A supermoon looks twice as big as a normal full Moon.',['Myth','Fact'],0,'At most about 14% wider than the smallest full Moon. See for yourself on December 23.'],
 ['Family Bonus','This week\'s Geminid meteors come from an object named 3200 Phaethon. What is it?',['A comet','An asteroid','A moon'],1,'Most meteor showers come from comets. The Geminids are the famous exception.'],
 ['Family Bonus','About how many Earths could fit inside Jupiter?',['13','130','1,300'],2,'Jupiter rises in the east tonight after 10 PM, right next to Mars.'],
 ['Family Bonus','Monday\'s winter solstice is caused by Earth\'s tilt. How tilted is Earth?',['About 5 degrees','About 23 degrees','About 45 degrees'],1,'23.4 degrees, enough to give us four seasons.'],
 ['Family Bonus','The Pleiades star cluster is also called what?',['The Seven Sisters','The Three Kings','The Big Dipper'],0,'Job 9:9 speaks of the One "who made the Bear and Orion, the Pleiades and the chambers of the south."'],
 ['Mystery Object','Mystery object: I am covered in bright streaks called rays. What am I?',['Mars','The Moon','Mercury'],1,'The rays spread from Tycho, a crater about 100 million years old.',['Something hit me about 100 million years ago.','You see me almost every night.']],
 ['Mystery Object','Mystery object: I glow pink and I am full of gas. What am I?',['The Orion Nebula','The Milky Way','A comet'],0,'The Orion Nebula is a cloud where new stars are forming, about 1,300 light-years away.',['Baby stars are being born inside me.','Find me under three stars in a row.']],
 ['Mystery Object','Mystery object: I am wrapped in blue haze. What am I?',['The Big Dipper','The North Star','The Pleiades'],2,'The Pleiades, the Seven Sisters, ride high in the east on December evenings.',['I am a family of hot young stars.','People call me the Seven Sisters.']]],
 sky:['Find the Moon. It is a little more than half lit tonight.','The two stars beside it are Hamal and Sheratan, in Aries the Ram.','Turn south for Saturn, the steady light that does not twinkle.','Look east for Orion climbing over the rooftops.','Come back and type SAW IT to tell us what you found!'],
 close:['Next Saturday: our Christmas special, three nights after the biggest full Moon of the year.','"The heavens declare the glory of God, and the sky above proclaims his handiwork." Psalm 19:1']},
'2026-12-26':{title:'Best of 2026 Special',
 qs:[
 ['Kids Round','What did the Artemis II astronauts fly around in April 2026?',['The Moon','Mars','Saturn'],0,'They got 252,756 miles from home, farther than anyone before them.'],
 ['Kids Round','What shape was the Moon this past Wednesday night?',['Full','Half','A thin crescent'],0,'It was the full Cold Moon, the closest full Moon of 2026.'],
 ['Kids Round','Which season just began in the northern half of Earth?',['Winter','Spring','Fall'],0,'Winter began at the solstice on Monday, December 21.'],
 ['Kids Round','What are snowflakes made of?',['Ice crystals','Salt','Bits of cloud dust'],0,'Almost every snowflake has six sides.'],
 ['Kids Round','Which planet is known as the Red Planet?',['Jupiter','Mars','Saturn'],1,'Mars rises in the east late this evening, right beside bright Jupiter.'],
 ['Myth vs. Fact','Myth or fact? The North Star is the brightest star in the night sky.',['Myth','Fact'],0,'Sirius is the brightest. The North Star is famous because it barely moves.'],
 ['Myth vs. Fact','Myth or fact? At the North Pole, the Sun does not rise at all in late December.',['Myth','Fact'],1,'The North Pole goes about six months without a sunrise.'],
 ['Myth vs. Fact','Myth or fact? Days start getting longer right after the December solstice.',['Myth','Fact'],1,'In the northern half of Earth, daylight has been growing since Monday.'],
 ['Myth vs. Fact','Myth or fact? A radio message from Voyager 1 reaches Earth in about an hour.',['Myth','Fact'],0,'It takes a whole day. Voyager 1 passed one light-day from Earth on November 18, 2026.'],
 ['Myth vs. Fact','Myth or fact? There is no sound in space.',['Myth','Fact'],1,'Sound needs air or something else to travel through, and space is almost empty.'],
 ['Family Bonus','The December full Moon has a traditional name. What is it?',['The Cold Moon','The Harvest Moon','The Wolf Moon'],0,'The Wolf Moon is January\'s. This year\'s Cold Moon was also a supermoon.'],
 ['Family Bonus','Earth is closest to the Sun on January 3. About how far away is the Sun then?',['About 9 million miles','About 91 million miles','About 910 million miles'],1,'About 91.4 million miles, roughly 3 million miles closer than in July.'],
 ['Family Bonus','The next meteor shower peaks the night of January 3. What is it called?',['The Quadrantids','The Perseids','The Leonids'],0,'It is named after Quadrans Muralis, a constellation that is no longer on the official list.'],
 ['Family Bonus','Halley\'s Comet was last seen from Earth in 1986. About how often does it return?',['Every 12 years','Every 76 years','Every 500 years'],1,'Its next visit is in 2061.'],
 ['Mystery Object','Mystery object: I am the brightest star in the night sky. What am I?',['Polaris','Sirius','Betelgeuse'],1,'Sirius is only 8.6 light-years away, one of our nearest neighbors.',['People call me the Dog Star.','Follow Orion\'s Belt down and to the left to find me.']],
 ['Mystery Object','Mystery object: I am the biggest planet in the solar system. What am I?',['Saturn','Neptune','Jupiter'],2,'Jupiter has more than 90 known moons. Four of them show up in binoculars.',['I have a storm bigger than Earth called the Great Red Spot.','I rise in the east late this evening, next to Mars.']],
 ['Mystery Object','Mystery object: I am a giant red star on Orion\'s shoulder. What am I?',['Rigel','Betelgeuse','Aldebaran'],1,'Betelgeuse is a red supergiant roughly 550 light-years away.',['I am so big that I would swallow the orbit of Mars.','My name sounds like "beetle juice."']]],
 sky:['Find Orion in the southeast and the three stars of his belt.','Follow the belt down and to the left to Sirius, the brightest star in the night sky.','Saturn is the steady light in the southwest.','The Moon rises in the east later this evening, three nights past full.','Come back and type SAW IT to tell us what you found!'],
 close:['Next Saturday: New Year, New Sky, one night before the first meteor shower of 2027.',
  '"Lift up your eyes on high and see: who created these?" Isaiah 40:26']},
'2027-01-02':{title:'New Year, New Sky',
 qs:[
 ['Kids Round','How long does Earth take to go all the way around the Sun?',['One day','One month','One year'],2,'Happy New Year! You just finished another lap, about 584 million miles.'],
 ['Kids Round','How many planets are in our solar system?',['8','9','12'],0,'Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus and Neptune.'],
 ['Kids Round','What makes the Moon shine?',['It is on fire','Sunlight bouncing off it','Tiny lamps'],1,'The Moon makes no light of its own. It is a big, dusty mirror.'],
 ['Kids Round','Which planet is closest to the Sun?',['Mercury','Earth','Neptune'],0,'Mercury zips around the Sun in only 88 days.'],
 ['Kids Round','What do we call a picture made by connecting the stars?',['A crater','A constellation','A comet'],1,'There are 88 official ones. Orion is up in the southeast right now.'],
 ['Myth vs. Fact','Myth or fact? Earth is closest to the Sun tonight.',['Myth','Fact'],1,'It happens shortly after 9 PM Eastern, at about 91.4 million miles. Winter comes from our tilt, not distance.'],
 ['Myth vs. Fact','Myth or fact? Stars twinkle because they blink on and off.',['Myth','Fact'],0,'Their light is steady. Our moving air makes it wiggle on the way down.'],
 ['Myth vs. Fact','Myth or fact? The tallest volcano we know of is on Mars.',['Myth','Fact'],1,'Olympus Mons is more than twice as tall as Mount Everest.'],
 ['Myth vs. Fact','Myth or fact? You can see the Great Wall of China from the Moon.',['Myth','Fact'],0,'It is far too thin. From the Moon, all of Earth looks like a blue and white marble.'],
 ['Myth vs. Fact','Myth or fact? Footprints on the Moon can last for millions of years.',['Myth','Fact'],1,'There is no wind or rain to wipe them away.'],
 ['Family Bonus','January is named after Janus, from old Roman stories. What was special about him?',['He had two faces','He rode a comet','He carried the Moon'],0,'One face looked back at the old year and one looked ahead to the new one.'],
 ['Family Bonus','Tomorrow night\'s Quadrantid meteors come from an object called 2003 EH1. What might it be?',['A lost moon','A burned-out comet','A piece of Mars'],1,'It looks like an asteroid, but it may be a comet that ran out of ice.'],
 ['Family Bonus','Mars reaches "opposition" on February 19. What does that mean?',['Earth is right between Mars and the Sun','Mars is hiding behind the Sun','Mars spins backward'],0,'That is when Mars is big, bright and up all night long.'],
 ['Family Bonus','A total solar eclipse on August 2 will last over six minutes. Where is the best view?',['Brazil','Japan','Egypt'],2,'Near the city of Luxor, day will turn to night over the ancient temples.'],
 ['Mystery Object','Mystery object: I am a glowing band across the whole sky. What am I?',['The Milky Way','A rainbow','The northern lights'],0,'It is our own galaxy, seen from the inside. You need a dark place to see it.',['I am made of billions of stars.','You live inside me.']],
 ['Mystery Object','Mystery object: people call me a dirty snowball. What am I?',['An asteroid','A comet','A star'],1,'Ice and dust, left over from the beginning of the solar system.',['I grow a tail when I get close to the Sun.','My tail always points away from the Sun.']],
 ['Mystery Object','Mystery object: I am the bright "morning star" this week. What am I?',['Jupiter','Sirius','Venus'],2,'Look southeast before sunrise. Venus is near the thin Moon these mornings.',['I am wrapped in thick clouds.','I am the hottest planet of all.']]],
 sky:['Find Saturn, the steady light in the southwest.','Look southeast for Orion and the three stars of his belt.','Follow the belt down and to the left to Sirius, the brightest star.','Bright Jupiter rises in the east later tonight. The Moon waits until just before dawn.','Come back and type SAW IT to tell us what you found!'],
 close:['Tomorrow night: the Quadrantid meteors, the first shower of 2027. Watch with us on the live sky camera.',
  '"He determines the number of the stars; he gives to all of them their names." Psalm 147:4']}};
function showEt(ms){try{SHOW_FMT=SHOW_FMT||new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'});
  const o={};SHOW_FMT.formatToParts(new Date(ms)).forEach(p=>o[p.type]=p.value);return{day:o.year+'-'+o.month+'-'+o.day,sec:(+o.hour%24)*3600+(+o.minute)*60+(+o.second)+(ms%1000)/1000}}catch(e){return null}}
// the show round at time ms, or null. Question rounds look like trivia rounds, so chat and phones answer them the same way.
function showAt(ms){if(typeof SHOW_SETS!=='object'||!SHOW_SETS)return null;let day,off;if(SHOW_FORCE){day=SHOW_FORCE_DAY;off=(ms-SHOW_FORCE)/1000}else{const e=showEt(ms);if(!e)return null;day=e.day;off=e.sec-SHOW_START}
  const S=SHOW_SETS[day];if(!S||off<0)return null;const segs=S.qs.length+3,i=Math.floor(off/SHOW_SLOT);if(i>=segs)return null;
  const t0=Math.round(ms-(off-i*SHOW_SLOT)*1000),r={n:9e8+Math.floor(t0/864e5)*32+i,k:'board',t0,close:t0,end:t0+SHOW_SLOT*1000,
    show:{i,segs,title:S.title,total:S.qs.length,seg:i===0?'intro':i===segs-2?'sky':i===segs-1?'close':'q'}};
  if(r.show.seg==='q'){const Q=S.qs[i-1];r.k='trivia';r.close=t0+SHOW_OPEN*1000;r.show.num=i;r.show.round=Q[0];r.q=Q[1];r.opts=Q[2];r.a=Q[3];r.fact=Q[4];r.show.clues=Q[5]||null}
  else if(r.show.seg==='sky')r.show.lines=S.sky;else if(r.show.seg==='close')r.show.lines=S.close;
  return r}
// the next show start (ms) within the coming 2 hours, for the "starting soon" card; 0 if none
function showSoon(ms){const e=showEt(ms);if(!e||!SHOW_SETS[e.day])return 0;const d=SHOW_START-e.sec;return d>0&&d<=7200?ms+d*1000:0}


const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'content-type' };
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...CORS } });
const KINDS = ['pin', 'clear', 'cloudy', 'meteor', 'iss'];
const clip = (s, n) => String(s || '').replace(/[^\p{L}\p{N} .,'-]/gu, '').trim().slice(0, n);
const BAD = /(fuck|shit|bitch|cunt|dick|cock|pussy|nigg|fag|slut|whore|porn|sex|rape|nazi|hitler|kill|http|www|\.com)/i;
// Classroom Sky Crew: a teacher adds the class to the map from live.ournightsky.us/classroom. Grade comes from a fixed list and the
// nickname is short and filtered, so no free text reaches the stream. No student names, city-level place only.
const GRADES = ['Pre-K', 'Kindergarten', '1st grade', '2nd grade', '3rd grade', '4th grade', '5th grade', '6th grade', '7th grade', '8th grade', '9th grade', '10th grade', '11th grade', '12th grade', 'Mixed grades', 'Homeschool', 'Club or group'];
const clsLabel = s => { const n = String(s || '').replace(/[^\p{L}\p{N} .'-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 22); return n.length > 1 && !BAD.test(n) ? n : ''; };
const cleanName = s => { const n = clip(s, 16).split(' ')[0]; return n.length > 1 && !BAD.test(n) ? n : ''; };

// The stream page posts chat spotters with a key that only the stream server has (local.js, not in git); only its hash lives here.
const SAMKEY_HASH = '8387ca9dc41060e689570c7769c1a6fc843c8aab3f6ea4b62feebb47d2b8744d';
const ytName = s => { const n = String(s || '').replace(/[^\p{L}\p{N} ._'@-]/gu, '').trim().slice(0, 24); return n.length > 1 && !BAD.test(n) ? n : ''; };
async function sha(s) { const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''); }
// Sunday 00:00 Eastern (UTC-5), the same week the stream page uses
function weekStart(now) { const d = new Date(now - 5 * 36e5); d.setUTCHours(0, 0, 0, 0); d.setUTCDate(d.getUTCDate() - d.getUTCDay()); return d.getTime() + 5 * 36e5; }
// visits worth double stars (Sam's sleigh, Christmas Eve 2026), worked out from the same clock as the stream
const DBL = (() => { const o = []; for (let n = Math.floor((SLEIGH_FROM - GAME_EPOCH) / SAM_SLOT) - 1; n <= Math.floor((SLEIGH_TO - GAME_EPOCH) / SAM_SLOT); n++) if (samMul(samAt(n)) > 1) o.push(n); return o.join(',') || '-1'; })();
// Greg, 2026-12-24: the channel's own spots stay off the board (he owns it), and a phone spotter who never typed a name gets the one he gave us
const BOARD_OWNER = x => x.voter === 'yt:UCSkspmJPDddA9Hjt60BsWgg' || String(x.name || '').toLowerCase().replace(/[^a-z0-9]/g, '') === 'ournightskyus';
const BOARD_NAMES = { '93A': 'scootamom' }; // last three characters of the phone's id, as shown in "Stargazer 93A"; a name typed on the phone wins
async function samBoard(db, since, lim) {
  const r = await db.prepare("SELECT voter, MAX(name) name, SUM((CASE WHEN rk=1 THEN 5 ELSE 3 END)*(CASE WHEN n IN ("+DBL+") THEN 2 ELSE 1 END)) pts, COUNT(*) c, SUM(CASE WHEN rk=1 THEN 1 ELSE 0 END) f FROM (SELECT voter,name,n,ROW_NUMBER() OVER (PARTITION BY n ORDER BY t) rk FROM sam WHERE t>?) GROUP BY voter ORDER BY pts DESC, c DESC LIMIT ?").bind(since, lim + 10).all();
  const tag = x => String(x.voter).slice(-3).toUpperCase(), phone = x => !String(x.voter).startsWith('yt:');
  return r.results.filter(x => !BOARD_OWNER(x)).slice(0, lim).map(x => ({ name: x.name || (phone(x) && BOARD_NAMES[tag(x)]) || ('Stargazer ' + tag(x)), pts: x.pts, spots: x.c, firsts: x.f, yt: String(x.voter).startsWith('yt:') }));
}

let ready = false;
async function init(db) {
  if (ready) return; ready = true;
  await db.batch([
    db.prepare('CREATE TABLE IF NOT EXISTS ev(id INTEGER PRIMARY KEY AUTOINCREMENT,t INTEGER,k TEXT,city TEXT,region TEXT,cc TEXT,lat REAL,lon REAL,name TEXT,h TEXT)'),
    db.prepare('CREATE INDEX IF NOT EXISTS ev_t ON ev(t)'),
    db.prepare('CREATE INDEX IF NOT EXISTS ev_h ON ev(h,k,t)'),
    db.prepare('CREATE TABLE IF NOT EXISTS sam(n INTEGER,voter TEXT,name TEXT,t INTEGER,PRIMARY KEY(n,voter))'),
    db.prepare('CREATE TABLE IF NOT EXISTS samx(voter TEXT,t INTEGER)'),
    db.prepare('CREATE TABLE IF NOT EXISTS cls(id INTEGER PRIMARY KEY AUTOINCREMENT,t INTEGER,grade TEXT,label TEXT,city TEXT,region TEXT,cc TEXT,lat REAL,lon REAL,h TEXT)'),
    db.prepare('CREATE TABLE IF NOT EXISTS spin(k TEXT PRIMARY KEY,city TEXT,region TEXT,lat REAL,lon REAL,t INTEGER)'),
    db.prepare('CREATE TABLE IF NOT EXISTS sky(id INTEGER PRIMARY KEY,t INTEGER,j TEXT)'),
    db.prepare('CREATE TABLE IF NOT EXISTS act(id INTEGER PRIMARY KEY AUTOINCREMENT,t INTEGER,k TEXT,v TEXT,voter TEXT,name TEXT,h TEXT)'),
    db.prepare('CREATE INDEX IF NOT EXISTS act_t ON act(t)'),
    db.prepare('CREATE TABLE IF NOT EXISTS live(id INTEGER PRIMARY KEY,t INTEGER,v TEXT)'),
    db.prepare('CREATE TABLE IF NOT EXISTS ans(n INTEGER,voter TEXT,choice INTEGER,name TEXT,t INTEGER,PRIMARY KEY(n,voter))'),
  ]);
}
async function ipHash(req) {
  const ip = req.headers.get('cf-connecting-ip') || '', d = new Date().toISOString().slice(0, 10);
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('ons-play|' + d + '|' + ip));
  return [...new Uint8Array(b)].slice(0, 8).map(x => x.toString(16).padStart(2, '0')).join('');
}
function here(req) {
  const c = req.cf || {};
  return { city: c.city || '', region: c.country === 'US' ? (c.region || '') : (c.country || ''), cc: c.country || '', lat: c.latitude ? Math.round(+c.latitude * 10) / 10 : null, lon: c.longitude ? Math.round(+c.longitude * 10) / 10 : null };
}
function pubRound(now) {
  const r = roundAt(now), o = { n: r.n, k: r.k, close: r.close, end: r.end, now };
  if (r.opts) o.opts = r.k === 'vote' ? r.opts.map(x => x[1]) : r.opts;
  if (r.q) o.q = r.q;
  if (r.k === 'trivia' && now > r.close) { o.a = r.a; o.fact = r.fact; }
  return o;
}

// Meteor cam extras (2026-12-28): the stream page says what is open (/api/skystate, same key as /api/samchat); older than 3 minutes = closed
async function skyNow(db, now) { const r = await db.prepare('SELECT t,j FROM sky WHERE id=1').first(); if (!r || now - r.t > 18e4) return { on: false }; try { return JSON.parse(r.j); } catch (e) { return { on: false }; } }

export default {
  async fetch(req, env) {
    const url = new URL(req.url), p = url.pathname, now = Date.now();
    if (req.method === 'OPTIONS') return new Response(null, { headers: CORS });
    // the phone page lives at live.ournightsky.us/play (built from PAGE by make_site_page.js); old links and printed QR codes forward there
    if (p === '/' || p === '/play' || p === '/play/') return Response.redirect('https://live.ournightsky.us/play/' + url.search, 302);
    if (p === '/api/round') return json(pubRound(now));
    if (p === '/api/hello') return json({ ...here(req), round: pubRound(now) });
    const db = env.DB; await init(db);

    if (p === '/api/feed') {
      const since = Math.max(+url.searchParams.get('since') || 0, now - 36e5 * 24), n = +url.searchParams.get('n');
      const ev = (await db.prepare('SELECT id,t,k,city,region,cc,lat,lon,name FROM ev WHERE t>? ORDER BY t LIMIT 60').bind(since).all()).results;
      const ans = Number.isFinite(n) ? (await db.prepare('SELECT voter,choice,name,t FROM ans WHERE n=? LIMIT 500').bind(n).all()).results : [];
      const ss = Math.max(+url.searchParams.get('ss') || 0, now - 36e5);
      const sam = (await db.prepare('SELECT n,voter,name,t FROM sam WHERE t>? ORDER BY t LIMIT 100').bind(ss).all()).results;
      const o = { now, n, ev, ans, sam };
      // meteor cam taps from phones, for stream pages that know them (they send &as=)
      if (url.searchParams.has('as')) o.act = (await db.prepare('SELECT id,t,k,v,voter,name FROM act WHERE t>? ORDER BY t LIMIT 40').bind(Math.max(+url.searchParams.get('as') || 0, now - 12e4)).all()).results;
      if (url.searchParams.get('tot')) {
        const rows = (await db.prepare('SELECT k,COUNT(*) c,COUNT(DISTINCT region) r FROM ev WHERE t>? GROUP BY k').bind(now - 12 * 36e5).all()).results;
        const tot = { pin: 0, places: 0, clear: 0, cloudy: 0, meteor: 0, iss: 0 };
        rows.forEach(x => { tot[x.k] = x.c; if (x.k === 'pin') tot.places = x.r; });
        tot.sam = ((await db.prepare('SELECT COUNT(*) c FROM sam WHERE t>?').bind(now - 12 * 36e5).first()) || {}).c || 0;
        o.tot = tot;
        if (Math.random() < 0.05) await db.batch([db.prepare('DELETE FROM ev WHERE t<?').bind(now - 15 * 864e5), db.prepare('DELETE FROM ans WHERE t<?').bind(now - 2 * 864e5), db.prepare('DELETE FROM sam WHERE t<?').bind(now - 400 * 864e5), db.prepare('DELETE FROM samx WHERE t<?').bind(now - 864e5), db.prepare('DELETE FROM act WHERE t<?').bind(now - 2 * 864e5), db.prepare('DELETE FROM cls WHERE t<?').bind(now - 400 * 864e5)]);
      }
      return json(o);
    }

    if (p === '/api/live') {
      // which YouTube broadcast is the 24/7 show right now (2026-12-31). The server says so every few minutes; older than 15 = unknown
      const r = await db.prepare('SELECT t,v FROM live WHERE id=1').first(), ok = r && now - r.t < 9e5;
      return json({ id: ok ? r.v : null, at: ok ? r.t : null, now });
    }

    if (p === '/api/sky') return json({ ...(await skyNow(db, now)), now });

    if (p === '/api/spins') {
      // the stream's own map lights (cities named in live chat), city level only, no names; for the website's map (2026-12-20)
      const list = (await db.prepare('SELECT city,region,lat,lon,t FROM spin WHERE t>? ORDER BY t DESC LIMIT 300').bind(now - 14 * 864e5).all()).results;
      if (Math.random() < 0.02) await db.prepare('DELETE FROM spin WHERE t<?').bind(now - 15 * 864e5).run();
      return json({ now, list });
    }

    if (p === '/api/classes') {
      // roll call for the stream's classroom scene and the teacher page: newest first, plus totals for the last 400 days
      const since = now - 400 * 864e5;
      const list = (await db.prepare('SELECT t,grade,label,city,region,cc,lat,lon FROM cls WHERE t>? ORDER BY t DESC LIMIT 60').bind(since).all()).results;
      const tot = await db.prepare("SELECT COUNT(*) c, COUNT(DISTINCT cc) n, COUNT(DISTINCT city||'|'||region) p FROM cls WHERE t>?").bind(since).first();
      return json({ now, list, tot: { classes: tot ? tot.c : 0, countries: tot ? tot.n : 0, places: tot ? tot.p : 0 } });
    }

    if (p === '/api/samboard') {
      const wk = weekStart(now);
      const [week, all, today] = await Promise.all([samBoard(db, wk, 10), samBoard(db, 0, 5), db.prepare('SELECT COUNT(*) c, COUNT(DISTINCT n) v FROM sam WHERE t>?').bind(now - 864e5).first()]);
      return json({ now, wk, week, all, today: today || { c: 0, v: 0 } });
    }

    if (req.method !== 'POST') return json({ error: 'not found' }, 404);
    let b = {}; try { b = await req.json(); } catch (e) { return json({ error: 'bad request' }, 400); }
    const h = await ipHash(req);

    if (p === '/api/pin' || p === '/api/report') {
      const k = p === '/api/pin' ? 'pin' : String(b.k || '');
      if (!KINDS.includes(k) || k === 'pin' && p !== '/api/pin') return json({ error: 'bad kind' }, 400);
      const wait = k === 'pin' ? 6 * 36e5 : 3 * 6e4;
      const dup = await db.prepare('SELECT t FROM ev WHERE h=? AND k=? AND t>? LIMIT 1').bind(h, k, now - wait).first();
      if (dup) return json({ ok: true, dup: true });
      const hr = here(req);
      let loc = hr;
      if (k === 'pin' && b.city && Number.isFinite(+b.lat) && Number.isFinite(+b.lon)) loc = { city: clip(b.city, 40), region: clip(b.region, 40), cc: clip(b.cc, 2), lat: Math.round(+b.lat * 10) / 10, lon: Math.round(+b.lon * 10) / 10 };
      if (!loc.city || !Number.isFinite(+loc.lat)) { if (k === 'pin') return json({ error: 'no place' }, 400); loc = { city: '', region: '', cc: '', lat: null, lon: null }; }
      if (BAD.test(loc.city + ' ' + loc.region)) return json({ error: 'bad place' }, 400);
      await db.prepare('INSERT INTO ev(t,k,city,region,cc,lat,lon,name,h) VALUES(?,?,?,?,?,?,?,?,?)').bind(now, k, loc.city, loc.region, loc.cc, loc.lat, loc.lon, cleanName(b.name), h).run();
      return json({ ok: true, city: loc.city, region: loc.region });
    }

    if (p === '/api/class') {
      const g = GRADES[+b.grade], lab = clsLabel(b.label);
      if (!g) return json({ error: 'bad grade' }, 400);
      if (String(b.label || '').trim() && !lab) return json({ error: 'bad label' }, 400);
      if (!b.city || !Number.isFinite(+b.lat) || !Number.isFinite(+b.lon) || Math.abs(+b.lat) > 90 || Math.abs(+b.lon) > 180) return json({ error: 'no place' }, 400);
      const loc = { city: clip(b.city, 40), region: clip(b.region, 40), cc: clip(b.cc, 2).toUpperCase(), lat: Math.round(+b.lat * 10) / 10, lon: Math.round(+b.lon * 10) / 10 };
      if (!loc.city || BAD.test(loc.city + ' ' + loc.region)) return json({ error: 'bad place' }, 400);
      // one check-in per network every 6 hours, and the same class in the same place is counted once a day
      const dup = await db.prepare('SELECT t FROM cls WHERE (h=? AND t>?) OR (grade=? AND label=? AND city=? AND region=? AND t>?) LIMIT 1').bind(h, now - 6 * 36e5, g, lab, loc.city, loc.region, now - 864e5).first();
      if (dup) return json({ ok: true, dup: true, city: loc.city, region: loc.region });
      const name = lab ? g + ' · ' + lab : g;
      await db.batch([
        db.prepare('INSERT INTO cls(t,grade,label,city,region,cc,lat,lon,h) VALUES(?,?,?,?,?,?,?,?,?)').bind(now, g, lab, loc.city, loc.region, loc.cc, loc.lat, loc.lon, h),
        db.prepare('INSERT INTO ev(t,k,city,region,cc,lat,lon,name,h) VALUES(?,?,?,?,?,?,?,?,?)').bind(now, 'class', loc.city, loc.region, loc.cc, loc.lat, loc.lon, name, h),
      ]);
      return json({ ok: true, city: loc.city, region: loc.region, name });
    }

    if (p === '/api/samchat') {
      // chat spotters (YouTube channel id + display name) relayed by the stream page
      if (await sha(String(b.key || '')) !== SAMKEY_HASH) return json({ error: 'forbidden' }, 403);
      const st = [];
      for (const x of (Array.isArray(b.spots) ? b.spots.slice(0, 60) : [])) {
        const a = samAt(+x.n), t = +x.t, id = clip(x.id, 40).replace(/\s/g, '');
        if (!a || !id || !(t >= a.start - 3000 && t <= a.end + 12e4)) continue;
        st.push(db.prepare('INSERT OR IGNORE INTO sam(n,voter,name,t) VALUES(?,?,?,?)').bind(a.n, 'yt:' + id, ytName(x.name), t));
      }
      if (st.length) await db.batch(st);
      return json({ ok: true, n: st.length });
    }

    if (p === '/api/livesave') {
      // sent by server/ons-live.py, with the same key as /api/samchat
      if (await sha(String(b.key || '')) !== SAMKEY_HASH) return json({ error: 'forbidden' }, 403);
      if (!/^[\w-]{11}$/.test(String(b.id || ''))) return json({ error: 'bad id' }, 400);
      await db.prepare('INSERT OR REPLACE INTO live(id,t,v) VALUES(1,?,?)').bind(now, b.id).run();
      return json({ ok: true });
    }

    if (p === '/api/skystate') {
      if (await sha(String(b.key || '')) !== SAMKEY_HASH) return json({ error: 'forbidden' }, 403);
      const j = JSON.stringify(b.s && typeof b.s === 'object' ? b.s : { on: false });
      if (j.length > 6000) return json({ error: 'too big' }, 400);
      await db.prepare('INSERT OR REPLACE INTO sky(id,t,j) VALUES(1,?,?)').bind(now, j).run();
      return json({ ok: true });
    }

    if (p === '/api/skyact') {
      // a tap on the phone page: only things that are open right now, and never free text except a short, filtered constellation name
      const voter = clip(b.voter, 24).replace(/\s/g, ''), k = String(b.k || ''), s = await skyNow(db, now);
      if (voter.length < 8) return json({ error: 'bad voter' }, 400);
      if (!s.on && k !== 'bingo') return json({ error: 'closed' }, 409);
      let v = '';
      if (k === 'peek' || k === 'light') { if (!(s[k] || []).includes(b.v)) return json({ error: 'closed' }, 409); v = b.v; }
      else if (k === 'exit') { if (!s.exit || now > s.exit.until) return json({ error: 'closed' }, 409); if (!['left', 'right', 'top', 'bottom'].includes(b.v)) return json({ error: 'bad' }, 400); v = b.v; }
      else if (k === 'square') { if (!s.square) return json({ error: 'closed' }, 409); if (!/^[a-d][1-3]$/.test(String(b.v))) return json({ error: 'bad' }, 400); v = b.v; }
      else if (k === 'bingo') { if (!['plane', 'bird', 'sat', 'moon', 'cloud', 'trail', 'bug', 'kite'].includes(String(b.v))) return json({ error: 'bad' }, 400); v = b.v; }
      else if (k === 'draw') {
        const d = b.v || {}, i = Array.isArray(d.i) ? d.i.slice(0, 9).map(Number) : [], w = String(d.w || '').replace(/[^\p{L} '-]/gu, ' ').replace(/\s+/g, ' ').trim().slice(0, 18);
        if (!s.draw || d.id !== s.draw.id) return json({ error: 'closed' }, 409);
        if (new Set(i).size < 3 || i.some(n => !Number.isInteger(n) || n < 0 || n >= s.draw.p.length)) return json({ error: 'bad' }, 400);
        if (w.length < 2 || BAD.test(w) || BAD.test(w.replace(/[^\p{L}]/gu, ''))) return json({ error: 'name' }, 400);
        v = JSON.stringify({ id: d.id, i, w });
      } else return json({ error: 'bad' }, 400);
      // requests: one a minute for each phone, ten a minute for each network (a classroom shares one); guesses: every 3 seconds
      const ask = k === 'peek' || k === 'light' || k === 'draw';
      const r = await db.prepare("SELECT SUM(CASE WHEN voter=? AND t>? AND (k IN ('peek','light','draw'))=? THEN 1 ELSE 0 END) a, COUNT(*) c FROM act WHERE (voter=? OR h=?) AND t>?").bind(voter, now - (ask ? 6e4 : 3000), ask ? 1 : 0, voter, h, now - 6e4).first();
      if (r && (r.a > 0 || r.c >= (ask ? 10 : 40))) return json({ error: 'wait' }, 429);
      await db.prepare('INSERT INTO act(t,k,v,voter,name,h) VALUES(?,?,?,?,?,?)').bind(now, k, v, voter, ytName(b.name), h).run();
      return json({ ok: true });
    }

    if (p === '/api/spinsave') {
      // the stream page sends its map lights here, with the same key as /api/samchat
      if (await sha(String(b.key || '')) !== SAMKEY_HASH) return json({ error: 'forbidden' }, 403);
      const st = [];
      for (const x of (Array.isArray(b.pins) ? b.pins.slice(0, 80) : [])) {
        const city = clip(x.name, 40), region = clip(x.rg, 40), lat = +x.lat, lon = +x.lon, t = Math.min(+x.at || 0, now);
        if (!city || !Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180 || !(t > now - 14 * 864e5) || BAD.test(city + ' ' + region)) continue;
        st.push(db.prepare('INSERT INTO spin(k,city,region,lat,lon,t) VALUES(?,?,?,?,?,?) ON CONFLICT(k) DO UPDATE SET t=MAX(t,excluded.t)').bind((city + '|' + region).toLowerCase(), city, region, Math.round(lat * 10) / 10, Math.round(lon * 10) / 10, t));
      }
      if (st.length) await db.batch(st);
      return json({ ok: true, n: st.length });
    }

    if (p === '/api/sam') {
      // a tap counts if Sam was on screen within the last ~90 s (the stream runs a little behind real time)
      const voter = clip(b.voter, 24).replace(/\s/g, '');
      if (voter.length < 8) return json({ error: 'bad voter' }, 400);
      const miss = await db.prepare('SELECT COUNT(*) c FROM samx WHERE voter=? AND t>?').bind(voter, now - 6e5).first();
      if (miss && miss.c >= 4) return json({ ok: true, hit: false, wait: true });
      const a = samNear(now, 9e4);
      if (!a) { await db.prepare('INSERT INTO samx(voter,t) VALUES(?,?)').bind(voter, now).run(); return json({ ok: true, hit: false }); }
      await db.prepare('INSERT OR IGNORE INTO sam(n,voter,name,t) VALUES(?,?,?,?)').bind(a.n, voter, ytName(b.name), now).run();
      const r = await db.prepare('SELECT COUNT(*) c FROM sam WHERE n=? AND t<=(SELECT t FROM sam WHERE n=? AND voter=?)').bind(a.n, a.n, voter).first();
      return json({ ok: true, hit: true, rank: r ? r.c : 1, x: samMul(a) });
    }

    if (p === '/api/answer') {
      const r = roundAt(now), c = +b.choice, voter = clip(b.voter, 24).replace(/\s/g, '');
      if (+b.n !== r.n || now > r.close || !(r.k === 'vote' || r.k === 'trivia')) return json({ error: 'closed' }, 409);
      if (!(c >= 0 && c <= 2) || voter.length < 8) return json({ error: 'bad answer' }, 400);
      const sql = r.k === 'vote' ? 'INSERT OR REPLACE INTO ans(n,voter,choice,name,t) VALUES(?,?,?,?,?)' : 'INSERT OR IGNORE INTO ans(n,voter,choice,name,t) VALUES(?,?,?,?,?)';
      await db.prepare(sql).bind(r.n, voter, c, cleanName(b.name), now).run();
      return json({ ok: true });
    }
    return json({ error: 'not found' }, 404);
  },
};

const PAGE = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Play along · Our Night Sky</title><meta name="theme-color" content="#060a16">
<meta name="description" content="Play along with the Our Night Sky 24/7 live stream: light up the viewer map, report your sky, vote and answer sky trivia.">
<style>
:root{--bg:#060a16;--card:#0d1630;--ink:#e8eef8;--dim:#8a97ad;--acc:#7fe3d0;--warm:#ffd27f;--line:rgba(159,195,255,.18)}
*{box-sizing:border-box}html{background:#060a16}body{margin:0;background:radial-gradient(ellipse at 50% 0,#13224a,#060a16 70%) fixed;color:var(--ink);font:16px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;padding:18px 16px 40px;max-width:520px;margin:auto}
h1{font-size:24px;margin:4px 0 2px}h1 span{color:#ff6b6b;font-size:13px;vertical-align:middle;margin-left:6px}.sub{color:var(--dim);margin:0 0 16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px;margin-bottom:14px}
.card h2{font-size:18px;margin:0 0 4px}.card p{color:var(--dim);margin:0 0 12px;font-size:14px}
button{font:600 17px system-ui,sans-serif;color:var(--ink);background:#1a2a55;border:1px solid var(--line);border-radius:14px;padding:14px;width:100%;cursor:pointer;text-align:left}
button:active{transform:scale(.98)}button.big{background:linear-gradient(90deg,#1f6f63,#2a5aa8);text-align:center;border:0}
button.done{background:#173a35;border-color:var(--acc);color:var(--acc)}button:disabled{opacity:.55}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}.grid button{text-align:center;padding:16px 8px}
.opts{display:grid;gap:10px}.where{font-size:17px;margin-bottom:10px}.where b{color:var(--warm)}
a{color:var(--acc)}.link{background:none;border:0;color:var(--acc);padding:6px 0;width:auto;font-size:14px;text-decoration:underline}
input{font:16px system-ui;width:100%;padding:12px;border-radius:12px;border:1px solid var(--line);background:#091124;color:var(--ink);margin-bottom:10px}
.ok{color:var(--acc);font-weight:600;margin-top:10px;min-height:1.2em}.tim{color:var(--warm);font-size:14px;margin-bottom:8px}
.q{font-size:18px;font-weight:600;margin-bottom:10px}.foot{color:var(--dim);font-size:12px;text-align:center;margin-top:18px}
.hl{border-color:var(--acc)!important;background:#173a35!important}
.samrow{display:flex;gap:12px;align-items:center;margin-bottom:10px}.samimg{flex:0 0 74px;height:88px}.samimg svg{width:100%;height:100%}.samrow p{margin:0}
.bd{margin:0;padding-left:26px;font-size:16px}.bd li{padding:5px 0;border-bottom:1px solid var(--line)}.bd li b{color:var(--warm);float:right}.bd li:first-child{font-weight:700}
.nrow{display:flex;gap:10px}.nrow input{flex:1;min-width:0;margin:0}.nrow button{flex:0 0 auto;width:auto;padding:0 22px;text-align:center}
.tabs{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}.tabs button,.chips button{width:auto;padding:10px 14px;font-size:15px;text-align:center}.tabs .on{background:#173a35;border-color:var(--acc);color:var(--acc)}.chips{display:flex;flex-wrap:wrap;gap:8px}
.sq{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}.sq button{text-align:center;padding:16px 0;border-radius:8px}#skMap{display:block;width:100%;background:#091124;border:1px solid var(--line);border-radius:12px;margin-bottom:10px;touch-action:manipulation}
</style></head><body>
<h1>Our Night Sky <span>● LIVE</span></h1><p class="sub">Play along with the 24/7 live sky. What you tap shows up on the stream in seconds.</p>

<div class="card"><h2>⭐ Your YouTube name (optional)</h2><p>Use the name you have on YouTube. It shows on screen with your light, your sky reports, your trivia wins and the Sam Spotter leaderboard.</p><div class="nrow"><input id="nm" maxlength="24" placeholder="Your YouTube name" autocomplete="nickname" enterkeyhint="done"><button id="nmBtn" type="button">Save</button></div><div class="ok" id="nmOk"></div></div>

<div class="card" id="cMap"><h2>📍 Light up the map</h2><p>Add a glowing light where you're watching from.</p>
<div class="where" id="where">Finding your city…</div>
<div id="chg" hidden><input id="cityIn" placeholder="Type your city, e.g. Macon" autocomplete="off"><div class="opts" id="cityRes"></div></div>
<button class="big" id="pinBtn" disabled>✨ Light my spot</button><button class="link" id="chgBtn">Not right? Change city</button><div class="ok" id="pinOk"></div></div>

<div class="card" id="cGame"><h2 id="gT">🎮 Live game</h2><div class="tim" id="gTim"></div><div class="q" id="gQ"></div><div class="opts" id="gOpts"></div><div class="ok" id="gOk"></div></div>

<div class="card" id="cSky"><h2>🌌 Play with the live sky</h2><p id="skP">Checking the sky camera…</p><div id="skAll" hidden>
<div class="tabs" id="skTabs"></div><div class="tim" id="skTip"></div><div id="skBody"></div></div><div class="ok" id="skOk"></div></div>

<div class="card" id="cSam"><div class="samrow"><div class="samimg">__SAM_MINI__</div><div><h2>🐾 Spot Sam!</h2><p>Sam, Greg's puppy, sneaks onto the stream at random. Tap the moment you see him for stars ⭐ (first spotter gets 5).</p></div></div>
<button class="big" id="samBtn">🐶 I spotted Sam!</button><div class="ok" id="samOk"></div></div>

<div class="card" id="cBoard"><h2>🏆 Top Sam Spotters this week</h2><p id="bdSub">Resets every Sunday. First to spot Sam gets 5 stars, everyone after gets 3.</p><ol class="bd" id="bd"><li>No spotters yet this week. Be the first!</li></ol></div>

<div class="card"><h2>🔭 Your sky right now</h2><p>Tell everyone watching what you can see.</p>
<div class="grid"><button data-k="clear">✨ Clear</button><button data-k="cloudy">☁️ Cloudy</button><button data-k="meteor">☄️ I saw a meteor!</button><button data-k="iss">🛰️ I saw the space station</button></div><div class="ok" id="repOk"></div></div>

<div class="card" id="cBingo"><h2>🎯 Sky Bingo</h2><p>Tap what you spot. Marks show on the stream. Just for fun: no prize, and never for a like or a subscribe.</p>
<div class="grid" id="bnPh"><button data-b="plane">✈️ Plane</button><button data-b="bird">🐦 Bird</button><button data-b="sat">🛰️ Satellite</button><button data-b="moon">🌙 Moon</button><button data-b="cloud">☁️ Cloud</button><button data-b="trail">〰️ Contrail</button><button data-b="bug">🪲 Bug</button><button data-b="kite">🪁 Kite</button></div><div class="ok" id="bnOk"></div></div>


<p class="foot"><a href="https://www.youtube.com/@ournightskyus/live">Watch the live stream</a> · We only keep your city, never your exact location.<br>Our Night Sky · Keep looking up!</p>
<script>
const $=id=>document.getElementById(id),ls={g(k){try{return localStorage.getItem(k)}catch(e){return null}},s(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
let voter=ls.g('ons_voter');if(!voter){voter=Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2);ls.s('ons_voter',voter)}
$('nm').value=ls.g('ons_name')||'';if($('nm').value)$('nmBtn').textContent='✓ Saved';
const saveName=()=>{const n=$('nm').value.trim();ls.s('ons_name',n);$('nmBtn').textContent='✓ Saved';$('nmOk').textContent=n?'Saved! Hi '+n+' 👋 Your name now goes with everything you tap.':'Saved. You will show as a stargazer.';$('nm').blur()};
$('nmBtn').onclick=saveName;$('nm').onkeydown=e=>{if(e.key==='Enter')saveName()};$('nm').oninput=()=>{$('nmBtn').textContent='Save';$('nmOk').textContent=''};
const post=(p,b)=>fetch(p,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({...b,name:$('nm').value.trim()})}).then(r=>r.json());
let loc=null,skew=0,round=null,picked={};
const loadBoard=()=>fetch('/api/samboard').then(r=>r.json()).then(d=>{if(!d.week||!d.week.length)return;const T=['🏆','🥈','🥉'];$('bd').innerHTML='';d.week.forEach((x,i)=>{const li=document.createElement('li');li.textContent=(T[i]||'')+' '+x.name+(x.firsts?' · '+x.firsts+' first':'');const b=document.createElement('b');b.textContent=x.pts+' ⭐';li.prepend(b);$('bd').appendChild(li)})}).catch(()=>{});loadBoard();setInterval(loadBoard,6e4);
let samWait=0;$('samBtn').onclick=async()=>{if(Date.now()<samWait)return;const B=$('samBtn');B.disabled=true;$('samOk').textContent='';
  try{const r=await post('/api/sam',{voter});
    if(r.hit){$('samOk').textContent=r.rank===1?'🎉 You got him FIRST! +'+5*(r.x||1)+' stars'+(r.x>1?' (sleigh, DOUBLE!)':'')+'. Watch for your name on the stream!':'🎉 You spotted Sam! You were #'+r.rank+'. +'+3*(r.x||1)+' stars ⭐';setTimeout(loadBoard,1500);samWait=Date.now()+30e3;B.textContent='🐾 Got him! Watch for the next one';setTimeout(()=>{B.textContent='🐶 I spotted Sam!';B.disabled=false},30e3);return}
    $('samOk').textContent=r.wait?'Too many guesses! Take a breather and watch for him. 👀':'Not yet! Sam is hiding. Keep watching 👀';samWait=Date.now()+(r.wait?6e4:15e3)}
  catch(e){$('samOk').textContent='Could not reach the stream. Try again.';samWait=Date.now()+5e3}
  setTimeout(()=>{B.disabled=false},Math.max(0,samWait-Date.now()))};
const label=l=>l.city+(l.region?', '+l.region:'');
fetch('/api/hello').then(r=>r.json()).then(h=>{skew=h.round.now-Date.now();if(h.city){loc=h;$('where').innerHTML='Watching from <b></b>?';$('where').querySelector('b').textContent=label(h);$('pinBtn').disabled=false}else{$('where').textContent='Type your city below.';$('chg').hidden=false}showRound(h.round)});
$('chgBtn').onclick=()=>{$('chg').hidden=false;$('cityIn').focus()};
let ct;$('cityIn').oninput=()=>{clearTimeout(ct);ct=setTimeout(async()=>{const q=$('cityIn').value.trim();if(q.length<2)return;
  const r=await fetch('https://geocoding-api.open-meteo.com/v1/search?count=5&language=en&format=json&name='+encodeURIComponent(q)).then(r=>r.json()).catch(()=>({}));
  $('cityRes').innerHTML='';(r.results||[]).forEach(g=>{const b=document.createElement('button');const l={city:g.name,region:g.country_code==='US'?(g.admin1||''):(g.country||''),cc:g.country_code||'',lat:g.latitude,lon:g.longitude};b.textContent=label(l)+(g.country_code==='US'?'':'');b.onclick=()=>{loc=l;loc.chosen=1;$('where').innerHTML='Watching from <b></b>';$('where').querySelector('b').textContent=label(l);$('chg').hidden=true;$('pinBtn').disabled=false};$('cityRes').appendChild(b)})},350)};
$('pinBtn').onclick=async()=>{$('pinBtn').disabled=true;const r=await post('/api/pin',loc&&loc.chosen?loc:{}).catch(()=>({}));
  if(r.ok){$('pinBtn').textContent='🌟 You\\'re on the map!';$('pinBtn').classList.add('done');$('pinOk').textContent=r.dup?'Your light is already glowing tonight. Look for it on the viewer map!':'Look for your light on the viewer map. It shows up within a few seconds.'}else{$('pinBtn').disabled=false;$('pinOk').textContent='Hmm, that didn\\'t work. Try again or change your city.'}};
document.querySelectorAll('[data-k]').forEach(b=>b.onclick=async()=>{b.disabled=true;const r=await post('/api/report',{k:b.dataset.k}).catch(()=>({}));b.classList.add('done');
  $('repOk').textContent=r.ok?(b.dataset.k==='meteor'?'☄️ Wow! Counted. Keep watching!':b.dataset.k==='iss'?'🛰️ Awesome! Wave at the crew!':'Thanks! Shared with everyone watching.'):'Try again in a moment.';setTimeout(()=>{b.disabled=false;b.classList.remove('done')},180000)});
document.querySelectorAll('[data-b]').forEach(b=>b.onclick=async()=>{b.disabled=true;const r=await post('/api/skyact',{voter,k:'bingo',v:b.dataset.b}).catch(()=>({}));
  $('bnOk').textContent=r.ok?'Marked! Watch the stream.':'Try again in a moment.';if(r.ok)b.classList.add('done');setTimeout(()=>{b.disabled=false},8000)});
function showRound(r){round=r;const g=$('gOpts');g.innerHTML='';$('gOk').textContent='';const open=r.k!=='board'&&Date.now()+skew<r.close;
  if(r.k==='vote'){$('gT').textContent='🔭 You pick what\\'s next';$('gQ').textContent=open?'What should the stream show next?':'Votes are in! Watch the stream.'}
  else if(r.k==='trivia'){$('gT').textContent='✨ Sky trivia';$('gQ').textContent=r.q}
  else{$('gT').textContent='🎮 Live game';$('gQ').textContent='Next game starts soon. Leaderboard is on screen now!'}
  (r.opts||[]).forEach((o,i)=>{const b=document.createElement('button');b.textContent=(r.k==='vote'?(i+1):'ABC'[i])+'   '+o;if(picked[r.n]===i)b.classList.add('hl');if(r.a!=null&&i===r.a)b.classList.add('hl');b.disabled=!open||picked[r.n]!=null&&r.k==='trivia';
    b.onclick=async()=>{const x=await post('/api/answer',{n:r.n,choice:i,voter}).catch(()=>({}));if(x.ok){picked[r.n]=i;showRound(r);$('gOk').textContent=r.k==='vote'?'Vote counted! You can change it until the round closes.':'Locked in! Watch the stream for the answer.'}else $('gOk').textContent='This round just closed. A new one starts soon!'};g.appendChild(b)});
  if(r.k==='trivia'&&r.a!=null)$('gOk').textContent=(picked[r.n]===r.a?'⭐ You got it! ':picked[r.n]!=null?'Not this time. ':'')+'Answer: '+r.opts[r.a]+'. '+r.fact}
/* Santa hat only Dec 1 to 25 */{const d=new Date(),x=document.querySelector('.samimg .xhat');if(x&&!(d.getMonth()===11&&d.getDate()<=25))x.style.display='none'}
// the meteor cam extras: what is open right now comes from the stream (/api/sky), taps go to /api/skyact
let sky=null,skTab='',skMine=[],skDots=0,skSig='',skBusy=0;
const skDo=async(k,v,msg)=>{if(Date.now()<skBusy)return;skBusy=Date.now()+2500;$('skOk').textContent='Sending…';const r=await post('/api/skyact',{voter,k,v}).catch(()=>({}));$('skOk').textContent=r.ok?msg:r.error==='wait'?'One at a time! Try again in a minute.':r.error==='name'?'Please pick another name for it.':r.error==='closed'?'That one just closed. Try another!':'Could not reach the stream. Try again.';return r.ok};
const skBtn=(t,f,c)=>{const b=document.createElement('button');b.type='button';b.textContent=t;if(c)b.className=c;b.onclick=f;return b};
const SKT={peek:['🔭 Peek','Tap one. Greg\u2019s own photo opens at its real spot in the live sky!'],light:['✨ Starlight','Tap a star and see what year its light left.'],exit:['🛰️ Satellite','Which side of the picture will it leave? A right answer wins stars.'],square:['🎯 Next meteor','Call the square where the next one will show. It counts until our camera catches a streak.'],draw:['✏️ Draw','Tap three or more stars to connect them, then name your constellation.']};
function skDraw(){const B=$('skBody');B.innerHTML='';$('skTip').textContent=SKT[skTab][1];const C=document.createElement('div');C.className='chips';
  if(skTab==='peek'||skTab==='light'){sky[skTab].forEach((n,i)=>C.appendChild(skBtn(n,()=>skDo(skTab,n,'Sent! Watch the sky camera on the stream. 👀'))));B.appendChild(C)}
  if(skTab==='exit'){const g=document.createElement('div');g.className='grid';[['left','⬅️ Left'],['right','➡️ Right'],['top','⬆️ Top'],['bottom','⬇️ Bottom']].forEach(x=>g.appendChild(skBtn(x[1],()=>skDo('exit',x[0],'Locked in: '+x[0]+'! Your newest guess counts.'))));B.appendChild(g)}
  if(skTab==='square'){const g=document.createElement('div');g.className='sq';[1,2,3].forEach(r=>'abcd'.split('').forEach(c=>g.appendChild(skBtn(c.toUpperCase()+r,async e=>{const t=e.target;if(await skDo('square',c+r,'You called '+c.toUpperCase()+r+'! 10 stars if the next streak lands there.')){g.querySelectorAll('.hl').forEach(x=>x.classList.remove('hl'));t.classList.add('hl')}}))));B.appendChild(g)}
  if(skTab==='draw'){const D=sky.draw;if(skDots!==D.id){skDots=D.id;skMine=[]}const N='http://www.w3.org/2000/svg',s=document.createElementNS(N,'svg');s.id='skMap';s.setAttribute('viewBox','0 0 1056 594');const el=(t,a)=>{const e=document.createElementNS(N,t);for(const k in a)e.setAttribute(k,a[k]);s.appendChild(e);return e};
    const pl=el('polyline',{fill:'none',stroke:'#ff9fd0','stroke-width':8,'stroke-linejoin':'round','stroke-linecap':'round'}),upd=()=>pl.setAttribute('points',skMine.map(i=>D.p[i].join(',')).join(' '));
    D.p.forEach((p,i)=>{const c=el('circle',{cx:p[0],cy:p[1],r:14,fill:'#fff'}),h=el('circle',{cx:p[0],cy:p[1],r:62,fill:'transparent'});h.style.cursor='pointer';if(skMine.includes(i))c.setAttribute('fill','#ff9fd0');h.onclick=()=>{if(skMine[skMine.length-1]===i||skMine.length>=9)return;skMine.push(i);c.setAttribute('fill','#ff9fd0');upd()}});upd();B.appendChild(s);
    const i=document.createElement('input');i.maxLength=18;i.placeholder='Name it, e.g. Dragon';i.id='skNm';B.appendChild(i);const g=document.createElement('div');g.className='grid';g.appendChild(skBtn('Start over',()=>{skMine=[];skDraw()}));
    g.appendChild(skBtn('🌟 Send it up',async()=>{if(new Set(skMine).size<3){$('skOk').textContent='Tap at least three stars first.';return}if(i.value.trim().length<2){$('skOk').textContent='Give it a name first.';i.focus();return}if(await skDo('draw',{id:D.id,i:skMine,w:i.value.trim()},'Sent! Your constellation goes up on the stream soon. 🌟')){skMine=[];skDraw()}}));B.appendChild(g)}}
async function skLoad(){if(document.hidden)return;const r=await fetch('/api/sky').then(r=>r.json()).catch(()=>null);if(!r)return;sky=r;const on=r.on,T=on?Object.keys(SKT).filter(k=>k==='peek'||k==='light'?(r[k]||[]).length:k==='exit'?r.exit&&r.exit.until>r.now:r[k]):[];
  $('skAll').hidden=!T.length;$('skP').textContent=T.length?'The sky camera sees stars right now. What you tap goes up on the stream.':'Opens after dark (US Eastern time) when our sky camera can see the stars. Come back tonight!';if(!T.length){skTab='';skSig='';return}
  const g=JSON.stringify([T,r.peek,r.light,r.exit,r.draw&&r.draw.id]);if(g===skSig)return;const keep=skTab==='draw'&&$('skNm')&&T.includes('draw')&&r.draw.id===skDots;skSig=g;if(!T.includes(skTab))skTab=T.includes('exit')?'exit':T[0];
  const tabs=()=>{$('skTabs').innerHTML='';T.forEach(k=>$('skTabs').appendChild(skBtn(SKT[k][0],()=>{skTab=k;$('skOk').textContent='';tabs();skDraw()},k===skTab?'on':'')))};tabs();if(!keep)skDraw()}
skLoad();setInterval(skLoad,12000);document.addEventListener('visibilitychange',skLoad);
setInterval(async()=>{const now=Date.now()+skew;if(round){const left=Math.max(0,Math.round((round.close-now)/1000));$('gTim').textContent=round.k!=='board'&&left>0?'Closes in '+Math.floor(left/60)+':'+String(left%60).padStart(2,'0'):''}
  if(!round||now>round.end||(round.k==='trivia'&&now>round.close&&round.a==null)){const r=await fetch('/api/round').then(r=>r.json()).catch(()=>null);if(r){skew=r.now-Date.now();showRound(r)}}},1000);
</script></body></html>`;
