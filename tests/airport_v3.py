import bpy, math, os
from mathutils import Vector
from pathlib import Path
out=Path("airport-v3").resolve();out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
def mat(name,color,metal=0,rough=.4):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1);p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
 return m
steel=mat("Brushed steel",(.32,.38,.43),.8);rubber=mat("Rubber",(.035,.04,.045),0,.75);red=mat("Red polycarbonate",(.48,.025,.018),.15,.27);floor=mat("Concrete",(.24,.26,.28),0,.8);yellow=mat("Safety yellow",(.85,.48,.025))
def box(name,loc,size,m,bevel=.02):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new("Rounded edges","BEVEL");b.width=bevel;b.segments=3;o.modifiers.new("Normals","WEIGHTED_NORMAL")
 return o
box("Floor",(0,0,-.15),(18,10,.3),floor)
for x in range(-8,9,4):
 for y in [-4,4]:box("Column",(x,y,2.5),(.22,.22,5),steel)
 box("Roof beam",(x,0,4.9),(.2,8,.25),steel)
for y in [0,2.5]:
 box("Belt",(0,y,1),(12,1.05,.12),rubber)
 for side in [-1,1]:box("Rail",(0,y+side*.59,.94),(12,.08,.24),steel)
 for x in range(-5,6,2):
  for side in [-1,1]:box("Support",(x,y+side*.42,.45),(.12,.12,.9),steel)
 for x in [-5.8,5.8]:
  bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.10,depth=1.05,location=(x,y,.95),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(steel)
bag=bpy.data.objects.new("Persistent suitcase",None);s.collection.objects.link(bag)
def part(name,loc,size,m,b=.02):
 o=box(name,loc,size,m,b);o.parent=bag;return o
part("Shell",(0,0,.17),(.68,.45,.34),red,.065)
for y in [-.15,-.075,0,.075,.15]:part("Shell rib",(0,y,.34),(.52,.018,.025),red,.009)
part("Zipper seam",(0,0,.14),(.69,.46,.025),rubber,.012)
part("Handle",(-.38,0,.19),(.10,.22,.07),rubber)
for x in [-.25,.25]:
 for y in [-.17,.17]:part("Wheel",(x,y,.035),(.09,.06,.07),rubber,.02)
for frame,x in [(1,-4.8),(12,-4.4),(60,3.5),(72,4.1)]:
 bag.location=(x,0,1.06);bag.keyframe_insert(data_path="location",frame=frame)
# Scanner exterior, open passage; illustrative not a certified machine.
for y in [-.72,.72]:box("Scanner side",(1,y,1.65),(1.7,.25,1.5),steel)
box("Scanner top",(1,0,2.42),(1.7,1.7,.25),steel)
for y in [-.8,.8]:box("Scanner safety trim",(0.12,y,1.65),(.08,.08,1.5),yellow)
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
for x in [-5,0,5]:
 bpy.ops.object.light_add(type="AREA",location=(x,-1,4.5));l=bpy.context.object;l.data.energy=900;l.data.shape="RECTANGLE";l.data.size=4;l.data.size_y=2
bpy.ops.object.camera_add(location=(8,-10,7));cam=bpy.context.object;aim(cam,(0,0,1));cam.data.lens=42;s.camera=cam
s.world=bpy.data.worlds.new("World");s.world.use_nodes=True;s.world.node_tree.nodes["Background"].inputs[0].default_value=(.25,.3,.4,1);s.world.node_tree.nodes["Background"].inputs[1].default_value=.35
s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.samples=16;s.cycles.use_denoising=False
for l in s.view_layers:l.cycles.use_denoising=False
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=72
# Add industrial enclosure and visible mechanical details.
wall=mat("Painted industrial wall",(.36,.39,.42),0,.65)
box("Rear wall",(0,4.6,2.5),(18,.2,5),wall)
for x in range(-8,9,2):
 box("Wall seam",(x,4.47,2.5),(.035,.04,5),steel)
for x in range(-5,6):
 for y in [0,2.5]:
  box("Motor housing",(x,y+.67,.76),(.25,.22,.22),steel,.04)
  box("Cable tray",(x,y+.65,.43),(1,.08,.08),rubber)
for x in range(-8,9,2):
 box("Safety lane marking",(x,-2,.006),(1.7,.075,.012),yellow,.001)
for x in [-4,0,4]:
 box("Luminaire",(x,0,4.65),(2,.25,.08),steel)
# Procedural concrete microtexture.
nt=floor.node_tree;p=nt.nodes.get("Principled BSDF")
noise=nt.nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=65
bump=nt.nodes.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.22;bump.inputs["Distance"].default_value=.025
nt.links.new(noise.outputs["Fac"],bump.inputs["Height"]);nt.links.new(bump.outputs["Normal"],p.inputs["Normal"])
# Move camera inside the structural columns.
cam.location=(6,-3.4,3.1);aim(cam,(-1,0,1.15));cam.data.lens=34
s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=64
s.cycles.use_denoising=True
for layer in s.view_layers:layer.cycles.use_denoising=True
# Import verified CC0 carousel into a separate arrivals zone.
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(Path("cc0/carousel.glb").resolve()))
added=set(bpy.data.objects)-before
assert any(o.type=="MESH" for o in added)
for o in added:
 if o.parent not in added:o.location.y+=7
# Apply photographic concrete with world-scale UV mapping.
nt=floor.node_tree;p=nt.nodes.get("Principled BSDF")
uv=nt.nodes.new("ShaderNodeTexCoord");mapping=nt.nodes.new("ShaderNodeVectorMath");mapping.operation="SCALE";mapping.inputs[3].default_value=.5
nt.links.new(uv.outputs["Object"],mapping.inputs[0])
for key,socket in [("diff","Base Color"),("rough","Roughness"),("nor_gl","Normal")]:
 t=nt.nodes.new("ShaderNodeTexImage");t.image=bpy.data.images.load(str(Path("cc0/"+key+".jpg").resolve()));t.image.pack()
 if key!="diff":t.image.colorspace_settings.name="Non-Color"
 nt.links.new(mapping.outputs[0],t.inputs["Vector"])
 if key=="nor_gl":
  # Use photographic normal only with UV tangent coordinates; retain procedural bump here.
  continue
 nt.links.new(t.outputs["Color"],p.inputs[socket])
mode=os.environ.get("REAL_RENDER_MODE","quick")
assert mode in ("quick","quality","production")
if mode=="quick":
 s.render.resolution_x=640;s.render.resolution_y=360;s.cycles.samples=8
elif mode=="production":
 s.render.resolution_x=1920;s.render.resolution_y=1080;s.cycles.samples=64
s.frame_set(24);s.render.filepath=str(out/"overview.png");bpy.ops.render.render(write_still=True)
if mode=="quick":raise SystemExit(0)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(out/"airport.blend"))
bpy.ops.export_scene.gltf(filepath=str(out/"airport.glb"),export_format="GLB")
if mode=="quality":raise SystemExit(0)
s.render.resolution_percentage=100;s.cycles.samples=64;s.render.filepath=str(out/"frame_");s.render.image_settings.file_format="PNG"
bpy.ops.render.render(animation=True)
assert len(list(out.glob("frame_*.png")))==72
