# wall of real desktops, sliding forever
from common import *
import numpy as np
TAU=math.tau; from hero import rr
SH=['3','10','special-2','7','9','special-1','4','1','special-4','6','5','12','8','11','special-3','desktop-poster','2','special-5']
def build(w,h,spp):
    s=reset(w,h,spp,'Khronos PBR Neutral','None'); s.cycles.max_bounces=4
    bpy.ops.mesh.primitive_plane_add(size=90,location=(0,0,-1.1)); bpy.context.object.data.materials.append(mat('wall',(.035,.17,.40),0,.7))
    ink=mat('ink',(.012,.012,.015),.2,.3); cols=[]
    PW,PH,GX,GY=3.2,1.8,3.62,2.2; n=0
    ms={}
    for k in SH:
        m=mat('s'+k,(0,0,0),0,.14); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(f'tex/s_{k}.png')); b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.95; ms[k]=m
    for c in range(6):
        e=bpy.data.objects.new('c',None); bpy.context.collection.objects.link(e); cols.append(e); e.location=((c-2.5)*GX,0,0)
        for r in range(-6,6):
            k=SH[(c*3+(r%3))%18]
            a=rr(PW,PH,.16,.15,ink,.03); a.parent=e; a.location=(0,r*GY,0); q=rr(PW-.09,PH-.09,.004,.11,ms[k],0); q.parent=e; q.location=(0,r*GY,.004)
    area((-13,3,9),(0,0,0),4,2600,(1,.97,.93)); area((9,-6,8),(0,0,0),6,500,(.9,.95,1))
    c=cam((-2.6,-9.5,9.6),(.1,-.3,-.2),42); c.rotation_euler.rotate_axis('Z',math.radians(-13)); c.data.dof.use_dof=True; c.data.dof.focus_distance=13.2; c.data.dof.aperture_fstop=.55
    return s,cols,GY
def pose(S,u):
    s,cols,GY=S
    for i,e in enumerate(cols):
        d=1 if i%2 else -1; e.location.y=d*u*3*GY+(0 if d<0 else -1.5*GY)+(.5*GY if i%2 else 0); e.location.z=.16*math.sin(TAU*u+i*1.1)
if __name__=='__main__':
    W,H,spp,N=map(int,sys.argv[1:5]); fr=sys.argv[5]; os.makedirs('rs',exist_ok=True); S=build(W,H,spp)
    for i in (range(N) if fr=='all' else [int(fr)]):
        p=os.path.abspath(f'rs/{i:04d}.png'); pose(S,i/N)
        if fr!='all' or not os.path.exists(p): shot(p)
