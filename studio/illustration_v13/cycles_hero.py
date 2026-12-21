"""Open physical materials and Cycles lighting on procedural geometry. Generic explanatory reconstruction.
Launch: blender -b -t 4 --python cycles_hero.py -- mode
"""
import bpy,numpy as np,json,sys,math
from mathutils import Vector,Matrix
from pathlib import Path
R=Path(__file__).resolve().parent;mode=sys.argv[sys.argv.index('--')+1]
z=np.load(R/(mode+'_scene.npz'));d=json.loads(str(z['desc']))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=10;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.075;scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=3;scene.cycles.transmission_bounces=2
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=50
scene.render.image_settings.file_format='PNG';scene.render.filepath=str(R/(mode+'_hero.png'))
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0.35
world=bpy.data.worlds.new('Industrial ambient');scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.48,.55,.63,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.26
mats={}
def mat(color,kind):
 color=tuple(float(x) for x in color);key=(*color,kind)
 if key in mats:return mats[key]
 m=bpy.data.materials.new('REAL13 '+str(key));m.use_nodes=True;m.diffuse_color=(*color,1);n=m.node_tree.nodes;link=m.node_tree.links;bs=n.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Metallic'].default_value=.81 if kind==1 else .0;bs.inputs['Roughness'].default_value=.25 if kind in (1,4) else .58
 if kind==2:bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=3
 if kind==4:bs.inputs['Coat Weight'].default_value=.50;bs.inputs['Coat Roughness'].default_value=.22
 if kind==5:bs.inputs['Roughness'].default_value=.24;bs.inputs['Metallic'].default_value=.25
 if kind!=2:
  tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=95 if kind in (1,4) else 28;tex.inputs['Detail'].default_value=2;tex.inputs['Roughness'].default_value=.72
  coord=n.new('ShaderNodeTexCoord');link.new(coord.outputs['Object'],tex.inputs['Vector']);bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16 if kind==1 else .24;bump.inputs['Distance'].default_value=.014 if kind in (1,4) else .033;link.new(tex.outputs['Fac'],bump.inputs['Height']);link.new(bump.outputs['Normal'],bs.inputs['Normal'])
  rr=n.new('ShaderNodeMapRange');rr.inputs['To Min'].default_value=.18 if kind in (1,4) else .44;rr.inputs['To Max'].default_value=.36 if kind in (1,4) else .72;link.new(tex.outputs['Fac'],rr.inputs[0]);link.new(rr.outputs[0],bs.inputs['Roughness'])
 mats[key]=m;return m
cache={}
def mesh_for(name,tint=None):
 key=(name,tuple(tint) if tint else None)
 if key in cache:return cache[key]
 a=z[name];nf=len(a)//3
 # Triangle mesh, retain original authored custom normals including smooth cylinder faces.
 mesh=bpy.data.meshes.new(name);mesh.vertices.add(len(a));mesh.vertices.foreach_set('co',np.ascontiguousarray(a[:,:3]).ravel())
 mesh.loops.add(len(a));mesh.loops.foreach_set('vertex_index',np.arange(len(a),dtype=np.int32))
 mesh.polygons.add(nf);mesh.polygons.foreach_set('loop_start',np.arange(0,len(a),3,dtype=np.int32));mesh.polygons.foreach_set('loop_total',np.full(nf,3,np.int32))
 cols=a[::3,6:].copy()
 if tint is not None:cols[cols[:,3]==4,:3]=tint
 unique,idx=np.unique(cols,axis=0,return_inverse=True)
 for c in unique:mesh.materials.append(mat(c[:3],int(c[3]+.1)))
 mesh.polygons.foreach_set('material_index',idx.astype(np.int32));mesh.polygons.foreach_set('use_smooth',np.ones(nf,dtype=bool));mesh.update()
 try:mesh.normals_split_custom_set_from_vertices(a[:,3:6].tolist())
 except Exception as e:print('normal fallback',e)
 cache[key]=mesh;return mesh
def obj(name,matrix,tint=None):
 o=bpy.data.objects.new(name,mesh_for(name,tint));scene.collection.objects.link(o);o.matrix_world=Matrix(matrix);return o
obj(d['scene'],np.eye(4).tolist())
for n,m,tint in d['items']:obj(n,m,tint)
def area(name,p,look,power,size,color=(1,1,1),size_y=None):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='RECTANGLE';data.size=size;data.size_y=size_y or size;data.color=color
 o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(look)-o.location).to_track_quat('-Z','Y').to_euler();return o
target=np.array(d['target']);eye=np.array(d['eye'])
if mode in ('pov','follow','network','sort','hook'):
 for x in range(-12,13,4):
  for y in [-4,2,6]:area('Overhead luminous strip',(x,y,5.35),(x,y,0),425,3.0,(.92,.96,1),.32)
 area('Camera fill',tuple(eye+[0,0,1]),tuple(target),380,4,(.88,.94,1))
elif mode.startswith('scan'):
 area('Key',(-3,-4,6),(0,0,1),1400,5,(1,.91,.78),2)
 area('Fill',(2,-1,5),(0,0,1),900,4,(.74,.88,1),1.5)
 area('Rim',(0,4,6),(0,0,1),1800,4,(.83,.92,1))
else:
 area('Key',(-8,-12,14),tuple(target),8500,14,(1,.91,.80))
 area('Fill',(8,-7,10),tuple(target),4500,9,(.78,.88,1))
 area('Rim',(-3,8,15),tuple(target),6500,12,(.83,.91,1))
# Ground plane extending past geometry for open-cutaway models.
if mode in ('scanner','scanreveal','load','plane','sort','network','release'):
 bpy.ops.mesh.primitive_plane_add(size=160,location=(0,0,-.31));bpy.context.object.data.materials.append(mat((.095,.11,.12),0))
camdata=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camdata);scene.collection.objects.link(cam);scene.camera=cam;cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camdata.lens=d['lens']*18;camdata.clip_end=200
scene.render.film_transparent=False
bpy.ops.wm.save_as_mainfile(filepath=str(R/(mode+'_hero.blend')))
bpy.ops.render.render(write_still=True)
