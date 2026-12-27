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
