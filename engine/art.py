import cairo, numpy as np, cv2, math, random
W,H=360,640
def hx(c): c=c.lstrip('#'); return tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
class S:
    """low-res surface with hard pixels"""
    def __init__(s,w=W,h=H):
        s.w,s.h=w,h; s.sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); s.c=cairo.Context(s.sf); s.c.set_antialias(cairo.ANTIALIAS_NONE)
        s.c.set_line_join(cairo.LINE_JOIN_ROUND); s.c.set_line_cap(cairo.LINE_CAP_ROUND)
    def arr(s): # BGRA
        s.sf.flush(); return np.ndarray((s.h,s.w,4),np.uint8,s.sf.get_data()).copy()
    def path(s,p,closed=True,smooth=True):
        c=s.c; n=len(p); c.new_path(); c.move_to(*p[0])
        if not smooth:
            for q in p[1:]: c.line_to(*q)
        else:
            for i in range(n if closed else n-1):
                g=(lambda k:p[k%n]) if closed else (lambda k:p[max(0,min(n-1,k))])
                a,b,d,e=g(i-1),g(i),g(i+1),g(i+2); t=6
                c.curve_to(b[0]+(d[0]-a[0])/t,b[1]+(d[1]-a[1])/t,d[0]-(e[0]-b[0])/t,d[1]-(e[1]-b[1])/t,d[0],d[1])
        if closed: c.close_path()
    def fill(s,p,col,smooth=True): s.path(p,True,smooth); s.c.set_source_rgb(*hx(col)); s.c.fill()
    def line(s,p,col,w,smooth=True): s.path(p,False,smooth); s.c.set_source_rgb(*hx(col)); s.c.set_line_width(w); s.c.stroke()
    def ell(s,x,y,rx,ry,col,rot=0):
        c=s.c; c.save(); c.translate(x,y); c.rotate(rot); c.scale(rx,ry); c.new_path(); c.arc(0,0,1,0,7); c.restore(); c.set_source_rgb(*hx(col)); c.fill()
    def rect(s,x,y,w,h,col): s.c.new_path(); s.c.rectangle(x,y,w,h); s.c.set_source_rgb(*hx(col)); s.c.fill()
    def rr(s,x,y,w,h,r,col):
        c=s.c; c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path(); c.set_source_rgb(*hx(col)); c.fill()
    def clip(s,p,smooth=True): s.path(p,True,smooth); s.c.save(); s.path(p,True,smooth); s.c.clip()
    def unclip(s): s.c.restore()

BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
def dith(h,w,stops):
    ys=np.linspace(0,1,h)[:,None]+ (np.tile(BAY,(h//4+1,w//4+1))[:h,:w]-.5)*0.055
    out=np.zeros((h,w,3),np.uint8)
    out[:]=[int(v*255) for v in hx(stops[0][1])[::-1]]
    for p,c in stops[1:]: out[ys>=p]=[int(v*255) for v in hx(c)[::-1]]
    return out

def finish(a,out_col=(26,12,18),rim_l=(70,160,255),rim_r=(190,90,50),ow=1):
    """rim light + dark outline. a = BGRA lowres layer"""
    m=(a[...,3]>127)
    def sh(m,dx,dy=0):
        r=np.zeros_like(m); h,w=m.shape
        r[max(0,dy):h+min(0,dy),max(0,dx):w+min(0,dx)]=m[max(0,-dy):h+min(0,-dy),max(0,-dx):w+min(0,-dx)]; return r
    f=a[...,:3].astype(np.float32)
    L=m&~sh(m,2+ow-1,1); Rr=m&~sh(m,-2-ow+1,0)
    f[L]=f[L]*.42+np.array(rim_l)*.58
    f[Rr&~L]=f[Rr&~L]*.55+np.array(rim_r)*.45
    o=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8) if ow==1 else cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*ow+1,2*ow+1)))>0
    r=np.zeros_like(a); r[o,:3]=out_col; r[o,3]=255; r[m,:3]=f[m].astype(np.uint8); return r
def over(b,l,x=0,y=0):
    h,w=l.shape[:2]; H0,W0=b.shape[:2]
    x0,y0,x1,y1=max(0,x),max(0,y),min(W0,x+w),min(H0,y+h)
    if x1<=x0 or y1<=y0: return b
    s=l[y0-y:y1-y,x0-x:x1-x]; m=s[...,3]>127; b[y0:y1,x0:x1][m]=s[m][:,:3]; return b

