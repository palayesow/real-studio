import bpy, math, os
from mathutils import Vector
from pathlib import Path
out=Path("airport-v5").resolve();out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
def mat(name,color,metal=0,rough=.4):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1);p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
 return m
steel=mat("Brushed steel",(.32,.38,.43),.8);rubber=mat("Rubber",(.008,.009,.012),0,.83);red=mat("Red polycarbonate",(.22,.008,.005),.05,.36);floor=mat("Concrete",(.24,.26,.28),0,.8);yellow=mat("Safety yellow",(.85,.48,.025))
def box(name,loc,size,m,bevel=.02):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new("Rounded edges","BEVEL");b.width=bevel;b.segments=3;o.modifiers.new("Normals","WEIGHTED_NORMAL")
 return o
box("Floor",(0,0,-.15),(18,10,.3),floor)
for x in range(-8,9,4):
 for y in [-4,4]:box("Column",(x,y,2.5),(.22,.22,5),steel)
 box("Roof beam",(x,0,4.9),(.2,8,.25),steel)
for y in [0]:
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
part("Zipper seam",(0,0,.14),(.682,.452,.009),rubber,.004)
part("Handle",(-.38,0,.19),(.045,.19,.045),rubber)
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
wall=mat("Painted industrial wall",(.18,.21,.24),0,.75)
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
 if o.parent not in added:o.location.y+=2.8; o.location.x+=-1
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
# Detailed industrial components and suitcase fittings.
white=mat("Powder coated ivory",(.23,.27,.30),.2,.43)
black=mat("Textured polymer",(.025,.028,.03),0,.48)
paper=mat("Tag paper",(.85,.83,.72),0,.7)
green=mat("Status green",(.02,.65,.12),0,.3)
def cyl(name,loc,r,depth,m,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=depth,location=loc,rotation=rot)
 o=bpy.context.object;o.name=name;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
for x in range(-55,56,5):
 for y in [-.56,.56]:
  cyl("Rail fastener",(x/10,y,1.065),.014,.012,steel)
for x in [-4,-2,0,2,4]:
 cyl("Drive motor",(x,-.73,.78),.13,.32,steel,(math.pi/2,0,0))
 for j in range(5):
  cyl("Motor cooling fin",(x,-.61-j*.045,.78),.15,.018,black,(math.pi/2,0,0))
for y in [-.72,.72]:
 box("Scanner cladding",(1,y,1.7),(1.76,.28,1.46),white,.045)
 for x in [.2,1.8]:
  for z in [1.15,2.25]:cyl("Panel bolt",(x,y-.15,z),.018,.018,steel,(math.pi/2,0,0))
box("Scanner control panel",(1.25,-.89,1.95),(.38,.09,.28),black)
box("Display",(1.25,-.945,1.99),(.24,.018,.12),green,.005)
for j in range(12):
 box("Flexible curtain strip",(.1,-.51+j*.093,1.98),(.035,.088,.66),black,.006)
# Tag and barcode remain attached to the same bag.
part("Baggage tag",(-.30,.15,.365),(.19,.075,.006),paper,.002)
for j in range(18):
 part("Barcode",(-.38+j*.008,.15,.37),(.002+(j%3)*.001,.048,.001),black,.0002)
for x in [-.22,.22]:
 for y in [-.18,.18]:
  o=cyl("Wheel hub",(x,y,.04),.042,.045,steel,(math.pi/2,0,0));o.parent=bag
for y in [-.09,.09]:part("Telescopic rail",(-.04,y,.355),(.38,.022,.018),steel,.005)
part("Telescopic grip",(-.24,0,.37),(.035,.22,.035),black,.01)
for m,scale,strength in [(red,180,.12),(rubber,95,.18),(steel,220,.08)]:
 nt=m.node_tree;p=nt.nodes.get("Principled BSDF");n=nt.nodes.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=scale
 b=nt.nodes.new("ShaderNodeBump");b.inputs["Strength"].default_value=strength;b.inputs["Distance"].default_value=.008
 nt.links.new(n.outputs["Fac"],b.inputs["Height"]);nt.links.new(b.outputs["Normal"],p.inputs["Normal"])
