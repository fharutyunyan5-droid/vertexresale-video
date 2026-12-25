import sys,os,subprocess,re,soundfile as sf
from kit import *
from eps import EP
E=sys.argv[1]; L=EP[E]; FPS=30
# ------ timeline
t=.12; T=[]
for i,(w,_,c,gap,sh,o) in enumerate(L):
    a,sr=sf.read(f'wav/{E}/{i:02d}.wav'); d=len(a)/sr; hop=int(sr*.01)
    e=np.array([np.sqrt((a[k:k+hop]**2).mean()) for k in range(0,len(a)-hop,hop)]); act=np.cumsum(np.convolve(e,np.ones(5)/5,'same')>.012); act=act/act[-1]
    ch=c.split('|'); q=np.array([len(re.sub('[^а-яёА-ЯЁa-zA-Z]','',x))+1 for x in ch],float); q=np.cumsum(q)/q.sum()
    T.append(dict(w=w,t0=t,t1=t+d,a=a,sr=sr,sh=sh,o=o,ch=[(t+s,x) for s,x in zip([0]+[float(np.searchsorted(act,x)*.01) for x in q[:-1]],ch)])); t+=d+gap
END=t+1.5; N=int(END*FPS); SH=[0]+[x['t0']-.09 for x in T[1:]]
env=np.zeros(N+60)
for x in T:
    h=x['sr']//FPS; n=len(x['a'])//h; e=np.array([np.sqrt((x['a'][k*h:(k+1)*h]**2).mean()) for k in range(n)]); f0=int(x['t0']*FPS); env[f0:f0+n]=e/np.percentile(e,92)
def mouth(f,who):
    tt=f/FPS
    if not any(x['w']==who and x['t0']-.02<=tt<=x['t1']+.03 for x in T): return 0
    e=env[f]; return 0 if e<.17 else .3 if e<.42 else .62 if e<.78 else 1
blink=lambda f,o:0 if f<25 else 1 if (f+o)%97<3 or (f+o)%151 in(60,61,62) else 0
@lru_cache(300)
def spr(who,x,y,k,**kw): s=S(); s.c.translate(x,y); s.c.scale(k,k); (ahmed if who=='a' else askhab)(s,**kw); return finish(s.arr())
# ------ brand
AV=cv2.cvtColor(cv2.imread('ava.png'),cv2.COLOR_BGR2RGB)
@lru_cache(40)
def ava_c(r): # round avatar cropped to the word
    z=Image.fromarray(AV[72:550,72:550]).resize((2*r,2*r),Image.LANCZOS); m=Image.new('L',(8*r,8*r),0); ImageDraw.Draw(m).ellipse((0,0,8*r-1,8*r-1),fill=255); z.putalpha(m.resize((2*r,2*r),Image.LANCZOS)); return z