# ---------- characters: units, origin between the feet, y up negative, height ~300
SK={'a':('#dd9d78','#b8704f','#f2bd98','#8d4a38'),'s':('#e3a681','#bd7756','#f6c6a2','#93503c')}
def head(s,who,mouth=0,blink=0,brow=0,look=0,tilt=0,emo=''):
    """origin = chin-centre at (0,0)"""
    c=s.c; c.save(); c.rotate(tilt)
    b,d,l,dd=SK[who]
    hair='#231a20' if who=='a' else '#1e161c'; hh='#3d2c34'
    # neck drawn elsewhere. ears
    for sx in(-1,1):
        s.ell(sx*27,-33,5,8.5,d); s.ell(sx*26.5,-33,3,5.5,b)
    face=[(-25,-60),(-27,-40),(-25.5,-20),(-18,-5),(-7,2),(7,2),(18,-5),(25.5,-20),(27,-40),(25,-60),(12,-73),(-12,-73)]
    s.fill(face,b); s.clip(face)
    s.fill([(9,-80),(17,-50),(15,-25),(8,0),(8,10),(40,10),(40,-80)],d)      # shadow side
    s.fill([(-24,-52),(-14,-55),(-12,-40),(-16,-28),(-24,-30)],l)               # cheek light
    # beard
    bt=-25 if who=='a' else -23
    s.fill([(-32,-44),(-23.5,-44),(-22,-27),(-15,bt+2),(-9,bt+3),(0,bt+1),(9,bt+3),(15,bt+2),(22,-27),(23.5,-44),(32,-44),(32,12),(-32,12)],hair)
    s.fill([(-20,-18),(-14,-13),(-12,-3),(-16,-3),(-22,-12)],hh)
    s.unclip()
    if who=='a': s.fill([(-19,-7),(-10,3),(-6,8),(6,8),(10,3),(19,-7),(8,-2),(-8,-2)],hair)
    # mouth
    my=-15
    s.fill([(-10,my-3),(-5,my-5.5),(5,my-5.5),(10,my-3),(9,my+4),(0,my+6+mouth*4),(-9,my+4)],b if mouth<.1 else hair)
    if mouth<.12:
        if emo=='smile': s.line([(-8,my-2),(-3,my+1.5),(4,my+1.5),(9,my-3)],dd,2.2)
        elif emo=='sad': s.line([(-7,my+2),(0,my-1),(7,my+2)],dd,2.2)
        else: s.line([(-7,my),(0,my+.6),(7,my-.4)],dd,2.2)
        s.line([(-4,my+4.5),(4,my+4.5)],d,1.2)
    else:
        o=2.2+mouth*6.5; w=8.5-mouth*1.2
        s.ell(0,my+o*.45,w+1.8,o+1.8,'#a4584b'); s.ell(0,my+o*.45,w,o,'#3a1118')
        s.clip([(-w,my-9),(w,my-9),(w,my+16),(-w,my+16)],False)
        s.rect(-w*.72,my-o*.5,w*1.44,2.2+mouth*.8,'#fff4e6')
        if mouth>.45: s.ell(0,my+o*1.15,w*.6,o*.42,'#d0566a')
        s.unclip()
    # nose
    s.fill([(1,-46),(4,-34),(8,-27),(5,-23.5),(-4,-23.5),(-6,-26.5),(-2,-29),(-1,-40)],d if who=='a' else d)
    s.fill([(-2.5,-46),(1.5,-46),(3,-31),(3.5,-27),(-3.5,-27),(-2,-34)],l)
    s.line([(-4,-23.6),(-1,-22.8),(4,-23.6)],dd,1.3)
    # eyes
    for sx in(-1,1):
        ex=sx*12.3; ey=-41
        if blink:
            s.line([(ex-6,ey),(ex,ey+2),(ex+6,ey)],'#2a151a',2.2)
        else:
            big=1.25 if emo=='shock' else 1
            s.fill([(ex-7,ey+.5),(ex-3,ey-4.2*big),(ex+3,ey-4.2*big),(ex+7,ey),(ex+3,ey+3.8*big),(ex-3,ey+3.8*big)],'#fff8ef')
            ix=ex+look*2.6; s.ell(ix,ey-.2,3.3,3.9,'#5a3320'); s.ell(ix,ey-.2,1.9,2.4,'#160a0c'); s.rect(ix-2.2,ey-3,1.7,1.7,'#ffffff')
            s.line([(ex-7.2,ey),(ex-3,ey-4.4*big),(ex+3,ey-4.4*big),(ex+7.2,ey-.5)],'#2a151a',2)
        by=-50.5-brow*3.2-(2 if emo=='shock' else 0)
        inn=ex-sx*7; ou=ex+sx*8.5; an=-2.6 if emo in('sad','shock') else (2.2 if emo=='angry' else .6)
        s.line([(inn,by+an),(ex+sx*1,by-2),(ou,by+1.4)],hair,3.9)
    # hair / cap
    if who=='s':
        s.fill([(-28,-42),(-27.5,-60),(-22,-76),(-8,-83),(8,-83),(22,-76),(27.5,-60),(28,-42),(24.5,-47),(23.5,-59),(15,-64.5),(0,-63),(-15,-64.5),(-23.5,-59),(-24.5,-47)],hair)
        s.fill([(-21,-73),(-7,-80),(8,-80),(14,-76),(0,-76),(-12,-72),(-20,-66)],hh)
        for k in range(-4,5): s.line([(k*4.6,-80+abs(k)),(k*4.6+2.4,-72+abs(k)*.8)],'#4c3842' if k%2 else '#120c10',1.4)
        s.fill([(-28,-42),(-27.5,-56),(-24.6,-56),(-24.5,-43)],'#4a3338'); s.fill([(28,-42),(27.5,-56),(24.6,-56),(24.5,-43)],'#38262c')
    else:
        s.fill([(-28,-45),(-28.5,-55),(-24.5,-55),(-24.5,-46)],hair); s.fill([(28,-45),(28.5,-55),(24.5,-55),(24.5,-46)],hair)
        dome=[(-30,-55),(-30,-70),(-22,-84),(-8,-90),(8,-90),(22,-84),(30,-70),(30,-55),(0,-59)]
        s.fill(dome,'#59627a'); s.clip(dome)
        for j in range(-95,-50,7):
            for i in range(-34,36,7):
                o=3.5 if (j//7)%2 else 0
                s.fill([(i+o,j-2),(i+o+2,j),(i+o,j+2),(i+o-2,j)],'#3b4258',False)
        s.fill([(12,-95),(18,-75),(16,-50),(40,-50),(40,-95)],'#434b62')
        s.line([(-9,-92),(-13,-75),(-13,-58)],'#363d52',1.2); s.line([(9,-92),(13,-75),(13,-58)],'#303648',1.2)
        s.unclip()
        s.ell(0,-90,3.5,1.8,'#2c3246')
        s.fill([(-31,-57),(-20,-64),(0,-66.5),(20,-64),(31,-57),(27,-51.5),(12,-55),(0,-56),(-12,-55),(-27,-51.5)],'#262b3d')
        s.line([(-26,-58.5),(-10,-62.5),(10,-62.5),(26,-58.5)],'#4b546e',1.5)
    c.restore()

def limb(s,pts,w,col): s.line(pts,col,w,True)
def hand(s,x,y,who,r=8.5,rot=0):
    b,d,l,dd=SK[who]; s.c.save(); s.c.translate(x,y); s.c.rotate(rot)
    s.rr(-r*.85,-r,r*1.7,r*2,r*.6,b); 
    for k in(-.35,.1,.5): s.line([(k*r,r*.1),(k*r,r*.95)],d,1.2)
    s.line([(-r*.8,-r*.4),(-r*1.15,r*.3)],b,r*.5); s.c.restore()
def phone(s,x,y,rot=0,k=1,back=True,scr='#57c8ff'):
    s.c.save(); s.c.translate(x,y); s.c.rotate(rot); s.c.scale(k,k)
    s.rr(-10,-20,20,40,4,'#7d1220' if back else '#17131c')
    if back: s.rr(-9,-19,17,37,3.5,'#c8202f'); s.rr(-7,-17,7,9,2,'#5d0d19'); s.ell(-4.4,-14.4,1.6,1.6,'#1b1220'); s.ell(-4.4,-10.4,1.6,1.6,'#1b1220'); s.line([(6,-15),(6,12)],'#f0616a',1.6)
    else: s.rr(-8.5,-18,17,36,2.5,scr); s.rect(-6,-12,12,3,'#ffffff'); s.rect(-6,-6,9,3,'#d7f2ff')
    s.c.restore()

def ahmed(s,arm='phone',breath=0,**h):
    b,d,l,dd=SK['a']; c=s.c; by=-breath
    # legs
    P,PD,PL='#a5835f','#7d5f45','#c2a078'
    s.fill([(-29,-160),(-34,-90),(-31,-16),(-9,-14),(-5,-80),(0,-126)],P); s.fill([(29,-160),(35,-90),(33,-16),(11,-14),(6,-80),(0,-126)],P)
    s.fill([(-12,-140),(-14,-70),(-17,-15),(-8,-14),(-5,-80),(0,-126)],PD,True); s.fill([(24,-150),(27,-80),(24,-15),(34,-16),(35,-90),(29,-155)],PD)
    for x in(-26,17): s.line([(x,-130),(x-2,-80),(x+1,-30)],PL,2.4)
    for x,q in((-22,-1),(22,1)):
        s.rr(x-14+q*2,-15,28,11,5,'#17151f'); s.rr(x-16+q*3,-7,32,7,3,'#f2efe8'); s.line([(x-6,-13),(x+6,-10)],'#e8e6ea',1.5); s.rect(x-14+q*3,-3,28,2,'#b9b3b8')
    c.save(); c.translate(0,by)
    # left (viewer) arm hanging
    limb(s,[(-36,-222),(-45,-190),(-43,-158)],12.5,d); limb(s,[(-37,-222),(-46,-190),(-44,-158)],9.5,b); hand(s,-43,-149,'a',7.5)
    # torso
    T,TL,TD='#2b2937','#45435a','#1b1925'
    s.fill([(-13,-242),(-32,-236),(-41,-224),(-35,-200),(-31,-150),(31,-150),(34,-200),(40,-224),(32,-236),(13,-242)],T)
    s.fill([(12,-238),(20,-200),(17,-150),(31,-150),(34,-200),(40,-224),(32,-236)],TD)
    s.fill([(-30,-232),(-18,-236),(-20,-210),(-27,-196)],TL); s.line([(-24,-170),(-8,-164),(6,-168)],TL,1.5); s.line([(-20,-185),(-6,-180)],TL,1.3)
    s.fill([(-32,-237),(-45,-228),(-52,-200),(-36,-194),(-31,-215)],T); s.line([(-51,-201),(-37,-195)],TL,1.8)
    s.fill([(-11,-256),(11,-256),(13,-242),(0,-232),(-13,-242)],d); s.line([(-13.5,-243),(0,-232),(13.5,-243)],TL,2.2)
    c.save(); c.translate(0,-252); head(s,'a',**h); c.restore()
    if arm=='phone':
        limb(s,[(37,-222),(55,-196),(48,-226)],12,d); limb(s,[(37,-222),(54,-196),(47,-228)],9,b); phone(s,49,-247,.12,1,True); hand(s,48,-235,'a',8,math.pi)
        s.fill([(32,-237),(45,-228),(54,-203),(40,-192),(31,-215)],TD); s.line([(53,-203),(41,-193)],TL,1.6)
    elif arm=='shock':
        for q in(1,):
            limb(s,[(37,-222),(60,-205),(44,-252)],12,d); limb(s,[(37,-222),(59,-206),(43,-252)],9,b); hand(s,42,-258,'a',8.5,math.pi)
            s.fill([(32,-237),(45,-230),(57,-212),(46,-198),(31,-212)],TD)
    else:
        limb(s,[(36,-222),(45,-190),(43,-158)],12.5,d); limb(s,[(35,-222),(44,-190),(42,-158)],9,b); hand(s,42,-149,'a',7.5)
        s.fill([(32,-237),(45,-228),(52,-200),(36,-194),(31,-215)],TD); s.line([(51,-201),(37,-195)],TL,1.6)
    c.restore()

def askhab(s,arm='down',breath=0,**h):
    b,d,l,dd=SK['s']; c=s.c
    P,PD,PL='#27324c','#1a2236','#3e4d70'
    s.fill([(-28,-160),(-31,-90),(-25,-14),(-9,-14),(-4,-80),(0,-126)],P); s.fill([(28,-160),(32,-90),(27,-14),(11,-14),(5,-80),(0,-126)],P)
    s.fill([(-11,-140),(-12,-70),(-14,-14),(-8,-14),(-4,-80),(0,-126)],PD); s.fill([(22,-150),(24,-80),(20,-14),(27,-14),(32,-90),(28,-155)],PD)
    for x in(-23,14): s.line([(x,-135),(x-1,-80),(x+2,-28)],PL,1.8)
    for x,q in((-19,-1),(20,1)):
        s.rect(x-6,-16,12,5,SK['s'][1]); s.rr(x-13+q*4,-12,27,11,5,'#8c2f3b'); s.line([(x-8+q*4,-9),(x+6+q*4,-9)],'#c35a62',2); s.rect(x-12+q*4,-2,25,2,'#4c1820')
    c.save(); c.translate(0,-breath)
    J,JL,JD='#232130','#413e55','#15131e'
    s.fill([(-20,-243),(-24,-148),(24,-148),(20,-243)],'#f3efe9',False); s.fill([(4,-240),(8,-200),(5,-148),(24,-148),(20,-243)],'#c9c3cf'); 
    s.line([(-9,-200),(-3,-180),(-6,-160)],'#d6d0d8',1.6)
    s.fill([(-12,-258),(12,-258),(13,-243),(0,-233),(-13,-243)],d); s.line([(-13,-244),(0,-233.5),(13,-244)],'#ffffff',2.4)
    # jacket
    s.fill([(-13,-247),(-34,-240),(-46,-228),(-41,-195),(-38,-143),(-14,-143),(-13,-190),(-8,-224)],J)
    s.fill([(13,-247),(34,-240),(46,-228),(41,-195),(38,-143),(15,-143),(14,-190),(9,-224)],JD)
    s.fill([(-13,-249),(-20,-240),(-15,-219),(-7,-226)],JL); s.fill([(13,-249),(20,-240),(16,-219),(8,-226)],J)
    s.line([(-15,-215),(-16,-146)],JL,1.6); s.fill([(-35,-234),(-26,-238),(-27,-205),(-35,-190)],JL)
    for y in(-205,-185,-165): s.ell(17.5,y,1.7,1.7,'#8d879e')
    s.fill([(-36,-212),(-21,-212),(-21,-198),(-28,-195),(-36,-198)],'#2f2c3f',False); s.line([(-36,-212),(-21,-212)],JL,1.4)
    def sleeve(p,col,hl,w=17): limb(s,p,w,col); limb(s,[(x-3.5,y) for x,y in p],3,hl)
    if arm=='point':
        sleeve([(-41,-226),(-55,-196),(-33,-176)],J,JL); s.rr(-31,-184,7,12,2,'#c9ccd8'); hand(s,-18,-177,'s',8,-1.3); s.line([(-14,-180),(-2,-183)],b,4.4)
    elif arm=='up':
        sleeve([(-41,-226),(-62,-204),(-57,-240)],J,JL); hand(s,-57,-256,'s',8.5,math.pi); s.line([(-51.5,-262),(-50,-280)],b,5)
    else:
        sleeve([(-41,-226),(-50,-192),(-47,-160)],J,JL); hand(s,-47,-147,'s',8)
    sleeve([(41,-226),(51,-192),(47,-162)],JD,J); s.rr(40,-160,14,5,2,'#c9ccd8'); s.ell(47,-158,4,4,'#30405e'); hand(s,47,-146,'s',8)
    c.save(); c.translate(0,-254); head(s,'s',**h); c.restore(); c.restore()

def char(fn,x,y,k,**kw):
    s=S(); s.c.translate(x,y); s.c.scale(k,k); fn(s,**kw); return finish(s.arr(),ow=1 if k<1.3 else 2)

# ---------- background
SKY=[(0,'#1d2350'),(.1,'#2a2f66'),(.2,'#45397a'),(.31,'#73447f'),(.42,'#a94f7a'),(.53,'#d9606a'),(.64,'#f07d57'),(.75,'#f9a24f'),(.86,'#ffc660'),(.95,'#ffe08a')]
def backdrop(w=440,h=640,hor=400,k=1.0,seed=3):
    r=random.Random(seed); s=S(w,h); im=np.zeros((h,w,3),np.uint8)
    im[:hor]=dith(hor,w,SKY)
    # stars
    for _ in range(26): x,y=r.randrange(w),r.randrange(int(hor*.28)); im[y,x]=(230,210,220)
    def cloud(cx,cy,L,cols):
        for j,(col,dy) in enumerate(cols):
            for _ in range(7):
                a=r.uniform(-L,L); s.ell(cx+a,cy+dy+r.uniform(-2,2),L*r.uniform(.25,.5)*(1-abs(a)/L*.6),(4.5-j)*k*r.uniform(.8,1.3),col)
    cloud(90*k,hor*.42,70*k,[('#8a4a80',0),('#e0707a',2),('#ffa878',4)]); cloud(330*k,hor*.27,80*k,[('#54407c',0),('#9a5088',2),('#d8687c',4)])
    cloud(250*k,hor*.62,95*k,[('#c65a6c',0),('#ffb066',2),('#ffd98c',4)]); cloud(30*k,hor*.7,60*k,[('#e07358',0),('#ffc878',2)])
    over(im,s.arr())
    # far skyline
    s=S(w,h)
    def bld(x,bw,bh,col,win,p):
        s.rect(x,hor-bh,bw,bh,col)
        for yy in range(int(hor-bh+4*k),hor-3,int(max(4,5*k))):
            for xx in range(int(x+3*k),int(x+bw-3*k),int(max(4,5*k))):
                if r.random()<p: s.rect(xx,yy,max(1,round(1.6*k)),max(2,round(2.4*k)),r.choice(win))
    x=-10
    while x<w:
        bw=r.randint(20,38)*k; bld(x,bw,r.randint(26,62)*k,'#7c4570',['#ffc067','#ffdf95'],.13); x+=bw+r.randint(0,5)
    # stepped tower (generic)
    tx=w*.70
    for ww,hh in((86,52),(62,78),(40,112),(26,138),(14,156)):
        s.rect(tx-ww*k/2,hor-hh*k,ww*k,hh*k,'#5f3767'); s.rect(tx-ww*k/2,hor-hh*k,max(1,3*k),hh*k,'#a85a72')
        for yy in range(int(hor-hh*k+4*k),hor-4,int(6*k)):
            for xx in range(int(tx-ww*k/2+5*k),int(tx+ww*k/2-3*k),int(6*k)):
                if r.random()<.33: s.rect(xx,yy,max(1,round(1.7*k)),max(2,round(2.6*k)),r.choice(['#ffd27a','#ffb357','#ffe9b0']))
    s.fill([(tx-5*k,hor-155*k),(tx,hor-196*k),(tx+5*k,hor-155*k)],'#5f3767',False); s.rect(tx-1,hor-199*k,2,5*k,'#ff5a5a')
    x=-6
    while x<w:
        bw=r.randint(26,52)*k; bld(x,bw,r.randint(14,36)*k,'#43294f',['#ffb85c','#ffe09a','#7fd6e8'],.3); x+=bw+r.randint(0,10)*k
    for i in range(26): 
        q=r.uniform(0,w); s.ell(q,hor-4*k,r.uniform(7,14)*k,r.uniform(6,11)*k,'#2c2440')
    for lx in(.12,.47,.93):
        X=w*lx; s.rect(X,hor-128*k,max(1,2.2*k),128*k,'#2a1f38'); s.line([(X+1,hor-126*k),(X+8*k,hor-132*k),(X+18*k,hor-131*k)],'#2a1f38',max(1,2*k)); s.rr(X+13*k,hor-132*k,11*k,4*k,1,'#fff0b8')
    over(im,s.arr())
    # asphalt
    g=dith(h-hor,w,[(0,'#6b4a68'),(.05,'#574260'),(.16,'#483a59'),(.34,'#3c3350'),(.6,'#322b46'),(.85,'#2a243c')]); im[hor:]=g
    s=S(w,h); s.rect(0,hor-1,w,3,'#8d5c74')
    for i in range(70):
        y=hor+6+ (h-hor-8)*r.random()**1.3; L=r.uniform(3,16)*k; s.rect(r.uniform(0,w),y,L,1,r.choice(['#7a5470','#5a4a6c','#2a2238','#b0687a' if y<hor+60 else '#544668']))
    for a in(-.75,-.2,.45,1.1): # parking lines
        X=w*.5; s.fill([(X+a*w*.42,hor+26*k),(X+a*w*.42+5*k,hor+26*k),(X+a*w*1.0+14*k,h),(X+a*w*1.0,h)],'#8c7c96',False)
    over(im,s.arr()); return im

def car(k=1.0,lit=True):
    """front view, origin ground-centre"""
    s=S(360,220); c=s.c; c.translate(180,205); c.scale(k,k)
    B,BL,BD,HI='#1f1d2b','#3a3850','#121019','#8d8bb0'
    s.ell(0,0,142,8,'#1c1729')
    for q in(-1,1): s.rr(q*104-17,-44,34,46,6,'#0d0b13'); s.rr(q*104-12,-38,24,34,5,'#1c1a26')
    # cabin
    s.fill([(-72,-92),(-52,-132),(-34,-139),(34,-139),(52,-132),(72,-92)],BD); 
    gl=[(-62,-93),(-46,-128),(-31,-133),(31,-133),(46,-128),(62,-93)]; s.fill(gl,'#3b3560'); s.clip(gl)
    s.fill([(-62,-90),(-30,-140),(-4,-140),(-34,-90)],'#c9697a',False); s.fill([(-24,-90),(6,-140),(14,-140),(-14,-90)],'#f29a72',False); s.rect(-70,-99,140,8,'#241f3a'); s.unclip()
    for q in(-1,1): s.fill([(q*70,-100),(q*88,-108),(q*92,-98),(q*74,-92)],B); s.line([(q*74,-104),(q*88,-106)],HI,1.4)
    body=[(-128,-60),(-122,-82),(-96,-95),(-60,-99),(60,-99),(96,-95),(122,-82),(128,-60),(130,-28),(120,-13),(-120,-13),(-130,-28)]
    s.fill(body,B); s.clip(body)
    s.fill([(-100,-95),(-60,-99),(60,-99),(100,-95),(70,-80),(-70,-80)],BL); s.fill([(-56,-98),(-14,-98),(-22,-68),(-64,-72)],'#a85a72'); s.fill([(-46,-98),(-24,-98),(-32,-72),(-52,-74)],'#ffb27a')
    s.line([(-40,-98),(-52,-66)],BD,1.6); s.line([(40,-98),(52,-66)],BD,1.6); s.fill([(64,-96),(90,-92),(98,-80),(72,-78)],'#565078'); s.unclip()
    # grille (vertical bars, no badge)
    gr=[(-47,-62),(47,-62),(54,-38),(44,-24),(-44,-24),(-54,-38)]; s.fill(gr,'#08070c',False); s.clip(gr,False)
    for x in range(-52,56,7): s.rect(x,-64,2.4,44,'#b9b8cc'); s.rect(x+2,-64,1,44,'#5b5970')
    s.unclip(); s.line(gr+[gr[0]],'#d8d6e6',1.8,False)
    for q in(-1,1):
        L=[(q*66,-60),(q*88,-68),(q*116,-70),(q*113,-56),(q*92,-49),(q*70,-50)]; s.fill(L,'#0f0e18'); 
        s.line([(q*72,-57),(q*92,-63),(q*112,-66)],'#ffffff' if lit else HI,3); s.ell(q*84,-55,4,3.4,'#fff6cf'); s.ell(q*97,-58,4,3.4,'#fff6cf')
        s.fill([(q*64,-38),(q*116,-42),(q*110,-22),(q*70,-20)],'#0b0a11'); s.line([(q*70,-31),(q*110,-34)],BL,1.8)
    s.rect(-124,-16,248,4,'#0a090f'); s.line([(-118,-15),(118,-15)],HI,1.2); s.rr(-24,-34,48,11,2,'#e9e7ee'); s.rect(-19,-30,38,3,'#3a3850')
    return finish(s.arr())
