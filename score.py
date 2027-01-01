"""Music, stadium and sound effects of a Ledger film, all synthesised here, and the final mix.
python3 score.py <id>   mixes out/<id>.json + out/<id>.voice.wav again -> out/<id>.wav (48 kHz stereo, -14 LUFS)
plan(J) -> tempo and style (say.py cuts the film on this grid) · events(J) -> sfx list · mix(J,voice) -> stereo, report"""
import sys,json,time,numpy as np
import os,kit
from scipy.signal import sosfiltfilt
from scipy.signal import butter,sosfilt,lfilter,oaconvolve,resample_poly
from scipy.ndimage import uniform_filter1d as avg,maximum_filter1d as top
SR=48000;TAU=2*np.pi;R=np.random.default_rng(1);CACHE={}
tt=lambda d:np.arange(max(1,int(d*SR)))/SR
hz=lambda m:440*2**((m-69)/12)
db=lambda x:10**(x/20)
sm=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1))
noise=lambda k:R.normal(size=int(k))
def flt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def edges(x,a=.003,b=.03):
    a,b=min(len(x)//2,int(a*SR)),min(len(x)//2,int(b*SR));x=x.copy();w=lambda k:sm(np.arange(k)/k).reshape((-1,)+(1,)*(x.ndim-1))
    if a: x[:a]*=w(a)
    if b: x[-b:]*=w(b)[::-1]
    return x
def loud(x,w=.05):
    """RMS of the loudest w seconds"""
    e=x*x if x.ndim==1 else (x*x).mean(1);k=min(len(e),int(w*SR));c=np.concatenate([[0],np.cumsum(e)]);return float(np.sqrt(max((c[k:]-c[:-k]).max()/k,1e-18)))
unit=lambda x,w=.05:x/loud(x,w)
def wide(x,p): return np.stack([x*np.cos(p*np.pi/2),x*np.sin(p*np.pi/2)],1)*1.41
def put(b,at,x,g=1.,p=.5):
    """add mono (panned 0..1) or stereo sound x to the stereo bus b at a time in seconds"""
    i=int(round(at*SR))
    if i<0: x=x[-i:];i=0
    x=x[:max(0,len(b)-i)]
    if len(x): b[i:i+len(x)]+=(x if x.ndim==2 else wide(x,p))*g
def memo(f):
    def w(*a,**k):
        q=(f.__name__,)+tuple(round(x,2) if isinstance(x,float) else x for x in a)+tuple(k.items())
        if q not in CACHE: CACHE[q]=f(*a,**k)
        return CACHE[q]
    return w

# ================================================================ instruments (each about RMS 1 at full voice)
BODY=dict(string=((280,90,.7),(460,120,.9),(720,200,.5),(1250,350,.5),(2600,700,.6)),horn=((420,200,1.1),(900,300,.4)),trumpet=((1150,450,1.3),(2500,700,.5)),
 ah=((780,110,4.),(1180,130,2.6),(2850,220,1.3),(3700,350,.7)),oh=((480,90,4.),(830,110,2.4),(2750,220,.5),(3600,350,.25)),oo=((340,80,3.5),(720,110,1.2),(2500,220,.2)),eh=((580,90,4.),(1750,150,2.),(2600,220,1.),(3600,350,.5)))
@memo
def table(kind,m,b):
    """one cycle of the instrument at a note; b 0 soft and dark .. 1 loud and bright"""
    f=hz(m);h=np.arange(1,max(2,min(110,int(15000/f)))+1)*f;k=h/f;res=sum(g*np.exp(-((h-c)/w)**2) for c,w,g in BODY[kind])
    a={'string':lambda:k**-.9*np.exp(-h/(900+5200*b))*(.55+res),'horn':lambda:np.exp(-h/(300+2100*b*b))*(.6+res)*k**-.25,'trumpet':lambda:np.exp(-h/(700+4200*b))*(.35+res)*k**-.2}.get(kind,lambda:k**(-1.15+.35*b)*(.05+res))()
    s=np.zeros(4097,complex);s[1:len(k)+1]=a*np.exp(1j*np.random.default_rng(int(m*7)).uniform(0,TAU,len(k)));w=np.fft.irfft(s,8192);return w/np.sqrt((w*w).mean())
DESK=dict(string=((-8,.1),(-4,.28),(-1,.42),(2,.6),(5,.76),(9,.92)),horn=((-5,.3),(0,.45),(4,.62)),trumpet=((-4,.55),(3,.7)),ah=((-14,.08),(-9,.24),(-4,.38),(1,.5),(5,.62),(10,.78),(15,.94)))
@memo
def sus(kind,m,d,b=.5,att=.25,rel=.35,trem=0.,swell=0.,scoop=0.):
    """a held note by a group of players: every one with an own tuning, vibrato and entry; louder also means brighter"""
    n=len(tt(d+rel));t=np.arange(n)/SR;out=np.zeros((n,2));u=t/(d+rel);env=sm(t/att)*sm((d+rel-t)/rel)
    env=env*((1-swell)+swell*u**1.8 if swell>0 else 1+swell*(1-np.exp(-t*3)));lo,hi=table(kind,m,round(b*.35,1)),table(kind,m,round(b,1));D=DESK.get(kind,DESK['ah']);f=hz(m);V=dict(string=.0030,horn=.0011,trumpet=.0022).get(kind,.0055)
    for c,p in D:
        z=t-R.uniform(0,.018);vr=R.uniform(4.9,5.9);ph=f*2**(c/1200)*(z-V/vr/TAU*np.cos(TAU*vr*t+R.uniform(0,6))*sm((t-.15)/.5))+R.uniform()
        if scoop: ph-=f*scoop*.06*np.exp(-t*22)/22 # brass and voices slide into the note
        i=(ph*8192).astype(np.int64)&8191;x=lo[i]*(1-env)+hi[i]*env
        if trem: x=x*(.55+.45*np.sin(TAU*(trem+R.uniform(-.6,.6))*t+R.uniform(0,6)))
        out+=wide(x,p)
    if kind=='string': out+=np.stack([flt(noise(n),[1800,6500],'band',1) for _ in 'ab'],1)*.10*b # the bow
    return out*env[:,None]/len(D)**.5*.72
@memo
def spicc(m,b=.6,k=0):
    t=tt(.34);f=hz(m);w=table('string',m,round(b,1));o=np.zeros((len(t),2))
    for c,p in DESK['string']: o+=wide(w[((f*2**(c/1200)*np.maximum(0,t-R.uniform(0,.012))+R.uniform())*8192).astype(np.int64)&8191],p)
    o+=np.stack([flt(noise(len(t)),[1500,7000],'band',1) for _ in 'ab'],1)*np.exp(-t*60)[:,None]*1.5;return unit(edges(o*(np.minimum(1,t/.012)*np.exp(-t*(13-4*b)))[:,None],.001,.08))
@memo
def pizz(m,b=.6,k=0):
    f=hz(m);d=.95;n=int(d*SR);s=.42;P=SR/f-s;M=int(P);fr=P-M;tap=np.convolve([1-s,s],[1-fr,fr])*np.exp(-5.0/f*(f/300)**.35);e=np.zeros(n);x=flt(noise(M+1),1400+3000*b,'low',1);x-=x.mean();e[:M+1]=x-np.roll(x,max(1,M//5))
    a=np.zeros(M+3);a[0]=1;a[M:M+3]-=tap;x=lfilter([1],a,e);x+=.9*flt(x,[190,420],'band',1);return unit(edges(x*np.exp(-tt(d)[:n]*2.6),.0015,.15))
@memo
def piano(m,v=.6,d=3.6,k=0):
    """struck strings: slightly sharp overtones, two strings a hair apart, a quick and a slow decay, felt noise"""
    f=hz(m);t=tt(d);o=np.zeros((len(t),2))
    for k in range(1,25):
        fk=f*k*np.sqrt(1+(.00012+.0000045*max(0,m-40)**1.5)*k*k)
        if fk>13000: break
        a=k**-(1.55-.75*v)*abs(np.sin(np.pi*k*.121))/.37*np.exp(-fk/(1500+6500*v));q=(.42+.20*k)*(f/220)**.45
        for s,pp in((-1,.38),(1,.62)): o+=wide(a*np.sin(TAU*fk*(1+s*.00022)*t+R.uniform(0,6))*(.72*np.exp(-t*q*2.4)+.28*np.exp(-t*q*.55)),pp+(k%3-1)*.05)
    o+=wide(flt(noise(len(t)),[90,1300],'band',1)*np.exp(-t*55),.5)*.25*v;return unit(edges(o*np.minimum(1,t*500)[:,None],.0008,.5))
@memo
def pulse(m,b=.5,d=.22,k=0):
    """the dark analogue pulse of modern film scores"""
    t=tt(d+.08);f=hz(m);x=sum(((f*c*t+q)%1-.5) for c,q in((1,0),(1.006,.3),(.994,.7)))+.8*np.sin(TAU*f*t);y=flt(x,300+500*b)*1.;y+=(flt(x,900+3800*b)-y)*np.exp(-t*(22-8*b));return unit(edges(np.tanh(y*1.4)*np.exp(-t*3),.004,.07))
@memo
def taiko(f=62.,b=.7,k=0,d=1.5):
    """a row of big drums: skin modes with a falling pitch, stick slap, several players a few ms apart"""
    t=tt(d);o=np.zeros((len(t),2))
    for j,p in enumerate((.5,.3,.7,.42)[:2+int(b>.5)*2]):
        z=np.maximum(0,t-(0 if j==0 else R.uniform(.003,.016)));g=f*R.uniform(.97,1.04);x=0
        for r,a,q in((1,1,4.6),(1.59,.55,8),(2.14,.42,11),(2.65,.28,14),(3.16,.2,18),(4.1,.14,24)): x=x+a*np.sin(TAU*(g*r*z+.9*r**.5*(1-np.exp(-z*30))))*np.exp(-z*q)
        sl=flt(noise(len(t)),[250,1400+4200*b],'band',1)*np.exp(-z*48)*(.7+1.6*b);o+=wide(np.tanh((x+sl)*(1+b))*(z>0),p)*(1 if j==0 else .6)
    return unit(edges(o,.0008,.3))
@memo
def stomp(k=0):
    """hundreds of feet on a wooden stand"""
    t=tt(.8);o=np.zeros((len(t),2))
    for _ in range(12):
        z=np.maximum(0,t-abs(R.normal(0,.014)));f=R.uniform(58,96);o+=wide(((np.sin(TAU*(f*z+.8*(1-np.exp(-z*45))))+.4*np.sin(TAU*f*2.7*z))*np.exp(-z*17)+.55*flt(noise(len(t)),[160,900],'band',1)*np.exp(-z*42))*(z>0),R.uniform(.15,.85))*R.uniform(.6,1)
    return unit(edges(np.tanh(o*.5),.001,.2))
@memo
def clap(k=0):
    t=tt(.55);o=np.zeros((len(t),2))
    for _ in range(16):
        z=np.maximum(0,t-abs(R.normal(0,.013)));f=R.uniform(850,2100);o+=wide(flt(noise(len(t)),[f*.6,f*1.7],'band',1)*np.exp(-z*R.uniform(70,130))*(z>0),R.uniform(.05,.95))*R.uniform(.5,1)
    return unit(edges(o+flt(o,[1000,5000],'band',1)*.6,.0005,.2),.03)
@memo
def snare(b=.5,k=0):
    t=tt(.3);x=(np.sin(TAU*186*t)+.6*np.sin(TAU*331*t))*np.exp(-t*30)*.7+flt(noise(len(t)),[1400,3000+6000*b],'band',1)*np.exp(-t*(30-9*b))*1.5;return unit(edges(x,.0006,.1),.03)
@memo
def shaker(k=0): t=tt(.1);return unit(edges(flt(noise(len(t)),[4800,11000],'band',1)*np.exp(-((t-.026)/.02)**2),.004,.02),.03)
@memo
def clock(k=0): t=tt(.12);return unit(edges(sum(a*np.sin(TAU*f*t+j)*np.exp(-t*q) for j,(a,f,q) in enumerate(((1,(1850,1520)[k],85),(.6,(3120,2650)[k],120),(.35,540,60)))),.0004,.03),.02)
@memo
def plates(d=3.2,k=0):
    """crash cymbal: a cloud of clashing partials over noise"""
    t=tt(d);o=np.zeros((len(t),2))
    for c in(0,1): o[:,c]=sum(np.sin(TAU*f*t+q)*np.exp(-t*(1.1+f/5200)) for f,q in zip(R.uniform(330,9500,46)**1.,R.uniform(0,6,46)))*.16+flt(noise(len(t)),[3000,14000],'band',1)*(np.exp(-t*2.1)+.8*np.exp(-t*14))*1.2
    return unit(edges(flt(o,300,'high'),.001,.6))
@memo
def swellcym(d): return edges(plates(max(d+.05,1.2))[:int(max(d,1.2)*SR)][::-1][-int(d*SR):]*(np.linspace(0,1,int(d*SR))**1.6)[:,None],.02,.004)
@memo
def boom(d=2.6,k=0):
    """the deep trailer hit: sub drop, body that small speakers can play, falling rubble"""
    t=tt(d);x=np.tanh(1.8*np.sin(TAU*(38*t+3.4*(1-np.exp(-t*9))))*np.exp(-t*2.0))+.5*np.sin(TAU*(95*t+2.2*(1-np.exp(-t*20))))*np.exp(-t*6);o=np.stack([x+flt(noise(len(t)),[120,1100],'band',1)*(np.exp(-t*9)*1.1+.18*np.exp(-t*2.2)) for _ in 'ab'],1);return unit(edges(o,.001,.8))
@memo
def riser(d,m):
    t=tt(d);u=t/d;o=np.stack([flt(noise(len(t)),[500,3000],'band',1)*u**2.4*.5+flt(noise(len(t)),[2500,9000],'band',1)*u**3.5*.5 for _ in 'ab'],1);f=hz(m)*2**(u**1.5);x=sum(np.sin(TAU*np.cumsum(f*c)/SR) for c in(1,1.009,1.498,2.01))*u**2;return edges(o+wide(x,.5)*.16,.05,.006)

# ================================================================ the plan of a film
def plan(J):
    """style, tempo and the unit (in quarter notes) on which pictures are cut"""
    r=np.random.default_rng(J['seed']*977+13);K={b['kind'] for b in J['beats']};sc=sum(b['kind']=='scene' for b in J['beats'])
    st='heart' if sc>=3 else r.choice(['noir','noir','hybrid']) if K&{'clue','wait'} else r.choice(['chase','chase','hybrid','anthem']) if 'race' in K else r.choice(['anthem','hybrid','stadium']) if 'rank' in K else r.choice(['noir','hybrid']) if J['format'] in('whatif','number') else r.choice(['anthem','stadium','chase']) if J['format']=='clubwar' else r.choice(['stadium','stadium','anthem','hybrid','chase'])
    lo,hi=dict(stadium=(96,112),chase=(122,138),anthem=(104,118),hybrid=(98,114),noir=(92,106),heart=(74,88))[st];return dict(style=str(st),bpm=int(r.integers(lo,hi+1)),unit=2 if st=='chase' else 1)
m,M=(0,3,7),(0,4,7);i_,iv,v,V,III,VI,VII,IV,bII,I=(0,m),(5,m),(7,m),(7,M),(3,M),(8,M),(10,M),(5,M),(1,M),(0,M)
TENSE=[[i_,VI,III,VII],[i_,VI,iv,V],[i_,VII,VI,VII],[i_,iv,VI,V],[i_,III,iv,VI],[i_,IV,VI,V],[i_,v,VI,iv]];NOIR=[[i_,bII,i_,V],[i_,VI,i_,V],[i_,iv,bII,V],[i_,(3,m),VI,V]];TENDER=[[III,VII,i_,VI],[VI,III,VII,i_],[III,i_,VI,VII],[i_,VI,III,VII]]
GLORY=[[VI,VII,i_,III],[III,VII,i_,VI],[VI,III,VII,i_],[III,VI,VII,III],[I,VII,IV,I],[I,(9,m),IV,V]]
RHY=[[(0,1.5),(1.5,.5),(2,1),(3,1)],[(0,.75),(.75,.75),(1.5,.5),(2,2)],[(0,1),(1,.5),(1.5,.5),(2,2)],[(0,2),(2,.75),(2.75,.75),(3.5,.5)],[(0,.5),(.5,.5),(1,1),(2,1.5),(3.5,.5)],[(0,1.5),(1.5,1.5),(3,1)],[(0,1),(1,1),(2,.5),(2.5,.5),(3,1)]]
OST=[(0,1,2,1),(0,2,1,2),(0,2,3,2),(0,1,2,3),(2,1,0,1),(0,0,2,1),(0,3,2,3)]
TAIKO=['X..x..x.X...x...','X.....x.X..x....','X..x..X...x.X.x.','X...x.x.X...x.xx','X.x...X.x...X...','X..X..X.......xx'];STOMP=['X.....X.X.......','X...X...X.X.....','X.......X.X.....','X..X....X.......','X.....X...X.....'];CLAPS=['....C.......C...','....C.......C.CC','....C..C....C...','....C......CC...','....C.....C.C...']
MARCH=['x.xxx.x.x.xxx.xx','x..xx.x.x..xx.xx','x.x.xxx.x.x.xxxx','xxx.x.x.xxx.x.xx'];RIFF=[[(0,.75,0),(.75,.75,0),(1.5,.5,2),(2,1.5,0)],[(0,1,0),(1.5,.5,0),(2,1,1),(3,1,0)],[(0,.5,0),(.5,.5,0),(1.5,.5,1),(2,1,0),(3.5,.5,-1)],[(0,1.5,0),(1.5,1,1),(2.5,1.5,0)],[(0,.5,0),(1,.5,0),(2,.5,1),(2.5,1.5,0)]]
near=lambda pc,lo:int(lo+(pc-lo)%12)
def ladder(notes,lo,n):
    o=[];x=lo
    while len(o)<n:
        if x%12 in notes: o.append(x)
        x+=1
    return o
class Song:
    """all buses and the choices the seed made; one method per instrument part, called with (t0,length in quarters,chord,energy 0..1)"""
    def __init__(s,J,n):
        r=s.r=np.random.default_rng(J['seed']*7919+5);s.Q=60/J['bpm'];s.n=n;s.key=int(r.integers(0,12));s.drum,s.low,s.mel,s.send=(np.zeros((n,2)) for _ in range(4));P=lambda L:L[r.integers(len(L))]
        s.taik,s.stom,s.clp,s.mar,s.rif,s.ost,s.rh=P(TAIKO),P(STOMP),P(CLAPS),P(MARCH),P(RIFF),P(OST),P(RHY);s.tune=[int(r.integers(1,4))];s.fast=bool(r.random()<.5);s.lead=P(['horn','string','trumpet']);s.vow=P(['ah','oh']);s.chant=r.random()<.6
        while len(s.tune)<len(s.rh): s.tune.append(int(np.clip(s.tune[-1]+r.choice([-1,1,1,2,-2]),0,5)))
        s.now=None;s.style=st=J['style'];s.pro=P(NOIR if st=='noir' else TENDER if st=='heart' else TENSE);s.glo=P(GLORY)
    def ch(s,c): root=s.key+c[0];return root,[(root+x)%12 for x in c[1]]
    def p(s,bus,t,x,g,pan=.5,wet=.3):
        t+=float(s.r.uniform(-.004,.006));put(bus,t,x,db(g),pan);put(s.send,t,x,db(g)*wet,pan)
    def hum(s): return float(s.r.uniform(.86,1.05))
    # ---- rhythm
    def pat(s,pt,n): return [(k/4,c) for k,c in enumerate(pt) if c!='.' and k/4<n]
    def taiko(s,t,n,c,e,g=0): [s.p(s.drum,t+q*s.Q,taiko(62. if z=='X' else 84.,min(1,round((.55 if z=='x' else .8)*e+.2,1)),int(q*4)%3),g-(0 if z=='X' else 5)-5*(1-e),.5 if z=='X' else .36,.35) for q,z in s.pat(s.taik,n)]
    def drive(s,t,n,c,e,g=-9): [s.p(s.drum,t+q/4*s.Q,taiko(118.,round(.3+.4*(q%4==0),1),q%3,.5),g-(0 if q%4==0 else 5+3*(q%2)),.62,.25) for q in range(int(n*4))]
    def stomps(s,t,n,c,e,g=0): [s.p(s.drum,t+q*s.Q,stomp(int(q*4)%3),g-4*(1-e),.5,.3) for q,z in s.pat(s.stom,n)]
    def claps(s,t,n,c,e,g=-7): [s.p(s.drum,t+q*s.Q,clap(int(q*4)%3),g-4*(1-e),.5,.45) for q,z in s.pat(s.clp,n)]
    def march(s,t,n,c,e,g=-15): [s.p(s.drum,t+q*s.Q,snare(round(.3+.5*e,1),int(q*4)%3),g+(4 if q%1==0 else 0)-5*(1-e)+float(s.r.uniform(-2,1)),.57,.3) for q,z in s.pat(s.mar,n)]
    def shake(s,t,n,c,e,g=-21): [s.p(s.drum,t+q/4*s.Q,shaker(q%3),g+(3 if q%4==2 else 0)-(3 if q%2 else 0),.66,.12) for q in range(int(n*4)) if s.fast or q%2==0]
    def clock(s,t,n,c,e,g=-15): [s.p(s.drum,t+q*s.Q,clock(q%2),g+2*e,.4+.2*(q%2),.5) for q in range(int(n))]
    # ---- low end
    def bass(s,t,n,c,e,g=-7):
        r,_=s.ch(c);d=n*s.Q-.1;[s.p(s.low,t,sus('string',near(r,31)+o,d,round(.3+.3*e,1),.12,.3),g-w,.5,.15) for o,w in((0,0),(12,3))]
    def throb(s,t,n,c,e,g=-7): r,_=s.ch(c);[s.p(s.low,t+q/2*s.Q,pulse(near(r,33)+(12 if (q%8 in(3,6)) and e>.5 else 0),round(e,1),.24,q%2),g-(0 if q%2==0 else 3),.5,.1) for q in range(int(n*2))]
    def throb16(s,t,n,c,e,g=-10): r,_=s.ch(c);[s.p(s.low,t+q/4*s.Q,pulse(near(r,45)+(7 if q%16 in(6,14) else 0),round(e*.8,1),.12,q%2),g-(0 if q%4==0 else 4),.35+.3*(q%2),.15) for q in range(int(n*4))]
    def riff(s,t,n,c,e,g=-6):
        r,_=s.ch(c);b=near(r,36);low=-2 if (c[0]-2)%12 in((0,2,4,5,7,9,10,11) if I in s.now else (0,2,3,5,7,8,10)) else -1
        for q,d,k in s.rif:
            if q<n: x=b+{0:0,1:3 if c[1]==m else 4,2:7,-1:low}[k];[s.p(s.low,t+q*s.Q,sus('horn',x+o,min(d,n-q)*s.Q*.8,round(.45+.55*e,1),.035,.14,swell=-.35,scoop=.6),g-w-5*(1-e),pp,.35) for o,w,pp in((0,0,.6),(12,3,.42))]
    def deep(s,t,n,c,e,g=-6): r,_=s.ch(c);s.p(s.low,t,piano(near(r,26),.55,4.5),g,.45,.6);s.p(s.low,t,piano(near(r,38),.45,4.5),g-4,.45,.6)
    # ---- middle
    def pad(s,t,n,c,e,g=-13): r,N=s.ch(c);[s.p(s.mel,t,sus('string',x,n*s.Q-.05,round(.25+.45*e,1),.3,.5),g,.5,.4) for x in ladder(N,53,3)]
    def choir(s,t,n,c,e,g=-14): r,N=s.ch(c);[s.p(s.mel,t,sus('oo' if e<.35 else s.vow,x,n*s.Q-.05,round(.3+.5*e,1),.35,.6),g,.5,.7) for x in ladder(N,55,3)+[near(r,43)]]
    def trem(s,t,n,c,e,g=-17): r,N=s.ch(c);[s.p(s.mel,t,sus('string',x,n*s.Q-.05,round(.3+.5*e,1),.25,.4,11.),g,.5,.45) for x in ladder(N,67,2)]
    def spic(s,t,n,c,e,g=-12):
        r,N=s.ch(c);L=ladder(N,55,5);k=4 if s.fast or s.style=='chase' else 2
        for q in range(int(n*k)): s.p(s.mel,t+q/k*s.Q,spicc(L[s.ost[q%4]]+(12 if e>.75 and q%8==7 else 0),round(.35+.5*e,1),q%2),g+(2 if q%k==0 else -1.5)+float(s.r.uniform(-1,1)),.5,.25)
    def plucks(s,t,n,c,e,g=-9): r,N=s.ch(c);L=ladder(N,50,5);[s.p(s.mel,t+q/2*s.Q,pizz(L[s.ost[q%4]],round(.5+.3*e,1),q%2),g-(0 if q%2==0 else 3),.34+.1*(q%4),.5) for q in range(int(n*2)) if q%8!=5]
    def keys(s,t,n,c,e,g=-10):
        r,N=s.ch(c);L=ladder(N,55,6);s.p(s.mel,t,piano(near(r,38),round(.4+.2*e,1)),g,.42,.4)
        for q in range(int(n*2)): s.p(s.mel,t+(q/2)*s.Q+float(s.r.uniform(0,.014)),piano(L[s.ost[q%4]+(q//4)%2],round(.32+.25*e+.08*(q%4==0),1)),g-1-(2 if q%2 else 0),.4+.05*(q%4),.45)
    def stab(s,t,c,e,g=-6):
        """brass, strings and drum on the moment a number lands"""
        r,N=s.ch(c);[s.p(s.mel,t,sus('horn',x,.42,round(.6+.4*e,1),.02,.35,swell=-.6,scoop=.5),g-5,.5,.6) for x in [near(r,36),near(r,48)]+ladder(N,55,3)];s.p(s.drum,t,taiko(56.,.9,1),g+4,.5,.5)
    # ---- the theme
    def notes(s,n,c,lo,alt):
        r,N=s.ch(c);L=ladder(N,lo,7);maj=s.now and I in s.now;sc={(s.key+x)%12 for x in((0,2,4,5,7,9,10 if VII in s.now else 11) if maj else (0,2,3,5,7,8,11 if c in(V,) else 10))};o=[]
        for k,(q,d) in enumerate(s.rh):
            if q>=n: break
            x=L[min(6,max(0,s.tune[k]+(alt if k>=len(s.rh)-2 else 0)))]
            if d<=.5 and o and k+1<len(s.rh): z=(o[-1][2]+L[min(6,s.tune[k+1])])/2;x=min((y for y in range(int(z)-3,int(z)+4) if y%12 in sc),key=lambda y:abs(y-z))
            o.append((q,min(d,n-q),x))
        return o
    def theme(s,t,n,c,e,g=-7,kind=None,lo=60,alt=0,layers=((0,0),)):
        kind=kind or s.lead
        for q,d,x in s.notes(n,c,lo,alt):
            for o,w in layers: s.p(s.mel,t+q*s.Q,piano(x+o,round(.45+.3*e,1)) if kind=='piano' else sus(kind,x+o,d*s.Q*.94,round(.4+.55*e,1),.05 if kind!='string' else .09,.2,swell=-.2,scoop=.5*(kind!='string')),g-w,.5,.5)

# which parts play from which energy on: (from energy, part, dB)
PARTS=dict(
 stadium=[(0,'bass',-9),(0,'stomps',-1),(.3,'claps',-7),(.35,'riff',-6),(.5,'spic',-13),(.6,'pad',-14),(.7,'taiko',-3),(.8,'choir',-14),(.55,'shake',-22)],
 chase=[(0,'spic',-10),(0,'throb',-8),(.25,'taiko',-3),(.35,'bass',-10),(.5,'pad',-14),(.55,'drive',-10),(.65,'riff',-9),(.8,'trem',-17),(.4,'shake',-22)],
 anthem=[(0,'march',-15),(0,'bass',-8),(.2,'pad',-13),(.3,'taiko',-3),(.4,'theme',-9),(.55,'spic',-13),(.7,'claps',-10),(.75,'riff',-9),(.85,'choir',-14)],
 hybrid=[(0,'throb',-6),(.15,'taiko',-3),(.3,'throb16',-12),(.35,'choir',-14),(.5,'riff',-7),(.6,'claps',-9),(.65,'spic',-13),(.8,'pad',-14),(.45,'shake',-21)],
 noir=[(0,'plucks',-8),(0,'clock',-15),(.0,'deep',-6),(.2,'bass',-12),(.35,'trem',-17),(.5,'throb',-11),(.6,'taiko',-6),(.75,'spic',-14)],
 heart=[(0,'keys',-9),(.2,'pad',-14),(.35,'bass',-11),(.5,'choir',-17),(.55,'taiko',-9),(.7,'spic',-15)])
def lift(s,t,n,c,k,style):
    """the big release"""
    s.pad(t,n,c,1,-12);s.bass(t,n,c,1,-6);s.taiko(t,n,c,1,0);s.choir(t,n,c,1,-12);s.shake(t,n,c,1,-20)
    s.theme(t,n,c,1,-6,'horn' if style!='chase' else 'trumpet',55,k%2);s.theme(t,n,c,1,-10,'string',67,k%2,((0,0),(12,4)))
    if style in('stadium','anthem','hybrid'): s.claps(t,n,c,1,-6);s.stomps(t,n,c,1,-2)
    if style in('chase','anthem','hybrid','noir'): s.spic(t,n,c,1,-12)
    if style=='heart': s.keys(t,n,c,1,-9);s.theme(t,n,c,1,-9,'piano',67,k%2)
    if style in('chase','hybrid'): s.drive(t,n,c,1,-10);s.throb(t,n,c,1,-9)
    if style=='anthem': s.march(t,n,c,1,-14)
SAD=lambda b:any(w.get('act') in('sad','kneel') for w in b.get('who',[]) if isinstance(w,dict)) or b.get('place') in('hospital','rain')
def energy(J):
    B=J['beats'];pay=next(i for i,b in enumerate(B) if b['t1']>J['pay']-.01);o=[]
    for i,b in enumerate(B):
        u=i/max(1,pay);e=.3+.6*u if J['style']!='heart' else .08+.62*u**1.3
        if b['kind']=='hook': e=.62 if J['style']!='heart' else .3
        if b['kind']=='wait': e=.12
        if SAD(b): e*=.45
        o.append(e)
    return o,pay
KG=dict(stadium=['stad'],anthem=['stad','duel'],hybrid=['duel'],chase=['phonk','duel'],noir=['tense'],heart=['heart'])
def kmusic(J,n):
    """a real piece of music: its strongest moment falls on the payoff, silence in the breath before it"""
    P,D=J['pay'],J['dur'];recent=json.loads(os.environ.get('RECENT_MUSIC') or '[]');x,m=kit.bed(KG[J['style']],J['seed'],D,bpm=J['bpm'],peak=P,recent=recent,sr=SR,tail=.5)
    if x is None: return None
    s=Song(J,n);s.chant=None;x=x[:n];x=np.pad(x,((0,n-len(x)),(0,0)));t=np.arange(n)/SR;u=sm((t-(P-J['breath']-3.2))/3)*(t<P)
    lo=sosfiltfilt(butter(2,240,'high',fs=SR,output='sos'),x,axis=0);x=x*(1-u[:,None]*.8)+lo*(u[:,None]*.8)   # the bass leaves before the payoff, so it lands harder
    x*=(1-(1-db(-30))*sm((t-(P-J['breath']))/.07)*(t<P))[:,None];e=np.sqrt(np.maximum(avg((x**2).mean(1),int(1.2*SR),mode='nearest'),1e-12));x*=.18/np.percentile(e,80)
    for name,at,g in(('riser2' if P>6 else 'riser1',P-J['breath']*.6,-7),('sub',P,-3)):
        q=kit.fx(name,J['seed'],SR)
        if q: put(x,max(0,at-q[1]),q[0],db(g))
    J['music']=m['id'];print('music',m['id'],m['bpm'],'x',m['rate'],flush=True);return x,s
def music(J,n):
    if kit.ready():
        q=kmusic(J,n)
        if q: return q
    s=Song(J,n);st=s.style;Q=s.Q;B=J['beats'];E,pay=energy(J);P=J['pay'];D=J['dur'];r=s.r;pro,glo=s.pro,s.glo;br=J['breath'];C=[];k=0
    for i,b in enumerate(B[:pay+1]): # ---- before the payoff: chords restart their count at every cut, so harmony and picture change together
        q0,q1=round(b['t0']/Q),round(min(b['t1'],P)/Q);q=q0
        while q<q1:
            ln=min(4,q1-q);ln=q1-q if q1-q==5 else ln;c=pro[k%4];s.now=pro;t=q*Q;race=b['kind']=='race';e=E[i] if not race else E[i]*.5+.5*(q-q0)/max(1,q1-q0);C.append((t,c));k+=1
            if b['kind']=='wait': # heartbeat scene: one high trembling chord that grows
                s.trem(t,ln,c,.3+.5*(q-q0)/max(1,q1-q0),-13);s.clock(t,ln,c,.5,-12);s.deep(t,ln,c,.3,-9)
            else:
                for w,part,g in PARTS[st]:
                    if e>=w:
                        g_=g+min(0,(e-w)*12-3)
                        if part=='theme': s.theme(t,ln,c,e,g_,None,55,k%2)
                        else: getattr(s,part)(t,ln,c,e,g_)
                if st=='heart' and k%2==0 and not SAD(b): s.theme(t,ln,c,e,-9,'piano' if e<.4 else 'string',67 if e<.4 else 60)
            q+=ln
        if i and b['kind']!='wait' and b['t0']<P-.1: s.p(s.drum,b['t0'],taiko(50.,.7,2),-3 if st!='heart' else -10,.5,.6)
        if i<pay and E[i]>.3 and st!='heart' and b['t1']-b['t0']>2.2: # small fill into the next cut
            [s.p(s.drum,b['t1']-(4-j)*Q/4,taiko(96.-8*j,.5,j%3,.6),-9+2*j,.35+.1*j,.4) for j in range(4)];s.p(s.mel,b['t1']-Q*1.5,swellcym(round(Q*1.5,2)),-17,.5,.2)
        if b['kind'] in('duel','count') and b.get('hit') and b['hit']<P-.2: s.stab(b['hit'],next(c for t,c in reversed(C) if t<=b['hit']+.01),E[i],-6 if st!='heart' else -12)
        for x in b.get('at',[]):
            if x<P-.2: s.p(s.drum,x,taiko(70.,.8,0),-2,.5,.5)
    if st!='heart': s.p(s.low,0,boom(),-1,.5,.3);s.p(s.mel,0,plates(),-9,.5,.3);s.stab(0,pro[0],1,-2) # the hook hits at once
    else: s.p(s.low,0,boom(),-9,.5,.4);s.deep(0,4,pro[0],.6,-5)
    rl=min(4.5 if st!='heart' else 5.5,P-br)*.8;s.p(s.mel,P-br-rl,riser(round(rl,2),near(s.key,55)),-8,.5,.3);s.p(s.mel,P-br-min(rl,2),swellcym(round(min(rl,2),2)),-9,.5,.2)
    s.now=glo # ---- the release, one steady rhythm to the end; the last half bar hangs on the dominant and falls into the hit at 0:00
    s.p(s.low,P,boom(3.4,1),1,.5,.4);s.p(s.mel,P,plates(3.6,1),-5,.5,.4);s.stab(P,glo[0],1,0);[s.stab(b['hit'],glo[0],1,-4) for b in B if b.get('hit',0)>P+1];q=round(P/Q);end=round(D/Q);tail=min(end-q-2,3 if end-q>7 else 2);k=0;ask=B[-1]['t0'] if B[-1]['kind']=='ask' else D
    while q<end-tail:
        ln=min(4,end-tail-q);t=q*Q;c=glo[k%4]
        if t<ask-.5*Q or k<1: lift(s,t,ln,c,k,st)
        else: s.pad(t,ln,c,.6,-11);s.bass(t,ln,c,.6,-8);s.theme(t,ln,c,.6,-8,'piano' if st in('heart','noir') else s.lead,60,1);s.taiko(t,ln,c,.6,-5);s.choir(t,ln,c,.5,-14);(s.keys if st=='heart' else s.claps)(t,ln,c,.6,-10)
        q+=ln;k+=1
    t=q*Q;d=D-t;dom=V if st!='heart' else VII;rr,N=s.ch(dom)
    for x in ladder(N,55,3)+[near(rr,43)]: s.p(s.mel,t,sus('string',x,d,.6,.15,.02,9.,.75),-9,.5,.25)
    s.p(s.low,t,sus('string',near(rr,31),d,.5,.1,.02),-7,.5,.1);s.p(s.mel,D-min(d,1.8),swellcym(round(min(d,1.8),2)),-7,.5,.1);[s.p(s.drum,t+j*Q/2,taiko(74.,round(.3+.1*j,1),j%3,.7),-9+1.3*j,.4+.05*j,.3) for j in range(int(d/Q*2))]
    # ---- room and glue
    h=hall(2.3);wet=np.stack([oaconvolve(s.send[:,c],h[:,c])[:n] for c in(0,1)],1);hit=np.sqrt(np.abs(avg((s.drum**2).mean(1),int(.03*SR))));side=1-.32*np.minimum(1,hit/max(1e-9,np.percentile(hit,97))) # everything makes way for the drums
    x=s.drum*1.05+flt(s.low+s.mel,30,'high')*avg(side,int(.05*SR))[:,None]+wet*.5;x=flt(x,30,'high');x+=.75*flt(x,1700,'high',1)-.38*flt(x,115,'low',1);t=np.arange(n)/SR # air for small speakers, less mud
    gate=1-(1-db(-34))*sm((t-(P-br))/.07)*(t<P);x*=gate[:,None]
    e=np.sqrt(np.maximum(avg((x**2).mean(1),int(1.2*SR),mode='nearest'),1e-12));lv=np.percentile(e[t<P-br],85);x*=((np.maximum(e,lv*.12)/lv)**-.3)[:,None];pk=np.percentile(np.abs(x),99.7);return np.tanh(x/pk*.8)/.8,s
@memo
def hall(d,lo=150,k=0):
    """impulse of a big hall: early echoes, then noise whose treble dies first"""
    t=tt(d);o=np.zeros((len(t)+int(.022*SR),2))
    for c in(0,1):
        x=noise(len(t));y=sum(flt(x,f,kd,1)*np.exp(-t*6.9/(d*q)) for f,kd,q in((500,'low',1.),([500,2500],'band',.85),(2500,'high',.42)));o[-len(t):,c]=y*sm(t/.03)
        for _ in range(9): o[int(R.uniform(.006,.075)*SR),c]+=R.uniform(3,9)*R.choice([-1,1])
    o=flt(o,lo,'high');return o/np.sqrt((o**2).sum(0))

# ================================================================ the crowd
def call(d,f0,vow,rise=.35,fall=.25,rough=.018):
    """one person shouting a vowel: pitch climbs and drops, the voice shakes"""
    t=tt(d);u=t/d;w=table(vow,round(69+12*np.log2(f0/440)),.8);f=f0*(1+rise*np.sin(np.pi*u**.6)-fall*u*u)*(1+rough*avg(noise(len(t)),900)*30);x=w[(np.cumsum(f)/SR*8192).astype(np.int64)&8191];return x*sm(u/.12)*sm((1-u)/.4)*(1+.25*avg(noise(len(t)),400)*20)
PPL=((105,175),(120,210),(170,260),(210,330))
def shouts(d,k,vows,att=.1,spread=.5,up=1.6,lens=(.6,1.6),rise=.35,fall=.25):
    n=int((d+1)*SR);o=np.zeros((n,2))
    for j in range(k):
        a,b=PPL[R.integers(4)];L=R.uniform(*lens);t=R.uniform(0,att) if j<k*(1-spread) else R.uniform(0,max(.1,d-L*.6));x=call(L,R.uniform(a,b)*up*R.uniform(.85,1.15),vows[R.integers(len(vows))],rise,fall);put(o,t,x,R.uniform(.25,1)/loud(x,.1),R.uniform(.03,.97))
    return o
def mass(n):
    """fifty thousand people at once: noise in the bands of the human voice, each band breathing on its own"""
    o=np.zeros((n,2));t=np.arange(n)/SR
    for f,w,g in((260,140,.5),(480,200,1.),(820,300,.85),(1300,450,.5),(2100,700,.26),(3600,1500,.12)):
        for c in(0,1):
            x=flt(noise(n),[f-w*.6,f+w*.7],'band',1);k=int(.35*SR);a=np.interp(t,np.arange(0,n/SR+.36,.35),1+.4*R.normal(size=len(np.arange(0,n/SR+.36,.35))));o[:,c]+=x/x.std()*g*np.clip(a,.3,2)
    return o
def ooh(d=1.5): x=shouts(d,46,['oh','oo'],.13,.15,1.35,(d*.7,d*1.05),.28,.42);return edges(x+.25*mass(len(x))*(sm(np.arange(len(x))/SR/.2)*np.exp(-np.arange(len(x))/SR*2.2))[:,None],.03,.5)
def roar(d=3.2,k=90,hold=1.1):
    x=shouts(d,k,['ah','eh','ah','oh'],.22,.6,1.75);n=len(x);t=np.arange(n)/SR;x=x/loud(x,.3)+.62*mass(n)*(sm(t/.18)*np.where(t<hold,1,np.exp(-(t-hold)*.75)))[:,None]
    for _ in range(3): L=R.uniform(.25,.6);put(x,R.uniform(.3,d),np.sin(TAU*np.cumsum(R.uniform(1900,2600)*(1+.25*np.sin(np.pi*tt(L)/L)))/SR)*sm(tt(L)/.05)*sm((L-tt(L))/.1),.12,R.uniform(.1,.9)) # people whistling
    return edges(x*sm((n/SR-t)/1.4)[:,None],.02,.6)
def applause(d):
    n=int((d+.5)*SR);t=np.arange(n)/SR;k=int(330*d);o=np.zeros((n,2))
    for c in(0,1):
        z=np.zeros(n);z[R.integers(0,n,k)]=R.exponential(1,k);b=np.exp(-tt(.03)*170);o[:,c]=flt(oaconvolve(z,b)[:n]*noise(n),[900,3800],'band',1)
    return edges(o/o.std(),.3,.6)
def chant(s,P,ask):
    """the whole stand sings the theme on the release"""
    o=np.zeros((s.n,2));q=0;k=0
    while P+q*s.Q<ask-.3:
        c=s.glo[k%4]
        for a,d,x in s.notes(4,c,48,k%2):
            if P+(q+a)*s.Q>ask: break
            for j in range(16): y=call(max(.22,d*s.Q*.95),hz(x)*2**(R.normal(0,14)/1200),'oh',.02,.03,.006);put(o,P+(q+a)*s.Q+abs(R.normal(0,.03)),y,R.uniform(.4,1)/loud(y,.1),R.uniform(.05,.95))
        q+=4;k+=1
    return o

# ================================================================ sound effects (mono or stereo, any level: LEVEL sets it)
def modes(d,L,hit=0,f=(300,4000),q=300): t=tt(d);x=sum(a*np.sin(TAU*h*t+j)*np.exp(-t*k) for j,(h,a,k) in enumerate(L));return x+(hit*flt(noise(len(t)),list(f),'band',1)*np.exp(-t*q) if hit else 0)
def drop(d,f,b,k,q): t=tt(d);return np.sin(TAU*(f*t+b*(1-np.exp(-t*k))))*np.exp(-t*q)
def f_thump(d,s): t=tt(.9);x=drop(.9,48,1.5,22,5.5)+.7*drop(.9,104,1,40,11)+flt(noise(len(t)),[180,900],'band',1)*np.exp(-t*26)*2.2+flt(noise(len(t)),[900,4200],'band',1)*(np.exp(-t*70)*1.3+.10*np.exp(-t*7));return edges(np.tanh(x*1.2),.001,.3)
def f_page(d,s):
    d=.62;t=tt(d);u=t/d;fl=sum(np.exp(-((u-c)/w)**2)*a for c,w,a in zip(np.sort(R.uniform(.1,.9,9)),R.uniform(.02,.06,9),R.uniform(.4,1,9)));x=flt(noise(len(t)),[1500,8500],'band',1)*(np.sin(np.pi*u)**1.2*.5+fl)+flt(noise(len(t)),[110,420],'band',1)*np.sin(np.pi*u**1.6)**2*2.2;p=.8-.6*sm(u);return edges(np.stack([x*np.cos(p*1.57),x*np.sin(p*1.57)],1),.02,.08)
def f_shimmer(d,s):
    d=1.7;t=tt(d);o=np.zeros((len(t),2));K=s.key if s else 0
    for j in range(16): f=hz(near(K+(0,7,4,12,2)[j%5],86+j));a=R.uniform(0,.55);z=np.maximum(0,t-a);o+=wide(np.sin(TAU*f*z)*np.exp(-z*R.uniform(3.5,7))*np.minimum(1,z*400),R.uniform(.1,.9))*R.uniform(.3,1)
    return edges(o,.004,.5)
def f_rise(d,s):
    """a stone statue pushes up through the page, then its gold catches the light"""
    d=1.25;t=tt(d);u=t/d;g=np.zeros(len(t));k=170;g[R.integers(0,int(len(t)*.92),k)]=R.exponential(1,k);grit=lfilter([1],[1,-np.exp(-900/SR)],g)*noise(len(t));f=flt(noise(len(t)),[70,330],'band')*(1+.6*np.sign(np.sin(TAU*(23*t+9*t*t))))
    x=(f/f.std()+.75*flt(grit,[500,3200],'band',1)/.12*.25)*sm(u/.15)*sm((1-u)/.18);o=np.zeros((int(2.4*SR),2));put(o,0,x/x.std(),.5);y=f_shimmer(0,s);put(o,.75,y/loud(y),.55);return o
def f_clunk(d,s): t=tt(1.2);x=modes(1.2,((142,.9,18),(318,1,26),(523,.7,34),(897,.5,40),(1430,.35,55),(2210,.2,70)),2.5,(400,5000),160)+drop(1.2,58,1,30,11)*1.2;hum=(np.sin(TAU*120*t)+.5*np.sin(TAU*240*t)+.3*np.sin(TAU*600*t))*sm((t-.03)/.1)*np.exp(-t*3.2)*.13;return edges(x+hum,.0008,.4)
def f_kick(d,s): t=tt(.4);return edges(np.tanh(1.6*(drop(.4,78,1.6,55,16)+.5*drop(.4,190,.8,60,30)))+flt(noise(len(t)),[500,4200],'band',1)*np.exp(-t*110)*2.4,.0006,.12)
def f_net(d,s): t=tt(.75);return edges(flt(noise(len(t)),[1800,8000],'band',1)*(np.exp(-((t-.06)/.05)**2)+.5*np.exp(-((t-.2)/.09)**2)*(1+np.sin(TAU*27*t))+.25*np.exp(-t*6)),.01,.2)
def f_whistle(d,s):
    d=d or .75;t=tt(d);tr=np.sin(TAU*34*t);p=TAU*np.cumsum(2890+95*tr)/SR;return edges((np.sin(p)+.45*np.sin(p*1.071+1)+.12*np.sin(2*p))*(.72+.28*tr)*sm(t/.03)*sm((d-t)/.05)+flt(noise(len(t)),[2400,5200],'band',1)*.16,.004,.03)
def f_stamp(d,s): t=tt(.7);x=np.tanh(1.7*(drop(.7,66,1.8,34,9)+.6*drop(.7,158,.9,50,20)))+flt(noise(len(t)),[300,2300],'band',1)*np.exp(-t*60)*3;y=flt(noise(len(t)),[2200,7000],'band',1)*np.exp(-np.maximum(0,t-.09)*40)*(t>.09)*.35;return edges(x+y,.0006,.25)
def f_quill(d,s): d=d or .9;t=tt(d);st=np.clip(np.sin(TAU*(5.2*t+.6*np.sin(TAU*1.3*t))),0,1)**.6;return edges(flt(noise(len(t)),[2400,7600],'band',1)*st*(.7+.3*np.sin(TAU*61*t)),.02,.08)
def f_tick(d,s):
    """a mechanical counter that races up and slows into the number"""
    d=max(.4,d);o=np.zeros((int((d+.1)*SR),2));N=int(14+13*d);u=np.linspace(0,1,N)
    for j,a in enumerate((u-.25*(u**1.35-u))*d):
        t=tt(.05);f=1900+900*u[j];put(o,a,(np.sin(TAU*f*t)+.6*np.sin(TAU*f*1.62*t+1)+flt(noise(len(t)),4000,'high',1)*.5)*np.exp(-t*190)*np.minimum(1,t*4000),.45+.55*u[j],.42+.16*(j%2))
    return o
def f_heart(d,s):
    o=np.zeros(int(.75*SR))
    for a,f,g in((0,52,1.),(.21,64,.7)): x=np.tanh(2.2*(drop(.4,f,.9,30,13)+.35*drop(.4,f*2.6,.5,40,22)))*g;i=int(a*SR);o[i:i+len(x)]+=x[:len(o)-i]
    return edges(o,.004,.1)
def f_whoosh(d,s): d=d or .55;t=tt(d);u=t/d;x=(flt(noise(len(t)),[180,650],'band',1)*(1-u)*1.4+flt(noise(len(t)),[600,2600],'band',1)*u)*np.sin(np.pi*u**1.4)**2;p=.12+.76*u;return edges(np.stack([x*np.cos(p*1.57),x*np.sin(p*1.57)],1),.02,.05)
def f_boom(d,s): return boom(3.,2)
def f_dribble(d,s):
    o=np.zeros((int((d or .6)*SR)+SR//2,2));a=0
    while a<(d or .5): t=tt(.35);put(o,a,np.tanh(1.5*drop(.35,82,1.1,60,19))+modes(.35,((312,.35,26),(655,.22,34),(1020,.12,45)),1.6,(300,2500),130),R.uniform(.8,1),.5);a+=R.uniform(.36,.42)
    return o
def f_swish(d,s): t=tt(.6);return edges(flt(noise(len(t)),[1400,7000],'band',1)*(np.exp(-((t-.07)/.05)**2)+.5*np.exp(-((t-.17)/.07)**2))+modes(.6,((455,.05,14),(1190,.03,18))),.006,.2)
def f_glove(d,s): t=tt(.35);return edges(np.tanh(2*(drop(.35,88,1.4,50,20)+flt(noise(len(t)),[220,2400],'band',1)*np.exp(-t*50)*2.4)),.0006,.1)
def f_bell(d,s):
    o=np.zeros(int(2.8*SR))
    for a in(0,.26,.52): x=modes(2.2,((655,1,2.6),(1312,.6,3.4),(1580,.5,4),(2240,.45,5),(3390,.3,8),(4800,.18,12)),1.2,(1000,6000),200);i=int(a*SR);o[i:i+len(x)]+=x[:len(o)-i]
    return edges(o,.0006,.8)
def f_racket(d,s): return edges(np.tanh(1.5*drop(.3,210,1.1,70,32))+modes(.3,((560,.5,30),(905,.4,38),(1480,.25,50)),2.2,(700,5000),150),.0005,.08)
def f_bat(d,s): return edges(modes(.5,((172,.4,30),(610,.7,42),(1210,1,55),(1890,.8,70),(2750,.5,90)),3,(900,6500),190),.0004,.12)
def f_hitpads(d,s): t=tt(.4);x=drop(.4,92,1.3,50,17)+modes(.4,((730,.5,48),(1160,.45,60),(1870,.3,75)),2.4,(350,3500),75);return edges(np.tanh(x*1.4),.0006,.1)
def f_steps(d,s,g=.31):
    o=np.zeros((int((d+.3)*SR),2));a=0;j=0
    while a<d: t=tt(.2);put(o,a,drop(.2,R.uniform(80,105),.6,60,34)+flt(noise(len(t)),[350,2600],'band',1)*(np.exp(-t*85)+.5*np.exp(-((t-.06)/.018)**2))*.9,R.uniform(.7,1),.42+.16*(j%2));a+=g*R.uniform(.95,1.05);j+=1
    return o
def f_walk(d,s): return f_steps(d,s,.52)
def f_taps(d,s):
    o=np.zeros((int((d+.4)*SR),2));a=.1
    while a<d: t=tt(.2);put(o,a,np.tanh(drop(.2,120,.9,70,30))+flt(noise(len(t)),[500,3000],'band',1)*np.exp(-t*120)*.9,R.uniform(.6,1),R.uniform(.4,.6));a+=R.uniform(.38,.5)
    return o
def f_rain(d,s):
    n=int((d+.6)*SR);o=[]
    for c in(0,1): k=int(300*(d+.6));z=np.zeros(n);z[R.integers(0,n,k)]=R.exponential(1,k)**1.5;dr=sum(lfilter([1],[1,-2*.965*np.cos(TAU*f/SR),.965**2],np.roll(z,R.integers(n))) for f in R.uniform(1100,4600,6));h=flt(noise(n),[700,7000],'band',1);o.append(h/h.std()*.6+dr/dr.std()*.5)
    return edges(np.stack(o,1),.25,.5)
def f_wind(d,s):
    n=int((d+.8)*SR);t=np.arange(n)/SR;o=[]
    for c in(0,1): x=flt(noise(n),[180,620],'band',1);y=flt(noise(n),[620,1500],'band');g=.55+.45*np.sin(TAU*t/2.7+c*.7+R.uniform(0,6));o.append(x/x.std()*.8+y/y.std()*.6*g**2)
    return edges(np.stack(o,1),.4,.7)
def f_night(d,s): # street at dusk: soft air and a few birds
    o=f_wind(d,s)*.35
    for _ in range(int(d*1.3)): t=tt(R.uniform(.07,.14));f=R.uniform(2900,4300);put(o,R.uniform(0,d),np.sin(TAU*np.cumsum(f*(1+.12*np.sin(TAU*R.uniform(9,16)*t)))/SR)*np.sin(np.pi*t/t[-1])**2,.3,R.uniform(.1,.9))
    return o
def f_jet(d,s): n=int((d+.8)*SR);t=np.arange(n)/SR;x=flt(noise(n),[90,900],'band',1);y=flt(noise(n),[1400,3200],'band',1);u=np.clip(t/(d+.8),0,1);return edges(np.stack([(x/x.std()+.35*y/y.std())*np.sin(np.pi*u)**1.2*g for g in(1.1-.6*u,.5+.6*u)],1),.3,.6)
def f_radio(d,s): n=int(d*SR);t=np.arange(n)/SR;x=flt(noise(n),[700,2600],'band')*(1+.6*np.sin(TAU*3.1*t)*np.sin(TAU*.7*t))+.1*np.sin(TAU*1000*t*(1+.02*np.sin(TAU*.8*t)));return edges(x*np.where(t<d*.62,1,np.exp(-np.maximum(0,t-d*.62)*5)),.05,.2)
FX={k[2:]:f for k,f in globals().items() if k.startswith('f_')};FX.update(ooh=lambda d,s:ooh(d or 1.5),roar=lambda d,s:roar(d or 3.2),cheer=lambda d,s:roar(d or 1.6,46),claps=lambda d,s:applause(d or 2))
# level against the voice in dB (loudest moment), share sent to the stadium echo
LEVEL=dict(thump=(3,.3),page=(-8,.25),shimmer=(-13,.6),rise=(-7,.35),clunk=(-1,.5),kick=(1,.3),net=(-9,.25),whistle=(-9,.6),stamp=(4,.35),quill=(-14,.1),tick=(-12,.12),heart=(3,.15),whoosh=(-8,.2),boom=(3,.3),dribble=(-5,.4),swish=(-9,.25),glove=(0,.3),bell=(-5,.5),racket=(-2,.4),bat=(-1,.5),hitpads=(0,.3),steps=(-10,.2),walk=(-12,.2),taps=(-9,.25),rain=(-15,.05),wind=(-17,.05),night=(-20,.1),jet=(-13,.2),radio=(-16,.05),ooh=(-5,.5),roar=(-1,.4),cheer=(-7,.45),claps=(-13,.4))
HOME=dict(soccer=('kick','net'),nba=('dribble','swish'),nfl=('hitpads','whoosh'),boxing=('glove','bell'),tennis=('racket','claps'),mlb=('bat','claps'))
def events(J):
    """[[second, sound, gain in dB, length]] : what the picture does, heard. Times are the beat's own marks (t0, hit, at)."""
    E=[];sp=J.get('sport','soccer');h1,h2=HOME.get(sp,HOME['soccer']);P=J['pay'];D=J['dur'];lead=None;a=lambda t,k,g=0,d=0:0<=t<D and E.append([round(float(t),3),k,round(float(g),1),round(float(d),2)])
    for i,b in enumerate(J['beats']):
        k,t0,t1=b['kind'],b['t0'],b['t1'];L=t1-t0;h=b.get('hit') or t0+L*.5;big=abs(h-P)<.02
        if k=='hook': a(0,'thump');a(0,'clunk',-2);a(.28,'clunk',-5);a(.18,h1,-3);a(max(.6,t1-.5),'whoosh')
        elif k=='intro': a(t0-.2,'page');a(t0+.1,'rise');a(h,'thump',-5)
        elif k=='duel':
            a(t0-.22,'page');a(t0+.15,'rise',-4);q=max(t0+.35,h-1.5);a(q,'tick',0,h-q);a(h,'thump',-1);a(h+.06,h1,-4)
            now=b.get('win');turn=now in('a','b') and lead is not None and now!=lead
            if now in('a','b'): a(h+.22,'ooh' if turn else 'cheer',0 if turn else -1,1.5);lead=now
        elif k=='count': a(t0-.2,'page',-2);q=max(t0+.1,h-1.4);a(q,'tick',0,h-q);a(h,'thump');a(h+.15,'cheer',-2,1.6)
        elif k=='rank':
            a(t0-.2,'page')
            for j,x in enumerate(b.get('at',[])): a(x,'thump',-3 if j<len(b['at'])-1 else 0);a(x+.05,'shimmer',-3)
        elif k=='race':
            a(t0,'whistle',0,.5);a(t0+.3,'steps',0,max(1,L-1.6));T=b.get('times',[]);n=len(T);S=b.get('series',{});prev=None;last=-9
            for q in np.linspace(.05,1,96) if S and n>1 else (): # the picture runs the years from 0.3 s to 1.7 s before the end; a new leader makes the crowd gasp
                now=max(S,key=lambda c:np.interp(q*(n-1),range(n),S[c]));t=t0+.3+q*(L-2)
                if prev and now!=prev and t-last>1.2: a(t,'ooh',-1,1.3);last=t
                prev=now
            [a(t0+.3+j/(n-1)*(L-2),'tick',-5,.4) for j in range(2,n,2)] if 2<n<30 else 0;a(t1-1.7,'thump');a(t1-1.65,'cheer',2,1.6)
        elif k=='clue':
            a(t0-.16,'whoosh',-1);a(t0+.3,{'club':'stamp','country':'stamp','number':'clunk','trophy':'shimmer','year':'page'}.get(b.get('type'),'stamp'),-5)
            if b.get('type')=='trophy': a(t0+.3,'thump',-4)
        elif k=='wait': s=b.get('at') or [t0+.2+j*(L-.4)/3 for j in range(3)];[a(x,'heart',j) for j,x in enumerate(s)];[a(x+(L/len(s))*.5,'heart',j-3) for j,x in enumerate(s) if x+L/len(s)*.5<t1-.25]
        elif k=='reveal': [a(h+x,'clunk',g) for x,g in((-.0,1),(.12,-2),(.24,-4))];a(h+.1,'rise',-2)
        elif k=='scene':
            act={w.get('act') for w in b.get('who',[]) if isinstance(w,dict)};pl=b.get('place');m_=t0+.42*L;amb={'rain':'rain','snow':'wind','street':'night','training':'wind','airport':'jet'}.get(pl)
            if amb: a(t0,amb,0,L)
            if b.get('prop')=='radio': a(t0+.2,'radio',0,L-.5)
            if act&{'kick','header'}: a(m_,'kick');pl in('stadium','training') and a(m_+.45,'net');pl=='stadium' and a(m_+.5,'cheer',2,min(2.4,max(1.,t1-m_)))
            if act&{'juggle','dribble'}: a(t0+.1,'dribble' if sp=='nba' else 'taps',0,L-.3)
            if 'run' in act: a(t0,'steps',2,L)
            if act&{'walk','carry'}: a(t0,'walk',2,L)
            if 'save' in act: a(m_,'glove',-2);a(m_+.1,'ooh',0,1.3)
            if 'dunk' in act: a(m_,'swish',2);a(m_+.02,'dribble',0,.2);a(m_+.15,'cheer',2,1.8)
            if 'throw' in act: a(m_-.1,'whoosh',2);a(m_+.5,'hitpads',-6)
            if 'punch' in act: a(m_,'glove');a(m_+.42,'glove',1)
            if 'serve' in act: a(m_,'racket')
            if pl=='ring' and i and J['beats'][i-1].get('place')!='ring': a(t0+.05,'bell')
            if act&{'lift','celebrate'}: a(t0+.3,'shimmer',2);big or a(t0+.35,'cheer',1,min(2.6,L))
            if 'sign' in act: a(t0+.4,'quill',2,min(1.2,L-.5))
            if 'jump' in act: a(t0+.3,'whoosh')
            if i and b.get('place')!=J['beats'][i-1].get('place'): a(t0-.2,'page',-4)
        elif k=='verdict': a(t0-.2,'page',-1);a(h+.02,'stamp',-1);a(min(t1-1,h+.85),'quill',0,.9);a(h+.25,'shimmer',2)
        elif k=='ask': a(t0-.2,'whoosh',-1);a(D-.55,'page',1)
        if big: a(P,'boom',1);a(P+.03,'roar',2,max(2.4,min(4.5,D-P-.6)));a(P+.7,'claps',0,max(1.5,D-P-1.6))
    return sorted(e for e in E if not(P-J['breath']-.05<e[0]<P-.03 and e[1] in('page','whoosh','tick','rise'))) # nothing moves while everybody holds their breath
def stadium(J,n,s,vr):
    """living crowd under everything: hums, swells into the decisive moment, holds its breath, explodes"""
    t=np.arange(n)/SR;P,D,br=J['pay'],J['dur'],J['breath'];B=J['beats'];far={'home','hospital','street','airport','training','rain','snow','dressing'};pt=[(0,-13)]
    for b in B:
        lv=-19 if b['kind']!='scene' else (-34 if b.get('place') in far else -17);lv+=dict(race=3,duel=1,wait=-5,clue=-2,ask=1).get(b['kind'],0)
        if b['t0']>=P-.05: lv=-12
        if b['kind']=='hook': lv=-15
        pt+=[(b['t0']+.25,lv),(b['t1']-.25,lv+(2 if b['kind'] in('duel','race') else 0))]
    w=[(max(0,P-br-2.6),None),(P-br-.05,-9),(P-br+.12,-27),(P-.02,-25),(P+.2,-6),(P+2.4,-9)];pt=[p for p in pt if not w[0][0]<=p[0]<=w[-1][0]]+w[1:];pt=sorted(pt);c=np.interp(t,[p[0] for p in pt],[p[1] for p in pt])
    q=kit.fx('stand',0,SR) if kit.ready() else None
    if q: a=int((J['seed']%9)*SR*.9);o=np.tile(q[0],(2+n//len(q[0]),1))[a:a+n];return flt(o/o.std(),150,'high')*(vr*db(c))[:,None]
    m_=mass(n);v=np.zeros((n,2))
    for _ in range(int(D*4.5)): x=call(R.uniform(.3,1.1),R.uniform(120,330)*1.2,('ah','oh','eh')[R.integers(3)]);put(v,R.uniform(0,D-.5),x,R.uniform(.1,.55)/loud(x,.1),R.uniform(0,1))
    o=m_/m_.std()*.75+v;o=flt(flt(o,170,'high'),5200,'low',1);return o*(vr*db(c))[:,None]
KX=dict(thump='hit',page='page',shimmer='twinkle',rise='riser1',clunk='lock',net='swish',whistle='whistle',stamp='stamp',quill='write',tick='count',whoosh='whoosh',boom='big',swish='swish',glove='hit',hitpads='hit',rain='rain',roar='roar',cheer='cheer',ooh='roar',claps='applause')
def kfx(k,d,t):
    """(sound, seconds before its moment) from recordings, or None"""
    if k=='kick': # the strike of a boot: a hard tap on top of the thud
        a,b=kit.fx('tap',int(t*9),SR),kit.fx('hit',2,SR)
        if not(a and b): return None
        x=np.zeros((max(len(a[0]),len(b[0]))+200,2));m=max(a[1],b[1]);put(x,m-b[1],b[0]);put(x,m-a[1],a[0],.8);return x,m
    q=kit.fx(KX[k],int(t*9),SR) if k in KX else None
    if not q: return None
    x,sy=q
    if k=='rise': return x,0.
    if k in('tick','quill') and d: L=max(.25,d);m=int(L*SR);x=np.concatenate([x]*(1+m//max(1,len(x))))[:m] if k=='quill' else kit.stretch(x,len(x)/SR/L,SR)[:m];return edges(x,.004,.03),0.
    if k in('rain','roar','cheer','ooh','claps') and d:
        m=int((d+(.5 if k!='rain' else 0))*SR);c=int(.4*SR);L=len(x)
        while len(x)<m: w=sm(np.arange(c)/c)[:,None];x=np.concatenate([x[:-c],x[-c:]*(1-w)+x[:c]*w,x[c:L]])
        return edges(x[:m],.02,min(.8,m/SR/2)),(.1 if k in('roar','cheer') else 0.)
    return x,sy
def effects(J,n,s,vr):
    fx=np.zeros((n,2));send=np.zeros((n,2));P=J['pay'];real=kit.ready()
    for t,k,g,d in J['sfx']:
        if k not in FX: print('  no sound for',k);continue
        K=kfx(k,d,t) if real else None;x,sy=K if K else (None,0);at=max(0,t-sy)
        if x is None: x=roar(d,90,max([1.1]+[b-t+.5 for a,b in spans(J) if a<=t+.3<b])) if k=='roar' else FX[k](d,s)
        y=x*vr*db(LEVEL[k][0]+g)/loud(x,.3 if k in('roar','cheer','ooh','rain','wind','jet','claps','night') else .05);p=R.uniform(.42,.58);put(fx,at,y,1,p);put(send,at,y,LEVEL[k][1]*(.5 if K else 1),p)
    h=hall(1.9,220,1);return fx+.55*np.stack([oaconvolve(send[:,c],h[:,c])[:n] for c in(0,1)],1)

# ================================================================ mix
KW=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1,-1.69065929318241,.73248077421585],[1,-2,1,1,-1.99004745483398,.99007225036621]])
def lufs(x):
    y=sosfilt(KW,x,axis=0);k=int(.4*SR);h=int(.1*SR);c=np.concatenate([[0],np.cumsum((y**2).sum(1))]);p=(c[k::h]-c[:-k:h][:len(c[k::h])])/k;L=-.691+10*np.log10(p+1e-15);q=p[L>-70]
    if not len(q): return -99.
    q2=q[-.691+10*np.log10(q)>-.691+10*np.log10(q.mean())-10];return float(-.691+10*np.log10(q2.mean()))
def truepeak(x): return 20*np.log10(max(np.abs(resample_poly(x[:,c],4,1)).max() for c in range(x.shape[1]))+1e-12)
def narrator(v):
    """clean, present, even: works on a phone speaker"""
    v=flt(v,80,'high');v=v+.34*flt(v,[2000,5000],'band',1)-.18*flt(v,[260,480],'band',1);r=np.sqrt(np.mean(v[np.abs(v)>.01]**2)) if (np.abs(v)>.01).any() else 1
    s=flt(v,5200,'high');es=np.sqrt(np.maximum(avg(s*s,int(.008*SR)),0)+1e-12);v=v+s*(avg(np.minimum(1,.27*r/es),int(.006*SR))-1) # softer s
    e=np.sqrt(np.maximum(avg(v*v,int(.03*SR)),0)+1e-12);act=e>e.max()*.08;ref=np.sqrt(np.mean(v[act]**2));g=np.minimum(1,(top(e,int(.05*SR))/(ref*.75))**-.55);v=v*avg(avg(g,int(.04*SR)),int(.04*SR));v=np.tanh(v/ref*.42)/.42 # about 2.2:1
    return v*(.16/np.sqrt(np.mean(v[act]**2)))
def fader(spans,n,low,down=.22,up=.5,hold=.38):
    """glides down just before speech, stays down through short pauses, comes back gently"""
    S=[]
    for a,b in sorted(spans):
        if S and a-S[-1][1]<hold+up*.5: S[-1][1]=max(b,S[-1][1])
        else: S.append([a,b])
    t=np.arange(n)/SR;g=np.ones(n)
    for a,b in S: g=np.minimum(g,1-(1-low)*sm((t-(a-down))/down)*(1-sm((t-b-.06)/up)))
    return g
def spans(J):
    o=[]
    for w,a,b in J['words']:
        if o and a-o[-1][1]<.28: o[-1][1]=max(b,o[-1][1])
        else: o.append([a,b])
    return o
def mix(J,voice=None,log=print):
    global R
    R=np.random.default_rng(J['seed']*31+7);CACHE.clear();n=round(J['dur']*SR);t=np.arange(n)/SR;T0=time.time();vr=.16;P,D=J['pay'],J['dur'];talk=voice is not None and np.abs(voice).max()>1e-3
    v=np.zeros(n);voice=voice[:n] if talk else v;real=kit.ready()
    if talk: v[:len(voice)]=voice;v=kit.polish(v,SR) if real else narrator(v)
    mu,s=music(J,n);T1=time.time();mu*=vr*db(1 if J['style']!='heart' else 2)/loud(mu,2.5);mu*=db(-3*(1-sm((t-P+.2)/.2)))[:,None]
    fx=effects(J,n,s,vr);cr=stadium(J,n,s,vr)
    if s.chant and J['style'] in('stadium','anthem','hybrid','chase'): # the stand sings along
        x=chant(s,P,min(D-1,J['beats'][-1]['t0']+1));fx+=x/max(1e-9,loud(x,.5))*vr*db(-9)
    sp=spans(J) if talk else [];mid=flt(mu,[900,4200],'band',1);k=fader(sp,n,0.);acc=np.maximum(*[(t>=p-.02)*(1-sm((t-p-.3)/.45)) for p in(0,P)]);punch=lambda f:f+(np.maximum(f,db(-1.5))-f)*acc;f6=punch(fader(sp,n,db(-6),up=.3))[:,None];mu=(mu-.3*mid*(1-k)[:,None])*punch(fader(sp,n,db(-7.5 if real else -8.5)))[:,None];fx*=f6;cr*=fader(sp,n,db(-3))[:,None]
    # wherever the bed still crowds a line, lean it back exactly there; single hits may punch through
    kw=lambda x:sosfilt(KW,x,axis=0);pw=lambda x,i,j:float(np.mean(x[i:j]**2))+1e-15
    if talk:
        vk,mk,fk=kw(v),kw(mu),kw(fx+cr);hk=lambda x:flt(x,190,'high');vh,mh,fh=hk(vk),hk(mk),hk(fk);lm=np.zeros(n);lf=np.zeros(n)
        for a,b in sp:
            for c in np.arange(a,b,.8):
                i,j=int(c*SR),int(min(b,c+.8)*SR)
                if j-i<.3*SR: i=max(0,j-int(.4*SR))
                on=any(c<p+.5 and c+.8>p+.05 for p in(0,P));V_,M_,F_=(vh,mh,fh) if on else (vk,mk,fk) # the hook and the payoff may hit: there only the range of the voice is kept clear
                E=pw(V_,i,j)*10**((-1.0 if on and c<1 else -1.1) if real else (-1.08 if on and c<1 else -1.24));m_,f=pw(M_,i,j),pw(F_,i,j);gf=min(1,max(.55*E,E-m_)/f);gm=min(1,max(.45*E,E-gf*f)/m_);lm[i:j]=np.maximum(lm[i:j],-10*np.log10(gm));lf[i:j]=np.maximum(lf[i:j],-10*np.log10(gf))
        lm,lf=(avg(top(x,int(.2*SR)),int(.2*SR)) for x in(lm,lf));mu*=db(-lm)[:,None];fx=(fx+cr)*db(-lf)[:,None]
    else: fx=fx+cr
    vs=np.stack([v,v],1);room=hall(.5,300,2);vs+=.035*np.stack([oaconvolve(v,room[:,c])[:n] for c in(0,1)],1);out=vs+mu+fx;f=np.minimum(1,np.minimum(t/.002,(D-t)/.006))[:,None];g=db(-14-lufs(out))
    for _ in range(3): # look-ahead limiter, then loudness again
        y=out*g;pk=np.abs(y).max(1);need=np.minimum(1,db(-2.6)/np.maximum(top(pk,int(.008*SR)),1e-9));lim=avg(need,int(.006*SR));y=y*lim[:,None];g*=db(-14-lufs(y))
    y=out*g;pk=np.abs(y).max(1);lim=avg(np.minimum(1,db(-2.6)/np.maximum(top(pk,int(.008*SR)),1e-9)),int(.006*SR))*g;q=lim[:,None]*f;y=out*q;tp=truepeak(y)
    if tp>-1.7: q=q*db(-1.8-tp);y=out*q
    rep=dict(lufs=round(lufs(y),1),tp=round(truepeak(y),1),music_s=round(T1-T0,1),mix_s=round(time.time()-T0,1),limit=round(-20*np.log10(lim.min()/g),1),stems=(vs*q,mu*q,fx*q),spans=sp)
    if talk: K=[sosfilt(KW,x,axis=0) for x in rep['stems']];rep['ratio']=[round(10*np.log10(pw(K[0],int(a*SR),int(b*SR))/pw(K[1]+K[2],int(a*SR),int(b*SR))),1) for a,b in sp if b-a>.25]
    return y,rep
if __name__=='__main__':
    import soundfile as sf
    f=f'out/{sys.argv[1]}';J=json.load(open(f+'.json'))
    if '--sfx' in sys.argv: J['sfx']=events(J)
    v,_=sf.read(f+'.voice.wav') if J.get('voiced')!='none' else (None,0);y,r=mix(J,v);st=r.pop('stems');sf.write(f+'.wav',y,SR,subtype='PCM_16')
    if '--stems' in sys.argv: [sf.write(f'{f}.{k}.wav',x,SR) for k,x in zip(('v','m','x'),st)]
    r.pop('spans');print(J['style'],J['bpm'],r)
