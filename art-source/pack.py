import sys,json,os,cv2,numpy as np
from kit import rd
W='/home/claude/web/a/'; GH=dict(hall=((-3.25,1.72,0),(-.95,1.3,0)),study=((-1.75,3.0,0),(-1.0,1.05,0)),dining=((0,5.6,0),(-1.3,1.0,0)),bath=((-1.2,1.62,.28),(-.25,1.35,0)),cellar=((.12,4.7,0),(-.75,1.2,0)))
GAIN=dict(hall=(2.7,1.9,2.2),study=(2.5,1.9,1.4),dining=(2.4,1.3,1.6),bath=(.95,.5,1.6),cellar=(1.7,1.4,.7))
rng=np.random.default_rng(1)
def enc(a,s): return np.clip(((np.maximum(a,0)/(np.maximum(a,0)+s))**(1/2.2))*255+rng.random(a.shape[:2]+(1,))-.5,0,255).astype('u1')
def scale(a): return float(max(np.percentile(a.max(2),99.),.02))
def grab(n,L,sfx=''):
    f=f'exr/{n}{sfx}_{L}.exr'; return rd(os.path.abspath(f))
R={}; test='test' in sys.argv; done=[]
for n in GH:
    full=os.path.exists(f'exr/{n}.json')
    if not full and not test: print('missing',n); continue
    sc=[]
    for L,g in zip(('flash','warm','moon'),GAIN[n]):
        if not full: 
            f=f'exr/{n}_t_{L}.exr' if os.path.exists(f'exr/{n}_t_{L}.exr') else f'exr/{n}_{L}.exr'
            a=rd(os.path.abspath(f)); a=cv2.resize(a,(4096,2048) if L=='flash' else (2048,1024))
        else: a=grab(n,L)
        s=scale(a); 
        if L=='flash': a=a+.35*(a-cv2.GaussianBlur(a,(0,0),1.6)); 
        cv2.imwrite(f'{W}{n}_{L}.jpg',enc(np.maximum(a,0),s),[1,82 if L=='flash' else 86]); sc.append(round(s*g,4))
        if L=='warm':
            t=a[int(a.shape[0]*.3):int(a.shape[0]*.72)]; w=int(t.shape[0]*1.37); x=a.shape[1]//2-w//2; t=t[:,x:x+w]*3.2*g; t=(t*(2.51*t+.03))/(t*(2.43*t+.59)+.14); cv2.imwrite(f'{W}t_{n}.jpg',(np.clip(cv2.resize(t,(300,220)),0,1)**.4545*255).astype('u1'),[1,82])
    B=json.load(open(f'exr/{n}.json')) if full else {}; g=[];gs=[]
    for i in (1,2):
        if full:
            T=[grab(n,L,f'_g{i}') for L in('flash','warm','moon')]; ss=[scale(t) for t in T]; h,w=T[0].shape[:2]; k=min(1,1100/max(h,w)); im=np.vstack([cv2.resize(enc(t,s),(int(w*k),int(h*k)),interpolation=cv2.INTER_AREA) for t,s in zip(T,ss)]); g.append(B[f'g{i}'])
        else: im=np.zeros((300,100,3),'u1'); ss=[1,1,1]; g.append([0,.01,0,.01])
        cv2.imwrite(f'{W}{n}_g{i}.jpg',im,[1,86]); gs.append([round(s*q*(1 if i==1 or j else .3),4) for j,(s,q) in enumerate(zip(ss,GAIN[n]))])
    R[n]=dict(sc=sc,g=g,gs=gs,gp=GH[n]); print(n,R[n])
    # eye level of the ghost for look tests
    for i in(0,1): p=list(GH[n][i]); p[2]+=1.35; R[n]['gp']=[p if j==i else q for j,q in enumerate(R[n]['gp'])]
for k in ['hale','finch','rourke','marsh','pike','widow']: cv2.imwrite(f'{W}{k}.jpg',cv2.imread(f'out/{k}.jpg'),[1,84])
for k in range(8):
    a=cv2.imread(f'out/j{k}.png').astype('f')/255; y,x=np.mgrid[:900,:900]/900.; v=np.clip(1.35-((x-.5)**2+(y-.42)**2)*3.2,.05,1)[...,None]; a=np.clip(a*1.25,0,1)**1.45*v*1.15; a+=rng.normal(0,.03,a.shape[:2]+(1,)); cv2.imwrite(f'{W}j{k}.jpg',(np.clip(a,0,1)*255).astype('u1'),[1,82])
for c in ['clock','book','safe','desk','table','jugs','fuse','chair']:
    if os.path.exists(f'out/c_{c}.png'):
        a=cv2.imread(f'out/c_{c}.png').astype('f')/255; y,x=np.mgrid[:a.shape[0],:a.shape[1]]; y=y/a.shape[0]; x=x/a.shape[1]; v=np.clip(1.25-((x-.5)**2+(y-.5)**2)*1.6,.2,1)[...,None]; m=np.percentile(a,97); a=np.clip(a/m*.8,0,1)*v; a+=rng.normal(0,.018,a.shape[:2]+(1,)); cv2.imwrite(f'{W}c_{c}.jpg',(np.clip(a,0,1)*255).astype('u1'),[1,84])
s=open('/home/claude/web/data.js').read().split('// Render data')[0]; open('/home/claude/web/data.js','w').write(s+'// Render data: layer brightness, ghost image areas, ghost positions\nconst ROOM = '+json.dumps(R)+';\n')
