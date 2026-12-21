"""Local Cycles renderer. Reuses V17 scene generator; never ships marketplace meshes."""
import bpy,math,sys,time,bmesh,os,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];variant=args[1];n=int(args[2]);w=int(args[3]);samples=int(args[4])
# Reuse scene construction verbatim, stop short of raster export.
exec(compile((R/'export_pro17.py').read_text().split('# material/texture attributes')[0],str(R/'export_pro17.py'),'exec'))
S=bpy.context.scene
# PBR texture maps in Blender, not just raster renderer
for m in bpy.data.materials:
 if not m.use_nodes:continue
 bs=m.node_tree.nodes.get('Principled BSDF')
 if not bs:continue
 if m.name.startswith('M_'):
  folder=R/'ground/textures'/m.name.removeprefix('M_')
  for suffix,socket in [('BaseColor','Base Color'),('Metallic','Metallic'),('Roughness','Roughness'),('Normal','Normal')]:
   files=list(folder.glob('*'+suffix+'*'))
   if not files:continue
   tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(files[0]),check_existing=True)
   if suffix!='BaseColor':tex.image.colorspace_settings.name='Non-Color'
   if suffix=='Normal':
    norm=m.node_tree.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.65;m.node_tree.links.new(tex.outputs['Color'],norm.inputs['Color']);m.node_tree.links.new(norm.outputs['Normal'],bs.inputs[socket])
   else:m.node_tree.links.new(tex.outputs['Color'],bs.inputs[socket])
 # Physically scaled procedural texture for construction material, no made-up photographic map
 elif any(q in m.name.lower() for q in ['steel','concrete','wall','shell_red','bearing','rail','floor']):
  nd=m.node_tree.nodes;ln=m.node_tree.links;coord=nd.new('ShaderNodeTexCoord');noise=nd.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=125 if 'steel' in m.name else 58;noise.inputs['Detail'].default_value=2
  ln.new(coord.outputs['Object'],noise.inputs['Vector']);bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.20;bump.inputs['Distance'].default_value=.012 if 'concrete' in m.name else .0025;ln.new(noise.outputs['Fac'],bump.inputs['Height']);ln.new(bump.outputs['Normal'],bs.inputs['Normal'])
  if not bs.inputs['Base Color'].is_linked:
   c=bs.inputs['Base Color'].default_value[:];ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=tuple(v*.72 for v in c[:3])+(1,);ramp.color_ramp.elements[1].color=tuple(min(1,v*1.15) for v in c[:3])+(1,);ln.new(noise.outputs['Fac'],ramp.inputs[0]);ln.new(ramp.outputs['Color'],bs.inputs['Base Color'])
# Small bevels on generated rectangular rail/steel primitives (not imported objects).
bpy.ops.object.select_all(action='DESELECT')
for o in list(S.objects):
 if o.type=='MESH' and len(o.data.vertices)==8 and max(o.dimensions)<18 and min(o.dimensions)>.025:
  bpy.context.view_layer.objects.active=o;o.select_set(True)
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  o.select_set(False);mod=o.modifiers.new('edge highlight','BEVEL');mod.width=.008;mod.segments=2
# clear stale selection
bpy.ops.object.select_all(action='DESELECT')
def area(name,p,target,power,size,color=(1,1,1),sy=None):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='RECTANGLE';data.size=size;data.size_y=sy or size;data.color=color;o=bpy.data.objects.new(name,data);S.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
if mode in ('hall','rollers'):
 S.world=bpy.data.worlds.new('indoor');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.22,.28,.38,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.13
 for x in ([-4,4] if mode=='hall' else [0]):
  for y in (-2,2):area('overhead soft industrial', (x,y,3.7 if mode=='rollers' else 5.08),(x,0,0),260 if mode=='rollers' else 800,3,(.87,.94,1),.5)
 area('warm side practical',(1,-2.8,2.9),(0,0,.8),100,2,(1,.75,.48),1)
 for m in bpy.data.materials:
  if m.name=='light strips':
   bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.72,.83,1,1);bs.inputs['Emission Strength'].default_value=3
else:
 S.world=bpy.data.worlds.new('airfield sky');S.world.use_nodes=True;nd=S.world.node_tree.nodes;sky=nd.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(36);sky.sun_rotation=math.radians(125);S.world.node_tree.links.new(sky.outputs['Color'],nd['Background'].inputs[0]);nd['Background'].inputs['Strength'].default_value=.35
 area('sky fill',(1,-6,8),(0,0,1),1500,8,(.85,.91,1))
