import actors as A
from kit import *
for k,(m,hd) in enumerate([(.15,(16,0,8)),(.75,(6,8,-4)),(1.15,(-4,-14,6))]): A.ghost_build(f'/tmp/j{k}.blend',m,hd,arms=((-60-k*8,34,20),(-64-k*8,-32,-18)),lower=((-24,0,0),(-20,0,0)))
n=0
for k,cs in enumerate([(1.55,1.25),(.95,.72,.56),(.47,.40,.36)]):
    reset(); e=A.add(f'/tmp/j{k}.blend',(0,0,0),rot=0,scale=1.); bpy.context.view_layer.update()
    aim(area((-.7,-1.0,2.0),(0,0,0),.25,26,(.7,.83,1)),(0,-.1,1.47)); aim(area((.8,.1,1.6),(0,0,0),.3,16,(1,.45,.2)),(0,-.1,1.47)); aim(area((.15,-1.1,1.0),(0,0,0),.2,7,(.9,.95,1)),(0,-.1,1.45))
    for d in cs: c=cam((.02,-.1-d,1.46-.03*n/8),(0.0+.004*n,-.1,1.45-.0025*n),36); c.rotation_euler[1]+=(-1)**n*.03*n/4; still(f'out/j{n}.png',900,900,14); n+=1
