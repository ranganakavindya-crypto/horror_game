import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
from kit import *
def build(hands=True):
    dk=wood('dark',(.018,.008,.004),(.065,.026,.011)); gold=brass((.45,.29,.1),.35,.8,'gold'); br=brass()
    paper=wallpaper(); X,Y0,Y1,H=2.9,-3.6,4.2,3.7
    fl=box((0,.3,-.05),(2*X+.4,Y1-Y0+.4,.1),checker(),0); box((0,.3,H+.05),(2*X+.4,Y1-Y0+.4,.1),plaster((.2,.18,.15)),0)
    wallrun((X,Y1),(-X,Y1),H,dk,paper,holes=[(X-.85,X+.85,0,2.5)]); wallrun((-X,Y1),(-X,Y0),H,dk,paper,holes=[(2.0,3.0,0,2.3)]); wallrun((-X,Y0),(X,Y0),H,dk,paper,holes=[(.55,1.65,.85,2.75),(4.15,5.25,.85,2.75)]); wallrun((X,Y0),(X,Y1),H,dk,paper)
    door((0,Y1,0),1.7,2.5,0,dk,br)
    # dark side passage on the left
    box((-X-1.6,Y1-2.5,1.15),(.1,1.4,2.4),plaster((.05,.045,.04)),0); 
    for s in(-1,1): box((-X-.8,Y1-2.5+s*.56,1.15),(1.7,.1,2.4),paper,0); box((-X+.0,Y1-2.5+s*.56,1.17),(.1,.12,2.36),dk,.02)
    box((-X-.8,Y1-2.5,2.4),(1.7,1.2,.1),paper,0); box((-X,Y1-2.5,2.37),(.12,1.3,.14),dk,.02)
    # entrance door behind, two windows
    door((0,Y0,0),1.3,2.35,math.pi,dk,br); cur=N('cur',.9,Sheen_Weight=.4); cur.set(Base_Color=cur.mix(cur.noise(cur.pos((1,1,.3)),4,7),(.09,.008,.01),(.02,.004,.004)))
    window((-1.8,Y0,.85),1.1,1.9,math.pi,dk,230,curtain=cur.m); window((1.8,Y0,.85),1.1,1.9,math.pi,dk,230,curtain=cur.m)
    rug((0,1.7),1.7,3.6)
    # grandfather clock, right wall
    e=(X-.27,1.6); W=wood('clockw',(.03,.012,.005),(.12,.05,.02),coat=.5,rough=.25)
    box((e[0],e[1],.19),(.36,.56,.38),W,.02); box((e[0]+.02,e[1],.42),(.32,.52,.08),W,.03); box((e[0]+.03,e[1],1.0),(.26,.42,1.15),W,.012)
    box((e[0]-.105,e[1],1.0),(.02,.24,.92),N('dkglass',.05,Base_Color=(.004,.004,.004),Coat_Weight=1.).m,.004)
    for sy in(-1,1): box((e[0]-.11,e[1]+sy*.14,1.0),(.03,.04,.98),W,.01)
    lathe((e[0]-.125,e[1],.78),[(.002,0),(.055,.002),(.06,.008),(.05,.014),(.002,.018)],br,32,(0,-math.pi/2,0)); box((e[0]-.12,e[1],1.1),(.004,.008,.6),br,0)
    box((e[0],e[1],1.61),(.34,.54,.07),W,.025); box((e[0]+.01,e[1],1.9),(.3,.5,.52),W,.012); box((e[0],e[1],2.2),(.36,.58,.08),W,.03); lathe((e[0],e[1],2.24),[(.05,0),(.03,.03),(.045,.07),(.02,.11),(.003,.17)],br)
    for sy in(-1,1): box((e[0]-.0,e[1]+sy*.17,2.3),(.3,.2,.1),W,.04,(sy*.35,0,0)); lathe((e[0]-.02,e[1]+sy*.25,2.24),[(.03,0),(.02,.03),(.032,.06),(.003,.12)],br)
    # dial
    D=np.full((700,700,3),(150,178,190),'u1'); c=350; 
    for i in range(60):
        a=math.radians(i*6); r0=300 if i%5 else 285; cv2.line(D,(int(c+r0*math.sin(a)),int(c-r0*math.cos(a))),(int(c+315*math.sin(a)),int(c-315*math.cos(a))),(20,16,14),3 if i%5 else 8,cv2.LINE_AA)
    for r in(320,278,120): cv2.circle(D,(c,c),r,(25,20,16),4,cv2.LINE_AA)
    for i,t in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']):
        a=math.radians(i*30); im=np.full((110,150,3),(150,178,190),'u1'); (tw,th),_=cv2.getTextSize(t,cv2.FONT_HERSHEY_TRIPLEX,1.7,5); cv2.putText(im,t,((150-tw)//2,55+th//2),cv2.FONT_HERSHEY_TRIPLEX,1.7,(20,16,14),5,cv2.LINE_AA)
        x,y=int(c+225*math.sin(a)),int(c-225*math.cos(a)); s=D[y-55:y+55,x-75:x+75]; np.minimum(s,im,out=s)
    def hand(a,L,w):
        a=math.radians(a); u=np.array([math.sin(a),-math.cos(a)]); n=np.array([u[1],-u[0]]); p=np.array([c-u*50,c+n*w,c+u*L,c-n*w]); cv2.fillPoly(D,[(p*8).astype('i4')],(12,10,10),cv2.LINE_AA,3); 
    if hands: hand(35,170,17); hand(60,270,11)
    cv2.circle(D,(c,c),18,(40,90,130),-1,cv2.LINE_AA); yy,xx=np.mgrid[:700,:700]; D[(yy-c)**2+(xx-c)**2>335**2]=(8,16,34); cv2.imwrite('/tmp/dial.png',D)
    tube([(e[0]-.152,e[1]+.21*math.cos(i*math.pi/12),1.9+.21*math.sin(i*math.pi/12)) for i in range(24)],.014,br,True)
    plane((e[0]-.1535,e[1],1.9),.42,.42,picture('/tmp/dial.png'),(math.pi/2,0,-math.pi/2))
    # console table left with guest book, candles, flowers; mirror above
    t=(-X+.27,.6); box((t[0],t[1],.86),(.46,1.5,.045),W,.014); box((t[0],t[1],.79),(.38,1.38,.09),W,.008)
    for sx in(-.16,.16):
        for sy in(-.65,.65): lathe((t[0]+sx,t[1]+sy,0),[(.018,0),(.028,.03),(.016,.07),(.02,.3),(.034,.5),(.02,.6),(.036,.68),(.036,.76)],W,20)
    pg=N('page',.8); pg.set(Base_Color=pg.mix(pg.noise(pg.pos(),25,6),(.5,.42,.28),(.3,.22,.12))); lea=N('lea',.5); lea.set(Base_Color=(.05,.012,.01)); lea.bump(lea.noise(lea.pos(),120,5),.3,.002)
    bk=(t[0]+.05,t[1]-.1,.885); box((bk[0],bk[1],.89),(.31,.46,.012),lea.m,.003)
    for s in(-1,1): box((bk[0],bk[1]+s*.107,.909),(.28,.205,.026),pg.m,.012,(s*.05,0,0))
    for i in range(9): box((bk[0]-.1+i*.022,bk[1]-.107,.9265-.0),(.0025,.15,.0008),lea.m,0,(-.05,0,0))
    cyl((bk[0]+.02,bk[1]+.05,.928),(bk[0]-.12,bk[1]+.17,.945),.003,br,10)
    for sy,h in((.48,.2),(-.58,.15)):
        lathe((t[0]+.02,t[1]+sy,.883),[(.055,0),(.058,.008),(.03,.018),(.012,.03),(.016,.06),(.011,.09),(.024,.12),(.03,.128),(.016,.13)],br); candle((t[0]+.02,t[1]+sy,1.01),h,.012,5)
    gltf('GlassVaseFlowers',(t[0]-.02,t[1]+.24,.883),.6,h=.42)
    mir=N('mir',.06,Metallic=1.,Base_Color=(.55,.57,.55)); q=mir.noise(mir.pos(),6,8,.7); mir.set(Base_Color=mir.mix(mir.ramp(q,[(.5,0.),(.7,1.)]),(.5,.52,.5),(.03,.025,.02)),Roughness=mir.ramp(q,[(.45,.03),(.65,.5)])); frame((-X+.03,t[1],1.95),.75,1.05,math.pi/2,mir.m,gold,.09,.06)
    # portraits & chairs
    pp=lambda k:picture(f'out/{k}.jpg'); frame((X-.03,-.4,2.0),.64,.8,-math.pi/2,pp('hale'),gold,.08); frame((X-.03,-1.75,2.0),.64,.8,-math.pi/2,pp('marsh'),gold,.08)
    for sx,k in((-1,'finch'),(1,'rourke')): frame((sx*1.85,Y1-.03,2.0),.6,.75,0,pp(k),gold,.075)
    vchair((1.75,Y1-.5,0),-.2,1.25); vchair((-1.8,Y1-.5,0),.3,1.25); gltf('Lantern',(2.45,-1.1,0),1.2,h=.55)
    # chandelier
    for i in range(12): tube([(0,1.7,H-i*.09),(0,1.7,H-(i+1)*.09)],.006,br)
    lathe((0,1.7,2.35),[(.003,0),(.04,.03),(.02,.08),(.06,.14),(.025,.2),(.035,.27),(.01,.32)],br)
    for i in range(8):
        a=i*math.pi/4; f=lambda r,z:(r*math.cos(a),1.7+r*math.sin(a),z); tube([f(.03,2.48),f(.2,2.3),f(.38,2.36),f(.42,2.5)],.008,br); lathe(f(.42,2.5),[(.03,0),(.034,.012),(.013,.014)],br,16)
        candle(f(.42,2.51),.1,.01,2.6,lit=i%3!=1)
    return dict(ghost=(-X-.45,Y1-2.5),yaw=0)
if __name__=='__main__':
    s=reset(); build(); pano(); shoot('hall',w=1024,mul=.5); preview('hall')
