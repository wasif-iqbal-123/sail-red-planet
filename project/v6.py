import numpy as np,soundfile as sf
from scipy import signal as sg,ndimage as nd
from pathlib import Path
from functools import lru_cache
S=44100
N=lambda t:round(S*t)
T=lambda d:np.arange(N(d))/S
rng=np.random.default_rng(890)
sin=np.sin
pi=np.pi
def filt(a,f,k='low',order=2):
 return sg.sosfilt(sg.butter(order,f,k,fs=S,output='sos'),a,axis=0)
def env(t,d,A,R):return np.clip(np.minimum(t/A,(d-t)/R),0,1)
def hz(m):return 440*2**((m-69)/12)
def rms(a):return (np.mean(a*a)+1e-12)**.5
import sys
long=True
parts=[0,1,2,5,3,2,5,3,4,7,6,7] if long else [0,1,2,3,4,5,6,7]
end=16*len(parts)
mix=np.zeros((N(end+6),2),np.float32)
send=mix.copy();vox=mix.copy()
def put(p,a,g,wet=0,pan=0,bus=mix):
 i=N(p+.6)
 if a.ndim==1:a=a[:,None]
 a=a*np.array([1-pan,1+pan])*g
 bus[i:i+len(a)]+=a
 if wet:send[i:i+len(a)]+=a*wet
