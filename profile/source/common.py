import bpy, math, sys, os
from mathutils import Vector
def reset(w,h,spp=64,view='AgX',look='AgX - Medium High Contrast'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'; p.get_devices()
    for d in p.devices: d.use=(d.type=='OPTIX')
    s.cycles.device='GPU'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.denoiser='OPTIX'
    s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=0.02
    s.render.use_persistent_data=True
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100
    s.view_settings.view_transform=view
    try: s.view_settings.look=look
    except Exception as e: print(e)
    s.render.image_settings.file_format='PNG'
    w_=bpy.data.worlds.new('w'); s.world=w_; w_.use_nodes=True
    w_.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
    return s
def mat(name,col=(.8,.8,.8),metal=0,rough=.4,emit=None,estr=0,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=estr
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    return m
def look(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(loc,tgt,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); o.location=loc; bpy.context.collection.objects.link(o); look(o,tgt); return o
def cam(loc,tgt,lens=50):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=loc
    bpy.context.collection.objects.link(o); look(o,tgt); bpy.context.scene.camera=o; return o
def scan(path,height=2.0,fwd='NEGATIVE_Z',up='Y'):
    before=set(bpy.data.objects); (bpy.ops.wm.stl_import if path.lower().endswith('stl') else bpy.ops.wm.obj_import)(filepath=path,forward_axis=fwd,up_axis=up)
    o=[x for x in bpy.data.objects if x not in before]
    bpy.ops.object.select_all(action='DESELECT')
    for x in o: x.select_set(True)
    bpy.context.view_layer.objects.active=o[0]
    if len(o)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    me=o.data; import numpy as np
    n=len(me.vertices); a=np.empty(n*3,dtype=np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    lo,hi=a.min(0),a.max(0); k=height/(hi-lo)[2]; a=(a-np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]))*k
    me.vertices.foreach_set('co',a.ravel()); me.update(); print(path.split('/')[-1],n,(hi-lo)*k)
    for p in me.polygons: break
    me.shade_smooth(); me.materials.clear(); return o
def shot(path): 
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
