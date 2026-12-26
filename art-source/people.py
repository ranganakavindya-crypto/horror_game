from common import *; from human import *
def skin(name,base,red,spots=0,dead=False,bumpy=1):
    s=N(name,.45); v=s.co()
    n1=s.noise(v,9,5); n2=s.noise(v,60,6,.7); 
    c=s.mix(s.ramp(n1,[(.35,0.),(.7,1.)]),base,tuple(a*b for a,b in zip(base,red)))
    c=s.mix(s.math('MULTIPLY',s.ramp(n2,[(.5,0.),(.75,1.)]),.35),c,tuple(x*.62 for x in base))
    if spots: c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(v,140,2),[(.62,0.),(.7,1.)]),spots),c,tuple(x*.4 for x in base))
    if dead:
        ve=s.ramp(s.n('TexVoronoi',{'feature':'DISTANCE_TO_EDGE'},Vector=s.mix(.12,v,s.noise(v,14,4,out=1)),Scale=26),[(0,1.),(.045,0.)])
        ve=s.math('MULTIPLY',ve,s.ramp(s.noise(v,7,3),[(.42,0.),(.62,.8)]))
        c=s.mix(ve,c,(.05,.035,.06))
        # dark sockets and mouth, from the MakeHuman region masks
        for f,w,col in (('mpfb_eyelids.jpg',.93,(.022,.012,.014)),('mpfb_lips.jpg',.8,(.03,.012,.014))):
            im=s.n('TexImage',{'image':bpy.data.images.load(D+'textures/'+f)},Vector=s.t.nodes.new('ShaderNodeTexCoord').outputs['UV'])
            c=s.mix(s.math('MULTIPLY',im,w),c,col)
    else:
        for f,w,col in (('mpfb_lips.jpg',.55,(.33,.09,.075)),('mpfb_ears.jpg',.2,(.5,.16,.1)),('mpfb_eyelids.jpg',.35,(base[0]*.6,base[1]*.4,base[2]*.4))):
            im=s.n('TexImage',{'image':bpy.data.images.load(D+'textures/'+f)},Vector=s.t.nodes.new('ShaderNodeTexCoord').outputs['UV'])
            c=s.mix(s.math('MULTIPLY',im,w),c,col)
    s.set(Base_Color=c,Subsurface_Weight=.25 if dead else .35,Subsurface_Radius=(1,.3,.15),Subsurface_Scale=.006,Roughness=s.ramp(n2,[(.3,.32),(.8,.6)]))
    pores=s.n('TexVoronoi',Vector=v,Scale=420); wr=s.noise(v,55,8,.75)
    b=s.bump(pores,.18*bumpy,.0006); s.bump(wr,.35*bumpy,.002,b); return s.m
def eyemat(dead=False):
    s=N('eye',.05,Coat_Weight=1.,Coat_Roughness=.0)
    if dead: s.set(Base_Color=s.mix(s.ramp(s.noise(s.co(),70,4),[(.45,0.),(.7,1.)]),(.5,.5,.47),(.35,.12,.1)),Emission_Color=(.7,.75,.8),Emission_Strength=.02); return s.m
    im=s.n('TexImage',{'image':bpy.data.images.load('/home/claude/assets/mh/makehuman/data/eyes/materials/brown_eye.png')},Vector=s.t.nodes.new('ShaderNodeTexCoord').outputs['UV'])
    s.set(Base_Color=im); return s.m
def plain(name,c,r=.5,**k): return N(name,r,Base_Color=c,**k).m
def cloth(name,c,scale=900,r=.85,alpha=None):
    s=N(name,r,Sheen_Weight=.1); v=s.co(); w=s.noise(v,scale,2)
    if alpha: s.set(Alpha=alpha(s))
    s.set(Base_Color=s.mix(s.noise(v,12,5),c,tuple(x*.45 for x in c))); s.bump(s.math('ADD',w,s.math('MULTIPLY',s.noise(v,16,5),6)),.25,.0015); return s.m
def hairmat(col,r=.3):
    m=bpy.data.materials.new('hair'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); h=t.nodes.new('ShaderNodeBsdfHairPrincipled'); o=t.nodes.new('ShaderNodeOutputMaterial')
    h.parametrization='COLOR'; h.inputs['Color'].default_value=(*col,1); h.inputs['Roughness'].default_value=r; h.inputs['Radial Roughness'].default_value=.4; h.inputs['Random Roughness'].default_value=.3
    t.links.new(h.outputs[0],o.inputs[0]); return m
