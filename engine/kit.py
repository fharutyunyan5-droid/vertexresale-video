import math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from people import *
def F(sz,w=800,n='Montserrat'):
    f=ImageFont.truetype(f'fonts/{n}.ttf',sz)
    if n!='PS2P': f.set_variation_by_axes([w])
    return f
def rgba(im): a=np.array(im); return a[...,[2,1,0,3]]
def blend(b,l,x,y,al=1.):
    x,y=int(x),int(y); h,w=l.shape[:2]; x0,y0,x1,y1=max(0,x),max(0,y),min(1080,x+w),min(1920,y+h)
    if x1<=x0 or y1<=y0: return
    s=l[y0-y:y1-y,x0-x:x1-x]; a=s[...,3:].astype(np.float32)*(al/255); d=b[y0:y1,x0:x1]; d[:]=(d*(1-a)+s[...,:3]*a).astype(np.uint8)
def billboard_low(b,dx):
    s=S(); c=s.c; c.translate(dx,0)
    for x in(90,262): s.rect(x,250,10,250,'#2a2036'); s.rect(x,250,3,250,'#54446a')
    s.rr(16,67,328,200,5,'#221a2c'); s.rr(18,69,324,196,4,'#4a3d5c'); s.rr(21,72,318,190,3,'#17121e'); s.rect(26,77,308,180,'#15121c')
    for x in range(40,330,56): s.rect(x,265,14,4,'#ffe9a8')
    over(b,finish(s.arr()))
PX,PY,PW,PH=222,372,636,1170
def phone_low(b):
    s=S(); s.fill([(300,640),(296,520),(300,440),(318,430),(332,470),(350,520),(380,640)],'#dd9d78'); s.fill([(322,640),(318,540),(322,470),(350,520),(380,640)],'#b8704f')
    over(b,finish(s.arr(),ow=2)); s=S()
    s.rr(62,112,236,418,22,'#7d1220'); s.rr(64,114,232,414,20,'#d3283a'); s.rr(69,119,222,404,16,'#120e17'); s.rect(64,170,2,60,'#ff7a80')
    over(b,finish(s.arr(),ow=2)); s=S()
    for i,y in enumerate((392,424,456,486)): s.rr(284-(2 if i in(1,2) else 0),y,30,27,11,'#dd9d78'); s.rr(286,y+3,13,9,4,'#f2bd98'); s.line([(290,y+26),(312,y+26)],'#b8704f',2)
    over(b,finish(s.arr(),ow=2))
Q='VertexResale'; WH=(255,255,255); MU=(170,160,176); BL=(44,158,226); RD=(226,24,54); CARD=(46,38,52); GR=(58,190,112)
def tap(d,x,y,u):
    if 0<=u<1: r=26+64*u; d.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,255,int(235*(1-u))),width=10)
def soldier(d,x,y,k,c,c2):
    """generic game hero silhouette"""
    d.ellipse((x-17*k,y-64*k,x+17*k,y-28*k),fill=c); d.pieslice((x-22*k,y-70*k,x+22*k,y-24*k),180,360,fill=c2)
    d.rounded_rectangle((x-27*k,y-26*k,x+27*k,y+32*k),int(9*k),fill=c); d.rectangle((x-27*k,y-4*k,x+27*k,y+6*k),fill=c2)
    d.rounded_rectangle((x-22*k,y+30*k,x-3*k,y+72*k),int(5*k),fill=c2); d.rounded_rectangle((x+3*k,y+30*k,x+22*k,y+72*k),int(5*k),fill=c2); d.line([(x-40*k,y+24*k),(x+42*k,y-14*k)],fill=(20,18,26),width=int(8*k))
PAL=[((86,120,220),(40,54,120)),((240,170,60),(150,64,40)),((90,190,150),(30,84,90))]
def thumb(d,x,y,w,h,i,play=True):
    a,b=PAL[i%3]
    for j in range(int(h)): q=j/h; d.line([(x,y+j),(x+w,y+j)],fill=tuple(int(b[k]*(1-q)+a[k]*q*.7+20*q) for k in range(3)))
    for g in range(5): X=x+w*(.1+.2*g); d.polygon([(X-30,y+h),(X,y+h*.25),(X+30,y+h)],fill=(255,255,255,16))
    soldier(d,x+w/2,y+h*.52,h/170,(245,226,200),b)
    if play: r=h*.17; d.ellipse((x+w-r*2.4,y+h-r*2.4,x+w-r*.4,y+h-r*.4),fill=(0,0,0,150)); cx,cy=x+w-r*1.4,y+h-r*1.4; d.polygon([(cx-r*.32,cy-r*.5),(cx+r*.55,cy),(cx-r*.32,cy+r*.5)],fill=WH)
def status(d): d.text((PW-120,44),'20:47',font=F(28,700),fill=WH,anchor='rm'); d.rounded_rectangle((PW-92,32,PW-42,56),7,outline=WH,width=3); d.rectangle((PW-86,38,PW-60,50),fill=WH); 
def new(): im=Image.new('RGB',(PW,PH),(16,20,30)); return im,ImageDraw.Draw(im,'RGBA')
def done(im): m=Image.new('L',(PW,PH),0); ImageDraw.Draw(m).rounded_rectangle((0,0,PW-1,PH-1),40,fill=255); im.putalpha(m); return rgba(im)
RG=np.random.default_rng(4); CF=[(RG.uniform(0,1080),RG.uniform(-1500,0),RG.uniform(500,1000),RG.uniform(0,6),[(72,150,255),(90,196,255),(110,214,120),(226,158,44),(200,110,240)][i%5]) for i in range(90)]
def confetti(b,t):
    for x,y,v,p,c in CF:
        Y=int(y+v*t*1.5); X=int(x+40*math.sin(t*4+p)); h=int(6+14*abs(math.sin(t*7+p)))
        if -30<Y<1920: cv2.rectangle(b,(X//3*3,Y//3*3),(X//3*3+18,Y//3*3+h),c,-1)
