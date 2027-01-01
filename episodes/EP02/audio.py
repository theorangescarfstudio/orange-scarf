import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;END=31;N=SR*END;rng=np.random.default_rng(3);dry=np.zeros(N);wet=np.zeros(N)
T0=.5;P=1.86;LAUGH=9.6;STORM=12.2;BREAK=13.5;TF=16.2;CATCH=16.84;PULL=20.3;B9=22.5;B10=23.75;WALK=23.95
def add(s,t,g=1,w=.3):
    i=int(t*SR);s=s[:max(0,N-i)];dry[i:i+len(s)]+=s*g;wet[i:i+len(s)]+=s*g*w
T=lambda d:np.arange(int(d*SR))/SR
lp=lambda x,f:sosfilt(butter(2,f,fs=SR,output='sos'),x)
def note(f,d=2.2):t=T(d);return sum(np.sin(2*np.pi*f*k*t+.1*k)/k**2*np.exp(-t*(1.6+k*.9)) for k in(1,2,3,4,5))*(1-np.exp(-t*400))
def pad(fs,d,a=1.2,c=900):
    t=T(d);x=sum(np.sin(2*np.pi*f*q*t+rng.random()*6)/(k)for f in fs for q0 in(.997,1.003)for k in(1,2,3)for q in(q0*k,));e=np.minimum(1,t/a)*np.minimum(1,(d-t)/a);return lp(x,c)*e/len(fs)
def thud(f=70,d=.7):t=T(d);return np.sin(2*np.pi*(f*t+f*.9*(1-np.exp(-t*18))/18))*np.exp(-t*7)+lp(rng.standard_normal(len(t)),500)*np.exp(-t*28)*1.6
def hit(d=.12,c=2500):t=T(d);return lp(rng.standard_normal(len(t)),c)*np.exp(-t*50)
def whoosh(d=.6):t=T(d);return lp(rng.standard_normal(len(t)),1400)*np.sin(np.pi*t/d)**2
m=lambda n:440*2**((n-69)/12)

def pluck(f,d=.5):t=T(d);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*20))*np.exp(-t*9)*(1-np.exp(-t*900))
def crack():t=T(.25);return sosfilt(butter(2,[700,3800],'band',fs=SR,output='sos'),rng.standard_normal(len(t)))*np.exp(-t*30)*2+np.sin(2*np.pi*230*t)*np.exp(-t*35)
def thunder(d=3):t=T(d);return lp(rng.standard_normal(len(t)),170)*5*np.exp(-t*1.5)*(1-np.exp(-t*30))+lp(rng.standard_normal(len(t)),1800)*np.exp(-t*12)*.9
# 1부: 경쾌한 경주 (D단조, 8분음표)
beat=.31;seq=[62,69,74,69,65,69,74,77, 60,67,72,67,64,67,72,76]
t=0;i=0
while t<LAUGH-.3:add(pluck(m(seq[i%16]+(12 if i%4==2 else 0))),t,.22,.35);t+=beat;i+=1
t=0;i=0
while t<STORM-.3:
    add(thud(52,.4),t,.42,.05)
    if i%2:add(hit(.07,6000),t+beat,.25,.1)
    t+=beat*2;i+=1
for k,(a,c) in enumerate([(0,[38,50,57]),(2.48,[36,48,55]),(4.96,[41,53,57]),(7.44,[43,55,58])]):add(pad([m(q) for q in c],2.7,.25,700),a,.2,.3)
# 판자는 가볍게, 돌은 묵직하게
x=0
for k in range(10):add(crack(),.35+k*.92,.13,.15)
for j in range(8):u=T0+P*(j+.55);add(thud(62,.9),u,.85,.3);add(hit(.18,900),u,.7,.3);add(note(m([50,53,57,60,62,65,69,72][j]),1.6),u,.22,.6)
for k in range(5):add(pluck(m([81,79,77,76,74][k]),.3),10.05+k*.13,.3,.4)
# 폭풍
d=TF-STORM+1.2;t=T(d);w=lp(rng.standard_normal(len(t)),700)*(.6+.4*np.sin(2*np.pi*.45*t));add(w*np.minimum(1,t/.8)*np.minimum(1,(d-t)/.9),STORM-.3,.75,.2)
for u,gg in((12.5,1),(13.4,.6),(15.1,.8),(16.22,.9)):add(thunder(),u,gg*.75,.3)
add(pad([m(26),m(38),m(39)],TF-STORM+.6,1,400),STORM,.4,.2)
t=STORM+.3;k=0
while t<TF:add(thud(44,.3),t,.5+.06*k,.1);add(note(m([50,51][k%2]),.6),t,.22,.3);t+=max(.2,.5-.03*k);k+=1
for i in range(13):add(crack(),BREAK+2.7*(i/12.2)**.8,.45,.3)
# 추락, 붙잡음, 정적
n=T(.6);add(np.sin(2*np.pi*(700*n-420*n*n))*np.minimum(1,n*12)*(1-n/.6),TF,.16,.5)
add(thud(48,1.6),CATCH,1.25,.6);add(hit(.3,2000),CATCH,.6,.5)
for k in range(3):add(thud(42,.35),17.6+k*.85,.4,.1);add(thud(40,.3),17.78+k*.85,.25,.1)
rn=T(3.4);add(lp(rng.standard_normal(len(rn)),2500)*np.minimum(1,rn)*np.minimum(1,(3.4-rn)),16.9,.045,0)
for u,n0 in((17.3,65),(17.85,69),(18.5,72),(19.2,70)):add(note(m(n0),2.6),u,.3,1)
add(pad([m(34),m(46),m(53),m(62)],3.6,1,800),17.2,.18,.6)
# 회복: 장조로
add(whoosh(.7),PULL,.3);add(thud(70,.5),PULL+.85,.5)
for u,c,dd in((20.9,[41,53,57,60],1.9),(22.5,[43,55,58,62],1.3),(WALK-.3,[46,53,58,62,65],1.9),(25.1,[48,55,60,64,67],1.6),(26.4,[41,53,57,60,65,69],4.5)):add(pad([m(q) for q in c],dd,.4,1900),u,.33,.6)
for u,n0 in((21.0,69),(21.5,72),(B9,74),(B10,77)):add(note(m(n0),2),u,.33,.9)
for u in(B9,B10):add(thud(62,.9),u,.85,.3);add(hit(.18,900),u,.7,.3)
for k in range(8):add(hit(.1,900),WALK+.1+k*.37,.3,.15);add(pluck(m([65,69,72,77,70,74,77,82][k])),WALK+k*.37,.24,.5)
add(thud(50,1.3),26.4,.8,.6)
for k in range(15):add(note(m([77,81,84,81,79,76,77,72][k%8]),1.8),26.4+k*.29,.17,.9)
ir=rng.standard_normal(int(2.2*SR))*np.exp(-T(2.2)*3);out=dry+fftconvolve(wet,lp(ir,4500))[:N]*.02
out=np.tanh(out/np.abs(out).max()*2.2);f=int(.35*SR);out[-f:]*=np.linspace(1,0,f);wavfile.write('a.wav',SR,(out*.85*32767).astype('int16'))