def iris(c,d,col=(.12,.05,.02),pupil=.0022,glow=0):
    s=N('iris',.05,Coat_Weight=1.,Coat_Roughness=.0); g=s.t.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    r=s.n('VectorMath',{'operation':'SUBTRACT'},_0=g,_1=tuple(c)); x=s.n('VectorMath',{'operation':'CROSS_PRODUCT'},_0=r,_1=tuple(d)); L=s.n('VectorMath',{'operation':'LENGTH'},out=1,_0=x)
    fib=s.noise(g,900,3); rr=s.math('ADD',L,s.math('MULTIPLY',s.math('SUBTRACT',fib,.5),.0012))
    k=s.math('MULTIPLY',rr,100); P=pupil*100
    s.set(Base_Color=s.ramp(k,[(P,(.002,.002,.002)),(P+.03,tuple(a*1.6 for a in col)),(.5,col),(.6,(.02,.012,.01)),(.68,(.55,.48,.44)),(1.,(.5,.33,.3))])); return s.m
def cut(m,f):
    "alpha-cut a material by a node expression f(N)->0/1"
    pass
SC=set(int(k) for k in json.load(gzip.open(D+'uv_layers/scalp_solid.json.gz')))
def person(targets,skinm,eyes,rot={},hair_kw=None,hairm=None,dress=None,sub=2,brow=None,beard=None,iris_col=(.12,.05,.02)):
    v=shape(targets); v=pose(v,rot)
    body=mesh('body',v,['body'],skinm,sub=sub)
    if eyes: mesh('eyes',v,['helper-l-eye','helper-r-eye'],eyes,sub=2)
    else:
        for sd in 'lr':
            c=centre(v,f'helper-{sd}-eye'); R=Euler([math.radians(a) for a in rot.get('head',(0,0,0))]).to_matrix(); d=R@Vector((0,-1,0)); d=(d*.35+Vector((0,-1,0))*.65).normalized()
            mesh('eye'+sd,v,[f'helper-{sd}-eye'],iris(c,d,iris_col),sub=2)
    bone=plain('teeth',(.5,.42,.3),.3); mesh('teeth',v,[g for g in BG if 'teeth' in g],bone,sub=1); mesh('tongue',v,['helper-tongue'],plain('tg',(.2,.03,.03),.3))
    lash=plain('lash',(.01,.008,.006)); mesh('lash',v,[g for g in BG if 'eyelash' in g],lash,sub=1).data
    top=v[[i for f in BG['body'] for i,_ in f]][:,2].max(); hc=(centre(v,'helper-l-eye')+centre(v,'helper-r-eye'))/2
    cen={}
    for k,f in enumerate(BG['body']):
        if k in SC: cen[tuple(round(x,4) for x in v[[i for i,_ in f]].mean(0))]=1
    scal=lambda c,n: 1 if min(((round(c.x+dx,4),round(c.y,4),round(c.z,4)) in cen) for dx in(0,)) else 0
    idx={p.index for p in body.data.polygons if p.index in SC}
    cset={tuple(round(x,5) for x in body.data.polygons[i].center) for i in idx}
    scal=lambda c,n: 1. if tuple(round(x,5) for x in c) in cset else 0.
    out={'v':v,'body':body,'eye':hc,'top':top}
    if hair_kw: hair(v,body,hairm,scal,**hair_kw)
    if brow:
        hair(v,body,brow,lambda c,n: 1. if (.013<c.z-hc[2]<.024 and .012<abs(c.x-hc[0])<.052 and n.y<-.3) else 0,lambda p:.009,n=900,seg=.002,lift=.4,comb=(0,-.2,.5),gravity=.0,noise=.25,thick=.00005,offs=.0015)
    if beard:
        hair(v,body,beard['mat'],beard['root'](hc),beard['len'],**beard['kw'])
    return out
F='macrodetails/'
def macro(sex,age,race='caucasian',mus='average',wt='average',h=None):
    u=f'{sex}-{age}-{mus}muscle-{wt}weight'
    t=[(F+f'{race}-{sex}-{age}',1.),(F+'universal-'+u,1.)]
    return t
EX='expression/units/caucasian/'
