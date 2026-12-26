import os
from kit import *; from hall import build as hall
import actors as A
R=random.Random(7)
def tint(ms,hue,val=1,sat=1,match=''):
    for m in {s.material for o in ms for s in o.material_slots if s.material and match in s.material.name}:
        t=m.node_tree; b=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED']
        if not b: continue
        i=b[0].inputs['Base Color']; h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=hue; h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=sat
        if i.is_linked: t.links.new(i.links[0].from_socket,h.inputs['Color'])
        else: h.inputs['Color'].default_value=i.default_value
        t.links.new(h.outputs[0],i)
def books(x0,x1,y,z,d,axis,m,face,hmax):
    "row of books along axis from x0..x1 on shelf z"
    p=x0
    while p<x1-.02:
        if R.random()<.06: p+=R.uniform(.03,.12); continue
        w=R.uniform(.018,.055); h=R.uniform(.62,.93)*hmax; dd=d*R.uniform(.7,.92); tilt=R.uniform(-.02,.02) if R.random()<.85 else .16
        c=(y-face*(d-dd)/2,p+w/2,z+h/2) if axis=='y' else (p+w/2,y-face*(d-dd)/2,z+h/2); s=(dd,w*.93,h) if axis=='y' else (w*.93,dd,h)
        box(c,s,R.choice(m),.004,(tilt if axis=='y' else 0,tilt if axis=='x' else 0,0)); p+=w
def bookmats():
    o=[]
    for c in((.06,.012,.01),(.012,.03,.02),(.015,.018,.045),(.07,.04,.018),(.03,.018,.012),(.09,.065,.035),(.02,.02,.02),(.05,.02,.03)):
        s=N('bk',.55); n=s.noise(s.pos(),30,5); st=s.ramp(s.n('TexWave',{'bands_direction':'Z'},Vector=s.pos(),Scale=5.),[(.93,0.),(.97,1.)]); s.set(Base_Color=s.mix(s.math('MULTIPLY',st,.5),s.mix(n,c,tuple(a*.35 for a in c)),(.30,.19,.06))); s.bump(n,.2,.002); o.append(s.m)
    return o
def candlestick(c,h,m,ch=.16,p=4):
    lathe(c,[(.05,0),(.052,.008),(.02,.02),(.012,.05),(.017,h*.4),(.01,h*.6),(.018,h*.85),(.026,h-.012),(.026,h),(.012,h)],m,28); candle((c[0],c[1],c[2]+h-.004),ch,.0115,p)
def scatter_paper(area_,n,z,s=.21):
    pg=N('paper2',.85); pg.set(Base_Color=pg.mix(pg.noise(pg.pos(),16,6),(.45,.38,.26),(.2,.15,.09)))
    ink=pg.n('TexWave',{'bands_direction':'Y'},Vector=pg.t.nodes.new('ShaderNodeTexCoord').outputs['UV'],Scale=7.,Distortion=1.,Detail=3.,Detail_Scale=9.)
    for i in range(n): x0,x1,y0,y1=area_; plane((R.uniform(x0,x1),R.uniform(y0,y1),z+i*.0012),s*.72,s,pg.m,(R.uniform(-.01,.01),0,R.uniform(0,6.3)))
