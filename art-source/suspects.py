from people import *
W=lambda c,r=.42:plain('hr',c,r,Specular_IOR_Level=.35)
def comb_back(p): return Vector((p.x*3,.9,.25 if p.z>1.5 else -.6))
def beard(col,l,wide=1,n=5000):
    return lambda:dict(mat=W(col),len=lambda p:l,root=lambda h:(lambda c,nn: 1. if (c.z<h[2]-.062 and c.z>h[2]-.135 and c.y<h[1]+.05*wide and c.y<-.05 and nn.z>-.95 and nn.y<.3 and not(abs(c.x-h[0])<.026 and h[2]-.088<c.z<h[2]-.066)) else 0),kw=dict(n=n,seg=.004,lift=.45,comb=(0,-.1,-.8),gravity=.12,noise=.3,thick=.00006,offs=.004))
mo=lambda n,w=1:(EX+n,w)
PP={
'hale':dict(t=macro('male','old',wt='min')+[('head/head-oval',.6),('nose/nose-scale-vert-incr',.3),mo('eyebrows-left-down',.6),mo('eyebrows-right-down',.6)],sk=((.50,.33,.25),(1.1,.75,.7)),h=dict(length=lambda p:.075,n=9000,lift=.12,comb=comb_back,gravity=.1,noise=.12,thick=.00006,offs=.004),hc=(.42,.40,.37),b=beard((.5,.48,.44),.04),coat=(.018,.017,.02),yaw=10),
'finch':dict(t=macro('female','young')+[mo('mouth-corner-puller',.35)],sk=((.60,.40,.31),(1.1,.72,.66)),h=dict(length=lambda p:.17,n=14000,lift=.12,comb=lambda p:Vector((.8 if p.x>.02 else -.8,.5,-.2)),gravity=.25,noise=.16,thick=.00007,offs=.01),hc=(.13,.05,.02),coat=(.10,.02,.03),yaw=-14,brow=(.08,.035,.015)),
'rourke':dict(t=macro('male','young','african','max')+[mo('eyebrows-left-down',.5),mo('eyebrows-right-down',.5),('head/head-square',.6)],sk=((.13,.065,.04),(1.1,.8,.7)),h=dict(length=lambda p:.008,n=22000,lift=.5,comb=(0,0,0),gravity=.02,noise=.3,thick=.00008,offs=.004,seg=.004),hc=(.008,.006,.005),b=beard((.01,.008,.007),.012,1.0,6500),coat=(.012,.02,.045),yaw=-8),
'marsh':dict(t=macro('female','old')+[mo('mouth-compression',.5),mo('eyebrows-left-up',.5),mo('eyebrows-right-up',.3)],sk=((.56,.40,.33),(1.1,.75,.7)),h=dict(length=lambda p:.16,n=22000,lift=.02,comb=lambda p:Vector((-p.x*2,1,.12)),gravity=.05,noise=.07,thick=.00007,offs=.012),hc=(.55,.53,.50),coat=(.02,.06,.05),yaw=16,ir=(.06,.12,.16),brow=(.3,.28,.26)),
'widow':dict(t=macro('female','young',wt='min')+[mo('eyebrows-left-inner-up',.4),mo('eyebrows-right-inner-up',.4)],sk=((.56,.42,.36),(1.05,.8,.78)),h=dict(length=lambda p:.5,n=15000,lift=.06,comb=lambda p:Vector((.8 if p.x>.0 else -.8,.55,-.1)),gravity=.3,noise=.1,thick=.00008,offs=.008),hc=(.008,.006,.005),coat=(.008,.008,.009),yaw=0,ir=(.05,.10,.12),brow=(.015,.01,.008)),
'pike':dict(t=macro('male','young',wt='min')+[mo('eyebrows-left-inner-up',.6),mo('eyebrows-right-inner-up',.6),('head/head-triangular',.5)],sk=((.57,.38,.30),(1.15,.7,.62)),h=dict(length=lambda p:.06,n=20000,lift=.12,comb=lambda p:Vector((.55 if p.x>-.03 else -.4,.6,.1)),gravity=.08,noise=.2,thick=.00006,offs=.008),hc=(.06,.028,.012),coat=(.07,.05,.032),yaw=6,ir=(.09,.13,.06),brow=(.12,.05,.02))}
import os
for k,p in PP.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    s=reset(); t=[x for x in p['t'] if os.path.exists(D+'targets/'+x[0]+'.target.gz') or print('MISSING',x)]
    g=person(t,skin('sk',*p['sk'],spots=.35 if k in('hale','marsh') else .08),None,rot={'upperarm_l':(0,40,0),'upperarm_r':(0,-40,0),'head':(3,0,p['yaw'])},hair_kw=p['h'],hairm=W(p['hc']),brow=W(p.get('brow',p['hc'])),iris_col=p.get('ir',(.12,.05,.02)),beard=p["b"]() if "b" in p else None)
    e=g['eye']; v=g['v']
    def sep(s): 
        x=s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(s.t.nodes.new('ShaderNodeNewGeometry').outputs['Position'],x.inputs[0]); return x.outputs
    def lapel(s):
        o=sep(s); ax=s.math('ABSOLUTE',s.math('SUBTRACT',o[0],float(e[0]))); vv=s.math('MULTIPLY',s.math('MAXIMUM',s.math('SUBTRACT',.075,ax),0),3.2)
        return s.math('LESS_THAN',s.math('ADD',o[2],vv),float(e[2]-.135))
    mesh('coat',v,['helper-tights'],cloth('coat',p['coat'],alpha=lapel),offset=.013,keep=lambda c:c[2]<e[2]-.1)
    mesh('collar',v,['helper-tights'],cloth('shirt',(.42,.39,.33),alpha=lambda s:s.math('LESS_THAN',sep(s)[2],float(e[2]-.122))),offset=.006,keep=lambda c:e[2]-.6<c[2]<e[2]-.09)
    bg=N('bg',1); bg.set(Base_Color=bg.mix(bg.noise(bg.pos(),1.6,6),(.012,.009,.006),(.07,.05,.03)))
    bpy.ops.mesh.primitive_plane_add(size=6,location=(0,1.2,1.5),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(bg.m)
    cam((e[0],e[1]-1.35,e[2]-.03),(e[0],e[1],e[2]-.035),98)
    aim(area((-.9,-1.0,e[2]+.6),(0,0,0),.5,22,(1,.86,.68)),e); aim(area((.9,-.4,e[2]+.1),(0,0,0),.6,3,(.8,.85,1)),e); aim(area((.6,.9,e[2]+.7),(0,0,0),.3,5,(1,.8,.6)),e)
    still(f'out/p_{k}.png',480,600,36)
