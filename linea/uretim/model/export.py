import bpy,sys,os
k,out=sys.argv[1],os.path.abspath('fiat-linea.'+sys.argv[1])
bpy.ops.wm.open_mainfile(filepath='car.blend')
if k=='fbx': bpy.ops.export_scene.fbx(filepath=out,apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='OFF')
if k=='obj': bpy.ops.wm.obj_export(filepath=out,export_materials=True,path_mode='STRIP')
if k=='glb': bpy.ops.export_scene.gltf(filepath=out)
bpy.ops.wm.read_factory_settings(use_empty=True)
{'fbx':lambda:bpy.ops.import_scene.fbx(filepath=out),'obj':lambda:bpy.ops.wm.obj_import(filepath=out),'glb':lambda:bpy.ops.import_scene.gltf(filepath=out)}[k]()
ms=[o for o in bpy.data.objects if o.type=='MESH']; bpy.context.view_layer.update()
from mathutils import Vector
P=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
print('KONTROL',k,'nesne',len(ms),'yuz',sum(len(o.data.polygons) for o in ms),'malzeme',len(bpy.data.materials),'boyut',[round(max(p[i] for p in P)-min(p[i] for p in P),3) for i in range(3)],os.path.getsize(out)//1024,'KB')
