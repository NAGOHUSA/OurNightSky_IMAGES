#!/usr/bin/env python3
"""Composes lofi-day.mp3, the daytime music for the 24/7 stream: original "coffee shop under the stars" lo-fi.
Everything is synthesized here (no samples, no loops from anyone else), so there is nothing to license.
Usage: python3 music/make_lofi.py [out.mp3] [--only N]     needs numpy, scipy, ffmpeg
"""
import sys, os, subprocess, zlib, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR=44100
def filt(x,kind,f,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
def hz(m): return 440*2**((m-69)/12)
def fade(x,a=.004,r=.03):
    n=len(x); A=min(n,int(a*SR)); R=min(n,int(r*SR))
    x[:A]*=np.linspace(0,1,A); x[-R:]*=np.linspace(1,0,R); return x
cache={}
def memo(f):
    def g(*a):
        k=(f.__name__,)+a
        if k not in cache: cache[k]=f(*a)
        return cache[k]
    return g
@memo
def rhodes(m,dur,vel):              # soft FM electric piano
    t=np.arange(int((dur+.5)*SR))/SR; f=hz(m); d=1.5*(60/m)
    body=np.sin(2*np.pi*f*t+(.25+1.1*vel)*np.exp(-t*2.2)*np.sin(2*np.pi*f*t))
    tine=np.sin(2*np.pi*f*t+.5*np.exp(-t*9)*np.sin(2*np.pi*f*7*t))*np.exp(-t*5)
    x=(body*np.exp(-t/d)+.22*vel*tine)*np.where(t<dur,1,np.exp(-(t-dur)*9))
    return fade(x*vel)
@memo
def bass(m,dur,vel):
    t=np.arange(int((dur+.08)*SR))/SR; f=hz(m)
    x=np.sin(2*np.pi*f*t)+.28*np.sin(4*np.pi*f*t)*np.exp(-t*3)+.08*np.sin(6*np.pi*f*t)*np.exp(-t*6)
    return fade(np.tanh(1.2*x)*np.exp(-t*.7)*vel,.008,.08)
@memo
def bell(m,vel):                    # glassy music-box star
    t=np.arange(int(2.6*SR))/SR; f=hz(m)
    x=np.sin(2*np.pi*f*t)*np.exp(-t*2.0)+.30*np.sin(2*np.pi*f*2.0*t+.4)*np.exp(-t*3.4)+.10*np.sin(2*np.pi*f*4.07*t)*np.exp(-t*8)
    return fade(x*vel,.006,.2)
@memo
def pad(m,dur):
    t=np.arange(int((dur+1.6)*SR))/SR; out=np.zeros((len(t),2)); f=hz(m)
    for c,(d,ph) in enumerate(((1.0025,.0),(.9975,1.7))):
        for h in range(1,6): out[:,c]+=np.sin(2*np.pi*f*d*h*t+ph*h)/h**1.9
    e=np.minimum(1,t/1.3)*np.where(t<dur,1,np.maximum(0,1-(t-dur)/1.6))
    return out*(e*e*(3-2*e))[:,None]
def drums(r):
    t=np.arange(int(.32*SR))/SR
    k=np.sin(2*np.pi*(47*t+ (62/30)*(1-np.exp(-30*t))))*np.exp(-t*13)
    n=r.standard_normal(len(t)); s=filt(n,'bandpass',[900,5200])*np.exp(-t*20)*.8+.45*np.sin(2*np.pi*185*t)*np.exp(-t*26)
    th=np.arange(int(.07*SR))/SR; h=filt(r.standard_normal(len(th)),'bandpass',[6000,11000])*np.exp(-th*75)
    rim=np.sin(2*np.pi*820*th)*np.exp(-th*95)+.4*np.sin(2*np.pi*1730*th)*np.exp(-th*130)
    return [fade(a.copy(),.0015,.02) for a in (k,s,h,rim)]
Q={'M9':[0,4,7,11,14],'m9':[0,3,7,10,14],'M7':[0,4,7,11],'m7':[0,3,7,10],'69':[0,4,7,9,14],'m11':[0,3,7,10,17],'9s':[0,5,7,10,14],'d9':[0,4,7,10,14]}
# name, key, bpm, swing, A chords, B chords (semitones above key, quality; one per bar), beat style
SONGS=[
 ('First Light Espresso',60,74,.60,[(5,'M9'),(4,'m7'),(9,'m9'),(0,'M9')],[(2,'m9'),(7,'9s'),(0,'M9'),(9,'m7')],0),
 ('Milky Way Latte',     63,70,.62,[(0,'M9'),(9,'m9'),(2,'m9'),(7,'9s')],[(5,'M9'),(7,'9s'),(4,'m7'),(9,'m9')],1),
 ('Sam by the Window',   65,80,.58,[(2,'m9'),(7,'d9'),(0,'M9'),(0,'69')],[(5,'M9'),(4,'m7'),(2,'m9'),(7,'9s')],0),
 ('Slow Orbit',          58,66,.61,[(9,'m9'),(5,'M9'),(0,'M9'),(7,'9s')],[(5,'M9'),(9,'m9'),(2,'m11'),(4,'m7')],2),
 ('Moon in the Mug',     62,76,.60,[(0,'M9'),(5,'M9'),(0,'69'),(5,'M9')],[(9,'m9'),(2,'m9'),(5,'M9'),(7,'9s')],1),
 ('Comet Crema',         67,72,.62,[(5,'M9'),(7,'9s'),(4,'m7'),(9,'m9')],[(2,'m9'),(4,'m7'),(5,'M9'),(0,'M9')],0),
 ('Andromeda Afternoon', 61,78,.59,[(9,'m9'),(2,'m9'),(7,'9s'),(0,'M9')],[(5,'M9'),(0,'M9'),(2,'m11'),(7,'9s')],1),
 ('Golden Hour, Evening Star',64,68,.61,[(5,'M9'),(0,'M9'),(2,'m9'),(9,'m9')],[(0,'M9'),(4,'m7'),(5,'M9'),(7,'9s')],2)]
def add(buf,x,t,pan=0.,g=1.):
    i=int(t*SR)
    if i<0 or i>=len(buf): return
    x=x[:len(buf)-i]
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)
    buf[i:i+len(x)]+=g*x
