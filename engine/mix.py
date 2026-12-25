import sys,numpy as np,soundfile as sf,subprocess
import eps as EPS
from render import T,SH,END,E
sr=44100; N=int(END*sr); vo=np.zeros(N+sr); mu=np.zeros(N+sr); fx=np.zeros(N+sr); rg=np.random.default_rng(1)
def add(b,x,t,g=1):
    i=max(0,int(t*sr)); n=max(0,min(len(x),len(b)-i)); b[i:i+n]+=x[:n]*g
for i,t in enumerate(T):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f"wav/{E}/{i:02d}.wav",'-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float); add(vo,a/np.sqrt((a[abs(a)>.02]**2).mean())*.17,t['t0'])
tt=lambda d:np.arange(int(d*sr))/sr
def kick(): x=tt(.28); return np.sin(2*np.pi*(46*x+18*(1-np.exp(-x*28))/2.2))*np.exp(-x*13)
def hat(): x=tt(.05); n=rg.normal(size=len(x)); return np.diff(n,prepend=0)*np.exp(-x*90)*.3
def snare(): x=tt(.18); return (rg.normal(size=len(x))*.45+np.sin(2*np.pi*190*x)*.5)*np.exp(-x*24)
def pluck(f,d=.5): x=tt(d); return (np.sign(np.sin(2*np.pi*f*x))*.25+np.sin(2*np.pi*f*x)*.7)*np.exp(-x*7)
def bass(f,d): x=tt(d); return np.tanh(1.6*np.sin(2*np.pi*f*x))*np.minimum(1,(d-x)*25)*np.minimum(1,x*200)
MOOD=EPS.MOOD.get(E,'fun'); bpm={'fun':104,'tense':90,'shop':112}[MOOD]; b=60/bpm; m=lambda n:440*2**((n-69)/12)
ch={'fun':[(48,(67,72,76)),(45,(69,72,76)),(41,(65,69,72)),(43,(67,71,74))],'tense':[(45,(69,72,76)),(44,(68,71,76)),(41,(65,69,72)),(40,(68,71,76))],'shop':[(41,(65,69,72)),(43,(67,71,74)),(40,(64,67,71)),(45,(69,72,76))]}[MOOD]; bar=0
while bar*4*b<END:
    t0=bar*4*b; r,c=ch[bar%4]
    for q in(0,1.5,2.5): add(mu,kick(),t0+q*b,.9)
    for q in(1,3): add(mu,snare(),t0+q*b,.4)
    for q in range(8): add(mu,hat(),t0+q*b/2+(.03 if q%2 else 0),.6 if q%2 else .9)
    for q,l in((0,1.3),(1.5,.8),(2.5,1.3)): add(mu,bass(m(r-12),l*b),t0+q*b,.42)
    for q,k in((0,0),(.5,1),(1.25,2),(2,1),(2.75,2),(3.5,0)): add(mu,pluck(m(c[k])),t0+q*b,.2)
    bar+=1
def whoosh(): x=tt(.22); n=np.convolve(rg.normal(size=len(x)),np.ones(12)/12,'same'); return n*np.sin(np.pi*x/.22)**2
def tone(f,d=.12,k=22): x=tt(d); return np.sin(2*np.pi*f*x)*np.exp(-x*k)
def buzz(): x=tt(.4); return np.sign(np.sin(2*np.pi*110*x))*.5*((x%.2)<.14)*np.exp(-x*2)
def boom(): x=tt(.6); return np.sin(2*np.pi*(38*x+10*(1-np.exp(-x*12))))*np.exp(-x*6)
for t in SH[1:]: add(fx,whoosh(),t-.09,.5)
def ding(t,fs=(784,1175),g=.12):
    for i,f in enumerate(fs): add(fx,tone(f,.45,8),t+i*.07,g)
msg=lambda t:(add(fx,tone(880,.12,26),t,.13),add(fx,tone(1175,.12,26),t+.04,.09))
add(fx,boom(),.02,.6); add(fx,buzz(),.05,.08)
for i,x in enumerate(T):
    o=x['o']; s=SH[i]; D=(SH[i+1] if i+1<len(T) else END)-s; u=o.get('ui')
    if u=='mama': [msg(s+q) for q in(.1,.75,1.35,1.95)]
    if u=='chat': [msg(s+.1+k*max(.4,(D-.7)/len(o['msgs']))) for k in range(len(o['msgs']))]
    if u=='scam': [msg(s+q) for q in(.05,.5,.95,1.6)]; add(fx,boom(),s+D-.72,.8); add(fx,buzz(),s+D-.7,.13)
    if u=='gate':
        w=D*.52
        for k in range(13): add(fx,rg.normal(size=700)*np.exp(-np.arange(700)/110),s+.1+(w-.45)*(k+1)/13,.07)
        add(fx,tone(1400,.05,70),s+w-.15,.25); ding(s+w,(659,988,1318),.1)
    if u=='pick': add(fx,tone(1400,.05,70),s+D*.42-.2,.25); [ding(s+D*.42+.15+k*(D*.58-.4)/3,(880+k*140,),.12) for k in range(3)]
    if x['sh']=='B': add(fx,boom(),x['ch'][1][0] if o['n']==1 else x['t0'],.5); add(fx,buzz(),x['ch'][1][0] if o['n']==1 else x['t0'],.07)
    if x['sh']=='C':
        for q,l in x['ch']:
            if any(k in l.lower() for k in('видео','почта','гарант','после')): ding(q,(784,1175),.11)
    if o.get('ov')=='stop': add(fx,boom(),x['ch'][-1][0],.8); add(fx,buzz(),x['ch'][-1][0],.14)
    if o.get('ov')=='neigh' or o.get('card'): msg(s+.25)
    if o.get('conf'): ding(s,(523,659,784,1046,1318),.12)
    if o.get('end'): ding(s+.05,(659,988,1318),.11)
e=np.convolve(np.abs(vo),np.ones(4410)/4410,'same'); mu*=.17*(1-.55*np.clip(e/.08,0,1)); fade=np.ones(N); fade[-int(.5*sr):]=np.linspace(1,0,int(.5*sr))
out=(vo[:N]+(mu[:N]+fx[:N]*.8))*fade; sf.write(f'mix_{E}.wav',np.tanh(out*1.1)/1.1,sr)
