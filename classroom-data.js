// Classroom Sky Crew: shared by the stream page (build.py injects it), the play Worker build and live.ournightsky.us/classroom (copied there).
// One sky question a day (Eastern date), science only. q = question, a = answer, talk = a prompt for the class.
// Every answer was checked against NASA pages before it went in. Keep q under 95 characters and a under 150.
var CLASS_GRADES=['Pre-K','Kindergarten','1st grade','2nd grade','3rd grade','4th grade','5th grade','6th grade','7th grade','8th grade','9th grade','10th grade','11th grade','12th grade','Mixed grades','Homeschool','Club or group'];
var CLASS_Q=[
 {q:'Why does the Moon seem to change shape during the month?',a:'It does not change. Half the Moon is always lit by the Sun. As it circles Earth, we see more or less of that lit half.',talk:'What shape was the Moon the last time you saw it?'},
 {q:'Why do stars twinkle?',a:'Starlight bends as it passes through moving air. The star is steady. Our air makes it shimmer.',talk:'Would stars twinkle if you stood on the Moon?'},
 {q:'Why do we have seasons?',a:'Earth is tilted about 23.5 degrees. The half tipped toward the Sun gets summer. It is not about being closer to the Sun.',talk:'When it is summer here, what season is it in Australia?'},
 {q:'If the Sun switched off, how long before we noticed?',a:'About 8 minutes and 20 seconds. That is how long sunlight takes to travel 93 million miles to Earth.',talk:'What would you do with those 8 minutes?'},
 {q:'Why is the Moon covered in craters, while Earth has so few?',a:'Both got hit. Earth has wind, rain and moving ground that erase craters. The Moon has no air or weather, so they stay.',talk:'What else could a footprint on the Moon tell us?'},
 {q:'What is a shooting star?',a:'Not a star at all. It is a bit of space dust, often smaller than a grain of sand, burning up in our air.',talk:'Has anyone here seen one? Where were you?'},
 {q:'Why is Mars red?',a:'Its dust is full of iron oxide. That is rust.',talk:'What else have you seen turn rusty?'},
 {q:'How many Earths would fit side by side across the Sun?',a:'About 109.',talk:'Guess first: 9, 109 or 1,009?'},
 {q:'Is the Sun a star?',a:'Yes. It is the closest star to Earth. The other stars look tiny only because they are so far away.',talk:'What would our sky look like with two Suns?'},
 {q:'Where do the stars go in the daytime?',a:'Nowhere. They are still there. Sunlight scattered by our air makes the sky too bright to see them.',talk:'When can you see a star in the daytime? (Hint: the Sun counts.)'},
 {q:'Why does the Sun rise in the east and set in the west?',a:'Earth spins toward the east. The Sun is not moving across our sky. We are turning.',talk:'Stand up and turn slowly. What seems to move?'},
 {q:'What makes the northern and southern lights?',a:'Particles from the Sun follow Earth\'s magnetic field toward the poles and make the air glow. Oxygen glows green.',talk:'What colors would you expect to see?'},
 {q:'Why do astronauts float on the space station?',a:'They are falling around Earth all the time. Gravity up there is still about 90 percent as strong as on the ground.',talk:'Have you felt your stomach float on a swing or a ride?'},
 {q:'How old is the light we see from the Andromeda Galaxy?',a:'About 2.5 million years old. It left long before anyone was here to see it.',talk:'When you look at the sky, are you looking at the past?'},
 {q:'How many Earths could fit inside Jupiter?',a:'About 1,300.',talk:'Guess first: 13, 130 or 1,300?'},
 {q:'Why do we always see the same side of the Moon?',a:'The Moon turns once for every trip around Earth, so the same face always points at us.',talk:'Try it: walk around a chair while always facing it.'},
 {q:'What is a constellation?',a:'A pattern of stars that people named. Astronomers use 88 official constellations to map the whole sky.',talk:'What pattern would you draw in the stars?'},
 {q:'Why does a comet have a tail?',a:'Sunlight warms its ice into gas and dust. The Sun pushes that away, so the tail always points away from the Sun.',talk:'Which way would the tail point if the comet was leaving the Sun?'},
 {q:'How hot is the surface of the Sun?',a:'About 10,000 degrees Fahrenheit (5,500 Celsius).',talk:'What is the hottest thing you have ever felt?'},
 {q:'What is a galaxy?',a:'A huge family of stars, gas and dust held together by gravity. Ours, the Milky Way, has at least 100 billion stars.',talk:'How long would it take to count to 100 billion?'},
 {q:'How far away is the Moon?',a:'About 239,000 miles (384,000 km). You could line up about 30 Earths in the gap.',talk:'How long would that take in a car on the highway?'},
 {q:'Which planet is the hottest? (It is not the closest to the Sun.)',a:'Venus. Its thick air traps heat, so it stays near 870 degrees Fahrenheit (465 Celsius).',talk:'Why might thick air keep a planet hot?'},
 {q:'What are Saturn\'s rings made of?',a:'Billions of pieces of ice and rock. Some are as small as dust. Some are as big as a house.',talk:'Why do you think the rings look solid from far away?'},
 {q:'Is a light-year a time or a distance?',a:'A distance. It is how far light travels in one year: almost 6 trillion miles.',talk:'What other words sound like one thing but mean another?'},
 {q:'Can you ever see the Moon in the daytime?',a:'Yes, often. The Moon is up during the day about half the time, and it is bright enough to show in a blue sky.',talk:'Look for it this week. Who can spot it first?'},
 {q:'How many sunrises do space station astronauts see each day?',a:'About 16. The station circles Earth about every 90 minutes at 17,500 miles per hour.',talk:'How would you know when to go to bed?'},
 {q:'How can the stars help you find north or south?',a:'In the north, the Big Dipper\'s two end stars point to Polaris, the North Star. In the south, the Southern Cross points the way.',talk:'Which one can you see from where you live?'},
 {q:'Why can we see different constellations in winter and summer?',a:'Earth travels around the Sun. Our night side faces a different part of space each season.',talk:'Which star pattern do you see in winter?'},
 {q:'What is space weather?',a:'Storms from the Sun. Flares and bursts of particles can disturb radios, satellites and power lines, and light up auroras.',talk:'Why would a pilot or an astronaut check space weather?'},
 {q:'What is the Sun made of?',a:'Mostly hydrogen and helium. It is a ball of glowing hot gas with no solid ground.',talk:'Where have you seen helium before?'},
 {q:'How many planets are in our solar system?',a:'Eight. Pluto has been called a dwarf planet since 2006.',talk:'Can you name all eight in order?'},
 {q:'Why does the Moon look so big when it is near the horizon?',a:'It is a trick of the brain called the Moon illusion. Measure it with your thumb. It is the same size all night.',talk:'Try it at the next moonrise and report back.'},
 {q:'How much of our solar system\'s stuff is in the Sun?',a:'About 99.8 percent. All the planets together are just the leftovers.',talk:'If the solar system was a pizza, how big is the planets\' slice?'},
 {q:'How old is the Sun?',a:'About 4.6 billion years old. It is roughly halfway through its life.',talk:'How do you think scientists figured that out?'},
 {q:'Can you hear sound in space?',a:'No. Sound needs air or something else to travel through, and space is almost empty.',talk:'How do astronauts talk to each other on a spacewalk?'},
 {q:'How long does Earth take to spin once? To go around the Sun once?',a:'One spin takes about 24 hours. One trip around the Sun takes about 365 and a quarter days. That quarter is why we have leap years.',talk:'How many trips around the Sun have you made?'}
];
// Day number on the Eastern calendar (UTC-5, same clock the games use), so the stream and the teacher page agree.
function classQ(now){var d=Math.floor((now-5*36e5)/864e5);return CLASS_Q[((d%CLASS_Q.length)+CLASS_Q.length)%CLASS_Q.length]}
