# the links as a keyboard
from common import *
import numpy as np
TAU=math.tau; from hero import decal
BL,PK,INK,WH=(.020,.105,.255),(.80,.012,.13),(.014,.018,.034),(.84,.83,.80)
K=[[('Ryoku','The distribution\nand its desktop',PK),('GlazePKG','Every package you have,\nin one list',INK),('RyoStore','Widgets, plugins and\nlock screens',WH)],
   [('RyoTunes','YouTube, Spotify and\nSoundCloud together',WH),('Ryoni','Agent chats, bot teams\nand scheduled work',INK),('Prowl','Code search that cites\nfile and line',INK)],
   [('Website','web',INK),('Docs','docs',INK),('Discord','discord',WH),('YouTube','youtube',INK),('X','x',INK)],
   [('Install Ryoku','One command on Arch, CachyOS, Void or Fedora, or a signed ISO for a fresh disk',PK)]]
def cap(w,d,h,r,tp,m,seg=10):
    def ring(w,d,r,z):
        p=[]
        for cx,cy,a0 in((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
            for k in range(seg+1): a=math.radians(a0+90*k/seg); p.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
        return p
    v=ring(w,d,r,-h)+ring(w-2*tp,d-2*tp,r,0); n=len(v)//2
    f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    me=bpy.data.meshes.new('k'); me.from_pydata(v,[],f); o=bpy.data.objects.new('k',me); bpy.context.collection.objects.link(o); me.materials.append(m)
    b=o.modifiers.new('b','BEVEL'); b.width=.055; b.segments=4; b.limit_method='ANGLE'; me.shade_smooth(); o.modifiers.new('n','WEIGHTED_NORMAL'); return o
def text(s,f,size,m,par,x,y,z,al='LEFT'):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.font=f; cu.size=size; cu.align_x=al; cu.extrude=.001; cu.space_line=.92; cu.materials.append(m); o=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(o); o.parent=par; o.location=(x,y,z); return o
def build(w,h,spp):
    s=reset(w,h,spp,'Khronos PBR Neutral','None'); s.cycles.max_bounces=5
    bpy.ops.mesh.primitive_plane_add(size=90,location=(0,0,-.62)); bpy.context.object.data.materials.append(mat('wall',BL,0,.72))
    FB=bpy.data.fonts.load(os.path.abspath('fonts/ArchivoX.ttf')); FG=bpy.data.fonts.load(os.path.abspath('fonts/Geo.ttf'))
    keys=[]; mt=lambda n,c,**k: mat(n,c,0,.36,**k); tl=mt('tl',(1,1,1),emit=(1,1,1),estr=.75); td=mt('td',(.004,.005,.010)); td.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0; td.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1
    Y=[1.90,0,-1.75,-3.38]; D=[1.42,1.42,1.12,1.18]
    for r,row in enumerate(K):
        cw=6/len(row)
        for i,(a,b,c) in enumerate(row):
            x=-3+cw*(i+.5); w_=cw-.17; m=mat(f'k{r}{i}',c,0,.34,(PK),0,Coat_Weight=.4,Coat_Roughness=.15)
            o=cap(w_,D[r],.52,.17,.085,m); o.location=(x,Y[r],0); tm=td if c==WH else tl; L=-w_/2+.24
            g=mat(f'g{r}{i}',(.012,.05,.12),0,.6,(1,.03,.22),0); u=cap(w_+.05,D[r]+.05,.02,.2,0,g); u.modifiers.clear(); u.location=(x,Y[r],-.585)
            if r==3: text(a,FB,.31,tm,o,0,.10,.004,'CENTER'); text(b,FG,.165,tm,o,0,-.27,.004,'CENTER')
            elif r<2: text(a,FB,.285,tm,o,L,.20,.004); text(b,FG,.172,tm,o,L,-.14,.004)
            else:
                z=decal(f'tex/{b}.png',.32,f'i{b}',.45 if c!=WH else 0,o,0,.14,.006)
                if c==WH: q=bpy.data.materials[f'i{b}'].node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(.015,.018,.03,1)
                text(a,FG,.178,tm,o,0,-.345,.004,'CENTER')
            keys.append((o,m,g,r,i))
    area((-5,4.5,7),(0,0,0),3,860,(1,.97,.93)); area((5,-4,5),(0,0,0),4,260,(.9,.95,1))
    c=cam((0,-7.82,11),(0,-.80,-.25),50); c.data.type='ORTHO'; c.data.sensor_fit='HORIZONTAL'; c.data.ortho_scale=6.0; return s,keys
ORDER=[0,4,8,11,2,6,1,10,5,11,3,7,9]
def pose(S,u):
    s,keys=S; n=len(ORDER)
    for k in range(len(keys)):
        o,m,g,r,i=keys[k]; t=min((((u-j/n+.5)%1-.5)*n for j,x in enumerate(ORDER) if x==k),key=abs)   # in key slots
        p=max(0,1-abs(t)/.62); p=p*p*(3-2*p); o.location.z=-.20*p; g.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5*max(0,1-abs(t-.15)/1.1)**2
if __name__=='__main__':
    W,H,spp,N=map(int,sys.argv[1:5]); fr=sys.argv[5]; os.makedirs('rk',exist_ok=True); S=build(W,H,spp)
    for i in (range(N) if fr=='all' else [int(fr)]):
        p=os.path.abspath(f'rk/{i:04d}.png'); pose(S,i/N)
        if fr!='all' or not os.path.exists(p): shot(p)
