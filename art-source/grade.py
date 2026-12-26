import cv2,numpy as np
o=[]
for k in ['hale','finch','rourke','marsh','pike','widow']:
    a=cv2.imread(f'out/p_{k}.png')[55:505,60:420].astype('f')/255
    h,w=a.shape[:2]; y,x=np.mgrid[:h,:w]; v=np.clip(1.25-((x/w-.5)**2*2.2+(y/h-.42)**2*2.6),.12,1)[...,None]
    g=a.mean(2,keepdims=True); a=(a*.72+g*.28*np.array([.82,.95,1.1]))*v
    a=np.clip(a*1.45,0,1)**1.12; a+=np.random.default_rng(1).normal(0,.022,(h,w,1))
    a=cv2.resize(np.clip(a*255,0,255).astype('u1'),(480,600),interpolation=cv2.INTER_CUBIC); cv2.imwrite(f'out/{k}.jpg',a,[1,86]); o.append(a)
cv2.imwrite('/tmp/s.png',np.hstack(o))
