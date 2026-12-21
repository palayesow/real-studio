"""Original studio cargo comparison, not manufacturer geometry. Blender Cycles test scenes.
Create native 1080 stills with source scene saved for asset benchmark camera matching."""
import bpy,math,sys,random
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parent; mode=sys.argv[sys.argv.index('--')+1]
random.seed(15);bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def mat(n,c,metal=0,rough=.4,noise=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;ns=m.node_tree.nodes;ln=m.node_tree.links;bs=ns.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 if noise:
  t=ns.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=67;t.inputs['Detail'].default_value=3;b=ns.new('ShaderNodeBump');b.inputs['Strength'].default_value=noise;b.inputs['Distance'].default_value=.025;ln.new(t.outputs['Fac'],b.inputs['Height']);ln.new(b.outputs['Normal'],bs.inputs['Normal'])
 return m
al=mat('anodized aluminium',(.39,.43,.47),.83,.31,.11);steel=mat('brushed steel',(.18,.23,.27),.82,.32,.13);rubber=mat('rubber',(.025,.028,.031),0,.77,.22);white=mat('painted shell',(.65,.70,.73),.18,.28,.07)
red=mat('red polycarbonate',(.48,.022,.027),.12,.24,.15);blue=mat('navy polymer',(.016,.055,.12),.1,.34,.13);tan=mat('dark champagne polymer',(.25,.18,.09),.12,.36,.1);yellow=mat('industrial warning paint',(.73,.42,.045),.10,.38,.05);floor=mat('concrete',(.15,.17,.18),0,.71,.25);dark=mat('cargo lining',(.07,.10,.12),.1,.58,.1);paper=mat('tag paper',(.78,.77,.70),0,.65)
def box(n,p,s,m,bev=.025,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=s;o.rotation_euler.z=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bev:
  x=o.modifiers.new('Rounded edges','BEVEL');x.width=bev;x.segments=3;y=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def cyl(n,p,r,d,m,axis='Y'):
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=d,location=p);o=bpy.context.object;o.name=n;o.data.materials.append(m);o.rotation_euler.x=math.pi/2 if axis=='Y' else 0;o.rotation_euler.y=math.pi/2 if axis=='X' else 0
 for f in o.data.polygons:f.use_smooth=True
 return o
def bag(x,y,z,c,angle=0,scale=1):
 # distinctive rounded hard shell, ribs, wheels, handle and a paper tag.
 def loc(a,b,h):
  return (x+scale*(a*math.cos(angle)-b*math.sin(angle)),y+scale*(a*math.sin(angle)+b*math.cos(angle)),z+scale*h)
 def b(n,a,b0,h,s,m,be=.015):return box(n,loc(a,b0,h),tuple(scale*k for k in s),m,be*scale,angle)
 b('shell',0,0,.19,(.69,.45,.34),c,.055);b('zipper seam',0,0,.19,(.702,.46,.026),rubber,.012)
 for i in range(7):b('moulded rib',-.24+i*.08,0,.365,(.027,.32,.024),c,.011)
 for a in [-.27,.27]:
  for h in [-.17,.17]:b('wheel',a,h,.026,(.065,.06,.062),rubber,.018)
 b('carry handle',.0,0,.401,(.20,.035,.03),rubber,.013)
 b('paper luggage tag',.15,.04,.39,(.17,.056,.006),paper,.002)
def belt(x0,x1,y,z,w=.95):
 box('belt bed',((x0+x1)/2,y,z-.09),(x1-x0,w,.18),steel,.02)
 box('belt surface',((x0+x1)/2,y,z),(x1-x0,w-.10,.07),rubber,.012)
 for yy in [y-w/2,y+w/2]:
  box('guard rail',((x0+x1)/2,yy,z+.12),(x1-x0,.045,.17),al,.012)
 for i in range(int((x1-x0)/.18)):
  a=x0+.10+i*.18; cyl('edge roller', (a,y,z-.025),.045,w-.08,steel)
 for a in [x0+.2,x1-.2]:
  for yy in [y-.32,y+.32]:
   box('leg',(a,yy,z/2),(.11,.11,z),steel,.012);box('base',(a,yy,.04),(.3,.27,.08),steel,.008)
def container(x,y,z):
 # generic tapered ULD-like cargo container, open side for visualization.
 # shell front open, rear and sides tapered; no claim of type dimensions.
 verts=[(-1.25,-.86,0),(1.25,-.86,0),(1.25,.86,0),(-1.25,.86,0),(-1.25,-.86,1.42),(.90,-.86,1.42),(.90,.86,1.42),(-1.25,.86,1.42)]
 verts=[(a+x,b+y,c+z) for a,b,c in verts]
 faces=[(0,1,2,3),(3,2,6,7),(0,3,7,4),(1,5,6,2),(4,7,6,5)] 
 me=bpy.data.meshes.new('generic ULD shell');me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new('generic open cargo container',me);S.collection.objects.link(o);me.materials.append(al);mod=o.modifiers.new('Sheet thickness','SOLIDIFY');mod.thickness=.028
 for xx in [-1.23,1.23]:
  box('frame rail',(x+xx,y,z+.055),(.07,1.78,.12),steel,.012)
 for yy in [-.85,.85]:
  box('bottom beam',(x,y+yy,z+.055),(2.53,.07,.10),steel,.01)
 for xx in [-1.20,-.55,.10,.82]:
  box('stiffener',(x+xx,y+.88,z+.73),(.055,.035,1.37),steel,.004)
  for zz in [.17,.5,.84,1.17]:cyl('rivet',(x+xx,y+.905,z+zz),.012,.018,steel)
 for xx in [-.78,-.02,.73]:
  for yy in [-.45,.15,.56]:bag(x+xx,y+yy,z+.10,random.choice([blue,tan,red]),0,.86)
 # visible closure roll, base and pallet corners
 box('door roll',(x-.15,y-.87,z+1.45),(2.22,.17,.15),dark,.045)
 box('pallet',(x,y,z-.045),(2.62,1.87,.12),steel,.018)
def area(n,p,target,power,size,color):
 l=bpy.data.lights.new(n,'AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=color;o=bpy.data.objects.new(n,l);S.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
box('tarmac slab',(0,0,-.16),(25,22,.30),floor,.05)
for x in range(-10,11,2):box('concrete seam',(x,0,.001),(.017,22,.005),rubber,0)
for y in range(-10,11,2):box('concrete seam',(0,y,.002),(24,.017,.005),rubber,0)
if mode=='uld':
 container(.2,0,.65);box('cargo loader platform',(.2,0,.50),(3.05,2.3,.24),steel,.06)
 for y in [-1.10,1.10]:box('loader rail',(.2,y,.49),(3.12,.13,.17),yellow,.02)
 for x in [-.93,1.30]:
  for y in [-.91,.91]:cyl('loader tire',(x,y,.24),.25,.20,rubber);cyl('hub',(x,y,.24),.105,.21,al)
 for x in [-3.35,-2.5]:bag(x,-.12,.1,blue if x<-3 else red,.13)
 eye=(4.15,-5.35,3.20);target=(.0,0,1.13)
else:
 # Open section of an aircraft cargo bay, side cutaway, no OEM likeness.
 box('cargo floor',(1.0,0,.95),(5,3.2,.18),al,.035);box('rear liner',(1.0,1.55,1.76),(5,.14,1.63),white,.04);box('roof',(1,0,2.57),(5,3.2,.14),white,.035)
 for x in [-1.30,-.48,.34,1.16,1.98,2.8,3.4]:
  box('structural frame',(x,1.45,1.75),(.07,.09,1.58),al,.012)
  box('roof frame',(x,0,2.47),(.07,3.06,.10),al,.012)
 for x in [-.3,.52,1.34,2.16,2.95]:
  for y in [.0,.66,1.21]:bag(x,y,1.07,random.choice([blue,tan]),0,.83)
 belt(-4.2,-1.55,-.26,1.04,1.0);bag(-2.15,-.26,1.09,red)
 for x in [-1.45,3.5]:box('cut end (illustrative)',(x,1.0,1.12),(.08,1.10,.26),yellow,.008)
 eye=(5.0,-7.1,4.10);target=(-.58,.15,1.25)
area('Large warm key',(-4,-5,7),target,2300,5.5,(1,.88,.74));area('Cool fill',(5,-2,5),target,1500,4,(.72,.85,1));area('Rim',(0,5,6),target,2600,3,(.88,.94,1))
w=bpy.data.worlds.new('Neutral environment');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.43,.53,.63,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35;S.world=w
cam=bpy.data.cameras.new('Comparison camera');o=bpy.data.objects.new('Camera',cam);S.collection.objects.link(o);o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=42;S.camera=o
S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.09;S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=3
# CPU Blender build may lack OIDN, leave off for predictable render.
S.cycles.use_denoising=False
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.filepath=str(R/(mode+'15.png'));S.view_settings.view_transform='AgX';S.view_settings.exposure=.25
bpy.ops.wm.save_as_mainfile(filepath=str(R/(mode+'15.blend')))
bpy.ops.render.render(write_still=True)
