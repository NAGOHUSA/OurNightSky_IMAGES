# How the 16 Quadrantids countdown Shorts were made (2026-12-28). RAW = Greg's Drive originals, named by the first 8 letters of the file name.
import json,subprocess,sys,pathlib
# Since 2026-12-31 it reads the same originals from meteors/ (FILES), so it runs in any checkout: python3 make.py 07 08 (writes src/ and out/ in the current folder)
REPO=pathlib.Path(__file__).resolve().parents[3];M=str(REPO/'meteors')+'/meteor-'
FILES={'196ac538':'2026-11-15-0415','e8a06e19':'color-trail','8102be6a':'2026-10-06-0308','3fc05c2f':'2026-08-21-0231','1d08800b':'2026-11-18-0421','cafa6ad0':'2026-07-13-0247','94e54caf':'2026-11-12-0519','finalMP4':'2026-05-20-2220','79bee28d':'2026-09-18-0605','v_e7017a':'2026-05-14-0354','3850b359':'2026-11-13-0105','MyMovie8':'2023-09-19-2110','6901053e':'2026-06-28-0100','2ae459ed':'2026-07-13-0148','5ff4bba0':'2024-12-13-0151'}
def raw(c):return M+FILES[c]+'.mp4'
for q in ('src','out'):pathlib.Path(q).mkdir(exist_ok=True)
# id, date, clip, crop(x,size|None), (a,b), note, title, captions
S=[
('01-brightest','2026-12-28','196ac538',(840,1080),(.05,2.6),'📷 Our sky camera · Nov 15, 2026','This Meteor Lit Up Our WHOLE Camera ☄️ Quadrantids Are Next! #Shorts',
 [['t','WAIT FOR THE FLASH',3.4],['t','The brightest meteor in our whole collection. Real camera, real sky.',4.4],['s','I barked at it. It left. You\'re welcome!',3.2],['t','Next big shower: the Quadrantids, Sunday night, January 3!',4.4]]),
('02-glowing-trail','2026-12-29','e8a06e19',(250,912),(0,4.2),'📷 Our sky camera','This Meteor Left a Trail That Kept GLOWING ☄️ #Shorts',
 [['t','WATCH THE TRAIL',3.4],['t','The meteor is gone in a blink. Its trail keeps on glowing.',4.4],['s','Like when I run past with muddy paws!',3.2],['t','Watch for one Sunday night, January 3: the Quadrantids!',4.4]]),
('03-one-second','2026-12-29','8102be6a',(840,1080),(1.0,2.6),'📷 Our sky camera · Oct 6, 2026','You Have ONE Second to Find the Meteor ☄️ Ready? #Shorts',
 [['t','FIND IT IN 1 SECOND',3.2],['t','Here it comes again, slower. Top right corner!',4.2],['s','Found it! Do I get a treat or a star?',3.2],['t','Practice now. The Quadrantids peak Sunday night, January 3!',4.4]]),
('04-one-good-night','2026-12-29','3fc05c2f',(840,1080),(0,1.7),'📷 Our sky camera · Aug 21, 2026','This Meteor Shower Has Only ONE Good Night ☄️ Jan 3 #Shorts',
 [['t','ONE NIGHT ONLY',3.0],['t','Most big showers last for nights. The Quadrantids peak for hours.',4.8],['t','Look from midnight to dawn: Sunday night into Monday, January 4.',4.6],['s','I set an alarm. The alarm is me. BARKING.',3.4]]),
('05-count-them','2026-12-30','COUNT',None,None,'📷 Our sky camera · 2026','How Many Meteors Can You Count? ☄️ Most People Miss One #Shorts',
 [['t','COUNT THE METEORS',4.0],['t','Real meteors from our own sky camera. Keep counting!',6.8],['s','I got SIX. Did you get them all?',3.6],['t','Now try it for real: the Quadrantids, Sunday night, January 3!',4.4]]),
('06-clouds-lit','2026-12-30','1d08800b',(60,1080),(.3,2.4),'📷 Our sky camera · Nov 18, 2026','A Meteor Lit Up the CLOUDS From Behind ☄️ #Shorts',
 [['t','IT LIT UP THE CLOUDS',3.4],['t','Look again after the flash. It left a thin glowing line!',4.4],['s','Who turned on the ceiling light?!',3.0],['t','More to come: the Quadrantids peak Sunday night, January 3!',4.4]]),
('07-lost-constellation','2026-12-30','cafa6ad0',(840,1080),(1.1,2.8),'📷 Our sky camera · Jul 13, 2026','This Meteor Shower Is Named After a Constellation That\'s GONE ☄️ #Shorts',
 [['t','THE LOST CONSTELLATION',3.2],['t','The Quadrantids are named for the Wall Quadrant, an old star pattern.',4.8],['t','It is not on star maps anymore. Its meteor shower still is!',4.4],['s','They LOST a constellation? Did they check the couch?',3.4]]),
('08-look-wrong-way','2026-12-31','94e54caf',(840,1080),(1.2,2.4),'📷 Our sky camera · Nov 12, 2026','You\'re Watching Meteor Showers WRONG ☄️ Do This Instead #Shorts',
 [['t','STOP STARING AT 1 SPOT',3.2],['t','Lie back and take in as much sky as you can. Meteors pop up anywhere!',5.0],['t','Give your eyes 20 minutes in the dark. No phone!',4.4],['s','Lie down and do nothing? I was BORN for this.',3.4]]),
('09-moon-vs-meteor','2026-12-31','finalMP4',None,(.05,2.4),'📷 Our sky camera · May 20, 2026','Meteor vs. Moon: Who Wins? ☄️🌙 #Shorts',
 [['t','METEOR vs. MOON',3.2],['t','A bright Moon hides faint meteors. This one was too bright to hide!',4.8],['t','Good news: on January 3 the Moon is a thin sliver that rises late.',4.8],['s','Thanks for sharing the sky, Moon!',3.0]]),
('10-meteor-or-satellite','2027-01-01','79bee28d',(312,1080),(.55,1.3),'📷 Our sky camera · Sep 18, 2026','Meteor or Satellite? We Honestly Don\'t Know 🤔☄️ #Shorts',
 [['t','WHAT WAS THAT?!',3.0],['t','One flash, no streak. A meteor heading right at us? A satellite?',5.0],['s','I vote giant space firefly!',3.0],['t','Tell us your guess! Then watch for real streaks on January 3.',4.4]]),
('11-rock-or-comet','2027-01-01','v_e7017a',(0,1080),(.95,2.9),'📷 Our sky camera · May 14, 2026','This Meteor Shower Comes From a Mystery Rock ☄️ #Shorts',
 [['t','WHO THREW THAT ROCK?',3.2],['t','Most showers come from comets. The Quadrantids come from 2003 EH1.',4.8],['t','It looks like an asteroid, but it may be a comet that ran out of gas!',5.0],['s','Same as me after dinner.',2.8]]),
('12-grain-of-sand','2027-01-02','3850b359',(500,1080),(0,.75),'📷 Our sky camera · Nov 13, 2026','Did You Catch It? A Real Meteor on Our Sky Camera ☄️🐶 #Shorts',
 [['t','DID YOU CATCH IT?',3.2],['t','Most meteors start as bits about the size of a grain of sand.',4.6],['s','I chased it. It did NOT come back.',3.2],['t','Tomorrow night: the Quadrantids! Look from midnight to dawn.',4.4]]),
('13-cloudy-plan','2027-01-02','MyMovie8',(200,1080),(1.6,3.3),'📷 Our sky camera · Sep 19, 2023','Cloudy for the Meteor Shower? Don\'t Give Up Yet ☁️☄️ #Shorts',
 [['t','CLOUDY? KEEP LOOKING!',3.2],['t','This meteor shot right through a gap in the clouds.',4.2],['t','Tomorrow night, check the sky every hour until dawn.',4.2],['s','Or watch with us. My couch has no clouds!',3.4]]),
('14-tonight','2027-01-03','6901053e',(100,1080),(.8,2.1),'📷 Our sky camera · Jun 28, 2026','TONIGHT: The Quadrantid Meteor Shower ☄️ When to Look #Shorts',
 [['t','METEOR SHOWER TONIGHT!',3.2],['t','The Quadrantids! Best from midnight until dawn, all across the US.',5.0],['t','Bundle up, lie back, look up. Just your eyes, no telescope!',4.6],['s','I packed snacks. They are all mine.',3.2]]),
('15-hundred-an-hour','2027-01-03','2ae459ed',(840,1080),(.9,2.2),'📷 Our sky camera · Jul 13, 2026','Will You REALLY See 100 Meteors an Hour Tonight? ☄️ #Shorts',
 [['t','100 METEORS AN HOUR?',3.2],['t','That is for a perfect, dark sky. Near city lights, expect far fewer.',4.8],['t','So go somewhere dark tonight and stay at least an hour!',4.4],['s','One is enough. I only have one mouth!',3.2]]),
('16-watch-with-us','2027-01-03','5ff4bba0',None,(.75,2.2),'📷 Our sky camera · Dec 13, 2024 (a Geminid)','Watch the Meteor Shower With Us TONIGHT ☄️🔴 #Shorts',
 [['t','STAY UP WITH US!',3.2],['t','Our sky camera watches all night. If the stars are out, so are we.',4.8],['s','See a streak? Type METEOR and I\'ll count it!',3.6],['t','Quadrantids: tonight, midnight to dawn. Keep looking up!',4.4]]),
]
PIC={'03':{'pic_scale':.92},'08':{'pic_y':130},'11':{'pic_y':130},'12':{'pic_y':130},'15':{'pic_y':130}}      # keeps the meteor clear of YouTube's buttons
FF=['ffmpeg','-v','error','-y'];ENC=['-an','-c:v','libx264','-preset','fast','-crf','10','-pix_fmt','yuv420p']
def crop(c):return f',crop={c[1]}:{c[1]}:{c[0]}:0' if c else ''
def build(i,clip,c,w):
    o=f'src/{i}.mp4'
    if clip=='COUNT':
        P=[('3fc05c2f',840,0,1.8),('b359857c',312,0,1.8),('bdcb1e73',840,.9,2.7),('cb57bf7f',200,0,1.8),('94e54caf',840,1.1,2.9),('a5eb6914',0,1.5,3.3)]
        a=[];f=''
        for k,(r,x,s,e) in enumerate(P):a+=['-i',raw(r)];f+=f'[{k}:v]trim={s}:{e},setpts=PTS-STARTPTS,fps=30,crop=1080:1080:{x}:0,setsar=1[p{k}];'
        f+=''.join(f'[p{k}]' for k in range(6))+'concat=n=6:v=1[o]'
        subprocess.run(FF+a+['-filter_complex',f,'-map','[o]']+ENC+[o],check=True);return o
    a,b=w;s=max(0,a-.15)
    f=f"[0:v]split[x][y];[x]trim={s}:{b+.5},setpts=PTS-STARTPTS,fps=30{crop(c)},setsar=1[n];[y]trim={s}:{b+.15},setpts=(PTS-STARTPTS)/0.35,fps=30{crop(c)},setsar=1[z];[n][z]concat=n=2:v=1[o]"
    subprocess.run(FF+['-i',raw(clip),'-filter_complex',f,'-map','[o]']+ENC+[o],check=True);return o
for i,d,clip,c,w,note,title,cap in S:
    if len(sys.argv)>1 and not any(i.startswith(x) for x in sys.argv[1:]):continue
    s=build(i,clip,c,w);j={'date':d,'title':title,'src':str(pathlib.Path(s).resolve()),'note':note,'captions':cap,**PIC.get(i[:2],{})}
    pathlib.Path(f'src/{i}.json').write_text(json.dumps(j,ensure_ascii=False))
    r=subprocess.run(['python3',str(REPO/'shorts/capture_av1.py'),f'src/{i}.json',f'out/{i}.mp4'],capture_output=True,text=True);print(r.stdout.strip() or r.stderr[-400:],flush=True)