def study():
    dk=wood('dark',(.02,.009,.004),(.08,.032,.012)); W=wood('desk',(.035,.013,.005),(.14,.055,.02),axis=0,coat=.5,rough=.22); gold=brass((.45,.29,.1),.35,.8,'gold'); br=brass(); ir=iron()
    paper=wallpaper((.055,.012,.012),(.12,.045,.025)); X,Y0,Y1,H=2.75,-2.9,3.6,3.3
    box((0,(Y0+Y1)/2,-.05),(2*X+.4,Y1-Y0+.4,.1),floorboards(),0); box((0,(Y0+Y1)/2,H+.05),(2*X+.4,Y1-Y0+.4,.1),plaster((.17,.15,.12)),0)
    wallrun((X,Y1),(-X,Y1),H,dk,paper,holes=[(X-.8,X+.8,.8,2.75)]); wallrun((-X,Y1),(-X,Y0),H,dk,paper); wallrun((-X,Y0),(X,Y0),H,dk,paper,holes=[(X-.5,X+.5,0,2.3)]); wallrun((X,Y0),(X,Y1),H,dk,paper)
    cur=N('cur',.9,Sheen_Weight=.4); cur.set(Base_Color=cur.mix(cur.noise(cur.pos((1,1,.3)),4,7),(.02,.035,.022),(.006,.01,.007)))
    window((0,Y1,.8),1.6,1.95,0,dk,330,cols=4,curtain=cur.m); door((0,Y0,0),1.0,2.3,math.pi,dk,br,False)
    rug((0,.9),2.6,3.4)
    B=bookmats(); D=.34
    def case(p0,p1,wall,axis,face,gap=None,top=2.75):
        n=max(1,round((p1-p0)/.82)); q=wall-face*D/2
        P=lambda a,z,sa,sz,dd=D,off=0: box((q-face*off,a,z) if axis=='y' else (a,q-face*off,z),(dd,sa,sz) if axis=='y' else (sa,dd,sz),dk,.006)
        for i in range(n+1): P(p0+(p1-p0)*i/n,top/2,.045,top)
        zs=[.1,.55,.93,1.3,1.68,2.05,2.4,top]
        for z in zs: P((p0+p1)/2,z,p1-p0,.03)
        P((p0+p1)/2,.05,p1-p0+.05,.1,D+.03); P((p0+p1)/2,top+.06,p1-p0+.12,.09,D+.08)
        for i in range(n):
            a=p0+(p1-p0)*i/n+.03; b=p0+(p1-p0)*(i+1)/n-.03
            for j in range(len(zs)-1):
                if gap and i==gap[0] and j in gap[1]: continue
                books(a,b,q,zs[j]+.016,D*.9,axis,B,-face,zs[j+1]-zs[j]-.03)
        return n
    # right wall: bookcases with the safe set in the middle
    case(-1.6,3.2,X,'y',1,gap=(3,(3,))); sy=-1.6+4.8*3.5/6; sz=1.49
    st=N('steel',.42,Metallic=.7,Base_Color=(.035,.045,.04)); nn=st.noise(st.pos(),12,7,.7); st.set(Roughness=st.ramp(nn,[(.35,.28),(.7,.7)]))
    box((X-.18,sy,sz),(.32,.7,.33),st.m,.012); box((X-.345,sy,sz),(.02,.6,.27),st.m,.012); lathe((X-.355,sy+.1,sz),[(.075,0),(.075,.012),(.055,.016),(.052,.034),(.02,.036),(.002,.036)],br,48,(0,-math.pi/2,0),.1,24)
    for i in range(3): a=i*2.094; cyl((X-.38,sy-.13,sz),(X-.38,sy-.13+.075*math.cos(a),sz+.075*math.sin(a)),.007,br,12)
    lathe((X-.355,sy-.13,sz),[(.02,0),(.016,.03),(.003,.036)],br,24,(0,-math.pi/2,0))
    case(-2.6,-.75,Y0,'x',-1); case(.75,2.3,Y0,'x',-1)
    # desk
    d=(0,2.0); box((0,d[1],.76),(1.75,.85,.045),W,.012); le=N('lt',.5,Base_Color=(.012,.035,.02)); le.bump(le.noise(le.pos(),90,5),.3,.002); box((0,d[1],.784),(1.45,.6,.004),le.m,.001)
    for sx in(-1,1):
        box((sx*.62,d[1],.38),(.44,.76,.72),W,.01)
        for i in range(3): box((sx*.62,d[1]-.39,.17+i*.21),(.37,.02,.18),W,.012); lathe((sx*.62,d[1]-.4,.17+i*.21),[(.012,0),(.006,.012),(.014,.024),(.003,.03)],br,20,(math.pi/2,0,0))
    box((0,d[1]+.3,.45),(.85,.02,.6),W,.004)
    gltf('StainedGlassLamp',(-.62,d[1]+.12,.783),0,h=.52); point((-.62,d[1]+.12,1.13),16,(1,.55,.24),.05,'warm')
    gltf('ScatteringSkull',(.56,d[1]+.05,.783),.35,h=.21); gltf('AntiqueCamera',(1.75,3.05,0),-2.6+math.pi,h=1.5)
    scatter_paper((-.35,.35,d[1]-.2,d[1]+.18),9,.788); lea=N('lea',.5,Base_Color=(.05,.012,.01)); box((.05,d[1]-.12,.81),(.24,.32,.03),lea.m,.006,(0,0,.3)); candlestick((.3,d[1]+.25,.783),.12,br,.13,5)
    vchair((.15,d[1]+.8,0),.25,1.2,(.02,.035,.022))
    # left wall: leather sofa, painting, chess table
    e,ms=gltf('SheenWoodLeatherSofa',(-X+.55,.6,0),math.pi/2,h=.85)
    frame((-X+.03,.6,1.95),.85,1.06,math.pi/2,picture('out/finch.jpg'),gold,.09,.05)
    lathe((-1.15,-.9,0),[(.2,0),(.2,.02),(.05,.05),(.03,.3),(.05,.5),(.03,.55),(.3,.57),(.31,.6),(.3,.61)],W,40); gltf('ABeautifulGame',(-1.15,-.9,.61),.4,scale=.62)
    candlestick((-X+.35,-1.6,.0),1.15,br,.2,12); scatter_paper((-1.6,1.2,-.6,1.2),12,.016)
    return dict(g1=(-1.75,3.0),g2=(-1.0,1.35))
