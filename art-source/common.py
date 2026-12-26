import bpy,math,random,sys,time,warnings
warnings.filterwarnings('ignore')
from mathutils import Vector,Euler
class N:
    "tiny shader-node helper"
    def __init__(s,name,rough=.6,**kw):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']; s.out=s.t.nodes['Material Output']
        s.set(Roughness=rough,**kw)
    def set(s,**kw):
        for k,v in kw.items():
            k=k.replace('_',' '); i=s.b.inputs[k]
            if hasattr(v,'node'): s.t.links.new(v,i)
            else: i.default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 and i.type=='RGBA' else v
        return s
    def n(s,typ,props={},out=0,**inp):
        x=s.t.nodes.new('ShaderNode'+typ)
        for k,v in props.items(): setattr(x,k,v)
        for k,v in inp.items():
            i=x.inputs[int(k[1:])] if k[0]=='_' and k[1:].isdigit() else x.inputs[k.replace('_',' ')]
            if hasattr(v,'node'): s.t.links.new(v,i)
            else: i.default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 and i.type=='RGBA' else v
        return x.outputs[out]
    def co(s,k='Object',scale=(1,1,1),rot=(0,0,0)):
        c=s.t.nodes.new('ShaderNodeTexCoord').outputs[k]
        return s.n('Mapping',Vector=c,Scale=scale,Rotation=rot)
    def pos(s,scale=(1,1,1),rot=(0,0,0)):
        return s.n('Mapping',Vector=s.t.nodes.new('ShaderNodeNewGeometry').outputs['Position'],Scale=scale,Rotation=rot)
    def noise(s,v,scale=5,det=6,rough=.6,dist=0,out=0): return s.n('TexNoise',out=out,Vector=v,Scale=scale,Detail=min(det,4.5),Roughness=rough,Distortion=dist)
    def ramp(s,f,stops):
        x=s.t.nodes.new('ShaderNodeValToRGB'); r=x.color_ramp
        while len(r.elements)<len(stops): r.elements.new(.5)
        for e,(p,c) in zip(r.elements,stops): e.position=p; e.color=(*c,1) if isinstance(c,tuple) else (c,c,c,1)
        s.t.links.new(f,x.inputs[0]); return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode
        for i,v in ((0,f),(6,a),(7,b)):
            if hasattr(v,'node'): s.t.links.new(v,x.inputs[i])
            else: x.inputs[i].default_value=(*v,1) if isinstance(v,tuple) else (v if i==0 else (v,v,v,1))
        return x.outputs[2]
    def math(s,op,a,b=0): return s.n('Math',{'operation':op},_0=a,_1=b)
    def bump(s,h,strength=.5,dist=.01,normal=None):
        kw=dict(Height=h,Strength=strength,Distance=dist)
        if normal is not None: kw['Normal']=normal
        o=s.n('Bump',**kw); s.set(Normal=o); return o
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
    c=s.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.blur_glossy=1
    c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=5; c.transparent_max_bounces=12
    s.render.threads_mode='AUTO'; s.render.use_persistent_data=True; s.view_settings.view_transform='AgX'
    return s
def area(loc,rot,size,power,col=(1,1,1),name='L',spread=math.pi):
    l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=power; l.color=col; l.spread=spread
    o=bpy.data.objects.new(name,l); o.location=loc; o.rotation_euler=rot; bpy.context.collection.objects.link(o); return o
def aim(o,p): o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler(); return o
def point(loc,power,col=(1,1,1),size=.02,name='P'):
    l=bpy.data.lights.new(name,'POINT'); l.shadow_soft_size=size; l.energy=power; l.color=col
    o=bpy.data.objects.new(name,l); o.location=loc; bpy.context.collection.objects.link(o); return o
def cam(loc,to,lens=50,name='cam'):
    c=bpy.data.cameras.new(name); c.lens=lens; o=bpy.data.objects.new(name,c); o.location=loc; aim(o,to); bpy.context.collection.objects.link(o); bpy.context.scene.camera=o; return o
def still(path,w,h,spp,fmt='PNG'):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=spp; s.render.filepath=path
    s.render.image_settings.file_format=fmt; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',path,round(time.time()-t,1),flush=True)