def ava(im,x,y,r): im.paste(ava_c(r),(int(x-r),int(y-r)),ava_c(r))
@lru_cache(8)
def banner(w,h,rad=30):
    ww=min(632,int(214*w/h)); hh=int(ww*h/w); x0=max(0,min(632-ww,311-ww//2)); z=Image.fromarray(AV[325-hh//2:325-hh//2+hh,x0:x0+ww]).resize((w,h),Image.LANCZOS); m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),rad*2,fill=255); z.putalpha(m.resize((w,h))); return z
@lru_cache(1)
def plate():
    im=Image.new('RGBA',(900,430),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,899,429),44,fill=(20,8,14)); d.rounded_rectangle((8,8,891,421),37,fill=RD); b=banner(864,292,30); im.paste(b,(18,18),b)
    d.text((450,366),'Telegram: @VertexResale',font=F(54,900),fill=WH,anchor='mm'); return rgba(im)
@lru_cache(200)
def bubble(txt,who):
    f=F(58); w=int(f.getlength(txt)); W0=w+76; im=Image.new('RGBA',(W0+20,150),(0,0,0,0)); d=ImageDraw.Draw(im); bgc,fg=(WH,(24,18,28)) if who=='A' else (RD,WH); m=W0//2+10; K=(20,8,14)
    d.rounded_rectangle((10,14,W0+10,118),24,fill=K); d.polygon([(m-20,110),(m+20,110),(m,142)],fill=K); d.rounded_rectangle((16,20,W0+4,112),19,fill=bgc); d.polygon([(m-12,109),(m+12,109),(m,132)],fill=bgc); d.text((W0//2+10,66),txt,font=f,fill=fg,anchor='mm'); return rgba(im)
def scale(l,s): return l if abs(s-1)<.01 else cv2.resize(l,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR)
def pop(x): x=max(0,min(1,x)); return 1+2.2*(x-1)**3+1.2*(x-1)**2
ez=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
def say(b,t,x,y):
    for l in T:
        if l['t0']<=t<l['t1']+.1:
            c=[q for q in l['ch'] if q[0]<=t][-1]; z=scale(bubble(c[1],l['w']),.7+.3*pop((t-c[0])/.13)); h,w=z.shape[:2]; blend(b,z,min(max(24,x-w/2),1056-w),y-h); return
# ------ backgrounds
def shopbg(k=1.,seed=2):
    w,h=440,640; r=random.Random(seed); s=S(w,h); s.rect(0,0,w,h,'#2a0f1c'); fl=int(h*.73)
    for j,y in enumerate(range(0,fl,int(11*k))):
        for x in range(-20,w,int(26*k)): s.rect(x+(j%2)*13*k+1,y+1,26*k-2,11*k-2,r.choice(['#35131f','#3a1523','#33111e','#401827']))
    s.rect(0,0,w,14*k,'#1a0912'); s.rect(0,14*k,w,2,'#ff3355')
    ys=[196*k,292*k,388*k] if k<1.3 else [120*k,216*k,300*k]
    for y in ys:
        if y>fl-10: continue
        n=int(w/(48*k))+1
        for i in range(n):
            x=i*48*k+8*k; a,b=r.choice([('#4a6fe0','#20306e'),('#f0a03c','#8a3a20'),('#4fc08e','#1c5a48'),('#b45ae0','#4c2070'),('#ff4d68','#7a1430')])
            s.rr(x-2*k,y-68*k,38*k,62*k,3*k,a); s.rr(x,y-66*k,34*k,58*k,2*k,b); cx=x+17*k
            s.ell(cx,y-46*k,6*k,6.5*k,'#f0d2b0'); s.rect(cx-7*k,y-54*k,14*k,6*k,a); s.rr(cx-9*k,y-39*k,18*k,18*k,3*k,'#f0d2b0'); s.rect(cx-9*k,y-32*k,18*k,4*k,a); s.line([(cx-13*k,y-22*k),(cx+13*k,y-34*k)],'#140a10',2.6*k); s.rect(cx-7*k,y-21*k,5*k,12*k,a); s.rect(cx+2*k,y-21*k,5*k,12*k,a)
        s.rect(0,y-5*k,w,6*k,'#6b3324'); s.rect(0,y-5*k,w,1.5*k,'#b8663c'); s.rect(0,y+1*k,w,2,'#160810')
    s.rect(0,fl-3,w,4,'#5a1c2c'); im=np.zeros((h,w,3),np.uint8); over(im,s.arr()); im[fl:]=dith(h-fl,w,[(0,'#4c1a28'),(.15,'#401522'),(.4,'#34111c'),(.7,'#280d17')])
    s=S(w,h)
    for i in range(-8,9): s.line([(w/2+i*30*k,fl),(w/2+i*85*k,h)],'#5a2130',1,False)
    for q in(.12,.34,.66): s.rect(0,fl+(h-fl)*q,w,1,'#5a2130')
    over(im,s.arr()); return im
@lru_cache(12)
def bg(kind,seed=3):
    if kind=='wide': b=backdrop(seed=seed); over(b,car(.86),40,272); return b
    if kind=='close': return backdrop(hor=470,k=1.7,seed=seed)
    if kind=='shop': return shopbg(1.)
    if kind=='shopc': b=shopbg(1.75,5); return (b*.72).astype(np.uint8)
    if kind=='shopm': return shopbg(1.35,9)
    return backdrop(hor=430,k=1.35,seed=seed)
# ------ phone screens (lt = local time, D = shot length)
def status(d): d.text((PW-120,44),'20:47',font=F(28,700),fill=WH,anchor='rm'); d.rounded_rectangle((PW-92,32,PW-42,56),7,outline=WH,width=3); d.rectangle((PW-86,38,PW-60,50),fill=WH)
def grad(d,y0,y1,a,b):
    for y in range(y0,y1): q=(y-y0)/(y1-y0); d.line([(0,y),(PW,y)],fill=tuple(int(a[i]*(1-q)+b[i]*q) for i in range(3)))
def bar(im,d,title,sub,av=True,col=(130,110,200)):
    d.rectangle((0,0,PW,176),fill=(48,18,30) if av else (34,40,56)); status(d); d.line([(48,104),(30,122),(48,140)],fill=WH,width=7,joint='curve')
    if av: ava(im,112,122,44)
    else: d.ellipse((68,78,156,166),fill=col); d.text((112,122),title[0],font=F(48,900),fill=WH,anchor='mm')
    d.text((174,104),title,font=F(36),fill=WH,anchor='lm'); d.text((174,144),sub,font=F(26,600),fill=MU,anchor='lm')
def chat(im,d,M,lt,y=212):
    for q,me,tx in M:
        if lt<q: break
        p=pop((lt-q)/.16); w=max(F(40,700).getlength(z) for z in tx)+60; h=36+54*len(tx); x=PW-28-w if me else 28; dy=(1-p)*40
        d.rounded_rectangle((x,y+dy,x+w,y+h+dy),28,fill=(170,26,50) if me else CARD)
        for j,z in enumerate(tx): d.text((x+30,y+45+dy+j*54),z,font=F(40,700),fill=WH,anchor='lm')
        y+=h+20
def ui_mama(lt,D):
    im,d=new(); bar(im,d,'Мама','в сети',False,(214,90,150)); chat(im,d,[(.1,0,['Сынок, я твою','игру продала']),(.75,1,['МАМА ЧТО']),(1.35,0,['Зато место','освободила']),(1.95,0,['Не благодари'])],lt); return done(im)
def ui_scam(lt,D):
    im,d=new(); bar(im,d,'Продавец 100%','был недавно',False,(120,120,130)); chat(im,d,[(.05,0,['Брат, быстрее!']),(.5,1,['А видео есть?']),(.95,0,['Зачем видео?','Доверься']),(1.6,0,['Почту потом','отдам, честно'])],lt)
    if lt>D-.75: p=pop((lt-D+.75)/.18); z=Image.new('RGBA',(560,190),(0,0,0,0)); e=ImageDraw.Draw(z); e.rounded_rectangle((5,5,554,184),26,outline=(255,40,60),width=16,fill=(40,6,12)); e.text((280,95),'ФЕЙК',font=F(130,900),fill=(255,40,60),anchor='mm'); z=z.resize((max(2,int(560*(1.6-.6*p))),max(2,int(190*(1.6-.6*p))))).rotate(12,expand=True); im.paste(z,(PW//2-z.width//2,860-z.height//2),z)
    return done(im)
def ui_gate(lt,D): # search -> channel with a shop link
    im,d=new(); sw=D*.52
    if lt<sw:
        q='@'+Q; n=int(np.clip((lt-.1)/(sw-.45),0,1)*len(q)); s=q[:n]; status(d); d.text((PW/2,112),'Telegram',font=F(42),fill=WH,anchor='mm'); d.rounded_rectangle((28,158,PW-28,250),26,fill=CARD,outline=RD,width=5); d.ellipse((54,186,84,216),outline=MU,width=6); d.line([(80,212),(92,225)],fill=MU,width=6); d.text((112,204),s,font=F(46),fill=WH,anchor='lm')
        if n>=4: d.rounded_rectangle((16,290,PW-16,462),26,fill=(74,24,40)); ava(im,104,376,68); d.text((192,352),Q,font=F(46),fill=WH,anchor='lm'); d.text((192,408),'@VertexResale',font=F(32,600),fill=(255,170,184),anchor='lm')
        ky=PH-400; d.rectangle((0,ky,PW,PH),fill=(34,28,40)); cur=s[-1:].upper()
        for r,row in enumerate(('QWERTYUIOP','ASDFGHJKL','ZXCVBNM')):
            w=PW/10.4; x0=(PW-len(row)*w)/2
            for i,k in enumerate(row): x=x0+i*w; y=ky+24+r*88; d.rounded_rectangle((x+4,y,x+w-4,y+74),10,fill=RD if k==cur else (74,64,84)); d.text((x+w/2,y+37),k.lower(),font=F(34,700),fill=WH,anchor='mm')
        d.rounded_rectangle((130,ky+290,PW-130,ky+360),12,fill=(74,64,84)); tap(d,320,376,(lt-sw+.2)/.3)
    else:
        u=lt-sw; grad(d,0,640,(110,12,34),(24,12,20)); status(d); r=int(150*max(.2,pop(u/.22))); ava(im,PW/2,260,r); d.text((PW/2,470),Q,font=F(66,900),fill=WH,anchor='mm'); d.text((PW/2,532),'@VertexResale',font=F(36,700),fill=(255,170,184),anchor='mm')
        k=6*math.sin(u*9); d.rounded_rectangle((40-k,600-k,PW-40+k,730+k),36,fill=RD); d.text((PW/2,665),'ОТКРЫТЬ МАГАЗИН',font=F(42,900),fill=WH,anchor='mm')
        for i in range(2): y=780+i*180; d.rounded_rectangle((40,y,PW-40,y+156),28,fill=CARD)
        for i,(a,b) in enumerate((('Видео до оплаты','у каждого аккаунта'),('Почта на тебя','перепривязка'))): y=780+i*180; d.ellipse((66,y+42,138,y+114),fill=GR); d.line([(84,y+79),(98,y+93),(121,y+63)],fill=WH,width=9,joint='curve'); d.text((166,y+58),a,font=F(39),fill=WH,anchor='lm'); d.text((166,y+106),b,font=F(30,600),fill=MU,anchor='lm')
        if D>1.2: tap(d,PW/2,665,(lt-D+.4)/.3)
    return done(im)
def ui_pick(lt,D): # feed -> video
    im,d=new(); op=D*.42
    if lt<op:
        sc=ez((lt-.1)/(op*.65))*470
        for i in range(4):
            y=200+i*470-sc
            if -470<y<PH: d.rounded_rectangle((24,y,PW-24,y+440),28,fill=CARD,outline=RD if i==1 and lt>op*.75 else None,width=10); thumb(d,44,y+20,PW-88,270,i); d.text((48,y+334),'Аккаунт PUBG Mobile',font=F(38),fill=WH,anchor='lm'); d.text((48,y+390),'Смотри видео',font=F(30,600),fill=MU,anchor='lm')
        tap(d,PW/2,360,(lt-op+.25)/.3); bar(im,d,Q,'магазин аккаунтов')
    else:
        u=lt-op; thumb(d,0,176,PW,560,1,False); x=PW*((lt*.45)%1.3); d.polygon([(x,176),(x+70,176),(x-40,736),(x-110,736)],fill=(255,255,255,34)); d.rectangle((0,716,PW,738),fill=(0,0,0,130)); d.rectangle((0,716,PW*min(1,u/(D-op)),738),fill=RD); bar(im,d,Q,'видео аккаунта')
        for i,l in enumerate(('Видео посмотрел','Аккаунт выбрал','Почта переходит')):
            y=800+i*104; on=u>.15+i*(D-op-.4)/3; d.rounded_rectangle((36,y-40,PW-36,y+48),22,fill=CARD); d.ellipse((58,y-24,114,y+32),fill=GR if on else (84,72,92)); d.text((140,y+4),l,font=F(40),fill=WH if on else MU,anchor='lm')
            if on: d.line([(72,y+5),(83,y+17),(101,y-9)],fill=WH,width=8,joint='curve')
    return done(im)
def ui_chat(lt,D,o):
    im,d=new(); bar(im,d,o['name'],o.get('sub','в сети'),False,tuple(o.get('col',(130,110,200)))); n=len(o['msgs']); chat(im,d,[(.1+i*max(.4,(D-.7)/n),m,t) for i,(m,t) in enumerate(o['msgs'])],lt); return done(im)
UI=dict(mama=ui_mama,scam=ui_scam,gate=ui_gate,pick=ui_pick)
# ------ billboards
BX,BY,BW,BH=78,231,924,540
def icon(d,cx,cy,k,ic,c):
    if ic=='clock': d.ellipse((cx-k,cy-k,cx+k,cy+k),outline=c,width=int(k*.2)); d.line([(cx,cy-k*.55),(cx,cy),(cx+k*.45,cy+k*.2)],fill=c,width=int(k*.2),joint='curve')
    if ic=='vid': d.rounded_rectangle((cx-k*1.2,cy-k*.85,cx+k*1.2,cy+k*.85),18,outline=c,width=int(k*.2)); d.polygon([(cx-k*.35,cy-k*.45),(cx+k*.5,cy),(cx-k*.35,cy+k*.45)],fill=c)
    if ic=='mail': d.rounded_rectangle((cx-k*1.2,cy-k*.85,cx+k*1.2,cy+k*.85),12,outline=c,width=int(k*.2)); d.line([(cx-k*1.05,cy-k*.65),(cx,cy+k*.2),(cx+k*1.05,cy-k*.65)],fill=c,width=int(k*.2),joint='curve')
    if ic=='shield': d.polygon([(cx,cy-k*1.1),(cx+k*.95,cy-k*.7),(cx+k*.8,cy+k*.4),(cx,cy+k*1.1),(cx-k*.8,cy+k*.4),(cx-k*.95,cy-k*.7)],fill=c); d.line([(cx-k*.4,cy),(cx-k*.08,cy+k*.34),(cx+k*.46,cy-k*.36)],fill=(26,16,24),width=int(k*.2),joint='curve')
    if ic=='help': d.rounded_rectangle((cx-k*1.1,cy-k*.9,cx+k*1.1,cy+k*.5),24,fill=c); d.polygon([(cx-k*.5,cy+k*.4),(cx+k*.1,cy+k*.4),(cx-k*.6,cy+k*1.05)],fill=c); [d.ellipse((cx+q*k*.55-9,cy-k*.2-9,cx+q*k*.55+9,cy-k*.2+9),fill=(26,16,24)) for q in(-1,0,1)]
DEF=('3 ПРИЗНАКА ФЕЙКА',(('ТОРОПИТ','clock'),('НЕТ ВИДЕО','vid'),('ПОЧТА ЕГО','mail')))
@lru_cache(8)
def signs(n,title,items):
    im=Image.new('RGBA',(BW,BH),(0,0,0,0)); d=ImageDraw.Draw(im); d.text((BW//2,72),title,font=F(min(62,int(62*860/F(62,900).getlength(title))),900),fill=WH,anchor='mm')
    for i,(l,ic) in enumerate(items):
        x=30+i*294; on=i<n; c=(255,60,84) if on else (92,80,100); d.rounded_rectangle((x,140,x+276,480),26,fill=(74,14,28) if on else (34,28,38),outline=c,width=8); d.text((x+42,196),str(i+1),font=F(62,900),fill=c,anchor='mm'); icon(d,x+138,300,56,ic,WH if on else (110,98,120)); d.text((x+138,434),l,font=F(min(35,int(35*250/F(35,900).getlength(l))),900),fill=WH if on else (110,98,120),anchor='mm')
    return rgba(im)
CK=[('Видео до оплаты','vid'),('Почта на тебя','mail'),('Гарант или возврат','shield'),('Помощь после покупки','help')]
@lru_cache(8)
def bigcard(n):
    im=Image.new('RGBA',(900,960),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,899,959),48,fill=(20,8,14)); d.rounded_rectangle((9,9,890,950),40,fill=(60,14,28)); b=banner(846,286,28); im.paste(b,(27,27),b)
    for i,(l,ic) in enumerate(CK):
        y=332+i*150; on=i<n; d.rounded_rectangle((36,y,864,y+134),28,fill=(226,24,54) if on else (44,18,28)); icon(d,122,y+69,34,ic,WH if on else (110,70,84)); d.text((206,y+70),l,font=F(46),fill=WH if on else (130,90,104),anchor='lm')
    return rgba(im)
@lru_cache(1)
def neigh():
    im=Image.new('RGBA',(700,300),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,699,299),38,fill=(20,8,14)); d.rounded_rectangle((8,8,691,291),32,fill=(40,54,110)); soldier(d,130,150,1.5,(250,222,170),(120,30,44)); d.text((250,96),'Сосед играет',font=F(56,900),fill=WH,anchor='lm'); d.text((250,166),'твоим аккаунтом',font=F(44,700),fill=(200,214,255),anchor='lm'); d.ellipse((250,212,278,240),fill=(90,230,130)); d.text((294,226),'в сети',font=F(38,700),fill=(150,240,176),anchor='lm'); return rgba(im)
@lru_cache(1)
def stop():
    im=Image.new('RGBA',(620,220),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,619,219),40,fill=(20,8,14)); d.rounded_rectangle((9,9,610,210),32,fill=(235,20,46)); d.text((310,108),'СТОП! ФЕЙК',font=F(84,900),fill=WH,anchor='mm'); return rgba(im)
@lru_cache(20)
def card(a,b,red):
    f=F(70,900); g=F(46,700); w=int(max(f.getlength(a),g.getlength(b) if b else 0))+110; h=250 if b else 180; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),38,fill=(20,8,14)); d.rounded_rectangle((8,8,w-9,h-9),32,fill=RD if red else (40,54,110)); d.text((w/2,90),a,font=f,fill=WH,anchor='mm')
    if b: d.text((w/2,176),b,font=g,fill=(255,224,230) if red else (200,214,255),anchor='mm')
    return rgba(im)
def frame(f):
    t=f/FPS; j=max(i for i,s in enumerate(SH) if s<=t+1e-6); x=T[j]; o=x['o']; n=x['sh']; t0=SH[j]; t1=SH[j+1] if j+1<len(T) else END; D=t1-t0; lt=t-t0; u=lt/D
    mA,mS,bA,bS=mouth(f,'A'),mouth(f,'S'),blink(f,0),blink(f,41); br=(f//22)%2; dx=round(-8*u) if j%2 else round(-8+8*u); sw=round(.022*math.sin(t*2.1)*50)/50; shop=o.get('shop')
    base=lambda k,s=3:bg(k,s)[:,40+dx*2:400+dx*2].copy(); up=lambda b:cv2.resize(b,(1080,1920),interpolation=cv2.INTER_NEAREST); bob=1 if max(mA,mS)>.5 else 0
    if n in 'AS':
        b=base('shopc') if shop else base('close',5 if n=='A' else 8); m=mA if n=='A' else mS
        kw=dict(arm=o['arm'],emo=o['emo'],look=o['look'],mouth=m,blink=bA if n=='A' else bS,brow=.4 if m>.5 else 0,breath=br,tilt=sw+(.03 if n=='A' else 0)); jump=abs(round(10*math.sin(lt*7))) if o.get('conf') else 0
        over(b,spr(n.lower(),165 if n=='A' else 190,1010,2.6,**kw),0,-bob*2-jump); im=up(b)
        if o.get('ov'):
            z={'neigh':neigh,'stop':stop}[o['ov']](); st=x['ch'][-1][0]-t0 if o['ov']=='stop' else .25
            if lt>st: z=scale(z,.5+.5*pop((lt-st)/.18)); blend(im,z,540-z.shape[1]/2,1400-z.shape[0]/2+6*math.sin(t*5))
        if o.get('card') and lt>.25: z=card(*o['card']); z=scale(z,.5+.5*pop((lt-.25)/.18)); z=scale(z,min(1,1000/z.shape[1])); blend(im,z,540-z.shape[1]/2,1400-z.shape[0]/2+6*math.sin(t*5))
        if o.get('conf'): confetti(im,lt+.9)
        say(im,t,540 if n=='A' else 560,404 if n=='A' else 424)
    elif n=='P':
        b=(base('shopm' if shop else 'mid',14)*.5).astype(np.uint8); phone_low(b); im=up(b); blend(im,(ui_chat(lt,D,o) if o['ui']=='chat' else UI[o['ui']](lt,D)),PX,PY); say(im,t,540,322)
    elif n=='B':
        b=base('mid',11); billboard_low(b,0); over(b,spr('a',172,945,1.85,arm='point',mouth=mA,blink=bA,look=.2,emo='',brow=.3 if mA>.5 else 0,breath=br,tilt=.03+sw),0,-bob); im=up(b); st=x['ch'][1][0] if len(x['ch'])>1 and o['n']==1 else x['t0']+.05; blend(im,signs(o['n'] if t>=st else o['n']-1,*o.get('board',DEF)),BX,BY); say(im,t,520,968)
    elif n=='C':
        b=(base('shopm' if shop else 'mid',17)*.6).astype(np.uint8); im=up(b); tx=[c[1] for c in x['ch']]; key=[('видео',1),('почта',2),('гарант',3),('после',4)] if o.get('all') else [('гарант',3),('после',4)]; k=0 if o.get('all') else 2
        for w,v in key:
            for s,l in x['ch']:
                if w in l.lower() and t>=s: k=max(k,v)
        z=scale(bigcard(k),.8+.2*pop(lt/.2)); blend(im,z,540-z.shape[1]/2,420+480-z.shape[0]/2); say(im,t,540,396)
    else:
        end=o.get('end'); b=base('shop' if shop else 'wide'); kA=dict(mouth=mA,blink=bA,breath=br,tilt=sw); kS=dict(mouth=mS,blink=bS,breath=1-br,tilt=-sw); la=0 if end and x['w']=='A' else .9; ls=0 if end and x['w']=='S' else -.9
        over(b,spr('a',78,612,1.08,arm=o['a'],emo='shock' if o['a']=='shock' else 'smile',look=la,**kA)); over(b,spr('s',284,612,1.1,arm=o['s'],emo='smile',look=ls,**kS)); im=up(b)
        if end: z=scale(plate(),.6+.4*pop(lt/.25)); blend(im,z,540-z.shape[1]/2,365-z.shape[0]/2)
        elif shop:
            z=rgba(banner(760,300,26)); cv2.rectangle(im,(148,168),(932,492),(20,8,20),-1); cv2.rectangle(im,(148,168),(932,492),(90,60,255) if (f//4)%23 else (60,30,140),9); blend(im,z,160,180)
        say(im,t,300 if x['w']=='A' else 800,770)
    k=1+.07*max(0,1-lt/.15)**2 if j else 1; sx=sy=0
    if o.get('ov')=='stop' and 0<=t-x['ch'][-1][0]<.3: q=t-x['ch'][-1][0]; a=16*(1-q/.3); sx,sy,k=a*math.sin(t*95),a*math.cos(t*80),1.03
    if k>1.001: im=cv2.warpAffine(im,np.float32([[k,0,540*(1-k)+sx],[0,k,960*(1-k)+sy]]),(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return im
if __name__=='__main__':
    m=sys.argv[2]
    if m=='still':
        ims=[cv2.resize(frame(int((SH[i]+((SH[i+1] if i+1<len(T) else END)-SH[i])*.72)*FPS)),(400,711),interpolation=cv2.INTER_AREA) for i in range(len(T))]
        while len(ims)%6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(f'st_{E}.png',np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)])); print(E,END)
    elif m=='n': print(N)
    else:
        a,b,o=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -threads 1 {o}.tmp.mp4',shell=True,stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(cv2.cvtColor(frame(f),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(o+'.tmp.mp4',o+'.mp4')
