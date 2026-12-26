import os
from kit import *; import people as P
from people import person,macro,EX,skin,eyemat,cloth,mesh,shape,pose,BG
def ghost_build(path,open_mouth=.0,head=(14,0,10),arms=((6,44,4),(6,-44,-4)),lower=((-14,0,0),(-14,0,0))):
    s=reset(); scr=open_mouth
    t=macro('female','young',wt='min')+[(EX+'mouth-open',scr),(EX+'eye-left-opened-up',.8),(EX+'eye-right-opened-up',.8),(EX+'eyebrows-left-inner-up',.8),(EX+'eyebrows-right-inner-up',.8),(EX+'mouth-depression',.5)]
    g=person(t,skin('dead',(.42,.42,.40),(.75,.82,.95),dead=True,bumpy=1.6),eyemat(True),rot={'upperarm_l':arms[0],'upperarm_r':arms[1],'lowerarm_l':lower[0],'lowerarm_r':lower[1],'head':head},
      hair_kw=dict(length=lambda p:.72,n=9000,lift=.1,comb=lambda p:Vector((.9 if p.x>.012+.01*math.sin(p.z*300) else -.9,.1,-.1)),gravity=.3,noise=.13,clump=.8,offs=.007,thick=.00011),hairm=P.plain('gh',(.006,.005,.005),.35,Specular_IOR_Level=.4))
    e=g['eye']; v=g['v']; d=cloth('dress',(.012,.011,.013)); 
    d2=N('skirt',.8,Base_Color=(.012,.011,.013)); d2.bump(d2.noise(d2.pos((22,22,1.2)),1.,4,.6),1.,.03)
    def al(s):
        x=s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(s.t.nodes.new('ShaderNodeTexCoord').outputs['Object'],x.inputs[0]); return s.math('LESS_THAN',x.outputs[2],float(e[2]-.105))
    mesh('dress',v,['helper-tights'],cloth('dress',(.012,.011,.013),alpha=al),offset=.012,keep=lambda c:c[2]<e[2]-.07 and not(abs(c[0])>.2 and c[2]<.0))
    mesh('skirt',v,['helper-skirt'],d2.m,offset=.03)
    # train that hides the feet
    lathe((0,-.01,0),[(.42,0.01),(.34,.2),(.27,.5),(.21,.8),(.165,1.0)],d2.m,80,flute=.13,nf=11)
    root=bpy.data.objects.new('GHOST',None); bpy.context.collection.objects.link(root)
    for o in list(bpy.data.objects):
        if o is not root and o.parent is None: o.parent=root
    bpy.ops.wm.save_as_mainfile(filepath=path); return e
def add(path,loc,face=None,rot=None,scale=1.12):
    with bpy.data.libraries.load(path) as (a,b): b.objects=a.objects
    root=None
    for o in b.objects:
        if o: bpy.context.collection.objects.link(o); root=o if o.name.startswith(('GHOST','SHROUD')) else root
    root.location=loc; root.scale=(scale,)*3
    root.rotation_euler=(0,0,rot if rot is not None else math.atan2(-loc[1],-loc[0])+math.pi/2); return root
def shroud_build(path,lean=8,turn=0,seed=1):
    s=reset(); r={'thigh_l':(-86,0,3),'thigh_r':(-86,0,-3),'calf_l':(84,0,0),'calf_r':(84,0,0),'upperarm_l':(12,44,0),'upperarm_r':(12,-44,0),'lowerarm_l':(-50,0,14),'lowerarm_r':(-50,0,-14),'spine_02':(lean,0,0),'head':(lean+6,0,turn)}
    v=pose(shape(macro('female' if seed%2 else 'male','young')),r); body=mesh('b',v,['body'],None,sub=0); lo=v[[i for f in BG['body'] for i,_ in f]][:,2].min(); body.location.z=-lo
    seat=.0-lo; bk=box((0,.17,.62),(.44,.05,.95),N('w').m,.02); st=box((0,-.05,.40),(.46,.46,.05),N('w').m,.02)
    for o in(body,bk,st): m=o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=.008; o.collision.cloth_friction=12
    bpy.context.view_layer.update(); fl=plane((0,0,0),6,6,N('f').m); fl.modifiers.new('c','COLLISION')
    n=100; S=2.3; top=max((body.matrix_world@x.co).z for x in body.data.vertices)+.05; rr=random.Random(seed)
    me=bpy.data.meshes.new('SH'); me.from_pydata([((i/n-.5)*S,(j/n-.5)*S-.12,top+rr.random()*.004) for j in range(n+1) for i in range(n+1)],[],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)])
    o=bpy.data.objects.new('SHROUD',me); bpy.context.collection.objects.link(o); c=o.modifiers.new('c','CLOTH'); q=c.settings; q.quality=10; q.mass=.3; q.tension_stiffness=12; q.compression_stiffness=12; q.shear_stiffness=5; q.bending_stiffness=.12; q.air_damping=2
    c.collision_settings.collision_quality=5; c.collision_settings.use_self_collision=False; c.collision_settings.distance_min=.008; c.point_cache.frame_end=80
    for f in range(1,81): s.frame_set(f)
    m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for x in list(bpy.data.objects): bpy.data.objects.remove(x)
    o=bpy.data.objects.new('SHROUD',m2); bpy.context.collection.objects.link(o)
    for p in m2.polygons: p.use_smooth=True
    o.modifiers.new('s','SUBSURF').render_levels=1
    l=N('linen',.85,Sheen_Weight=.3); k=l.noise(l.co(),2.3,8,.7); l.set(Base_Color=l.mix(l.ramp(k,[(.38,0.),(.72,1.)]),(.40,.37,.31),(.09,.065,.04))); l.bump(l.noise(l.co(),300,2),.2,.0015); m2.materials.append(l.m)
    bpy.ops.wm.save_as_mainfile(filepath=path)
if __name__=='__main__':
    ghost_build('/tmp/g1.blend',.0,(16,0,8)); ghost_build('/tmp/g2.blend',1.,(4,24,-6),arms=((-52,30,18),(-58,-26,-14)),lower=((-18,0,0),(-12,0,0)))
    shroud_build('/tmp/s1.blend',7,0,1); shroud_build('/tmp/s2.blend',14,20,2)
    s=reset(); add('/tmp/g1.blend',(-1.3,0,0),rot=0); add('/tmp/g2.blend',(-.4,0,0),rot=0); add('/tmp/s1.blend',(.6,0,0),rot=.2,scale=1.); add('/tmp/s2.blend',(1.6,0,0),rot=-.3,scale=1.)
    box((0,.5,-.05),(8,6,.1),floorboards(),0); cam((0,-4.2,1.4),(.1,0,.85),50); aim(area((-2,-3,3),(0,0,0),.4,90,(.75,.85,1)),(0,0,1)); aim(area((2.5,-1,2),(0,0,0),.3,50,(1,.6,.35)),(0,0,1)); still('/tmp/act.png',960,560,20)
