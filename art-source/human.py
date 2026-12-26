import bpy,gzip,json,math,random
import numpy as np
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
D='/home/claude/assets/mpfb/src/mpfb/data/'
def load_obj():
    v=[];uv=[];groups={};g=None
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': v.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': uv.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]; groups.setdefault(g,[])
        elif p[0]=='f':
            groups[g].append([tuple(int(x or 1)-1 for x in q.split('/')[:2]) for q in p[1:]])
    return np.array(v),np.array(uv),groups
BV,BUV,BG=load_obj()
def target(v,name,w=1.0):
    for l in gzip.open(D+'targets/'+name+'.target.gz','rt'):
        p=l.split()
        if len(p)==4 and p[0][0]!='#':
            v[int(p[0])]+=w*np.array([float(x) for x in p[1:]])
def shape(targets):
    v=BV.copy()
    for n,w in targets: target(v,n,w)
    # y-up decimetre -> z-up metre, facing -Y
    o=np.stack([v[:,0],-v[:,2],v[:,1]],1)*.1
    o[:,2]-=o[[i for f in BG['body'] for i,_ in f],2].min()
    return o
def centre(v,g): 
    ids=list({i for f in BG[g] for i,_ in f}); return v[ids].mean(0)
def pose(v,rot,rig='game_engine'):
    """rot: {bone:(x,y,z deg)} world-axis rotations about the bone head, children inherit"""
    r=json.load(open(D+f'rigs/standard/rig.{rig}.json')); b=r.get('bones',r)
    w=json.load(open(D+f'rigs/standard/weights.{rig}.json'))['weights']
    M={}
    def mat(n):
        if n in M: return M[n]
        p=b[n].get('parent'); P=mat(p) if p else np.eye(4)
        m=np.eye(4)
        if n in rot:
            h=b[n]['head']; h=centre(v,h['cube_name']) if h.get('cube_name') else np.array(h['default_position'])
            R=np.array(Euler([math.radians(a) for a in rot[n]]).to_matrix())
            m[:3,:3]=R; m[:3,3]=h-R@h
        M[n]=P@m; return M[n]
    acc=np.zeros((len(v),4,4)); tot=np.zeros(len(v))
    for n,lst in w.items():
        if n not in b: continue
        m=mat(n)
        for i,x in lst: acc[i]+=x*m; tot[i]+=x
    z=tot<1e-6; acc[z]=np.eye(4); tot[z]=1; acc/=tot[:,None,None]
    return np.einsum('nij,nj->ni',acc,np.c_[v,np.ones(len(v))])[:,:3]
def mesh(name,v,groups,mat=None,offset=0,keep=None,sub=1):
    fs=[f for g in groups for f in BG[g]]
    if keep: fs=[f for f in fs if keep(v[[i for i,_ in f]].mean(0))]
    ids=sorted({i for f in fs for i,_ in f}); mp={i:k for k,i in enumerate(ids)}
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v[ids]],[],[[mp[i] for i,_ in f] for f in fs])
    ul=me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv',BUV[[t for f in fs for _,t in f]].astype('f').ravel())
    me.validate(); 
    for p in me.polygons: p.use_smooth=True
    if offset:
        ns=np.array([x.normal[:] for x in me.vertices]); co=v[ids]+ns*offset
        me.vertices.foreach_set('co',co.astype('f').ravel())
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if sub:
        m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub
    return o
def hair(v,body,mat,root,length,n=9000,seg=.012,lift=.35,comb=(0,0,0),gravity=.22,noise=.12,thick=.00006,seed=1,clump=.5,offs=.004):
    """grow strands from faces for which root(centre)->probability"""
    rng=random.Random(seed)
    dg=bpy.context.evaluated_depsgraph_get(); bvh=BVHTree.FromObject(body,dg)
    me=body.data; fs=[];ws=[]
    for p in me.polygons:
        w=root(p.center,p.normal)
        if w>0: fs.append(p); ws.append(w*p.area)
    picks=rng.choices(fs,ws,k=n); cs=[];pts=[]
    down=Vector((0,0,-1)); combf=comb if callable(comb) else (lambda p,c=Vector(comb):c)
    guides={}
    for p in picks:
        vs=[me.vertices[i].co for i in p.vertices]; a,b=rng.random(),rng.random()
        pos=vs[0].lerp(vs[1],a).lerp(vs[3 if len(vs)>3 else 2].lerp(vs[2],a),b)
        key=tuple(round(x/.012) for x in pos); 
        if key not in guides: guides[key]=Vector([rng.gauss(0,1) for _ in range(3)])*noise
        L=length(pos)*rng.uniform(.75,1.05); k=max(3,int(L/seg)); comb=combf(pos); d=(comb+down*.25); d=(d-p.normal*d.dot(p.normal)).normalized()+p.normal*lift; d.normalize(); line=[pos.copy()]
        off=offs*rng.uniform(.4,2.2); jit=guides[key]*clump+Vector([rng.gauss(0,1) for _ in range(3)])*noise*(1-clump)
        for s in range(k):
            d=(d+down*gravity+jit*.25+comb*max(0,.25-s*.02)).normalized(); pos=pos+d*seg
            c,nn,_,dist=bvh.find_nearest(pos)
            if c is not None:
                inside=(pos-c).dot(nn)<0; o2=min(off,.001+s*.0015)
                if inside or dist<o2: 
                    q=c+nn*o2; d=(q-line[-1]).normalized() if (q-line[-1]).length>1e-5 else d; pos=q
            line.append(pos.copy())
        cs.append(len(line)); pts+=line
    h=bpy.data.hair_curves.new('hair'); h.add_curves(cs)
    h.points.foreach_set('position',np.array(pts,dtype='f').ravel())
    rad=[]
    for c in cs: rad+=[thick*(1-.7*(i/c)**2) for i in range(c)]
    h.points.foreach_set('radius',np.array(rad,dtype='f'))
    o=bpy.data.objects.new('hair',h); bpy.context.collection.objects.link(o); h.materials.append(mat); return o
