import bpy,sys,math
from mathutils import Vector
a=sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); view,out,W,H,S=a[1],a[2],int(a[3]),int(a[4]),int(a[5]); TH=int(a[6]) if len(a)>6 else 1
sc=bpy.context.scene; 
def L(n,d): o=bpy.data.objects.new(n,d); sc.collection.objects.link(o); return o
def aim(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
me=bpy.data.meshes.new('zemin'); me.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); g=bpy.data.materials.new('zemin'); g.use_nodes=True; b=next(k for k in g.node_tree.nodes if k.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(.045,.045,.05,1); b.inputs['Roughness'].default_value=.55; me.materials.append(g)
nt=g.node_tree; mo_=next(k for k in nt.nodes if k.type=='OUTPUT_MATERIAL'); mx=nt.nodes.new('ShaderNodeMixShader'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(.030,.030,.034,1)
ge=nt.nodes.new('ShaderNodeNewGeometry'); ds=nt.nodes.new('ShaderNodeVectorMath'); ds.operation='DISTANCE'; ds.inputs[1].default_value=(2.3,0,0); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=3.2; mr.inputs[2].default_value=9; mr.interpolation_type='SMOOTHSTEP'
k=nt.links.new; k(ge.outputs['Position'],ds.inputs[0]); k(ds.outputs['Value'],mr.inputs[0]); k(mr.outputs[0],mx.inputs[0]); k(b.outputs[0],mx.inputs[1]); k(em.outputs[0],mx.inputs[2]); k(mx.outputs[0],mo_.inputs[0])
if view!='top': L('zemin',me)
def area(loc,tg,e,sx,sy,c=(1,1,1)):
    l=bpy.data.lights.new('isik','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=c; o=L('isik',l); o.location=loc; aim(o,tg); o.visible_camera=False
    l.use_nodes=True; nt=l.node_tree; E=next(k for k in nt.nodes if k.type=='EMISSION'); N=nt.nodes.new; K=nt.links.new
    g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); K(g.outputs['Parametric'],sp.inputs[0]); lp=N('ShaderNodeLightPath'); last=None
    for ax,w in (('X',.18),('Y',.38)):
        a=N('ShaderNodeMath'); a.operation='PINGPONG'; a.inputs[1].default_value=.5; K(sp.outputs[ax],a.inputs[0]); m=N('ShaderNodeMapRange'); m.interpolation_type='SMOOTHSTEP'; m.inputs[1].default_value=0; m.inputs[2].default_value=w; K(a.outputs[0],m.inputs[0])
        if last is None: last=m.outputs[0]
        else: t=N('ShaderNodeMath'); t.operation='MULTIPLY'; K(last,t.inputs[0]); K(m.outputs[0],t.inputs[1]); last=t.outputs[0]
    i=N('ShaderNodeMath'); i.operation='SUBTRACT'; i.inputs[0].default_value=1.5; i.use_clamp=False; q=N('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=1.5; K(lp.outputs['Is Camera Ray'],q.inputs[0]); K(q.outputs[0],i.inputs[1])
    t=N('ShaderNodeMath'); t.operation='MULTIPLY'; K(last,t.inputs[0]); K(i.outputs[0],t.inputs[1]); K(t.outputs[0],E.inputs['Strength']); return o
area((2.3,0,5.5),(2.3,0,0),210,6,1.8); area((-4.5,-5.5,3.2),(1.2,0,.6),120,5,1.2); area((3.5,-7,2.6),(2.5,0,.6),120,7,.9); area((3,7,3),(2.3,0,.6),90,7,1); area((9.5,-1.5,3),(4,0,.6),130,4,1.0); area((-6,2.5,2.5),(0,0,.6),90,4,1)
import os
for i,o in enumerate([o for o in sc.collection.objects if o.type=='LIGHT']): o.hide_render=str(i) in os.environ.get('OFF','')
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=next(k for k in w.node_tree.nodes if k.type=='BACKGROUND'); bg.inputs[0].default_value=(.030,.030,.034,1); bg.inputs[1].default_value=1.0
c=L('cam',bpy.data.cameras.new('c')); sc.camera=c
V=dict(hero=((-5.6,-5.25,1.95),(2.02,-.05,.64),74),wire=((-5.6,-5.25,1.95),(2.02,-.05,.64),74),front=((-14,0,1.0),(0,0,.74),None),rear=((18,0,1.0),(0,0,.74),None),side=((2.28,-16,.76),(2.28,0,.76),None),top=((2.28,0,16),(2.28,0,0),None),rq=((9.4,-5.6,1.9),(2.5,-.05,.66),62),
 nose=((-2.6,-2.3,1.2),(.35,-.35,.62),62),tail=((7.4,-2.3,1.35),(4.2,-.35,.75),62),wheel=((.2,-3.2,.75),(.95,-.85,.5),70),badge=((-1.2,-.12,.72),(.06,0,.67),70),lamp=((-1.0,-1.25,.95),(.25,-.58,.75),75),tl=((5.9,-1.5,1.1),(4.4,-.5,.88),75),door=((1.9,-3.6,1.1),(2.2,-.85,.72),45),cab=((.2,-4.2,1.5),(2.0,-.5,1.05),75))
p,tg,f=V[view]; c.location=p; aim(c,tg)
if view=='top': c.rotation_euler=(0,0,0)
if f: c.data.lens=f
elif view in('front','rear'): c.data.lens=36/2.25*abs(p[0]-(0 if view=='front' else 4.5)); 
else: c.data.type='ORTHO'; c.data.ortho_scale=4.9
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=S; cy.use_denoising=True; cy.denoising_prefilter='FAST'; cy.max_bounces=8; cy.transparent_max_bounces=12; cy.caustics_reflective=False; cy.caustics_refractive=False
sc.render.threads_mode='FIXED'; sc.render.threads=TH; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.5

cm=bpy.data.materials['Cam']; nt=cm.node_tree; pb=next(k for k in nt.nodes if k.type=='BSDF_PRINCIPLED'); mo=next(k for k in nt.nodes if k.type=='OUTPUT_MATERIAL'); tb=nt.nodes.new('ShaderNodeBsdfTransparent'); tb.inputs[0].default_value=(.3,.3,.3,1); ge=nt.nodes.new('ShaderNodeNewGeometry'); mx=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(ge.outputs['Backfacing'],mx.inputs[0]); nt.links.new(pb.outputs[0],mx.inputs[1]); nt.links.new(tb.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],mo.inputs[0])
if view=='wire':
    dk=bpy.data.materials.new('dk'); dk.use_nodes=True; b_=next(k for k in dk.node_tree.nodes if k.type=='BSDF_PRINCIPLED'); b_.inputs['Base Color'].default_value=(.030,.030,.034,1); b_.inputs['Roughness'].default_value=.8
    wh=bpy.data.materials.new('wh'); wh.use_nodes=True; nt=wh.node_tree; e_=nt.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value=(.62,.64,.68,1); nt.links.new(e_.outputs[0],next(k for k in nt.nodes if k.type=='OUTPUT_MATERIAL').inputs[0])
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.name.startswith('zemin'): continue
        if o.users_collection[0].name=='Ic' or 'Yazi' in o.name: o.hide_render=o.users_collection[0].name!='Ic'
        o.data.materials.clear(); o.data.materials.append(dk); o.data.materials.append(wh)
        if o.users_collection[0].name!='Ic': m=o.modifiers.new('w','WIREFRAME'); m.thickness=.0026; m.use_replace=False; m.material_offset=1; m.use_even_offset=False; m.offset=.6
if out.endswith('.blend'):
    sc.render.threads_mode='AUTO'; sc.cycles.samples=128; sc.render.filepath='//'; bpy.ops.wm.save_as_mainfile(filepath=out,compress=True); sys.exit()
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
