from common import *
import numpy as np
TAU=math.tau
SHOTS=['3','10','special-2','7']
# backdrop, plate tint, bright accent: read off each wallpaper
PAL=[((.020,.105,.255),(.020,.050,.110),(1,.03,.22)),((.42,.030,.012),(.10,.012,.008),(1,.52,.22)),((.085,.275,.315),(.03,.10,.12),(1,.80,.42)),((.175,.130,.265),(.045,.035,.065),(1,.10,.16))]
SW=[None,(.31,.44),(.47,.60),(.62,.745)]   # when shot i starts to flood in, and is full
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
def which(u):
    """current shot, next shot, mix 0..1"""
    for n,(i,j) in enumerate([(0,1),(1,2),(2,3)]):
        a,b=SW[n+1]
        if u<a: return i,i,0
        if u<b: return i,j,(u-a)/(b-a)
    a,b=.87,.995
    if u<a: return 3,3,0
    if u<b: return 3,0,(u-a)/(b-a)
    return 0,0,0
def explode(u): return ss(.05,.25,u)-ss(.76,.95,u)
def rr(w,d,h,r,m,bev=.012,seg=10,name='rr'):
    """rounded slab, top at z=0"""
    p=[]
    for cx,cy,a0 in((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        for k in range(seg+1): a=math.radians(a0+90*k/seg); p.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    n=len(p); v=[(x,y,0) for x,y in p]+[(x,y,-h) for x,y in p]
    f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); uv=me.uv_layers.new()
    for l in me.loops: x,y,_=v[l.vertex_index]; uv.data[l.index].uv=(x/w+.5,y/d+.5)
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'; me.shade_smooth() if hasattr(me,'shade_smooth') else None; e=o.modifiers.new('n','WEIGHTED_NORMAL')
    return o
def imgnode(nt,path,ext='CLIP'):
    n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(os.path.abspath(path)); n.extension=ext; return n
def decal(path,size,m_name,emis,parent,x,y,z,aspect=1,tint=True):
    m=mat(m_name,(1,1,1),0,.4); nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=imgnode(nt,path)
    nt.links.new(t.outputs['Alpha'],b.inputs['Alpha']); 
    if not tint: nt.links.new(t.outputs['Color'],b.inputs['Base Color']); nt.links.new(t.outputs['Color'],b.inputs['Emission Color'])
    else: b.inputs['Emission Color'].default_value=(1,1,1,1)
    b.inputs['Emission Strength'].default_value=emis
    o=rr(size*aspect,size,.001,.001,m,0); o.parent=parent; o.location=(x,y,z); return o
def wave(m,hot):
    """old colour outside a growing sphere, new one inside, a bright rim between"""
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; g=N('ShaderNodeNewGeometry'); s=N('ShaderNodeVectorMath'); s.operation='DISTANCE'; s.name='wD'; s.inputs[1].default_value=(0,0,1.4)
    f=N('ShaderNodeMapRange'); f.name='wF'; f.interpolation_type='SMOOTHSTEP'; f.inputs[3].default_value=1; f.inputs[4].default_value=0
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.name='wC'; r=N('ShaderNodeValToRGB'); r.name='wR'; e=r.color_ramp.elements; e[0].position=.30; e[0].color=(0,0,0,1); e[1].position=.62; e[1].color=(1,1,1,1); z=e.new(.98); z.color=(0,0,0,1)
    mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.name='wH'; mu.inputs[1].default_value=0; L=nt.links.new
    L(g.outputs['Position'],s.inputs[0]); L(s.outputs['Value'],f.inputs[0]); L(f.outputs[0],mx.inputs['Factor']); L(mx.outputs[2],b.inputs['Base Color']); L(f.outputs[0],r.inputs[0]); L(r.outputs[0],mu.inputs[0]); L(mu.outputs[0],b.inputs['Emission Strength']); m['hot']=hot
def setwave(m,a,b_,rim,k):
    n=m.node_tree.nodes; R=.6+13.5*k; w=.5+1.3*k; n['wC'].inputs[6].default_value=(*a,1); n['wC'].inputs[7].default_value=(*b_,1); on=0<k<1
    n['wF'].inputs[1].default_value=R-w if on else -2; n['wF'].inputs[2].default_value=R if on else -1; n['wH'].inputs[1].default_value=m['hot']*(math.sin(math.pi*k)**.6 if on else 0); n['Principled BSDF'].inputs['Emission Color'].default_value=(*rim,1)
def build(w,h,spp):
    s=reset(w,h,spp,'Khronos PBR Neutral','None'); s.cycles.max_bounces=8; s.cycles.transparent_max_bounces=12; s.cycles.transmission_bounces=6
    M={}
    M['wall']=mat('wall',(.1,.1,.1),0,.75); M['plate']=mat('plate',(.05,.05,.05),.35,.32,Coat_Weight=.35,Coat_Roughness=.12)
    M['acc']=mat('acc',(1,0,0),0,.35,(1,0,0),.7); M['white']=mat('white',(.86,.85,.82),0,.35); M['ink']=mat('ink',(.012,.012,.015),.2,.3)
    M['glass']=mat('glass',(.92,.95,1),0,.16,Transmission_Weight=1,IOR=1.18); M['steel']=mat('steel',(.55,.55,.57),1,.24)
    M['name']=mat('name',(.8,.8,.8),0,.5)
    wave(M['wall'],.55); wave(M['name'],.5)
    # studio sweep
    pr=[(-9,0)]+[(6,0)]; R=3
    pts=[(-14,0),(3.0,0)]+[(3.0+R*math.sin(a),R-R*math.cos(a)) for a in np.linspace(0,math.pi/2,24)[1:]]+[(6.0,16)]
    v=[(x,y,z) for y,z in pts for x in(-22,22)]; f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pts)-1)]
    me=bpy.data.meshes.new('cyc'); me.from_pydata(v,[],f); cyc=bpy.data.objects.new('cyc',me); bpy.context.collection.objects.link(cyc); me.materials.append(M['wall']); me.shade_smooth()
    root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root)
    L=[]
    def layer():
        e=bpy.data.objects.new('L',None); bpy.context.collection.objects.link(e); e.parent=root; L.append(e); return e
    def put(o,p,x,y,z): o.parent=p; o.location=(x,y,z); return o
    PW,PD=3.4,2.0
    # 0 base
    e=layer(); put(rr(PW,PD,.26,.16,M['plate'],.03),e,0,0,0); decal('tex/mark.png',.86,'mk',.62,e,0,-.42,.003,556/482,False)
    put(rr(PW-.5,.02,.05,.009,M['acc'],0),e,0,-PD/2-.0,-.10)
    # 1 distributions
    e=layer(); put(rr(PW,PD,.09,.16,M['plate'],.02),e,0,0,0)
    for i,n in enumerate(['archlinux','cachyos','voidlinux','fedora','nixos']):
        x=(i-2)*.62; put(rr(.52,.52,.11,.12,M['acc'] if i==0 else M['ink'],.02),e,x,0,.11); decal(f'tex/{n}.png',.30,'d'+n,.55,e,x,0,.114)
    for i in range(5): put(rr(.30,.05,.02,.02,M['steel'],0),e,(i-2)*.62,-.62,.012); put(rr(.02,.30,.02,.008,M['steel'],0),e,(i-2)*.62,-.44,.012); put(rr(.02,.36,.02,.008,M['steel'],0),e,(i-2)*.62,.45,.012)
    put(rr(2.9,.02,.02,.008,M['steel'],0),e,0,.63,.012)
    # 2 signed packages
    e=layer(); put(rr(PW,PD,.07,.16,M['plate'],.02),e,0,0,0); pk=[]
    rng=np.random.default_rng(3)
    for ix in range(13):
        for iy in range(7):
            a=rng.random(); o=put(rr(.19,.19,.15,.035,M['acc'] if a<.10 else M['white'] if a<.38 else M['ink'],.012,4),e,(ix-6)*.235,(iy-3)*.235,.15); pk.append((o,ix,iy))
    # 3 compositor: tiled windows
    e=layer(); put(rr(PW,PD,.06,.16,M['glass'],.02),e,0,0,0)
    def win(x,y,w_,d_,acc):
        put(rr(w_,d_,.07,.07,M['ink'],.015),e,x,y,.10); put(rr(w_-.03,.018,.012,.008,M['acc'] if acc else M['steel'],0),e,x,y+d_/2-.035,.108)
        n=int((d_-.25)/.105)
        for k in range(n): l=(w_-.2)*(.35+.6*rng.random()); put(rr(l,.032,.01,.015,M['acc'] if rng.random()<.2 else M['white'],0,4),e,x-w_/2+.09+l/2,y+d_/2-.15-k*.105,.107)
    win(-.80,0,1.58,1.76,1); win(.82,.45,1.52,.86,0); win(.43,-.45,.74,.86,0); win(1.21,-.45,.74,.86,0)
    # 4 shell
    e=layer(); put(rr(PW,PD,.05,.16,M['glass'],.02),e,0,0,0)
    put(rr(1.7,.13,.05,.06,M['ink'],.012),e,0,.86,.06); put(rr(.34,.05,.012,.024,M['acc'],0),e,0,.86,.072)
    for x in(-.7,-.6,-.5,.5,.6,.7): put(rr(.055,.055,.012,.026,M['white'],0),e,x,.86,.072)
    put(rr(1.5,.20,.06,.09,M['ink'],.014),e,0,-.80,.07)
    for i in range(7): put(rr(.13,.13,.03,.035,M['acc'] if i==3 else M['white'],.006),e,(i-3)*.195,-.80,.10)
    put(rr(.92,.62,.06,.09,M['ink'],.014),e,-1.05,.12,.07); eq=[]
    for i in range(12): eq.append((put(rr(.042,.30,.02,.02,M['acc'],0,4),e,-1.05+(i-5.5)*.066,.06,.09),i))
    put(rr(.95,.95,.06,.10,M['white'],.014),e,1.02,0,.07)
    for i in range(35):
        a=i==17; put(rr(.075,.075,.014,.03,M['acc'] if a else M['ink'],0,4),e,1.02+(i%7-3)*.115,.20-(i//7)*.125,.086)
    put(rr(.34,.06,.014,.02,M['ink'],0),e,.76,.36,.086)
    put(rr(.92,.44,.06,.09,M['ink'],.014),e,0-.02,.12,.07); put(rr(.66,.08,.014,.035,M['white'],0),e,-.02,.22,.084)
    for i in range(3): put(rr(.66-.12*i,.034,.012,.015,M['steel'],0),e,-.05-.06*i,.10-.075*i,.083)
    # 5 desktop
    e=layer(); put(rr(PW,PD,.07,.16,M['ink'],.02),e,0,0,0)
    sc=mat('screen',(0,0,0),0,.22); sc.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.22; nt=sc.node_tree; b=nt.nodes['Principled BSDF']; A=imgnode(nt,f'tex/s_{SHOTS[0]}.png'); B=imgnode(nt,f'tex/s_{SHOTS[1]}.png'); A.name='A'; B.name='B'
    ims=[A.image,B.image]+[bpy.data.images.load(os.path.abspath(f'tex/s_{n}.png')) for n in SHOTS[2:]]
    uv=nt.nodes.new('ShaderNodeTexCoord'); vm=nt.nodes.new('ShaderNodeMapping'); vm.inputs['Location'].default_value=(-.5*1.7,-.5,0); vm.inputs['Scale'].default_value=(1.7,1,0)
    ln=nt.nodes.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; mr=nt.nodes.new('ShaderNodeMapRange'); mr.name='wipe'; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'
    nt.links.new(uv.outputs['UV'],vm.inputs[0]); nt.links.new(vm.outputs[0],ln.inputs[0]); nt.links.new(ln.outputs['Value'],mr.inputs[0]); nt.links.new(mr.outputs[0],mx.inputs['Factor'])
    nt.links.new(A.outputs[0],mx.inputs[6]); nt.links.new(B.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.0
    put(rr(PW-.10,PD-.10,.004,.12,sc,0),e,0,0,.004)
    # name on the wall
    cu=bpy.data.curves.new('t','FONT'); cu.body='neur0map'; cu.font=bpy.data.fonts.load(os.path.abspath('fonts/ArchivoX.ttf')); cu.size=2.75; cu.extrude=.05; cu.bevel_depth=.012; cu.align_x='CENTER'; cu.space_character=.96
    t=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(t); t.rotation_euler.x=math.pi/2; t.location=(0,5.90,2.52); cu.materials.append(M['name'])
    k=area((-6,-5,9),(0,0,1.4),3.2,900,(1,.97,.93)); area((7,-3,5),(0,0,1.4),4,260,(.9,.95,1)); area((0,-2,11),(0,5.5,4),6,650)
    r=area((3,4.5,4.5),(0,0,1.5),2.5,260)
    c=cam((0,-13.2,8.6),(0,0,2.02),60)
    return s,root,L,pk,eq,M,ims,c
BASE=[.30,.42,.66,.86,.99,1.12]    # collapsed heights
def mixc(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def pose(S,u):
    s,root,L,pk,eq,M,ims,c=S; e=explode(u)
    root.rotation_euler.z=math.radians(-33+13*math.sin(TAU*(u-.1))); k=1-max(0,min(1,e)); q=1+.20*k; root.scale=(q,q,q); root.location=(0,-.25*k,.12+.62*k+.05*k*math.sin(TAU*2*u))
    for i,l in enumerate(L):
        d=max(0,min(1,e)); l.location.z=BASE[i]+d*(i*.60)+d*.025*math.sin(TAU*(2*u+i*.17)); l.rotation_euler.z=math.radians(d*(i-2.5)*1.1*math.sin(TAU*u))
    for o,ix,iy in pk: o.location.z=.15+.055*e*(1+math.sin(TAU*(4*u)-ix*.55-iy*.35))
    for o,i in eq: o.scale.y=.25+.75*abs(math.sin(TAU*(3*u)+i*1.7)*math.cos(TAU*(2*u)+i*.9))
    i,j,m=which(u); nt=bpy.data.materials['screen'].node_tree; nt.nodes['A'].image=ims[i]; nt.nodes['B'].image=ims[j]
    ms=ss(0,.42,m); rad=ms*1.12; w=nt.nodes['wipe']; w.inputs[1].default_value=rad-.05 if m else -2; w.inputs[2].default_value=rad if m else -1
    p,q=PAL[i],PAL[j]; mo=ss(.12,.5,m); P,A=(mixc(p[n],q[n],mo) for n in(1,2))
    def setc(k,col,em=False):
        b=M[k].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1)
        if em: b.inputs['Emission Color'].default_value=(*col,1)
    kw=max(0,(m-.16)/.84)**1.35; nm=lambda W:tuple(min(1,x*.30+.66) for x in W)
    setwave(M['wall'],p[0],q[0],q[2],kw); setwave(M['name'],nm(p[0]),nm(q[0]),q[2],kw)
    setc('plate',P); setc('acc',A,True); setc('ink',tuple(x*.16+.004 for x in P))
def anchors(S):
    s,root,L,*_,c=S; bpy.context.view_layer.update()
    P=[]
    for l in L:
        for x,y in((1.7,-1.0),(-1.7,-1.0),(1.7,1.0),(-1.7,1.0)): P.append(tuple(l.matrix_world@Vector((x,y,-.03)))+(1,))
    from bpy_extras.object_utils import world_to_camera_view as wc
    return np.array([[*wc(s,c,Vector(p[:3]))[:2]] for p in P]).reshape(len(L),4,2)
if __name__=='__main__':
    import time
    mode=sys.argv[1]; W,H,spp,N=map(int,sys.argv[2:6]); out=sys.argv[6]; os.makedirs(out,exist_ok=True)
    S=build(W,H,spp); fr=range(N) if mode=='all' else [int(x) for x in sys.argv[7:]]
    for i in fr:
        p=os.path.abspath(f'{out}/{i:04d}.png'); u=i/N; pose(S,u); t=time.time()
        ii,j,m=which(u); np.savez(p[:-4],a=anchors(S),e=explode(u),wall=np.array(mixc(PAL[ii][0],PAL[j][0],m)),acc=np.array(mixc(PAL[ii][2],PAL[j][2],m)))
        if not os.path.exists(p): shot(p)
        print('F',i,round(time.time()-t,1),flush=True)