for x in [-6,-3,0,3,6]:
 box("Overhead duct",(x,3.8,4.2),(3,.48,.48),steel,.06)
 for y in [-1.5,1.5]:
  bpy.ops.object.light_add(type="AREA",location=(x,y,4.5));l=bpy.context.object;l.data.energy=400;l.data.shape="RECTANGLE";l.data.size=2.5;l.data.size_y=.45
# Close the hall and introduce directional light.
box("End wall",(-9,0,2.5),(.2,10,5),wall)
box("Ceiling",(0,0,5.1),(18,10,.2),wall)
for x in [-7,-3,1,5]:
 box("Vent grille",(x,4.45,3.5),(1.1,.07,.5),black)
 for j in range(8):box("Vent slat",(x,4.40,3.29+j*.06),(1,.03,.018),steel,.002)
for x in [-5,-3,-1,3,5]:
 for y in [-.43,.43]:
  box("Support foot",(x,y,.055),(.26,.24,.09),steel)
# Fine zipper teeth on the visible long sides.
for j in range(65):
 for y in [-.226,.226]:
  part("Zipper tooth",(-.29+j*.009,y,.14),(.004,.005,.008),steel,.001)
part("Tag visible",(-.18,-.12,.374),(.18,.065,.004),paper,.001)
for j in range(19):part("Tag stripe",(-.255+j*.007,-.12,.377),(.002,.045,.001),black,.0001)
# Panel seams and ventilation on the scanner exterior.
for z in [1.22,2.15]:
 box("Panel seam",(1,-.866,z),(1.55,.008,.009),black,.001)
for j in range(12):box("Cooling slot",(1.48,-.867,1.35+j*.035),(.38,.009,.014),black,.002)
def label(body,loc,size):
 bpy.ops.object.text_add(location=loc,rotation=(math.pi/2,0,0))
 o=bpy.context.object;o.data.body=body;o.data.size=size;o.data.extrude=.0003;o.data.materials.append(paper)
label("BAGGAGE SCREENING",(.27,-.872,2.25),.065)
label("SYSTEM READY",(1.14,-.958,1.99),.023)
for o in s.objects:
 if o.type=="LIGHT":o.data.energy*=.42
s.world.node_tree.nodes["Background"].inputs[1].default_value=.12
bpy.ops.object.light_add(type="AREA",location=(-3,-2.8,3.4));l=bpy.context.object;l.data.energy=550;l.data.size=2;aim(l,(-2,0,1))
s.view_settings.view_transform="AgX"
s.view_settings.exposure=-.5
s.view_settings.look="AgX - Medium High Contrast"
mode=os.environ.get("REAL_RENDER_MODE","quick")
assert mode in ("quick","quality","production")
if mode=="quick":
 s.render.resolution_x=640;s.render.resolution_y=360;s.cycles.samples=24
elif mode=="production":
 s.render.resolution_x=1920;s.render.resolution_y=1080;s.cycles.samples=64
s.frame_set(24)
for name,pos,target,lens in [
 ("overview",(7,-3.5,4.2),(0,1,1.1),28),
 ("suitcase",(-3.5,-1.8,1.85),tuple(bag.location+Vector((0,0,.17))),48),
 ("scanner",(-1.7,-2.8,2.4),(1,0,1.65),40)]:
 cam.location=pos;aim(cam,target);cam.data.lens=lens;s.camera=cam
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
 assert (out/(name+".png")).stat().st_size>100
cam.location=(7,-3.5,4.2);aim(cam,(0,1,1.1));cam.data.lens=28
if mode=="quick":raise SystemExit(0)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(out/"airport.blend"))
bpy.ops.export_scene.gltf(filepath=str(out/"airport.glb"),export_format="GLB")
if mode=="quality":raise SystemExit(0)
s.render.resolution_percentage=100;s.cycles.samples=64;s.render.filepath=str(out/"frame_");s.render.image_settings.file_format="PNG"
bpy.ops.render.render(animation=True)
assert len(list(out.glob("frame_*.png")))==72