bank=sorted(Path('bank').glob('*'),key=lambda x:x.name.lower())
@lru_cache(None)
def sample(b,m=0,rr=1):
 if not m:path=next(x for x in bank if x.stem==b);base=0
 else:
  path=min([x for x in bank if x.name.startswith(b) and x.stem.endswith('_'+str(rr))],key=lambda x:abs(int(x.stem[2:4])-m))
  base=int(path.stem[2:4])
 a,s=sf.read(path,always_2d=True)
 a=a[:s*6]
 j=np.argmax(np.max(abs(a),1)>abs(a).max()*(.065 if m else .025))
 a=a[max(0,j-int(.009*s)):]
 # resampling with anti-alias filtering
 a=sg.resample_poly(a,500,round(500*s/S*2**((m-base)/12)),axis=0)
 a=filt(a,32 if not m else 65,'high')
 if b in ('vs','vl'):a=filt(a,7600)
 if b=='pn':a=filt(a,5900)
 if b.startswith('snare'):a=filt(a,6900)
 z=a[:N(4)]
 z=z[:len(z)//882*882].reshape(-1,882,a.shape[1])
 level=(np.mean(z*z,(1,2)).max())**.5
 return (a/level).astype('f')
def inst(b,p,m,d,g,pan=0,rr=1,wet=.33,attack=.005,rel=.115):
 a=sample(b,m,rr)[:N(d)]
 t=np.arange(len(a))/S
 put(p,a*env(t,len(t)/S,attack,rel)[:,None],g,wet,pan)
def perc(b,p,g,d=1.6,pan=0,wet=.24):inst(b,p,0,d,g,pan,1,wet,.002,d*.32)
def kick(p,g):
 t=T(1.25)
 a=sin(2*pi*(47*t+2*(1-np.exp(-t*30))+1.1*(1-np.exp(-t*115))))
 a=np.tanh(1.75*a*np.exp(-7*t))*env(t,1.25,.002,.2)
 put(p,a,.259*g)
 perc('bdrum3_fff_1',p,.082*g,1.4)
 perc('EthnicLargeMallet_hit_f_1',p+.009,.056*g,.76,-.1)
def snare(p,g):
 perc('snare1_f_1',p,.084*g,.74,.08,.46)
 perc('snare1_ff_2',p+.017,.046*g,.8,-.19,.48)
 perc('EthnicLargeMallet_hit_f_1',p-.004,.077*g,.85,.02,.34)
 t=T(.4);put(p,sin(2*pi*(158*t+.78*(1-np.exp(-t*75))))*np.exp(-16*t)*env(t,.4,.002,.05),.136*g,.16)
def bass(p,m,d,g,drive):
 t=T(d);f=hz(m);x=2*pi*f*t
 sub=sin(x)+.23*sin(2*x)
 # separated sub oscillator and moving saturated midrange
 mod=.5+.5*sin(2*pi*t*2-.9)
 amp=(1.3+drive*(1.6+1.2*mod))
 a=0
 for j in (-1,1):
  ph=x*(1+.002*j)
  a+=np.tanh(amp*(sin(ph*2)+.46*sin(ph*3)+.32*sin(ph*4)+.18*sin(ph*6)))
 mid=filt(a,[92,1400],'bandpass')
 dip=1-.23*np.exp(-12*(t%1))
 put(p,(sub+.45*mid*(.6+drive*.48))*env(t,d,.025,.154)*dip,g)
def swell(p,g):
 a=sample('susp_hit_softmall_mp')[:N(2.8)][::-1]
 t=np.arange(len(a))/S
 put(p-len(t)/S,a*env(t,len(t)/S,.9,.09)[:,None],g,.51)
 perc('susp_hit_softmall_f',p,.73*g,3.8,.13,.3)
def space(a):
 out=np.zeros_like(a)
 for j in range(2):
  t=T(3.5)
  ir=filt(rng.normal(size=len(t)),[220,5900],'bandpass')*np.exp(-t*2.8)*env(t,3.5,.078,.25)
  ir[:N(.029)]=0
  out[:,j]=sg.oaconvolve(a[:,j],ir/np.linalg.norm(ir))[:len(a)]
 return out
# Two-bar answers, then the turnaround
lead=[(0,70),(8,63),(9,63),(11,63),(12,66),(13,66),(15,66),(16,68),(20,70),(24,68),(27,66),(28,63)]
riff=lead+[(32+t,n) for t,n in lead]+[(64,65),(72,61),(73,61),(75,61),(76,63),(77,63),(79,63),(80,58),(84,63),(88,65),(91,63),(92,61),(96,66),(100,66),(104,58),(105,58),(107,58),(108,73),(109,73),(111,73),(112,65),(116,65),(120,75),(121,75),(123,75),(124,77)]
E,D,G,A=27,25,30,32
chords={E:[51,54,58],D:[49,53,56],G:[49,54,58],A:[51,56,60]}
for num,section in enumerate(parts):
 p=num*16
 w=[.56,.77,.88,1,.66,.93,1.06,.83][section]
 seq=[(0,E,8),(8,D,4),(12,G,2),(14,D,2)]
 if section==6:seq=[(0,E,4),(4,G,4),(8,D,4),(12,A,4)]
 for start,m,d in seq:
  q=p+start
  for off in range(0,d,4):
   dur=min(d-off,4)
   bass(q+off,m,dur,.113*w if q else .035,.15 if section in (0,4) else .98)
   inst('cl',q+off-.04,m+12,dur+.22,.052*w,-.11,wet=.35,attack=.13,rel=.33)
   for k,n in enumerate(chords[m]):
    if q==0 and not off:continue
    level=[.017,.022,.021,.031,.021,.025,.036,.021][section]
    inst('vl',q+off-.08,n+12,dur+.29,level*(.42 if section==4 else .77),[-.28,.22,-.09][k],wet=.44,attack=.36,rel=.48)
   if section in (3,5,6,7):
    inst('hn',q+off-.06,m+24,dur+.11,.036*w,.18,wet=.41,attack=.18,rel=.27)
    inst('hn',q+off+.015,m+19,dur-.12,.025*w,-.2,wet=.42,attack=.28,rel=.46)
  for i in range(2*d):
   t=q+i*.5
   top=(68 if i%8<2 else 66) if m==E else {D:65,G:70,A:68}[m]
   if t-p==7:top=68
   if t-p==7.5:top=70
   if t-p>=14 and m==D:top=68
   bottom={E:63,D:61,G:66,A:63}[m]
   g=[.046,.028,.028,.037,.02,.029,.041,.033][section]*(1 if i%2==0 else .77)
   for k,n in enumerate([bottom,top]):
    inst('vs',t-.016+rng.uniform(-.006,.006),n,.59,g,[-.22,.24][k],1+(i+k)%2,.38)
    if section in (0,4):inst('pn',t,n,.69,g*.46,.08,wet=.33,rel=.28)
   if t>=4:
    inst('cs',t-.008,m+12 if i%4!=3 else m+24,.66,.065*w*(.75 if i%2 else 1),-.17,1+i%2)
   if section in (3,6) or (section==5 and start>=8):
    inst('cs',t+.238,m+19,.38,.042,.24,1+i%2)
   if t%2==0:
    inst('pn',t,m+24,2.12,.038*w,-.14,rel=.54)
 if section not in (0,6):
  for i,(tick,n) in enumerate(riff):
   nexttick=riff[i+1][0] if i+1<len(riff) else 128
   d=(nexttick-tick)*.125
   t=p+tick*.125
   g=[0,1,.55,.97,1,.55,0,1][section]*(.76 if tick%4 else 1)
   inst('pn',t,n,d+.22,.099*g*(1.25 if section==4 else 1),.025,wet=.3,rel=.2)
   inst('vs',t-.015,n,min(.64,d+.19),.068*g*(.3 if section==4 else 1),-.12,1+i%2,.4)
   if d>.28 and section!=4:
    inst('vl',t-.03,n,d+.14,.034*g,.1,wet=.43,attack=.07,rel=.16)
   if section in (3,4,7):inst('pn',t+.008,n-12,d+.38,.045*g,-.12,rel=.29)
 if section==6:
  for i,m in enumerate([70,75,73,70,73,70,68,66,65,68,73,77,75,72,68,72]):
   inst('vl',p+i-.12,m,1.37,.048,.12,wet=.48,attack=.21,rel=.38)
   inst('pn',p+i,m,1.21,.044,rel=.38)
# Resolved ending

for n in [51,58,63,66,70]:
 inst('pn',end,n,4.7,.054,rel=1.6)
 inst('vl' if n>58 else 'cl',end-.03,n,2.88,.024,attack=.12,rel=2.26)
bass(end,E,1.65,.067,.25)
perc('susp_hit_softmall_mp',end,.021,4.2)
# Picking noise and harmonics give the short, repeated notes a defined attack.
def pluck(t,n,d,g):
 u=T(d+.24)
 phase=2*pi*hz(n)*u
 a=sum(sin(k*phase*(1+.000055*k*k))*np.exp(-(3.3+k*1.4)*u)*v for k,v in enumerate([0,1,.55,.28,.38,.21,.17,.125,.09,.06]) if k)
 put(t,a*env(u,d+.24,.003,.22),g,.22,.07)
for part,idx in enumerate(parts):
 if idx in (0,6):continue
 for tick,n in riff:
  pluck(16*part+tick*.125,n,.23,.047*(.64 if tick%4 else 1)*(.55 if idx in (2,5) else 1))
for i in range(32):
 pluck(i*.5,63 if i<16 else (61 if i<24 or i>=28 else 66),.3,.044)
for b in range(16,end+1,16):
 t=T(2.6)
 for j in [-1,1]:
  a=filt(rng.normal(size=len(t)),[1200,9900],'bandpass')
  put(b-2.6,a*(t/2.6)**3*env(t,2.6,.24,.125),.012,.3,j*.64)
  put(b,a*np.exp(-1.95*t)*env(t,2.6,.017,.23),.019,.38,j*.67)
for num,section in enumerate(parts):
 p=16*num
 high=section in (3,6,7)
 for j in range(4):
  q=p+j*4
  if high:
   root=([E,G,D,A] if section==6 else [E,E,D,G])[j]
   for k in [0,1.5,2]:
    inst('hn',q+k-.05,root+24,.83,.052,.24,wet=.48,attack=.08,rel=.38)
    inst('cl',q+k-.02,root+12,.73,.056,-.24,wet=.37,attack=.044,rel=.3)
   if section==6 or (section==7 and num==len(parts)-1):
    for k in range(8):
     r=D if section==7 and j==3 and k>=4 else root
     n=chords[r][[0,1,2,1,2,1,0,1][k]]+24
     inst("vs",q+.5*k-.015,n,.54,.038 if k%2==0 else .026,.26,1+k%2,.5)
    inst('vl',q-.06,chords[root][-1]+12,2.21,.03,-.3,wet=.52,attack=.36,rel=.56)
 if section==6:
  # Lift the final brass phrase above the strings
  for i,n in enumerate([51,54,58,63,61,58,54,58,56,53,56,61,60,56,51,56]):
   inst("hn",p+i-.06,n,1.18,.053,-.22,wet=.5,attack=.1,rel=.36)
mix+=.86*space(send)
mix+=.28*filt(mix,2300,'high')-.14*filt(mix,[430,1250],'bandpass')
# Pitch-preserving tempo aligned vocal stem
v=sf.read('grid.wav',dtype='float32')[0]
def sing(p,start,d,g):
 a=filt(v[N(start):N(start)+N(d)],[105,12500],'bandpass')
 a-=.32*filt(a,[2700,7900],'bandpass')
 level=nd.uniform_filter1d((a*a).mean(1),N(.19)).clip(0)**.5
 a*=((.012+level)**-.34)[:,None]
 a/=np.percentile(np.sqrt(nd.uniform_filter1d((a*a).mean(1),N(.12)).clip(0)),82)
 put(p,a*env(T(d),d,.062,.18)[:,None],g,bus=vox)
def verse(p,src):
 for k in range(3):
  sing(p+.63+4*k,src+.63+4*k,3.96,.104)
def shout(p,src=32,g=.106):
 if src==176 and p!=144:src=32
 sing(p-.84,src-.84,2.04,g*10**(-1/20))
shout(16)
if long:
 for p in [32,48,80,96]:verse(p,p+16)
 sing(63.1,79.1,14.3,.084)
 for k in range(4):shout(112+k*4,128+k*4,.091)
 sing(128,160,15.19,.085)
 for k in range(4):shout(144+k*4,176+k*4,.1)
 sing(175.1,191.1,16.07,.084)
else:
 verse(32,64)
 for k in [0,2]:shout(48+4*k,176+4*k)
 sing(64,160,5.3,.074)
 verse(80,48)
for k in [0,1,2]:shout(end-32+k*4,176+k*4)
if not long:shout(112)
shout(end)
echo=vox.copy()
tail=filt(vox,3200)
for j in range(1,4):echo[N(.375*j):]+=.23**j*tail[:-N(.375*j),::(-1 if j%2 else 1)]
vox=(echo+.34*space(echo))*10**(-3.25/20)
# Individual sync points, in seconds from the opening chord.
# No automatic drum loop. Preserve the natural timing within each fill.
tr=sf.read("drums.wav",dtype="float32")[0]
hits=np.zeros_like(mix)
tailbus=np.zeros_like(mix)
cues=[(16,"launch",.86),(26,"tap",.60)]
if long:
 cues += [(32,"single",.65),(48,"three",.83),(56,"tap",.72),(64,"flash",1),(65,"answer",.8),(72,"three",.88),(80,"single",.64),(96,"single",.79),(108,"tap",.68),(112,"rush",1),(120,"three",.9),(126,"tap",.65)]
else:
 cues += [(32,"single",.68),(40,"tap",.72),(48,"three",1),(50,"tap",.76),(56,"flash",.96),(57,"answer",.7)]
cues += [(end-48,"launch",.9),(end-40,"tap",.72),(end-32,"flash",1.05),(end-31,"answer",.86),(end-29,"tap",.84),(end-24,"rush",1.06),(end-18,"blast",.96),(end-12,"tap",.82),(end-8,"three",.95),(end,"final",1.1)]
# Secondary accents only, without new rolls or a repeating beat.
cues += [(8,'tap',.50),(end-56,'single',.58),(end-4,'tap',.70)]
if long:
 cues += [(40,'tap',.59),(88,'tap',.61)]
cues.sort()
def layer(p,a,g,wet=.24):
 i=N(p+.6)
 if a.ndim==1:a=a[:,None]
 hits[i:i+len(a)]+=g*a
 tailbus[i:i+len(a)]+=g*wet*a
def extract(p,src,d,g,wet=.24):
 a=filt(tr[N(src):N(src)+N(d)],[32,13700],'bandpass')
 peak=np.sqrt(nd.uniform_filter1d((a*a).mean(1),N(.09)).max())
 layer(p,a*env(T(d),d,.008,min(.33,d*.34))[:,None],g/peak,wet)
def shell(p,g,f):
 t=T(1.26)
 a=sin(2*pi*(f*t+1.52*(1-np.exp(-42*t))+.48*(1-np.exp(-140*t))))
 a*=np.exp(-t*5.4)*env(t,1.26,.0018,.15)
 layer(p,a,g,.19)
for p,kind,g in cues:
 fill=kind in ("three","rush")
 start=-1.02 if fill else (-.72 if kind=="launch" else -.06)
 i=N(p+.6+start-.35)
 t=T(1.68-start)+start-.35
 depth=.16 if kind in ("tap","answer") else .42
 dip=np.interp(t,[start-.35,start,-.036,.04,.24,1.32],[0,depth*.75,depth,depth,depth*.8,0])
 mix[i:i+len(t)]*=(1-dip[:,None])
 if fill:
  fast=kind=="rush"
  if fast:
   extract(p-1.025,93.225,1.12,.26*g,.22)
  else:
   for j in range(3):
    extract(p-1.025+j/3,73.225+j/3,.333,(.193+.027*j)*g,.28)
  for j in range(3):
   shell(p-1+j/3,g*(.161+.036*j),98-12*j)
 if kind=="tap":
  extract(p-.044,76.206,.86,.18*g,.34)
  shell(p,.18*g,74)
  continue
 if kind=="launch":extract(p-.97,69.28,1.87,.195*g)
 if kind=="blast":extract(p-.09,100.16,2.02,.19*g)
 src,d={"flash":(86.18,1.03),"answer":(87.19,.94),"final":(115.63,3.3),"single":(82.18,1.45)}.get(kind,(74.18,1.63))
 extract(p-.07,src,d,(.228 if kind=="final" else .275)*g,.36)
 shell(p,.24*g,58)
 t=T(2.85)
 sub=sin(2*pi*(38.89*t+2.5*(1-np.exp(-t*12))))*np.exp(-2.35*t)
 layer(p+.016,sub*env(t,2.85,.009,.32),.148*g,.03)
 for name,delay,amp in [("bdrum_ff_1",.021,.137),("EthnicLargeMallet_hit_f_1",.004,.128)]:
  a=sample(name)[:N(2.35)]
  layer(p+delay,a*env(np.arange(len(a))/S,len(a)/S,.003,.52)[:,None],amp*g,.54)
hits+=space(tailbus)
def master(a,label):
 # Ride the music before summing percussion to keep the accents intact.
 level=nd.uniform_filter1d((a*a).mean(1),N(3.2)).clip(0)**.5
 gain=np.clip((.122/(level+.0001))**.54,.68,1.52)
 a-=vox*(1-10**(-2/20))  # keep V5 backing gain while lowering lead and vocal effects by 2 dB
 a*=nd.uniform_filter1d(gain,N(1.6))[:,None]
 a=filt(a+hits*.81,27,'high',3)*1.39
 pk=nd.maximum_filter1d(np.max(abs(a),axis=1),N(.032))
 a*=nd.uniform_filter1d(np.minimum(1,1.18/(pk+.001)),N(.024))[:,None]
 a=.934*np.tanh(a*1.1)
 a[-N(2):]*=np.linspace(1,0,N(2))[:,None]
 sf.write('../output/Sail - Red Planet V6 '+label+'.wav',a,S,subtype='PCM_24')
master(mix+vox,'Extended Vocal' if long else 'Epic')


