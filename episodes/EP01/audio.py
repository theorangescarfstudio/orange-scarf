import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;END=31.5;N=int(SR*END);rng=np.random.default_rng(3);dry=np.zeros(N);wet=np.zeros(N)
drops=[.7,2.5,4.2,5.7,7.0,8.1];FALL=10.4;REV=12.9;TOSS=17.5;CL=23.6;CS=.46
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
add(pad([m(33),m(45),m(52)],FALL+.4,.6,500),0,.20);add(pad([m(29),m(41),m(48)],6,1.5,600),4.5,.12)
# 불안한 반복음: 점점 빨라짐
t=.0;i=0
while t<FALL-.2:
    add(note(m([57,60,64,60,58,60,65,60][i%8]),1.2),t,.16+.012*i**.8,.5);t+=.5-.022*t;i+=1
t=.2
while t<FALL: add(thud(48,.35),t,.28+.03*t,.1);add(thud(44,.3),t+.17,.18+.02*t,.1);t+=1.0-.05*t
# 발소리
lo=lambda t:sum(min(1,max(0,(t-d-.65)/.2)) for d in drops);x=0;k=0
for n in range(int(FALL*200)):
    x+=(215+(62-215)*lo(n/200)/6)/200
    if int(x/75)>k:k=int(x/75);add(hit(.1,900),n/200,.35,.15)
for j,d in enumerate(drops):add(whoosh(.55),d,.22);add(thud(78-4*j),d+.68,.55+.05*j)
add(thud(42,1.6),FALL+.42,1.25,.6);add(hit(.5,1500),FALL+.42,.5,.6)
# 깨달음
for n,g in((57,.35),(64,.28),(72,.3)):add(note(m(n),3.5),REV,g,1)
add(pad([m(41),m(53),m(57)],5,1.5,700),REV,.13,.6)
# 돌 = 계단, 음이 하나씩 올라감
ch=[[41,57,60,65],[43,59,62,67],[45,60,64,69],[41,57,60,65],[43,59,62,67],[36,60,64,67]]
for j,c in enumerate(([60,62,64,67,69,72])):
    u=TOSS+j*1.0;add(hit(.12,1200),u+.16,.3);add(thud(95,.4),u+.62,.4);add(note(m(c+12),2.2),u+.62,.34,.9);add(note(m(c+19),1.6),u+.62,.10,1)
    add(pad([m(q) for q in ch[j]],1.5,.35,1100),u+.2,.12,.6)
for j,c in enumerate([72,74,76,79,81,84,88]):add(note(m(c),2),CL+j*CS+.38,.3,.9);add(hit(.1,1800),CL+j*CS+.4,.3)
for u,c,d in((CL,[41,57,60,65],2),(CL+1.8,[43,59,62,67],2.1),(CL+3.2,[36,48,60,64,67,72],4.7)):add(pad([m(q) for q in c],d,.5,2000),u,.30,.6)
add(thud(52,1.2),CL+3.25,.7,.6)
for j in range(16):add(note(m([72,76,79,84,79,76,74,79][j%8]),1.8),CL+3.4+j*.26,.17,.9)
ir=rng.standard_normal(int(2.2*SR))*np.exp(-T(2.2)*3);out=dry+fftconvolve(wet,lp(ir,4500))[:N]*.02
out=np.tanh(out/np.abs(out).max()*1.9);f=int(.35*SR);out[-f:]*=np.linspace(1,0,f);wavfile.write('a.wav',SR,(out*.85*32767).astype('int16'))