# Cutaway from the exact same LD3 exterior. Remove camera-facing upper panel of mesh,
# add representative bags; explicit illustration, not a real loading plan.
if variant=='uld_cut':
 o=bpy.data.objects['LD3Container'];bpy.context.view_layer.update()
 sys.path.insert(0,str(R))
 from cutaway19 import section_mesh
 retained,qa=section_mesh(o,(0,-.55,1.15),(0,1,0),name='LD3Container_SECTION')
 print('CUTAWAY_ULD',json.dumps(qa),flush=True)
 bpy.data.objects.remove(o,do_unlink=True)
 with bpy.data.libraries.load(str(R/'kit_import.blend'),link=False) as (src,dst):dst.objects=[k for k in src.objects if k.startswith(('BAG_Hardshell_Large_Red','BAG_Hardshell_Cabin_Navy','BAG_Hardshell_Medium_Silver'))]
 for obj in dst.objects:S.collection.objects.link(obj)
 bpy.context.view_layer.update()
 for prefix in ['BAG_Hardshell_Large_Red','BAG_Hardshell_Cabin_Navy','BAG_Hardshell_Medium_Silver']:
  parts=[o for o in dst.objects if o.name.startswith(prefix)];pts=[o.matrix_world@Vector(c) for o in parts for c in o.bound_box]
  pivot=Vector([(min(p[i] for p in pts)+max(p[i] for p in pts))/2 for i in (0,1)]+[min(p.z for p in pts)])
  positions={'BAG_Hardshell_Large_Red':(-.32,.03,.77),'BAG_Hardshell_Cabin_Navy':(.39,.03,.77),'BAG_Hardshell_Medium_Silver':(-.32,.03,1.056)}
  for a in parts:a.location-=pivot;a.location+=Vector(positions[prefix])
 # thin orange outline identifies the illustrative opening
 edge=mat('cut indicator',(.9,.24,.035),.4,.2)
 for x in (-.77,.77):cube('cut edge',(x,-.55,1.48),(.022,.026,1.45),edge)
 cube('cut top',(0,-.55,2.30),(1.52,.025,.024),edge)
# Optional raster fallback uses the actual sectioned mesh and same PBR maps.
if n==0:
 bpy.context.view_layer.update()
 mode='uld_cut19'
 src=(R/'export_pro17.py').read_text().split('# material/texture attributes')[1]
 exec(compile('# material/texture attributes'+src,str(R/'export_pro17.py'),'exec'))
 raise SystemExit(0)
# camera and animation
camd=bpy.data.cameras.new('documentary camera');cam=bpy.data.objects.new('documentary camera',camd);S.collection.objects.link(cam);S.camera=cam;camd.lens=39 if mode=='rollers' else 37
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=samples;S.cycles.use_denoising=False;S.cycles.max_bounces=3;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=2;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.2;S.cycles.adaptive_min_samples=2;S.cycles.seed=15;S.cycles.use_animated_seed=False
S.render.resolution_x=w;S.render.resolution_y=w*9//16;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.threads_mode='FIXED';S.render.threads=int(__import__('os').environ.get('REAL_THREADS','4'));S.render.use_persistent_data=True
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-1.1 if mode in ('hall','rollers') else -.5
bag=[(o,o.location.copy()) for o in S.objects if o.get('moving_group')==1];rollers=[(o,o.matrix_world.copy()) for o in S.objects if int(o.get('moving_group',0))>=100]
from mathutils import Matrix
out=R/'v19'/variant;out.mkdir(parents=True,exist_ok=True)
for i in range(n):
 if (out/f'{i:04d}.png').is_file():continue
 t=i/max(n-1,1) if n>1 else .5
 if mode=='rollers':
  x=-.9+1.8*t
  for o,p in bag:o.location=p+Vector((x,0,.65))
  for o,m in rollers:
   cx=(int(o['moving_group'])-100-22)*.145;c=Vector((cx,0,.6));o.matrix_world=Matrix.Translation(c)@Matrix.Rotation(1.8*t/.07,4,'Y')@Matrix.Translation(-c)@m
  eye=(x-1.25,-1.48,1.51);target=(x+.15,0,.77)
 elif mode=='hall':
  x=-3.03+2.42*t
  for o,p in bag:o.location=p+Vector((x,0,.62))
  eye=(x-2.2,-1.8,1.66);target=(x+.6,0,.78)
 else:
  eye=(3.0-.2*t,-4.2,2.75);target=(0,0,1.14)
 cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 bpy.context.view_layer.update();S.render.filepath=str(out/f'{i:04d}.png');a=time.time();bpy.ops.render.render(write_still=True);print('CYCLES_FRAME',variant,i,round(time.time()-a,2),flush=True)
