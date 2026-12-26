from common import *
import numpy as np, cv2, os
G='/home/claude/assets/gltf/Models/'
bpy.context
def link(o,m=None):
    if m: o.data.materials.append(m)
    return o
def box(c,s,m,bev=.006,rot=(0,0,0)):
    x,y,z=[a/2 for a in s]; me=bpy.data.meshes.new('b')
    me.from_pydata([(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    o=bpy.data.objects.new('b',me); o.location=c; o.rotation_euler=rot; bpy.context.collection.objects.link(o); me.materials.append(m)
    if bev: 
        b=o.modifiers.new('v','BEVEL'); b.width=min(bev,min(s)*.4); b.segments=2; b.harden_normals=False
        for p in me.polygons: p.use_smooth=True
    return o
def lathe(c,prof,m,seg=40,rot=(0,0,0),flute=0,nf=0):
    vs=[];fs=[]
    for r,z in prof:
        for i in range(seg):
            a=2*math.pi*i/seg; R=r*(1-flute*max(0,math.cos(a*nf))**4); vs.append((R*math.cos(a),R*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(seg): k=(i+1)%seg; fs.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    fs+=[tuple(range(seg))[::-1],tuple((len(prof)-1)*seg+i for i in range(seg))]
    me=bpy.data.meshes.new('l'); me.from_pydata(vs,[],fs); me.materials.append(m)
    for p in me.polygons[:-2]: p.use_smooth=True
    o=bpy.data.objects.new('l',me); o.location=c; o.rotation_euler=rot; bpy.context.collection.objects.link(o); 
    e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=.7; return o
def cyl(a,b,r,m,seg=20):
    a,b=Vector(a),Vector(b); d=b-a; o=lathe(a,[(r,0),(r,d.length)],m,seg); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def tube(pts,r,m,cyc=False):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=5; c.resolution_u=14
    s=c.splines.new('NURBS' if len(pts)>2 else 'POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_endpoint_u=True; s.order_u=3; s.use_cyclic_u=cyc
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def plane(c,w,h,m,rot=(0,0,0)):
    me=bpy.data.meshes.new('p'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); u=me.uv_layers.new()
    for l,x in zip(u.data,[(0,0),(1,0),(1,1),(0,1)]): l.uv=x
    o=bpy.data.objects.new('p',me); o.location=c; o.rotation_euler=rot; bpy.context.collection.objects.link(o); me.materials.append(m); return o
def gltf(name,loc,rotz=0,h=None,scale=None,tilt=(0,0)):
    before=set(bpy.data.objects); f=[x for x in (f'{G}{name}/glTF/{name}.gltf',f'{G}{name}/glTF-Binary/{name}.glb') if os.path.exists(x)][0]
    bpy.ops.import_scene.gltf(filepath=f); new=[o for o in bpy.data.objects if o not in before]
    for im in bpy.data.images:
        if im.size[0]>1024: im.scale(1024,int(1024*im.size[1]/im.size[0]))
    for o in [o for o in new if o.type in('CAMERA','LIGHT')]: new.remove(o); bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); ms=[o for o in new if o.type=='MESH']
    P=np.array([(o.matrix_world@Vector(c))[:] for o in ms for c in o.bound_box]); lo,hi=P.min(0),P.max(0)
    k=scale or h/(hi[2]-lo[2]); e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e)
    pre=bpy.data.objects.new('E0',None); bpy.context.collection.objects.link(pre); pre.location=(-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]); pre.parent=e
    for o in new:
        if o.parent is None or o.parent not in new: o.parent=pre
    e.location=loc; e.scale=(k,)*3; e.rotation_euler=(*tilt,rotz); return e,ms
def clone(e,loc,rotz):
    "instance a hierarchy cheaply"
    mp={}
    def rec(o,p):
        n=o.copy(); bpy.context.collection.objects.link(n); n.parent=p; mp[o]=n
        for c in o.children: rec(c,n)
        return n
    n=rec(e,None); n.location=loc; n.rotation_euler[2]=rotz; return n
# ---------- materials
def wood(name='wood',c1=(.045,.018,.008),c2=(.14,.06,.025),axis=2,rough=.38,wear=.5,coat=.15,scale=1):
    s=N(name,rough,Coat_Weight=coat,Coat_Roughness=.25); sc=[14*scale]*3; sc[axis]=1.1*scale; v=s.pos(tuple(sc)); n1=s.noise(v,1.6,8,.62,1.2); n2=s.noise(v,9,4,.7)
    d=s.noise(s.pos(),2.2,7,.68)
    c=s.mix(s.ramp(n1,[(.3,0.),(.7,1.)]),c1,c2); c=s.mix(s.math('MULTIPLY',s.ramp(n2,[(.45,0.),(.62,1.)]),.5),c,tuple(x*.35 for x in c1))
    c=s.mix(s.math('MULTIPLY',s.ramp(d,[(.5,0.),(.72,1.)]),wear),c,(.16,.14,.11))
    s.set(Base_Color=c,Roughness=s.ramp(d,[(.35,rough*.75),(.7,min(1,rough*1.9))])); s.bump(s.math('ADD',n1,s.math('MULTIPLY',n2,.5)),.28,.003); return s.m
def floorboards():
    s=N('boards',.4); v=s.pos(rot=(0,0,math.pi/2)); br=s.n('TexBrick',{'offset':.37,'squash':1},Vector=v,Color1=(1,1,1),Color2=(.15,.15,.15),Mortar=(0,0,0),Scale=1,Mortar_Size=.004,Mortar_Smooth=.2,Brick_Width=1.9,Row_Height=.15)
    fac=s.n('TexBrick',{'offset':.37},out=1,Vector=v,Scale=1,Mortar_Size=.004,Mortar_Smooth=.2,Brick_Width=1.9,Row_Height=.15)
    g=s.n('VectorMath',{'operation':'ADD'},_0=s.pos((16,1.2,1)),_1=s.mix(1,br,(9,31,0),'MULTIPLY')); gr=s.noise(g,1.8,8,.65,1.4)
    c=s.mix(s.ramp(gr,[(.3,0.),(.72,1.)]),(.028,.013,.007),(.12,.056,.026)); c=s.mix(.55,c,s.mix(br,(.3,.3,.3),(1.5,1.4,1.3)),'MULTIPLY')
    d=s.noise(s.pos(),1.3,8,.7); c=s.mix(s.math('MULTIPLY',s.ramp(d,[(.47,0.),(.7,1.)]),.55),c,(.13,.115,.095)); c=s.mix(fac,c,(.002,.002,.002))
    s.set(Base_Color=c,Roughness=s.ramp(d,[(.35,.24),(.65,.75)])); s.bump(s.math('SUBTRACT',s.math('MULTIPLY',gr,.4),s.math('MULTIPLY',fac,1.5)),.6,.006); return s.m
def damask(fn='/tmp/damask.png'):
    W,H=512,768; a=np.zeros((H,W),'u1')
    def leaf(cx,cy,ang,L,w):
        t=np.linspace(0,1,40); r=np.sin(t*math.pi)**.8*w; ca,sa=math.cos(ang),math.sin(ang); bend=np.sin(t*math.pi*.9)*L*.18
        l=[(cx+t_*L*ca-(b+q)*sa,cy+t_*L*sa+(b+q)*ca) for t_,b,q in zip(t,bend,r)]+[(cx+t_*L*ca-(b-q)*sa,cy+t_*L*sa+(b-q)*ca) for t_,b,q in zip(t[::-1],bend[::-1],r[::-1])]
        for dx in(-W,0,W):
            for dy in(-H,0,H):
                p=np.array(l)+(dx,dy); cv2.fillPoly(a,[(p*8).astype('i4')],255,cv2.LINE_AA,3)
                p[:,0]=2*(cx0+dx)-p[:,0]; cv2.fillPoly(a,[(p*8).astype('i4')],255,cv2.LINE_AA,3)
    for cx0,cy0 in((W//2,H//4),(0,3*H//4)):
        for an,L,w,dy in((-1.45,150,20,-10),(-1.0,150,24,0),(-.45,135,22,20),(.15,120,20,45),(.75,110,17,75),(1.3,120,14,95),(-.75,85,9,-90),(-1.2,70,8,-130)): leaf(cx0+6,cy0+dy,an,L,w)
        for an,L,w,dy in((-.2,150,6,120),(.5,120,6,120)): leaf(cx0+4,cy0+dy,an,L,w)
    cv2.imwrite(fn,cv2.GaussianBlur(a,(3,3),0)); return fn
def wallpaper(c1=(.022,.045,.038),c2=(.06,.085,.06),axis='x'):
    s=N('paper',.6); xyz=s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(s.pos((1.6,1.6,1.07)),xyz.inputs[0]); im=s.n('TexImage',{'image':bpy.data.images.load(damask())},Vector=s.n('CombineXYZ',_0=s.math('ADD',xyz.outputs[0],xyz.outputs[1]),_1=xyz.outputs[2]))
    c=s.mix(im,c1,c2); p=s.pos(); fade=s.noise(p,.8,8,.7); c=s.mix(s.ramp(fade,[(.35,.0),(.75,.7)]),c,(.10,.085,.055))
    st=s.noise(s.pos((3.2,3.2,.35)),1.3,9,.7,.6); c=s.mix(s.math('MULTIPLY',s.ramp(st,[(.5,0.),(.68,1.)]),.85),c,(.02,.015,.01))
    pe=s.ramp(s.noise(p,1.15,10,.66,.7),[(.605,0.),(.622,1.)]); c=s.mix(pe,c,s.mix(s.noise(p,20,6),(.16,.14,.12),(.30,.27,.23)))
    s.set(Base_Color=c,Roughness=s.mix(im,.75,.42)); b=s.bump(s.math('SUBTRACT',s.math('MULTIPLY',im,.12),pe),.8,.006); s.bump(s.noise(p,45,5),.15,.003,b); return s.m
def plaster(c=(.22,.19,.15),dirt=.8,name='plaster'):
    s=N(name,.9); p=s.pos(); n=s.noise(p,1.2,10,.68); cr=s.n('TexVoronoi',{'feature':'DISTANCE_TO_EDGE'},Vector=s.mix(.25,p,s.noise(p,2.5,6,out=1)),Scale=1.3)
    k=s.ramp(cr,[(0,1.),(.012,0.)]); k=s.math('MULTIPLY',k,s.ramp(s.noise(p,.9,3),[(.45,0.),(.6,1.)]))
    x=s.mix(s.ramp(n,[(.35,0.),(.72,dirt)]),c,tuple(a*.16 for a in c)); s.set(Base_Color=s.mix(k,x,(.01,.008,.006))); s.bump(s.math('SUBTRACT',s.math('MULTIPLY',s.noise(p,14,7),.3),k),.5,.01); return s.m
def checker(a=(.42,.39,.34),b=(.012,.012,.013),size=.45):
    s=N('marble',.2,Coat_Weight=.2); p=s.pos((1/size,)*3,(0,0,math.pi/4)); ch=s.n('TexChecker',out=1,Vector=s.n('VectorMath',{'operation':'ADD'},_0=p,_1=(0,0,.5)),Scale=1.)
    v=s.noise(s.pos(),3,10,.7,2.2); vein=s.ramp(v,[(.44,0.),(.5,1.),(.56,0.)]); A=s.mix(vein,a,(.16,.14,.12)); B=s.mix(s.math('MULTIPLY',vein,.7),b,(.12,.11,.10)); c=s.mix(ch,A,B)
    g=s.n('TexBrick',{'offset':0.},out=1,Vector=p,Scale=1,Mortar_Size=.008,Brick_Width=1,Row_Height=1)
    d=s.noise(s.pos(),1.4,9,.72); c=s.mix(s.ramp(d,[(.42,.05),(.72,.8)]),c,(.045,.036,.026)); c=s.mix(g,c,(.01,.008,.006)); s.set(Base_Color=c,Roughness=s.ramp(d,[(.35,.1),(.65,.6)])); s.bump(s.math('MULTIPLY',g,-1),.5,.004); return s.m
def brass(c=(.55,.36,.12),r=.28,dirt=.7,name='brass'):
    s=N(name,r,Metallic=1.); n=s.noise(s.pos(),16,7,.7); f=s.ramp(n,[(.42,0.),(.7,dirt)]); s.set(Base_Color=s.mix(f,c,(.05,.035,.02)),Roughness=s.ramp(n,[(.35,r),(.7,.75)])); return s.m
def iron(c=(.05,.045,.042),rust=.5):
    s=N('iron',.5,Metallic=.8); n=s.noise(s.pos(),9,9,.7); f=s.ramp(n,[(.45,0.),(.68,rust)]); s.set(Base_Color=s.mix(f,c,(.13,.045,.015)),Roughness=s.ramp(n,[(.4,.35),(.65,.9)]),Metallic=s.ramp(n,[(.45,.9),(.6,.2)])); s.bump(n,.3,.004); return s.m
WAX=[]
def wax(): return N('wax',.42,Base_Color=(.62,.52,.36),Subsurface_Weight=1.,Subsurface_Radius=(1,.45,.2),Subsurface_Scale=.025).m
def candle(loc,h=.16,r=.013,power=1.6,mat=None,lit=True,rng=random.Random(4)):
    "a lit candle: wax, wick, flame. its light belongs to the 'warm' layer"
    m=bpy.data.materials.get('wax') or wax(); x,y,z=loc
    pr=[(r*1.05,0),(r,h*.3),(r*1.02,h*.8),(r*.98,h-.004),(r*.75,h),(r*.6,h-.004)]; lathe(loc,pr,m,20)
    for i in range(3):
        a=rng.random()*6.3; L=rng.uniform(.2,.75)*h; tube([(x+r*math.cos(a),y+r*math.sin(a),z+h-.002),(x+1.12*r*math.cos(a),y+1.12*r*math.sin(a),z+h-L/2),(x+1.1*r*math.cos(a),y+1.1*r*math.sin(a),z+h-L)],r*.17,m)
    cyl((x,y,z+h-.004),(x+.001,y,z+h+.012),.0011,bpy.data.materials.get('blk') or N('blk',.9,Base_Color=(.005,.005,.005)).m,8)
    if lit:
        f=bpy.data.materials.get('flame')
        if not f:
            s=N('flame'); s.t.nodes.remove(s.b); e=s.t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.50,.14,1); e.inputs[1].default_value=55; s.t.links.new(e.outputs[0],s.out.inputs[0]); f=s.m
        o=lathe((x,y,z+h+.006),[(.0005,0),(.0045,.006),(.0058,.012),(.0042,.024),(.0018,.036),(.0003,.044)],f,14); o['warm']=1; o.visible_shadow=False
        point((x,y,z+h+.026),power,(1,.50,.19),.012,'warm')
def frame(c,w,h,rotz,pic,gold,t=.055,d=.04):
    "picture hanging on wall; rotz=0 faces -Y"
    e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e); e.location=c; e.rotation_euler=(0.03,0,rotz)
    parts=[box((0,0,(h+t)/2),(w+2*t,d,t),gold,.014),box((0,0,-(h+t)/2),(w+2*t,d,t),gold,.014),box((-(w+t)/2,0,0),(t,d,h+2*t),gold,.014),box(((w+t)/2,0,0),(t,d,h+2*t),gold,.014),plane((0,0,0),w,h,pic,(math.pi/2,0,0))]
    for p in parts: p.parent=e
    return e
def picture(fn):
    s=N('pic',.35,Coat_Weight=.3); im=s.n('TexImage',{'image':bpy.data.images.load(os.path.abspath(fn))},Vector=s.t.nodes.new('ShaderNodeTexCoord').outputs['UV']); s.set(Base_Color=s.mix(.25,im,(.05,.035,.02))); s.bump(s.noise(s.pos(),60,4),.2,.002); return s.m
# ---------- architecture: walls at x=±X, y=±Y, height H
def wallrun(a,b,H,lower,upper,wain=1.05,holes=(),panel=.62,inward=None,trim=None,rails=True):
    """wall from a to b (2d). holes: (start,end,z0,z1) along the run"""
    a,b=Vector((*a,0)),Vector((*b,0)); L=(b-a).length; u=(b-a)/L; n=Vector((-u.y,u.x,0)); ang=math.atan2(u.y,u.x); trim=trim or lower
    def B(s0,s1,z0,z1,off,th,m,bev=.005):
        if s1-s0<.004 or z1-z0<.004: return
        c=a+u*((s0+s1)/2)+n*(off); return box((c.x,c.y,(z0+z1)/2),(s1-s0,th,z1-z0),m,bev,(0,0,ang))
    cuts=sorted({0,L,*[h[0] for h in holes],*[h[1] for h in holes]})
    for s0,s1 in zip(cuts,cuts[1:]):
        hs=[h for h in holes if h[0]<=s0+1e-4 and h[1]>=s1-1e-4]; segs=[(0,H)]
        for h in hs: segs=[q for z0,z1 in segs for q in ((z0,min(z1,h[2])),(max(z0,h[3]),z1)) if q[1]-q[0]>.003]
        for z0,z1 in segs:
            if wain and z0<wain: B(s0,s1,z0,min(z1,wain),-.06,.12,lower,0)
            if z1>wain: B(s0,s1,max(z0,wain or 0),z1,-.06,.12,upper,0)
            if z1>H-.01 and rails: B(s0,s1,H-.09,H,.035,.07,trim,.03); B(s0,s1,H-.15,H-.09,.018,.036,trim,.015)
            if wain and z0<.01 and rails:
                B(s0,s1,0,.16,.014,.028,trim,.008); 
                if z1>=wain: B(s0,s1,wain-.03,wain+.03,.02,.04,trim,.014)
                w=s1-s0; k=max(1,round(w/panel)) if w>.25 and z1>=wain else 0
                for i in range(k):
                    p0=s0+w*i/k+.055; p1=s0+w*(i+1)/k-.055; q0,q1=.22,wain-.09
                    for r in((p0,p1,q0,q0+.03),(p0,p1,q1-.03,q1),(p0,p0+.03,q0,q1),(p1-.03,p1,q0,q1)): B(*r,.008,.018,trim,.007)
                    B(p0+.07,p1-.07,q0+.07,q1-.07,.004,.016,trim,.007)
def door(c,w,h,rotz,m,knob,double=True,case=None):
    e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e); e.location=c; e.rotation_euler=(0,0,rotz); P=[]
    case=case or m
    for sx in((-1,1) if double else (0,)):
        W=w/2 if double else w; cx=sx*w/4; P.append(box((cx,0,h/2),(W-.006,.045,h),m,.004))
        for z0,z1 in((.12*h,.40*h),(.45*h,.93*h)):
            x0,x1=cx-W/2+.09,cx+W/2-.09
            for r in((x0,x1,z0,z0+.03),(x0,x1,z1-.03,z1),(x0,x0+.03,z0,z1),(x1-.03,x1,z0,z1)): P.append(box(((r[0]+r[1])/2,-.026,(r[2]+r[3])/2),(r[1]-r[0],.024,r[3]-r[2]),m,.009))
            P.append(box((cx,-.022,(z0+z1)/2),(x1-x0-.14,.02,z1-z0-.14),m,.009))
        kx=cx-(W/2-.06)*(sx or 1); k=lathe((kx,-.03,.43*h),[(.022,0),(.022,.006),(.008,.01),(.008,.03),(.024,.04),(.028,.052),(.02,.066),(.002,.07)],knob,24,(math.pi/2,0,0)); P.append(k)
    for sx in(-1,1): P.append(box((sx*(w/2+.06),-.02,(h+.02)/2),(.12,.09,h+.02),case,.02))
    P.append(box((0,-.02,h+.07),(w+.3,.1,.14),case,.02)); P.append(box((0,-.03,h+.16),(w+.38,.14,.04),case,.014))
    for p in P: p.parent=e
    return e
def window(c,w,h,rotz,m,moon=60,glow=.6,cols=3,rows=4,curtain=None,broken=False):
    "frame + glass + a moon-light card outside; rotz=0 means the window is on the +Y wall looking -Y"
    e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e); e.location=c; e.rotation_euler=(0,0,rotz); P=[]
    for i in range(cols+1): P.append(box((-w/2+w*i/cols,.05,h/2),(.06 if i in(0,cols) else .022,.07,h),m,.006))
    for i in range(rows+1): P.append(box((0,.05,h*i/rows),(w,.07,.06 if i in(0,rows) else .022),m,.006))
    P.append(box((0,-.05,-.04),(w+.24,.2,.05),m,.012))
    for sx in(-1,1): P.append(box((sx*(w/2+.055),-.015,h/2),(.11,.06,h+.16),m,.016))
    P.append(box((0,-.02,h+.09),(w+.3,.09,.14),m,.02))
    sky=bpy.data.materials.get('sky')
    if not sky:
        s=N('sky'); s.t.nodes.remove(s.b); em=s.t.nodes.new('ShaderNodeEmission'); p=s.pos(); c_=s.mix(s.ramp(s.noise(p,.9,8,.65),[(.35,0.),(.7,1.)]),(.012,.02,.035),(.10,.15,.22))
        tr=s.ramp(s.noise(s.pos((1.5,1.5,.5)),2.2,9,.75,1.),[(.5,1.),(.53,0.)]); c_=s.mix(s.math('MULTIPLY',tr,.93),c_,(.001,.0015,.002)); s.t.links.new(c_,em.inputs[0]); em.inputs[1].default_value=glow*3; s.t.links.new(em.outputs[0],s.out.inputs[0]); sky=s.m
    g=plane((0,.35,h/2),w*2.2,h*1.6,sky,(math.pi/2,0,0)); g['moon']=1; P.append(g)
    gl=N('glass',.08,Base_Color=(.8,.85,.88),Transmission_Weight=1.,IOR=1.05); d=gl.noise(gl.pos((1,1,.25)),20,6,.7); gl.bump(d,.15,.004); gp=plane((0,.05,h/2),w,h,gl.m,(math.pi/2,0,0)); gp.visible_shadow=False; P.append(gp)
    if curtain:
        for sx in(-1,1):
            vs=[];fs=[];nx,nz=60,30; rr=random.Random(sx+3)
            for j in range(nz+1):
                t=j/nz; pinch=1-.45*math.exp(-((t-.42)/.2)**2)
                for i in range(nx+1):
                    q=i/nx; X=(w/2+.22)-(w*.42)*q*pinch; vs.append((sx*X,-.13+.035*math.sin(q*34+sx+t*1.3)*(.5+t*.3)+.02*math.sin(q*11),h+.18-t*(h+.18+c[2]-.03)))
            for j in range(nz):
                for i in range(nx): k=j*(nx+1)+i; fs.append((k,k+1,k+nx+2,k+nx+1))
            me=bpy.data.meshes.new('cu'); me.from_pydata(vs,[],fs); me.materials.append(curtain)
            for p in me.polygons: p.use_smooth=True
            o=bpy.data.objects.new('cu',me); bpy.context.collection.objects.link(o); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.004; P.append(o)
        P.append(cyl((-w/2-.35,-.13,h+.2),(w/2+.35,-.13,h+.2),.016,m))
    for p in P: p.parent=e
    # moonlight: a small bright source far outside gives hard window-shaped shafts
    if moon:
        l=bpy.data.lights.new('moon','AREA'); l.size=.35; l.energy=moon; l.color=(.55,.72,1); o=bpy.data.objects.new('moon',l); bpy.context.collection.objects.link(o)
        R=Euler((0,0,rotz)).to_matrix(); o.location=Vector(c)+R@Vector((w*.35,3.2,h/2+2.6)); aim(o,Vector(c)+R@Vector((0,0,h*.45)))
        g.visible_shadow=False
    return e
def rug(c,w,h,rot=0,c1=(.12,.012,.012),c2=(.03,.025,.05)):
    W,H=512,int(512*h/w); a=np.zeros((H,W,3),'u1'); 
    def pal(i): return [(26,22,96),(40,30,30),(70,110,150),(18,14,52),(46,70,60)][i%5]
    for i,k in enumerate((0,14,44,52,96,106)): cv2.rectangle(a,(k,k),(W-k-1,H-k-1),pal(i),-1)
    for x in range(72,W-60,30):
        for y in(74,H-74): cv2.ellipse(a,(x,y),(11,14),0,0,360,pal(2),-1,cv2.LINE_AA); cv2.circle(a,(x,y),4,pal(0),-1,cv2.LINE_AA)
    for y in range(104,H-90,30):
        for x in(74,W-74): cv2.ellipse(a,(x,y),(14,11),0,0,360,pal(2),-1,cv2.LINE_AA); cv2.circle(a,(x,y),4,pal(0),-1,cv2.LINE_AA)
    for r,i in((150,3),(125,2),(112,0),(80,1),(60,2),(48,3),(20,2)):
        t=np.linspace(0,6.283,240); R=r*(1+.13*np.cos(8*t)); p=np.stack([W/2+R*np.cos(t)*.95,H/2+R*np.sin(t)*min(1.7,h/w)],1); cv2.fillPoly(a,[(p*8).astype('i4')],pal(i),cv2.LINE_AA,3)
    cv2.imwrite('/tmp/rug.png',a); s=N('rug',.95,Sheen_Weight=.2); im=s.n('TexImage',{'image':bpy.data.images.load('/tmp/rug.png',check_existing=False)},Vector=s.t.nodes.new('ShaderNodeTexCoord').outputs['UV']); n=s.noise(s.pos(),2.5,8,.7)
    s.set(Base_Color=s.mix(s.ramp(n,[(.4,.15),(.7,.85)]),im,(.03,.024,.018))); s.bump(s.noise(s.pos(),260,3),.8,.004); o=plane((c[0],c[1],.012),w,h,s.m,(0,0,rot)); return o
VC={}
def vchair(loc,rotz,h=1.15,col=(.075,.007,.010)):
    "carved high-back chair with buttoned velvet; faces -Y at rotz=0"
    key=(col,)
    if key not in VC or VC[key][1]!=bpy.context.scene.as_pointer():
        w=bpy.data.materials.get('chw') or wood('chw',(.018,.007,.003),(.07,.027,.011),coat=.5,rough=.25); vl=N('velvet',.85,Sheen_Weight=.7,Sheen_Tint=(.5,.12,.12)); n=vl.noise(vl.co(),7,6,.7); vl.set(Base_Color=vl.mix(vl.ramp(n,[(.38,0.),(.7,.8)]),col,(.02,.012,.01))); vl.bump(vl.noise(vl.co(),320,2),.3,.0015)
        e=bpy.data.objects.new('CH',None); bpy.context.collection.objects.link(e); P=[]
        P.append(box((0,0,.44),(.50,.48,.06),w,.02)); P.append(box((0,-.01,.485),(.45,.43,.07),vl.m,.03))
        for sx in(-1,1):
            P.append(lathe((sx*.21,-.2,0),[(.014,0),(.024,.02),(.017,.05),(.02,.12),(.03,.27),(.018,.33),(.03,.37),(.026,.42)],w,18)); P.append(tube([(sx*.2,.30,0),(sx*.205,.23,.2),(sx*.21,.21,.45),(sx*.215,.25,.85),(sx*.2,.32,1.2)],.02,w)); P.append(lathe((sx*.2,.32,1.19),[(.02,0),(.03,.02),(.022,.045),(.012,.05),(.02,.07),(.002,.09)],w,18))
        P.append(box((0,.262,.86),(.36,.045,.56),w,.015,(-.12,0,0))); P.append(box((0,.235,.86),(.31,.045,.50),vl.m,.022,(-.12,0,0)))
        P.append(tube([(-.2,.315,1.16),(-.1,.32,1.24),(0,.32,1.28),(.1,.32,1.24),(.2,.315,1.16)],.024,w)); P.append(box((0,.31,1.17),(.38,.03,.09),w,.012,(-.12,0,0))); P.append(lathe((0,.32,1.28),[(.028,-.01),(.04,.015),(.026,.04),(.003,.055)],w,20))
        for i in range(4):
            for j in range(-1,2): P.append(lathe((j*.09,.214+.0155*i*.0+(.66+i*.13-.86)*.12,.66+i*.13),[(.011,0),(.008,.006),(.001,.008)],w,12,(math.pi/2,0,0)))
        for p in P: p.parent=e
        VC[key]=(e,bpy.context.scene.as_pointer()); e.location=loc; o=e
    else: o=clone(VC[key][0],loc,rotz)
    o.rotation_euler=(0,0,rotz); o.scale=(h/1.3,)*3; return o
# ---------- layers & rendering
def layer(which):
    for o in bpy.data.objects:
        nm=o.name.split('.')[0]
        if nm in('warm','moon','flash') and o.type=='LIGHT': o.hide_render=(nm!=which)
        if o.get('warm'): o.hide_render=False; o.visible_camera=True
    fl=bpy.data.materials.get('flame')
    def strength(m,v):
        for n in m.node_tree.nodes:
            if n.type=='EMISSION':
                if 'base' not in m: m['base']=n.inputs[1].default_value
                n.inputs[1].default_value=m['base']*v
    for m in bpy.data.materials:
        if m.name.startswith(('flame','ember')): strength(m,1 if which=='warm' else 0)
        if m.name.startswith('sky'): strength(m,1 if which=='moon' else 0)
def pano(z=1.6):
    c=bpy.data.cameras.new('pano'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; c.clip_start=.02; o=bpy.data.objects.new('pano',c); o.location=(0,0,z); o.rotation_euler=(math.pi/2,0,0); bpy.context.collection.objects.link(o); bpy.context.scene.camera=o
    point((.09,-.02,z-.16),52,(1,.95,.87),.03,'flash'); return o
SPP={'flash':24,'warm':72,'moon':72}
def shoot(name,layers=('flash','warm','moon'),w=4096,border=None,mul=1.):
    s=bpy.context.scene; r=s.render; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.resolution_x=w; r.resolution_y=w//2
    if border: r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=border
    else: r.use_border=False
    for L in layers:
        layer(L); s.cycles.samples=int(SPP[L]*mul); s.cycles.max_bounces=3 if L=='flash' else 4; s.cycles.diffuse_bounces=1 if L=='flash' else 3; s.render.use_persistent_data=False; s.cycles.use_auto_tile=False; s.cycles.denoising_use_gpu=False; r.filepath=f'/home/claude/game/exr/{name}_{L}.exr'
        t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',name,L,w,round(time.time()-t,1),flush=True)
def uvof(p,z=1.6):
    x,y,h=p[0],p[1],p[2]-z; r=math.sqrt(x*x+y*y+h*h); return .5+math.atan2(x,y)/(2*math.pi), .5+math.asin(h/r)/math.pi
def rd(fn):
    im=bpy.data.images.load(fn,check_existing=False); w,h=im.size; a=np.empty(w*h*im.channels,'f'); im.pixels.foreach_get(a); a=a.reshape(h,w,-1)[::-1,:,2::-1].copy(); bpy.data.images.remove(im); return a
def preview(name,layers=('flash','warm','moon')):
    out=[]
    for L in layers:
        a=rd(f'/home/claude/game/exr/{name}_{L}.exr'); a=a/(a+.6)*1.3; out.append(np.clip(a**.45*255,0,255).astype('u1'))
    cv2.imwrite(f'/tmp/{name}.png',np.vstack(out))
