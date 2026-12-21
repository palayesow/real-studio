"""REAL Studio — inspect a legally obtained local demo asset in Blender.
Run in isolated workspace, no autoexec, on copies:
blender -b --disable-autoexec --python inspect_asset15.py -- model.glb report.json
This is a technical audit, not legal or visual certification. No remote downloads.
"""
import bpy,sys,json,os
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];p=Path(args[0]).resolve();out=Path(args[1]);bpy.ops.wm.read_factory_settings(use_empty=True)
e=p.suffix.lower()
if e=='.blend':bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
elif e in ('.glb','.gltf'):bpy.ops.import_scene.gltf(filepath=str(p))
elif e=='.fbx':bpy.ops.import_scene.fbx(filepath=str(p))
elif e=='.obj':bpy.ops.wm.obj_import(filepath=str(p))
else:raise ValueError('Supported formats: BLEND, GLB, GLTF, FBX, OBJ')
objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
if not objs:raise RuntimeError('No renderable geometry')
tri=0;verts=0;uv_missing=[];material_missing=[];mesh_details=[];bounds=[]
for o in objs:
 me=o.data;me.calc_loop_triangles();tri+=len(me.loop_triangles);verts+=len(me.vertices)
 if not me.uv_layers:uv_missing.append(o.name)
 if not me.materials:material_missing.append(o.name)
 bounds.extend([o.matrix_world@Vector(v) for v in o.bound_box])
 mesh_details.append({'name':o.name,'triangles':len(me.loop_triangles),'uv_layers':len(me.uv_layers),'materials':[m.name for m in me.materials if m]})
images=[]
for im in bpy.data.images:
 if im.source not in ('FILE','TILED','SEQUENCE','MOVIE'):continue
 path=bpy.path.abspath(im.filepath,library=im.library)
 images.append({'name':im.name,'packed':bool(im.packed_file),'external_exists':os.path.isfile(path),'resolution':list(im.size),'colorspace':im.colorspace_settings.name})
mins=[min(v[i] for v in bounds) for i in range(3)];maxs=[max(v[i] for v in bounds) for i in range(3)]
materials=[]
for mat in bpy.data.materials:
 nodes=list(mat.node_tree.nodes) if mat.use_nodes and mat.node_tree else []
 materials.append({'name':mat.name,'principled':any(n.type=='BSDF_PRINCIPLED' for n in nodes),'image_texture_count':sum(n.type=='TEX_IMAGE' for n in nodes),'normal_map':any(n.type=='NORMAL_MAP' for n in nodes)})
r={'file':p.name,'file_bytes':p.stat().st_size,'format':e,'blender_version':bpy.app.version_string,'mesh_objects':len(objs),'vertices':verts,'triangles':tri,'scene_units':bpy.context.scene.unit_settings.system,'scene_unit_scale':bpy.context.scene.unit_settings.scale_length,'bbox_size_scene_units':[round(maxs[i]-mins[i],4) for i in range(3)],'mesh_missing_uv':uv_missing,'mesh_missing_material':material_missing,'textures':images,'external_texture_missing':[x['name'] for x in images if not x['packed'] and not x['external_exists']],'materials':materials,'actions':len(bpy.data.actions),'armatures':len([o for o in bpy.context.scene.objects if o.type=='ARMATURE']),'object_details':mesh_details,'not_certified':['license','physical accuracy','artistic fit','PBR calibration','animated part separation','render speed','UV overlap','seller claims']}
out.write_text(json.dumps(r,indent=2,ensure_ascii=False));print('INSPECTION_OK',len(objs),tri,flush=True)