def voicing(root,q,prev):           # closest inversion to the previous chord, so chords glide
    pcs=[(root+i)%12 for i in Q[q]][1:]; best=None
    for lo in range(53,62):
        v=sorted(lo+((p-lo)%12) for p in pcs); c=abs(np.mean(v)-62)*.4+(sum(min(abs(a-b) for b in prev) for a in v) if prev else 0)
        c+=4*sum(1 for a,b in zip(v,v[1:]) if b-a==1 and a<57)
        if best is None or c<best[0]: best=(c,v)
    return best[1]
def motif(r):                       # 2 bars: start steps (8ths) and contour moves
    st=sorted(r.choice([0,2,3,4,6,7,8,10,11,12],size=int(r.integers(4,7)),replace=False))
    return [(int(s),int(m)) for s,m in zip(st,r.choice([-2,-1,-1,1,1,2],size=len(st)))]
def song(idx):
    name,key,bpm,sw,A,B,style=SONGS[idx]; r=np.random.default_rng(zlib.crc32(name.encode()))
    cache.clear(); beat=60/bpm; bar=4*beat
    # section: (bars, chords, drums 0-2, bass, melody, pad)
    S=[(4,A,0,0,0,1),(8,A,1,1,0,1),(8,A,2,1,1,0),(8,B,2,1,2,1),(8,A,2,1,1,1),(4,B,0,0,2,1),(8,B,2,1,1,1),(8,A,2,1,1,0),(4,A,0,1,0,1)]
    bars=sum(s[0] for s in S); N=int((bars*bar+6)*SR)
    keys,bs,dr,mel,pd=[np.zeros((N,2)) for _ in range(5)]; duck=np.ones(N)
    K,Sn,H,R=drums(r); hum=lambda a=.007: float(r.normal(0,a))
    at=lambda b,e: b*bar+(e//2)*beat+(sw*beat if e%2 else 0)       # 8th note position with swing
    scale=[key%12+i for i in (0,2,4,7,9)]; ladder=sorted(p+12*o for p in scale for o in range(5,8) if 70<=p+12*o<=91)
    M=[motif(r),motif(r)]; prev=None; b0=0; pos=len(ladder)//2
    for nb,ch,dl,bl,ml,pl in S:
        for b in range(nb):
            bb=b0+b; deg,q=ch[b%len(ch)]; root=key+deg; v=voicing(root,q,prev); prev=v
            last=(b0+nb==bars and b==nb-1)
            hits=[(0,3.4 if style==2 or last else 1.6,.62)]
            if not last and style!=2: hits+=[(3 if style==0 else 5,1.1,.42)]+([(6,.6,.34)] if r.random()<.4 else [])
            for e,d,vel in hits:
                for j,m in enumerate(v): add(keys,rhodes(m,round(d*beat,3),round(vel-.03*j,2)),at(bb,e)+j*.011+abs(hum()),-.25+.5*j/len(v),.30)
            br=36+(root-36)%12
            if br<33: br+=12
            if br>45: br-=12
            if bl:
                add(bs,bass(br,round(1.5*beat,3),.9),at(bb,0)+.004)
                if not last:
                    add(bs,bass(br,round(.8*beat,3),.7),at(bb,5 if style else 3))
                    if r.random()<.45: add(bs,bass(br+7 if br<40 else br-5,round(.4*beat,3),.55),at(bb,7))
            if pl:
                for m in v[:4]: add(pd,pad(m+12 if m<60 else m,round(bar,3)),at(bb,0),0,.045)
            if dl:
                ks=[0,5] if style==0 else [0,3,4] if style==1 else [0,4]
                if dl==1: ks=[0,4]
                if b==nb-1 and r.random()<.6: ks=ks+[7]
                for e in ks:
                    t=at(bb,e); add(dr,K,t,0,.62); i=int(t*SR); n=int(.28*SR); 
                    seg=duck[i:i+n]; seg[:]=np.minimum(seg,1-.28*np.exp(-np.arange(len(seg))/(.09*SR)))
                for e in (2,6): add(dr,Sn if dl==2 else R,at(bb,e)+.012+abs(hum(.004)),.06,.26 if dl==2 else .16)
                for e in range(8):
                    if r.random()<(.95 if e%2==0 else .72): add(dr,H,at(bb,e)+hum(.004),.28,(.10 if e%2 else .15)*r.uniform(.6,1.1))
            if ml and b%2==0 and not (ml==1 and b%8==6):
                mo=M[(b//4)%2] if ml==1 else M[1][::2]
                tones=[x%12 for x in ([root+i for i in Q[q]])]
                for j,(s,mv) in enumerate(mo):
                    if r.random()<.12: continue
                    cb=b+s//8
                    if cb>=nb: continue
                    d2,q2=ch[cb%len(ch)]; tones=[(key+d2+i)%12 for i in Q[q2]]
                    pos=int(np.clip(pos+mv,1,len(ladder)-2))
                    if s%4==0 or j==len(mo)-1:         # strong beats land on chord tones
                        pos=min((i for i,n in enumerate(ladder) if n%12 in tones),key=lambda i:abs(i-pos))
                    vel=round(float(r.choice([.5,.6,.7])),1)
                    add(mel,bell(ladder[pos],vel),at(b0+b+s//8,s%8)+hum(),float(r.uniform(-.45,.45)),.15)
        b0+=nb
    t=np.arange(N)/SR
    trem=.10*np.sin(2*np.pi*t*bpm/60/2); keys*=np.stack([1+trem,1-trem],1)
    keys=filt(filt(keys,'low',3600),'high',110); pd=filt(pd,'low',1500); bs=filt(bs,'low',700); mel=filt(mel,'low',6000)
    d=int(.75*beat*SR); echo=np.zeros_like(mel); src=filt(mel,'low',2600)
    for k in range(1,5): echo[d*k:]+=(src[:-d*k] if k%2 else src[:-d*k,::-1])*.42**k*1.0
    n=int(2.6*SR); ir=r.standard_normal((n,2))*np.exp(-np.arange(n)/SR*2.5)[:,None]; ir[:int(.012*SR)]=0
    ir=filt(filt(ir,'low',3800),'high',250); ir/=np.sqrt((ir**2).sum(0))
    send=.22*keys+.8*(mel+echo)+.5*pd+.05*dr; wet=np.stack([fftconvolve(send[:,c],ir[:,c])[:N] for c in (0,1)],1)
    x=(keys+pd+.6*wet)*duck[:,None]+.34*bs*(.5+.5*duck[:,None])+1.35*mel+.95*echo+filt(dr,'low',8500)*.95
    # worn tape: slow wow plus a little flutter
    w=.0011*np.sin(2*np.pi*.45*t+1)+.00012*np.sin(2*np.pi*5.3*t); p=np.clip((t+w)*SR,0,N-1)
    x=np.stack([np.interp(p,np.arange(N),x[:,c]) for c in (0,1)],1)
    x=filt(np.tanh(1.15*x)/1.15,'low',11000); x=filt(x,'high',32)
    nz=filt(r.standard_normal((N,2)),'bandpass',[300,5000],1)*.0011          # record surface
    pops=np.zeros((N,2)); 
    for i in r.integers(0,N-400,int(N/SR*2.2)): pops[i:i+60]+=(r.normal(0,1)*np.exp(-np.arange(60)/9))[:,None]*r.uniform(.3,1,2)
    x+=nz+filt(pops,'bandpass',[700,6000])*.012
    F=int(5*SR); x[-F:]*=(np.linspace(1,0,F)**1.5)[:,None]; G=int(.8*SR); x[:G]*=np.linspace(0,1,G)[:,None]
    return name,x
def main():
    a=[z for z in sys.argv[1:] if not z.startswith('--')]; only=None
    if '--only' in sys.argv: only=int(sys.argv[sys.argv.index('--only')+1]); a=[z for z in a if z!=str(only)]
    out=a[0] if a else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lofi-day.mp3')
    parts=[]; tt=0
    for i in ([only] if only is not None else range(len(SONGS))):
        n,x=song(i); rms=np.sqrt((x**2).mean()); x*=.095/rms; print(f'{int(tt//60):02d}:{int(tt%60):02d}  {n}  {len(x)/SR:.0f}s peak {abs(x).max():.2f}',flush=True)
        parts.append(x.astype(np.float32)); tt+=len(x)/SR-4.2
    ov=int(4.2*SR); x=parts[0]                 # each song starts as the last one's echo fades: no dead air
    for y in parts[1:]: x[-ov:]+=y[:ov]; x=np.concatenate([x,y[ov:]])
    if only is None: x=x[:-int(3.3*SR)]
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','alimiter=limit=0.7:level=0,volume=-2.9dB','-c:a','libmp3lame','-b:a','128k',out],input=x.tobytes(),check=True)
main()
