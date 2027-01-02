import bpy,numpy as np,math,os,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
L=int(sys.argv[1]); MID=(.804+3.607)/2
img=bpy.data.images.load(os.path.abspath('renk.png')); mr=bpy.data.images.load(os.path.abspath('mr.png')); mr.colorspace_settings.name='Non-Color'; img.alpha_mode='CHANNEL_PACKED'
def mat(n,tex=True,alpha=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(k for k in nt.nodes if k.type=='BSDF_PRINCIPLED'); m.use_backface_culling=False
    if not tex: b.inputs['Base Color'].default_value=(.235,.004,.010,1); b.inputs['Roughness'].default_value=.27; b.inputs['Metallic'].default_value=.25; return m
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.links.new(t.outputs[0],b.inputs['Base Color']); u=nt.nodes.new('ShaderNodeTexImage'); u.image=mr; s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(u.outputs[0],s.inputs[0]); nt.links.new(s.outputs['Green'],b.inputs['Roughness']); nt.links.new(s.outputs['Blue'],b.inputs['Metallic'])
    if alpha: nt.links.new(t.outputs[1],b.inputs['Alpha']); m.surface_render_method='BLENDED'
    return m
MT={'Linea':mat('Linea')}
Z=np.load(f'lod{min(L,1)}.npz')
def rot(P): return np.stack([-P[:,1],P[:,0],P[:,2]],1)
def mesh(name,gs,wheel=False):
    V,N,U,F,I=[],[],[],[],[];o=0
    for k,g in enumerate(gs):
        P=Z[g+'_P'].copy()
        if not wheel: P=P-[MID,0,0]
        V.append(rot(P));N.append(rot(Z[g+'_N']));U.append(Z[g+'_U']);F.append(Z[g+'_F']+o);I+=[k]*len(Z[g+'_F']);o+=len(P)
    V,N,U,F=map(np.vstack,(V,N,U,F)); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist()); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',U[F.ravel()].ravel()); me.polygons.foreach_set('use_smooth',[True]*len(F)); 
    for g in gs: me.materials.append(MT['Linea'])
    me.polygons.foreach_set('material_index',I); N=N/np.linalg.norm(N,axis=1,keepdims=True); me.normals_split_custom_set_from_vertices(N.tolist()); return me
def node(n,d=None,p=None,loc=(0,0,0)): o=bpy.data.objects.new(n,d); bpy.context.scene.collection.objects.link(o); o.parent=p; o.location=loc; return o
def deci(o,ratio,weld=0):
    bpy.context.view_layer.objects.active=o
    if weld: w=o.modifiers.new('w','WELD'); w.merge_threshold=weld
    m=o.modifiers.new('d','DECIMATE'); m.ratio=ratio; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); me.validate(); return me
root=node('Linea'); gs=['Govde']
b=node('Govde',mesh('Govde',gs),root); w=mesh('Teker',['Teker'],True)
if L:
    b.data=deci(b,(.50,.125)[L-1],(.0,.004)[L-1]); t=node('t',w); w=deci(t,(.42,.14)[L-1],(.0,.003)[L-1]); bpy.data.objects.remove(t)
def snap(me):   # sadelestirme renk kutularini karistirmasin
    uv=me.uv_layers[0].data
    for p in me.polygons:
        c=[(int(uv[i].uv.x*8),int((1-uv[i].uv.y)*8)) for i in p.loop_indices]
        if all(q[1]<4 for q in c):
            m=max(set(c),key=c.count)
            for i in p.loop_indices: uv[i].uv=((m[0]+.5)/8,1-(m[1]+.5)/8)
        elif any(q[1]<4 for q in c):
            m=next(q for q in c if q[1]<4)
            for i in p.loop_indices: uv[i].uv=((m[0]+.5)/8,1-(m[1]+.5)/8)
if L: snap(b.data); snap(w)
for ax,x in (('On',.804),('Arka',3.607)):
    for sd,s in (('Sag',-1),('Sol',1)):
        a=node(f'Teker_{ax}_{sd}',None,root,(s*.752,x-MID,.328)); d=node(f'Donus_{ax}_{sd}',None,a); m=node(f'Jant_{ax}_{sd}',w,d)
        if s>0: m.rotation_euler=(0,0,math.pi)
tri=lambda me:sum(len(p.vertices)-2 for p in me.polygons); print('LOD',L,'govde',tri(b.data),'teker',tri(w),'toplam',tri(b.data)+4*tri(w))
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'ham{L}.glb'),export_yup=True,export_apply=False,export_animations=False)