def dining():
    dk=wood('dark',(.016,.008,.004),(.06,.026,.012)); W=wood('table',(.03,.011,.004),(.11,.045,.016),axis=1,coat=.6,rough=.18); gold=brass((.45,.29,.1),.35,.8,'gold'); br=brass(); sil=brass((.6,.58,.52),.2,.5,'silver')
    paper=wallpaper((.018,.028,.05),(.05,.06,.075)); X,Y0,Y1,H=2.8,-2.2,6.0,3.6
    box((0,(Y0+Y1)/2,-.05),(2*X+.4,Y1-Y0+.4,.1),floorboards(),0); box((0,(Y0+Y1)/2,H+.05),(2*X+.4,Y1-Y0+.4,.1),plaster((.17,.15,.12)),0)
    wallrun((X,Y1),(-X,Y1),H,dk,paper,holes=[(.7,1.7,.8,2.9),(3.9,4.9,.8,2.9)]); wallrun((-X,Y1),(-X,Y0),H,dk,paper,holes=[(3.05,4.35,0,1.15)]); wallrun((-X,Y0),(X,Y0),H,dk,paper,holes=[(X-.55,X+.55,0,2.35)]); wallrun((X,Y0),(X,Y1),H,dk,paper)
    cur=N('cur',.9,Sheen_Weight=.4); cur.set(Base_Color=cur.mix(cur.noise(cur.pos((1,1,.3)),4,7),(.07,.006,.012),(.018,.003,.004)))
    for x in(-1.6,1.6): window((x,Y1,.8),1.0,2.1,0,dk,260,curtain=cur.m)
    door((0,Y0,0),1.1,2.35,math.pi,dk,br,False); rug((0,2.9),2.9,5.2)
    # fireplace (left)
    fy=2.3; mb=checker((.3,.28,.25),(.3,.28,.25),9); so=N('soot',.95,Base_Color=(.008,.007,.006)).m
    for s_ in(-1,1): box((-X+.09,fy+s_*.78,.62),(.26,.24,1.24),mb,.02); lathe((-X+.24,fy+s_*.78,.0),[(.07,0),(.07,.08),(.05,.1),(.045,1.0),(.06,1.05),(.07,1.12)],mb,30,flute=.12,nf=12)
    box((-X+.1,fy,1.2),(.28,1.8,.2),mb,.02); box((-X+.14,fy,1.33),(.42,2.05,.07),mb,.02); box((-X+.2,fy,.03),(.75,1.9,.06),mb,.015)
    box((-X-.5,fy,.6),(.06,1.4,1.3),so,0); [box((-X-.25,fy+s_*.67,.6),(.55,.06,1.3),so,0) for s_ in(-1,1)]; box((-X-.25,fy,1.17),(.55,1.3,.05),so,0)
    em=N('ember'); em.t.nodes.remove(em.b); ee=em.t.nodes.new('ShaderNodeEmission'); em.t.links.new(em.ramp(em.noise(em.pos(),14,6,.7),[(.42,(.01,.002,.001)),(.6,(1,.16,.02)),(.78,(1,.55,.15))]),ee.inputs[0]); ee.inputs[1].default_value=7; em.t.links.new(ee.outputs[0],em.out.inputs[0])
    lg=wood('log',(.008,.006,.005),(.03,.02,.014),axis=1)
    for i in range(6): cyl((-X-.35+.08*(i%3),fy-.38+.03*i,.12+.08*(i//3)),(-X-.2-.03*(i%3),fy+.36-.05*i,.13+.09*(i//3)),.045,lg)
    for i in range(46): bx=(-X-.24+R.gauss(0,.09),fy+R.gauss(0,.2),.07+R.random()*.05); o=lathe(bx,[(.001,-.02),(.022,-.008),(.02,.01),(.001,.02)],em.m,7,(R.random()*3,R.random()*3,0))
    point((-X-.12,fy,.33),42,(1,.33,.08),.12,'warm')
    for y in(1.6,3.0): candlestick((-X+.12,y,1.365),.22,sil,.16,5)
    gltf('AnisotropyBarnLamp',(-X+.16,2.75,1.365),1.3,h=.3)
    frame((-X+.03,fy,2.15),.95,.95,math.pi/2,picture('out/widow.jpg') if os.path.exists('out/widow.jpg') else so,gold,.1,.05)
    # five guests on the right wall, and an empty frame
    for i,k in enumerate(['hale','finch','rourke','marsh','pike']): frame((X-.03,-.3+i*.98,1.98),.6,.75,-math.pi/2,picture(f'out/{k}.jpg'),gold,.075)
    frame((X-.03,-.3+5*.98,1.98),.6,.75,-math.pi/2,N('void',.4,Base_Color=(.006,.005,.005)).m,gold,.075)
    # table
    ty0,ty1=1.15,4.75; box((0,(ty0+ty1)/2,.735),(1.15,ty1-ty0,.05),W,.016); box((0,(ty0+ty1)/2,.67),(.98,ty1-ty0-.2,.08),W,.01)
    for x in(-.42,.42):
        for y in(ty0+.2,(ty0+ty1)/2,ty1-.2): lathe((x,y,0),[(.03,0),(.045,.05),(.03,.1),(.06,.3),(.035,.42),(.065,.52),(.05,.64)],W,24)
    lin=N('runner',.9); q=lin.noise(lin.pos(),3,8,.7); lin.set(Base_Color=lin.mix(lin.ramp(q,[(.4,0.),(.72,1.)]),(.33,.29,.23),(.07,.045,.03))); lin.bump(lin.noise(lin.pos(),260,2),.3,.0015); box((0,(ty0+ty1)/2,.7625),(.42,ty1-ty0+.02,.004),lin.m,.001)
    ch=None; por=N('china',.12,Base_Color=(.5,.47,.42),Coat_Weight=.6).m; gl=N('wineglass',.0,Base_Color=(1,1,1),Transmission_Weight=1.,IOR=1.45).m; wine=N('wine',.05,Base_Color=(.05,.002,.004),Coat_Weight=1.).m; pc=N('card',.8,Base_Color=(.52,.46,.34)).m
    seats=[(-1,1.75),(-1,2.95),(-1,4.15),(1,1.75),(1,2.95),(1,4.15)]
    for sx,y in seats:
        rz=(math.pi/2)*sx*-1+R.uniform(-.12,.12)
        vchair((sx*(.80+R.random()*.1),y+R.uniform(-.05,.05),0),(-math.pi/2 if sx>0 else math.pi/2)*1+R.uniform(-.14,.14),1.3)
        lathe((sx*.4,y,.762),[(.05,0),(.08,.003),(.125,.014),(.128,.017),(.08,.007),(.002,.005)],por,48)
        g=(sx*.27,y+.2,.762); lathe(g,[(.034,0),(.034,.002),(.006,.006),(.0045,.05),(.006,.075),(.03,.1),(.036,.13),(.031,.17),(.030,.17),(.035,.13),(.029,.102),(.002,.082)],gl,32); lathe((g[0],g[1],g[2]+.0835),[(.002,0),(.0285,.02),(.033,.036),(.0325,.037),(.002,.037)],wine,32)
        for dy,L in((-.17,.2),(.155,.21)): box((sx*.4,y+dy,.765),(L,.012,.003),sil,.001)
        box((sx*.2,y,.782),(.004,.09,.045),pc,.001,(0,sx*-.25,0))
    for y in(2.1,3.65):
        lathe((0,y,.765),[(.08,0),(.085,.012),(.03,.03),(.018,.07),(.026,.12),(.014,.2),(.022,.27),(.012,.33)],sil,32)
        for i in range(5):
            a=i*2*math.pi/5; r=0 if i==4 else .15; a=i*math.pi/2+.4; f=lambda r_,z:(r_*math.cos(a),y+r_*math.sin(a),z)
            if r: tube([f(.01,.98),f(.09,.93),f(.15,.97),f(.15,1.08)],.006,sil)
            lathe((*f(r,0)[:2],1.08 if r else 1.12),[(.012,-.02),(.026,0),(.028,.008),(.012,.01)],sil,20); candle((*f(r,0)[:2],1.088 if r else 1.128),.1+R.random()*.08,.0105,3.2)
    gltf('GlassVaseFlowers',(0,2.88,.765),.3,h=.36); vchair((0,ty1+.4,0),0,1.5)
    # chandelier, dead
    for i in range(10): tube([(0,2.9,H-i*.1),(0,2.9,H-(i+1)*.1)],.006,br)
    lathe((0,2.9,2.4),[(.01,0),(.09,.04),(.03,.1),(.05,.2),(.02,.24)],br)
    for i in range(8): a=i*math.pi/4; f=lambda r,z:(r*math.cos(a),2.9+r*math.sin(a),z); tube([f(.03,2.5),f(.25,2.35),f(.45,2.42),f(.5,2.54)],.009,br); candle(f(.5,2.54),.08,.01,0,lit=False)
    return dict(g1=(0,5.25),g2=(-1.15,1.2))
def bath():
    X,Y0,Y1,H=1.95,-1.9,3.1,2.95; por=N('porcelain',.12,Coat_Weight=.6); q=por.noise(por.pos((1,1,.4)),2.6,8,.75,.5); por.set(Base_Color=por.mix(por.ramp(q,[(.45,0.),(.7,1.)]),(.5,.5,.46),(.16,.085,.035)),Roughness=por.ramp(q,[(.45,.1),(.7,.6)])); por=por.m
    def tiles():
        s=N('tiles',.12,Coat_Weight=.4); g=s.t.nodes.new('ShaderNodeNewGeometry'); xyz=s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(g.outputs['Position'],xyz.inputs[0]); cb=s.n('CombineXYZ',_0=s.math('ADD',xyz.outputs[0],xyz.outputs[1]),_1=xyz.outputs[2])
        A=dict(Vector=cb,Scale=1.,Mortar_Size=.0035,Mortar_Smooth=.3,Brick_Width=.2,Row_Height=.1); c=s.n('TexBrick',Color1=(.30,.36,.31),Color2=(.40,.44,.38),Mortar=(.03,.025,.018),**A); m=s.n('TexBrick',out=1,**A)
        p=s.pos((1.8,1.8,.5)); d=s.noise(p,1.8,9,.74,.4); c=s.mix(s.ramp(d,[(.42,0.),(.72,.95)]),c,(.05,.03,.014)); k=s.ramp(s.n('TexVoronoi',{'feature':'DISTANCE_TO_EDGE'},Vector=s.pos(),Scale=2.6),[(0,1.),(.006,0.)]); k=s.math('MULTIPLY',k,s.ramp(s.noise(s.pos(),1.4,3),[(.5,0.),(.58,1.)])); c=s.mix(k,c,(.008,.006,.004))
        s.set(Base_Color=c,Roughness=s.ramp(d,[(.4,.09),(.66,.65)])); s.bump(s.math('MULTIPLY',s.math('ADD',m,k),-1),.6,.004,s.n('Bump',Height=s.n('TexNoise',Vector=cb,Scale=9.),Strength=.06,Distance=.01)); return s.m
    ti=tiles(); pl=plaster((.20,.22,.19),1.); wh=wood('white',(.20,.21,.18),(.32,.32,.28),wear=.9); ir=iron(); br=brass((.42,.30,.13),.3,.9)
    f=N('wetfloor',.3); p=f.pos((1/.16,)*3); hx=f.n('TexChecker',Vector=f.n('VectorMath',{'operation':'ADD'},_0=p,_1=(0,0,.5)),Color1=(.34,.35,.31),Color2=(.015,.017,.018),Scale=1.); gr=f.n('TexBrick',{'offset':0.},out=1,Vector=p,Scale=1.,Mortar_Size=.02,Brick_Width=1.,Row_Height=1.); d=f.noise(f.pos(),1.3,8,.7); pud=f.ramp(f.noise(f.pos(),.75,5,.5),[(.46,1.),(.53,0.)])
    c=f.mix(gr,hx,(.012,.01,.008)); c=f.mix(f.ramp(d,[(.4,.1),(.7,.85)]),c,(.035,.022,.012)); c=f.mix(f.math('MULTIPLY',pud,.6),c,(.006,.006,.005)); f.set(Base_Color=c,Roughness=f.mix(pud,f.ramp(d,[(.4,.25),(.6,.75)]),.015),Coat_Weight=pud); f.bump(f.math('MULTIPLY',f.math('MULTIPLY',gr,-1),f.math('SUBTRACT',1,pud)),.5,.004)
    box((0,.6,-.05),(2*X+.4,Y1-Y0+.4,.1),f.m,0); box((0,.6,H+.05),(2*X+.4,Y1-Y0+.4,.1),pl,0)
    wallrun((X,Y1),(-X,Y1),H,ti,pl,1.9,rails=False); wallrun((-X,Y1),(-X,Y0),H,ti,pl,1.9,rails=False); wallrun((-X,Y0),(X,Y0),H,ti,pl,1.9,holes=[(X-.45,X+.45,0,2.15)],rails=False); wallrun((X,Y0),(X,Y1),H,ti,pl,1.9,holes=[(3.2,4.2,1.25,2.6)],rails=False)
    for a in(((X-.02,.6),(.05,Y1-Y0)),((-X+.02,.6),(.05,Y1-Y0)),((0,Y1-.02),(2*X,.05)),((0,Y0+.02),(2*X,.05))): box((*a[0],1.9),(*a[1],.05),por,.02); 
    window((X,1.8,1.25),1.0,1.35,-math.pi/2,wh,300,cols=2,rows=3); door((0,Y0,0),.9,2.15,math.pi,wh,br,False)
    # claw-foot tub along the left wall, dark water
    tx,ty=-1.2,1.35; L,Wd=1.7,.76; 
    def ring(sc,z,lift=0): return [(tx+Wd/2*sc*math.copysign(abs(math.cos(a))**.75,math.cos(a)),ty+L/2*(sc if sc<1 else 1+(sc-1)*.5)*math.copysign(abs(math.sin(a))**.75,math.sin(a)),z+lift*max(0,math.sin(a))**3) for a in [i*2*math.pi/72 for i in range(72)]]
    rs=[ring(.45,.15),ring(.72,.18),ring(.88,.28),ring(.95,.42),ring(.98,.58,.06),ring(1.06,.6,.07),ring(1.08,.625,.07),ring(1.02,.64,.07),ring(.95,.62,.07),ring(.92,.45),ring(.84,.3),ring(.68,.22),ring(.4,.2)]
    vs=[v for r in rs for v in r]; fs=[(j*72+i,j*72+(i+1)%72,(j+1)*72+(i+1)%72,(j+1)*72+i) for j in range(len(rs)-1) for i in range(72)]+[tuple(range(72))[::-1],tuple((len(rs)-1)*72+i for i in range(72))]
    me=bpy.data.meshes.new('tub'); me.from_pydata(vs,[],fs); me.materials.append(por); [setattr(p_,'use_smooth',True) for p_ in me.polygons]; o=bpy.data.objects.new('tub',me); bpy.context.collection.objects.link(o)
    wa=N('water',.02,Base_Color=(.012,.004,.003),Coat_Weight=1.); wa.bump(wa.noise(wa.pos(),7,3),.12,.01); w=ring(.935,.53); me=bpy.data.meshes.new('wa'); me.from_pydata(w,[],[tuple(range(72))]); me.materials.append(wa.m); bpy.context.collection.objects.link(bpy.data.objects.new('wa',me))
    for sx in(-1,1):
        for sy in(-1,1): tube([(tx+sx*.2,ty+sy*.55,.2),(tx+sx*.32,ty+sy*.62,.14),(tx+sx*.27,ty+sy*.64,.05),(tx+sx*.34,ty+sy*.68,.02)],.026,br)
    # taps and curtain ring
    for dx in(-.09,.09): cyl((tx+dx,ty+L/2+.1,0),(tx+dx,ty+L/2+.1,.85),.013,br); lathe((tx+dx,ty+L/2+.1,.85),[(.02,0),(.02,.04),(.012,.05),(.035,.06),(.035,.07),(.003,.075)],br,20,flute=.3,nf=4)
    tube([(tx,ty+L/2+.1,.8),(tx,ty+L/2-.02,.86),(tx,ty+L/2-.13,.82),(tx,ty+L/2-.14,.73)],.016,br); cyl((tx-.12,ty+L/2+.1,.8),(tx+.12,ty+L/2+.1,.8),.014,br)
    ringp=[(tx+.42*math.cos(a),ty+.88*math.sin(a),2.25) for a in [i*math.pi/6 for i in range(12)]]; tube(ringp,.012,br,True); cyl((tx,ty,2.25),(tx,ty,H),.01,br)
    cu=N('shower',.5,Subsurface_Weight=.5,Subsurface_Scale=.02); n=cu.noise(cu.pos((1,1,.4)),2,8,.72); cu.set(Base_Color=cu.mix(cu.ramp(n,[(.4,0.),(.72,1.)]),(.38,.37,.30),(.10,.055,.025))); vs=[];fs=[];nx=130;nz=26
    for j in range(nz+1):
        for i in range(nx+1):
            a=.75+1.75*i/nx; k=1+.10*math.sin(i*.75)+.03*math.sin(i*.31+j*.2); t=j/nz; vs.append((tx+.42*k*math.cos(a)*(1+.0*t),ty+.9*(1+.05*math.sin(i*.75))*math.sin(a),2.23-t*(1.72+.05*math.sin(i*.4))))
    for j in range(nz):
        for i in range(nx): k=j*(nx+1)+i; fs.append((k,k+1,k+nx+2,k+nx+1))
    me=bpy.data.meshes.new('sc'); me.from_pydata(vs,[],fs); me.materials.append(cu.m); [setattr(p_,'use_smooth',True) for p_ in me.polygons]; bpy.context.collection.objects.link(bpy.data.objects.new('sc',me))
    # sink + mirror on the front wall
    sx=.55; lathe((sx,Y1-.27,0),[(.15,0),(.14,.03),(.075,.1),(.065,.5),(.11,.7),(.2,.76)],por,40); lathe((sx,Y1-.28,.74),[(.12,0),(.25,.06),(.285,.12),(.29,.15),(.27,.155),(.245,.14),(.2,.07),(.05,.035),(.003,.03)],por,56); box((sx,Y1-.08,.86),(.56,.16,.14),por,.03)
    for dx in(-.13,.13): lathe((sx+dx,Y1-.1,.93),[(.02,0),(.015,.04),(.03,.05),(.03,.06),(.003,.066)],br,20,flute=.3,nf=4)
    tube([(sx,Y1-.1,.93),(sx,Y1-.11,1.05),(sx,Y1-.22,1.05),(sx,Y1-.24,.98)],.013,br); cyl((sx,Y1-.05,0),(sx,Y1-.05,.7),.02,ir)
    mir=N('mir',.05,Metallic=1.); q=mir.noise(mir.pos((1,1,.6)),3,8,.72); mir.set(Base_Color=mir.mix(mir.ramp(q,[(.52,0.),(.7,1.)]),(.55,.58,.56),(.03,.022,.015)),Roughness=mir.ramp(q,[(.4,.03),(.62,.45)])); frame((sx,Y1-.03,1.62),.62,.82,0,mir.m,wh,.05,.035)
    # pipes
    for z,x0,x1 in((2.45,-X,X),(2.33,-X,X)): cyl((x0,Y1-.07,z),(x1,Y1-.07,z),.03,ir)
    for x in(-.35,1.5): cyl((x,Y1-.07,0),(x,Y1-.07,2.4),.026,ir); [lathe((x,Y1-.07,z),[(.038,0),(.038,.05)],ir,16) for z in(.4,1.3,2.1)]
    lathe((1.5,Y1-.13,1.35),[(.075,0),(.085,.008),(.075,.016)],brass((.3,.02,.015),.5,.9,'red'),30,(math.pi/2,0,0),.12,6)
    # stool with the two jugs, bucket, bulb
    wd=wood('stool',(.05,.03,.018),(.16,.10,.055),axis=0,wear=.8); jx,jy=.35,1.75; box((jx,jy,.48),(.62,.34,.04),wd,.012)
    for a in(-.25,.25):
        for b_ in(-.12,.12): cyl((jx+a,jy+b_,.47),(jx+a*1.15,jy+b_*1.2,0),.018,wd)
    cop=brass((.48,.2,.09),.25,.75,'copper')
    for x,s_ in((jx-.16,1.0),(jx+.15,.74)):
        lathe((x,jy,.5),[(r*s_,z*s_) for r,z in((.09,0),(.1,.01),(.118,.1),(.105,.2),(.07,.27),(.064,.31),(.08,.345),(.076,.345),(.06,.31),(.06,.2),(.002,.19))],cop,48); tube([(x+.066*s_,jy,.5+.31*s_),(x+.17*s_,jy,.5+.33*s_),(x+.17*s_,jy,.5+.2*s_),(x+.112*s_,jy,.5+.12*s_)],.01*s_,cop)
    lathe((1.25,.6,0),[(.12,0),(.125,.01),(.165,.3),(.17,.305),(.16,.3),(.12,.02),(.002,.02)],ir,40); gltf('Lantern',(1.35,2.45,0),.4,h=.5)
    cyl((.35,.9,H),(.35,.9,2.36),.004,ir,8); lathe((.35,.9,2.3),[(.02,0),(.022,.05),(.008,.07)],br,20); bu=N('flameb'); bu.t.nodes.remove(bu.b); e=bu.t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.62,.28,1); e.inputs[1].default_value=30; bu.t.links.new(e.outputs[0],bu.out.inputs[0]); o=lathe((.35,.9,2.2),[(.003,0),(.026,.015),(.032,.04),(.02,.08),(.014,.1)],bu.m,24); o['warm']=1; o.visible_shadow=False; point((.35,.9,2.24),34,(1,.64,.32),.03,'warm')
    for x,y,h in((1.0,Y1-.18,.0),): pass
    for x,y,h in((-1.78,.35,.09),(-1.7,.2,.14),(-1.8,.12,.05)): candle((x,y,.0),h,.02,3)
    return dict(g1=(-1.28,2.72),g2=(-.35,1.75))
def cellar():
    X,Y0,Y1=3.0,-3.0,5.6; ir=iron(); br=brass(); wd=wood('old',(.03,.018,.01),(.11,.065,.035),wear=.7)
    def brick(vault=False):
        s=N('brick',.9)
        if vault: v=s.t.nodes.new('ShaderNodeTexCoord').outputs['UV']
        else:
            xyz=s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(s.t.nodes.new('ShaderNodeNewGeometry').outputs['Position'],xyz.inputs[0]); v=s.n('CombineXYZ',_0=s.math('ADD',xyz.outputs[0],xyz.outputs[1]),_1=xyz.outputs[2])
        v2=s.mix(.012,v,s.noise(s.pos(),5,4,out=1)); A=dict(Vector=v2,Scale=1.,Mortar_Size=.009,Mortar_Smooth=.5,Brick_Width=.25,Row_Height=.085,Bias=-.1); c=s.n('TexBrick',Color1=(.16,.07,.04),Color2=(.06,.032,.024),Mortar=(.10,.088,.07),**A); m=s.n('TexBrick',out=1,**A)
        d=s.noise(s.pos(),1.1,9,.72); c=s.mix(s.ramp(d,[(.4,0.),(.7,.9)]),c,(.014,.012,.010)); mo=s.ramp(s.noise(s.pos(),.8,7,.7,.4),[(.55,0.),(.72,.7)]); c=s.mix(mo,c,(.022,.032,.014)); sa=s.ramp(s.noise(s.pos(),2.7,8,.75),[(.6,0.),(.75,.6)]); c=s.mix(sa,c,(.28,.26,.22))
        s.set(Base_Color=c,Roughness=s.ramp(d,[(.3,.45),(.6,.95)])); s.bump(s.math('SUBTRACT',s.math('MULTIPLY',s.noise(s.pos(),22,7,.7),.7),s.math('MULTIPLY',m,1.2)),.8,.016); return s.m
    b=brick(); bv=brick(True)
    st=N('flag',.5); v=st.mix(.03,st.pos(),st.noise(st.pos(),2.,4,out=1)); A=dict(Vector=v,Scale=1.,Mortar_Size=.012,Mortar_Smooth=.6,Brick_Width=.72,Row_Height=.46); c=st.n('TexBrick',{'offset':.4},Color1=(.12,.11,.10),Color2=(.065,.06,.055),Mortar=(.012,.01,.008),**A); m=st.n('TexBrick',{'offset':.4},out=1,**A); d=st.noise(st.pos(),1.4,9,.72); st.set(Base_Color=st.mix(st.ramp(d,[(.4,0.),(.7,.8)]),c,(.018,.014,.01)),Roughness=st.ramp(st.noise(st.pos(),.9,6,.6),[(.4,.12),(.6,.75)])); st.bump(st.math('SUBTRACT',st.math('MULTIPLY',st.noise(st.pos(),9,7),.5),m),.7,.012)
    box((0,1.3,-.05),(2*X+.6,Y1-Y0+.6,.1),st.m,0); spring=1.15
    wallrun((X,Y1),(-X,Y1),3.4,b,b,0,holes=[(X-.65,X+.65,0,2.2)],rails=False); wallrun((-X,Y0),(X,Y0),3.4,b,b,0,rails=False); wallrun((-X,Y1),(-X,Y0),spring,b,b,0,rails=False); wallrun((X,Y0),(X,Y1),spring,b,b,0,rails=False)
    def vault(x,h,y0,y1,z,m_,fl=1):
        n=40; vs=[];uv=[];fs=[]
        for i in range(n+1):
            a=math.pi*i/n
            for y in(y0,y1): vs.append((x*math.cos(a),y,z+h*math.sin(a))); uv.append((y,a*(x+h)/2))
        for i in range(n): fs.append((2*i,2*i+1,2*i+3,2*i+2))
        me=bpy.data.meshes.new('v'); me.from_pydata(vs,[],fs); u=me.uv_layers.new()
        for l in me.loops: u.data[l.index].uv=uv[l.vertex_index]
        me.materials.append(m_); [setattr(p,'use_smooth',True) for p in me.polygons]; bpy.context.collection.objects.link(bpy.data.objects.new('v',me))
    vault(X,1.75,Y0,Y1,spring,bv)
    for y in(-1.9,1.2,4.3):   # ribs with piers
        n=22
        for i in range(n):
            a=math.pi*(i+.5)/n; box(((X-.1)*math.cos(a),y,spring+1.65*math.sin(a)),(.34,.5,.44),b,.012,(0,-a+0.0,0))
        for s_ in(-1,1): box((s_*(X-.14),y,spring/2),(.36,.56,spring),b,.015); box((s_*(X-.15),y,spring),(.42,.64,.1),st.m,.015)
    door((0,Y1,0),1.3,2.2,0,wd,ir)
    # circle of six chairs. five are taken.
    import actors as A_
    C=(0,1.9); 
    chairs=[(-2.05,1.0),(-1.75,2.65),(-.72,3.75),(.8,3.75),(1.8,2.6)]
    def chair(p,rz):
        e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e); e.location=(*p,0); e.rotation_euler=(0,0,rz)
        P=[box((0,0,.43),(.44,.44,.035),wd,.01)]+[cyl((sx*.18,sy*.18,.42),(sx*.2,sy*.2,0),.018,wd) for sx in(-1,1) for sy in(-1,1)]+[cyl((sx*.19,.19,.42),(sx*.2,.25,1.08),.017,wd) for sx in(-1,1)]+[box((0,.215+.012*i,.62+i*.17),(.4,.018,.07),wd,.008,(-.08,0,0)) for i in range(3)]
        for p_ in P: p_.parent=e
        return e
    for i,p in enumerate(chairs):
        a=math.atan2(-p[1]+.6,-p[0])+math.pi/2; A_.add(['/tmp/s1.blend','/tmp/s2.blend'][i%2],(*p,0),rot=a+(-.12,.1,.05,-.08,.12)[i],scale=1.0+.03*(i%3))
    chair((.12,2.35),math.pi*0+.12); pc=N('card',.8,Base_Color=(.55,.49,.36)).m; box((.12,2.3,.475),(.14,.004,.07),pc,.001,(-.3,0,.12))
    for i in range(26):
        a=R.uniform(0,6.283); r=R.uniform(1.15,1.5); x,y=C[0]+r*math.cos(a)*1.05,C[1]+r*math.sin(a)*.95
        if y<.75: continue
        candle((x,y,0),R.uniform(.05,.2),R.uniform(.014,.026),2.6,lit=i%3==0)
    ch=N('chalk',.95,Base_Color=(.42,.40,.36)); ch.set(Alpha=ch.ramp(ch.noise(ch.pos(),38,5,.7),[(.42,0.),(.55,1.)]))
    for r in(1.04,1.1): 
        n=120; vs=[(C[0]+q*math.cos(i*2*math.pi/n),C[1]+q*math.sin(i*2*math.pi/n),.004) for i in range(n) for q in(r,r+.022)]; me=bpy.data.meshes.new('c'); me.from_pydata(vs,[],[(2*i,2*i+1,(2*i+3)%(2*n),(2*i+2)%(2*n)) for i in range(n)]); me.materials.append(ch.m); bpy.context.collection.objects.link(bpy.data.objects.new('c',me))
    # fuse board on the right pier wall, nine lamps
    fy=.2; box((X-.09,fy,1.02),(.1,.82,.92),wd,.012); si=N('slate',.35,Base_Color=(.02,.022,.025)).m; box((X-.15,fy,1.02),(.03,.72,.82),si,.006); gb=N('bulb',.05,Base_Color=(.8,.75,.6),Transmission_Weight=.85,IOR=1.3).m
    for i in range(3):
        for j in range(3): c_=(X-.165,fy+(i-1)*.22,1.02+(j-1)*.24); lathe(c_,[(.045,0),(.045,.012),(.03,.02),(.03,.03)],br,28,(0,-math.pi/2,0)); lathe((c_[0]-.03,c_[1],c_[2]),[(.02,0),(.034,.025),(.036,.045),(.02,.068),(.002,.074)],gb,28,(0,-math.pi/2,0))
    for i in range(3): tube([(X-.09,fy+(i-1)*.2,1.48),(X-.12,fy+(i-1)*.23,1.7),(X-.35,fy+(i-1)*.1,2.1)],.011,N('cable',.6,Base_Color=(.01,.01,.01)).m)
    # barrels, lantern, coffin-lids
    for i,(x,y) in enumerate(((-2.45,-.6),(-2.4,-1.35),(2.35,-1.2))):
        lathe((x,y,0),[(.24,0),(.27,.1),(.31,.42),(.27,.76),(.24,.85),(.22,.85),(.22,.82),(.002,.82)],wd,40); [lathe((x,y,z),[(r,0),(r+.006,.004),(r+.006,.04),(r,.045)],ir,40) for z,r in((.08,.268),(.24,.297),(.55,.301),(.73,.275))]
    gltf('Lantern',(-2.42,-.62,.85),.5,h=.45); candlestick((2.3,-1.2,.85),.1,br,.16,10)
    for x in(-2.5,2.5): candlestick((x,4.9,0),1.3,ir,.22,14)
    point((0,Y1+.5,2.4),4,(.5,.7,1),.2,'moon'); l=area((0,.4,2.75),(0,0,0),.5,26,(.5,.68,1),'moon'); 
    return dict(g1=(.12,4.55),g2=(-.75,1.55))
ROOMS=dict(hall=hall,study=study,dining=dining,bath=bath,cellar=cellar)
GH=dict(hall=((-3.25,1.72,0),(-.95,1.3,0)),study=((-1.75,3.0,0),(-1.0,1.05,0)),dining=((0,5.6,0),(-1.3,1.0,0)),bath=((-1.2,1.62,.28),(-.25,1.35,0)),cellar=((.12,4.7,0),(-.75,1.2,0)))
CL=dict(hall=[('clock',(1.6,1.6,1.86),(2.6,1.6,1.9),38),('book',(-2.05,.5,1.5),(-2.58,.5,.93),42)],study=[('safe',(1.55,1.2,1.49),(2.4,1.2,1.49),38),('desk',(.05,1.05,1.65),(0,2.0,.8),30)],dining=[('table',(.75,1.2,1.35),(-.1,2.5,.8),30)],bath=[('jugs',(.35,.75,.95),(.35,1.75,.68),36)],cellar=[('fuse',(1.85,.2,1.02),(2.9,.2,1.02),34),('chair',(.1,1.0,1.15),(.12,2.35,.7),34)])
def bounds(p,hw=.62,top=2.0,z=1.6):
    d=math.hypot(p[0],p[1]); nx,ny=-p[1]/d,p[0]/d; U=[];V=[]
    for s_ in(-hw,0,hw):
        for f in(-.35,0,.35):
            for h in(p[2]-.0,p[2]+top): q=(p[0]+nx*s_+p[0]/d*f,p[1]+ny*s_+p[1]/d*f,h); u,v=uvof(q,z); U.append(u); V.append(v)
    q=lambda x,up: (math.ceil if up else math.floor)(x*128)/128
    return q(min(U),0),q(max(U),1),max(0,q(min(V),0)),q(max(V),1)
if __name__=='__main__':
    import json
    n=sys.argv[1]; mode=sys.argv[2]; reset(); ROOMS[n]()
    if mode=='test': pano(); shoot(n+'_t',w=1024,mul=.2); preview(n+'_t')
    if mode=='full':
        pc=pano(); shoot(n,('flash',),w=4096,mul=.3); shoot(n,('warm',),w=2048,mul=.22); shoot(n,('moon',),w=2048,mul=.15)
        B={}
        for i,p in enumerate(GH[n]):
            g=A.add(f'/tmp/g{i+1}.blend',p); b=bounds(p,.62 if i==0 else .8,2.02 if i==0 else 2.05); B[f'g{i+1}']=b; shoot(f'{n}_g{i+1}',w=4096,border=b,mul=.24)
            for o in [g]+list(g.children_recursive): o.hide_render=True
        json.dump(B,open(f'exr/{n}.json','w')); s=bpy.context.scene; s.render.use_border=False; 
        for nm,c,t,l in CL[n]:
            cam(c,t,l); layer('warm'); s.cycles.max_bounces=4
            for o in bpy.data.objects:
                if o.name.split('.')[0]=='moon' and o.type=='LIGHT': o.hide_render=False
            k=point((c[0]+.12,c[1]-.25,c[2]+.35),5,(1,.9,.78),.05,'fill'); still(f'/home/claude/game/out/c_{nm}.png',900,675,14); k.hide_render=True
