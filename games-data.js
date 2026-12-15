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
function roundAt(ms){const n=Math.floor((ms-GAME_EPOCH)/ROUND_MS),t0=GAME_EPOCH+n*ROUND_MS,k=['vote','trivia','board'][((n%3)+3)%3];
  const r={n,k,t0,close:t0+(k==='vote'?.6:k==='trivia'?.5:0)*ROUND_MS,end:t0+ROUND_MS};
  if(k==='vote'){const p=VOTE_POOL.slice(),rnd=gameRng(n);for(let i=p.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[p[i],p[j]]=[p[j],p[i]]}r.opts=p.slice(0,3)}
  if(k==='trivia'){const T=TRIVIA[((n*7)%TRIVIA.length+TRIVIA.length)%TRIVIA.length];r.q=T[0];r.opts=T[1];r.a=T[2];r.fact=T[3]}
  return r}
// Spot Sam: Greg's pup Sam sneaks onto the stream at random times. Like the game rounds, his schedule follows the clock,
// so the stream, the chat reader and the phone Worker all agree on when he was on screen.
var SAM_SLOT=480000,SAM_SHOW=26000,SAM_ACTS=['peekL','peekR','trot','rocket','hang','duo','peekL','trot'];
// he shows up in about 4 of every 5 eight-minute windows, and never skips two windows in a row (so the longest wait is about 16 minutes)
function samRaw(n){return gameRng(n*97+13)()<=0.8}
function samAt(n){if(!samRaw(n)&&samRaw(n-1))return null;const t0=GAME_EPOCH+n*SAM_SLOT,r=gameRng(n*97+13);r();
  const start=t0+35000+Math.floor(r()*(SAM_SLOT-100000));return{n,start,end:start+SAM_SHOW,act:SAM_ACTS[Math.floor(r()*SAM_ACTS.length)],v:r()}}
// the appearance a spot at time ms belongs to; grace covers stream delay and chat being read once a minute
function samNear(ms,grace){const n=Math.floor((ms-GAME_EPOCH)/SAM_SLOT);for(const k of[n,n-1]){const a=samAt(k);if(a&&ms>=a.start-3000&&ms<=a.end+grace)return a}return null}
