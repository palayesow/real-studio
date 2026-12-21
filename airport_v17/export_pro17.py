"""Export only scene render buffers locally, never commit third-party geometry."""
import bpy,math,json,sys
import numpy as np
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parent; mode=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=str(R/('kit_import.blend' if mode in ('hall','rollers') else 'ground_import.blend')))
S=bpy.context.scene
def mat(n,c,r=.55,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;return m
def cube(n,p,d,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d;o.data.materials.append(m);return o
def cylinder(n,p,r,depth,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=depth,location=p);o=bpy.context.object;o.name=n;o.data.materials.append(m);return o
def center(o):
 pts=[o.matrix_world@Vector(c) for c in o.bound_box];return Vector([(min(p[i] for p in pts)+max(p[i] for p in pts))/2 for i in range(3)])
def recenter(o,x,y):
 c=center(o);o.location.x+=x-c.x;o.location.y+=y-c.y
def dup(o,delta):
 a=o.copy();a.data=o.data;S.collection.objects.link(a);a.location+=Vector(delta);return a
def bag_parts(src):
 return [o for o in src if o.name.startswith('BAG_Hardshell_Large_Red')]
def normalize_bag(parts):
 pts=[o.matrix_world@Vector(c) for o in parts for c in o.bound_box]
 pivot=Vector([(min(p[i] for p in pts)+max(p[i] for p in pts))/2 for i in (0,1)]+[min(p.z for p in pts)])
 for o in parts:o.location-=pivot;o['moving_group']=1
 return pivot
if mode=='rollers':
 for o in list(S.objects):
  if not o.name.startswith('BAG_Hardshell_Large_Red'):bpy.data.objects.remove(o,do_unlink=True)
 normalize_bag(list(S.objects))
 red=bpy.data.materials['MAT_Suitcase_Shell_Red'];red.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.34,.018,.025,1)
 steel=mat('brushed stainless',(.43,.47,.50),.23,.85);dark=mat('bearing housing',(.055,.067,.078),.36,.55);rubber=mat('roller grip',(.037,.045,.05),.8);yellow=mat('warning yellow',(.88,.58,.035),.4);floor=mat('concrete',(.22,.24,.25),.77);wall=mat('wall',(.19,.23,.25),.72);white=mat('light strips',(.9,.94,1),.18);paper=mat('tag',(.82,.8,.73),.7);ink=mat('ink',(.012,.014,.016),.7)
 tag=cube('tag',(-.13,0,.294),(.22,.10,.007),paper);tag['moving_group']=1
 for i in range(9):
  o=cube('barcode',(-.21+i*.018,0,.3),(.004 if i%3 else .009,.072,.0015),ink);o['moving_group']=1
 for i in range(44):
  x=(i-22)*.145
  o=cylinder('driven roller',(x,0,.6),.07,1.22,steel);o.rotation_euler.x=math.pi/2;o['moving_group']=100+i
  for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
  o=cube('rotation mark',(x,0,.668),(.022,.52,.006),rubber);o['moving_group']=100+i
  for y in (-.67,.67):
   o=cylinder('roller axle',(x,y,.6),.024,.13,dark);o.rotation_euler.x=math.pi/2
 for y in (-.73,.73):
  cube('rail',(0,y,.57),(6.6,.13,.24),dark);cube('rail top',(0,y,.711),(6.6,.14,.025),steel)
  for x in (-2.7,-.9,.9,2.7):cube('leg',(x,y,.24),(.14,.15,.48),dark);cube('foot',(x,y,.025),(.29,.27,.05),steel)
 for x in (-2.7,-.9,.9,2.7):cube('cross brace',(x,0,.26),(.12,1.5,.10),dark)
 cube('floor',(0,0,-.11),(18,12,.2),floor)
 for y in (-2.1,2.1):cube('floor marking',(0,y,.002),(14,.075,.008),yellow)
 for x in (-8.9,8.9):cube('end wall',(x,0,2.2),(.2,8,4.4),wall)
 for y in (-4,4):cube('wall',(0,y,2.2),(18,.2,4.4),wall)
 for x in range(-8,9,4):
  for y in (-3.7,3.7):cube('post',(x,y,2.2),(.25,.25,4.4),dark)
  cube('ceiling crossbeam',(x,0,4.10),(.2,8,.3),dark)
 for y in (-2,0,2):cube('light strip',(0,y,3.95),(15,.16,.07),white)
 cube('ceiling panels',(0,0,4.4),(18,8,.2),wall)
 for y in (.85,):
  for x in (-2.5,0,2.5):cube('guard post',(x,y,.83),(.075,.075,.23),yellow)
  cube('guard rail',(0,y,.96),(6,.045,.065),yellow)
elif mode=='hall':
 for o in list(S.objects):
  if not o.name.startswith(('CONVEYOR','BAG_Hardshell')):bpy.data.objects.remove(o,do_unlink=True)
 originals=[o for o in S.objects if o.name.startswith('CONVEYOR')]
 red=bag_parts(list(S.objects));normalize_bag(red)
 # The straight section runs x=-3.6 to x~0; avoid traversing the curved transition blindly.
 paper=mat('luggage tag',(.78,.77,.67),.7);ink=mat('barcode ink',(.015,.018,.02),.65)
 tag=cube('tag',(-.13,0,.294),(.22,.10,.007),paper);tag['moving_group']=1
 for i in range(9):
  bar=cube('barcode',(-.21+i*.018,0,.3),(.004 if i%3 else .009,.072,.0015),ink);bar['moving_group']=1
 bpy.data.materials['MAT_Suitcase_Shell_Red'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.27,.018,.023,1)
 # place remaining bags static on side conveyors; run parallel tracks 25m long.
 for o in list(S.objects):
  if o.name.startswith('BAG_Hardshell_Cabin_Navy'):o.location+=Vector((4,3,0))
  if o.name.startswith('BAG_Hardshell_Medium_Silver'):o.location+=Vector((-7,-3,0))
 for x,y in [(-12.4,-1.6),(-6.2,-.8),(6.2,.8),(12.4,1.6)]:
  for o in originals:dup(o,(x,y,0))
 for y in [-3,3]:
  for x in [-12.4,-6.2,0,6.2,12.4]:
   for o in originals:dup(o,(x,y+x/6.2*.8,0))
 floor=mat('floor concrete',(.20,.235,.25),.72);wall=mat('walls graphite',(.22,.27,.30),.8);steel=mat('columns blue steel',(.10,.15,.19),.38,.3);white=mat('light strips',(.8,.9,.96),.35);yellow=mat('safety yellow',(.83,.52,.05));seam=mat('concrete seams',(.08,.10,.12))
 cube('hall floor',(0,0,-.10),(42,20,.2),floor)
 for x in range(-20,21,4):cube('expansion joint',(x,0,.002),(.018,20,.006),seam)
 for y in range(-10,11,4):cube('expansion joint',(0,y,.003),(42,.018,.006),seam)
 for y in [-9.9,9.9]:cube('wall',(0,y,2.9),(42,.25,5.8),wall)
 for x in [-20.8,20.8]:cube('end wall',(x,0,2.9),(.25,20,5.8),wall)
 roof=mat('ceiling panels',(.13,.16,.19),.8);cube('ceiling',(0,0,5.8),(42,20,.2),roof)
 for x in range(-18,19,6):
  for y in [-7.5,7.5]:
   cube('column',(x,y,2.9),(.4,.4,5.8),steel);cube('protective collar',(x,y,.35),(.54,.54,.7),yellow)
  cube('roof cross beam',(x,0,5.35),(.3,20,.42),steel)
 for y in [-6,-2,2,6]:
  for x in range(-16,17,4):cube('ceiling LED',(x,y,5.23),(3.0,.12,.08),white)
 for y in [-5.1,5.1]:cube('floor safety line',(0,y,.008),(40,.075,.008),yellow)
 # additional repeated bags, no animated parts other than hero.
else:
 names=['BeltLoader','BaggageTractor','BaggageCart'] if mode=='load' else ['LD3Container','ULDDolly']
 for o in list(S.objects):
  if o.name not in names:bpy.data.objects.remove(o,do_unlink=True)
 if mode=='load':
  recenter(bpy.data.objects['BeltLoader'],0,0);recenter(bpy.data.objects['BaggageTractor'],-4,4);recenter(bpy.data.objects['BaggageCart'],.6,4)
  with bpy.data.libraries.load(str(R/'kit_import.blend'),link=False) as (src,dst):dst.objects=[n for n in src.objects if n.startswith('BAG_Hardshell_Large_Red')]
  for o in dst.objects:S.collection.objects.link(o)
  bpy.context.view_layer.update();normalize_bag(dst.objects)
  paper=mat('luggage tag',(.78,.77,.67),.7);ink=mat('barcode ink',(.02,.02,.02),.65)
  tag=cube('tag',(-.13,0,.294),(.22,.10,.007),paper);tag['moving_group']=1
  for i in range(9):
   bar=cube('barcode',(-.21+i*.018,0,.3),(.004 if i%3 else .009,.072,.0015),ink);bar['moving_group']=1
  bpy.data.materials['MAT_Suitcase_Shell_Red'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.27,.018,.023,1)
 else:
  recenter(bpy.data.objects['ULDDolly'],0,0);recenter(bpy.data.objects['LD3Container'],0,0);bpy.data.objects['LD3Container'].location.z+=.70
 floor=mat('apron concrete',(.27,.29,.30),.8);seam=mat('seams',(.10,.12,.13));yellow=mat('safety marking',(.73,.50,.07));wall=mat('terminal facade',(.24,.30,.33));glass=mat('terminal glass',(.075,.15,.21),.23,.3);frames=mat('facade uprights',(.32,.37,.40),.45,.3)
 cube('apron',(0,0,-.1),(100,100,.2),floor)
 for a in range(-40,41,5):
  cube('joint',(a,0,.003),(.02,90,.008),seam);cube('joint',(0,a,.003),(90,.02,.008),seam)
 for y in [-3.3,7]:cube('yellow marking',(0,y,.008),(45,.1,.01),yellow)
 # distant apron service building, not a representation of a particular airport
 cube('service facade',(0,17,3.5),(65,1,7),wall)
 for x in range(-28,29,4):
  cube('glazing',(x,16.42,4.8),(3.7,.09,2.3),glass);cube('mullion',(x+1.9,16.35,4.8),(.12,.18,2.6),frames)
 for x in range(-24,25,8):cube('service door',(x,16.4,1.6),(3.6,.12,3.1),frames)
bpy.context.view_layer.update()
# material/texture attributes grouped by moving/static and material. Blender loop triangles export.
groups={};meta={}
for o in S.objects:
 if o.type!='MESH':continue
 me=o.data;me.calc_loop_triangles();M=o.matrix_world;normal=M.to_3x3().inverted().transposed();uv=me.uv_layers.active.data if me.uv_layers.active else None
 for tri in me.loop_triangles:
  m=o.data.materials[tri.material_index] if len(o.data.materials)>tri.material_index else None
  key=(int(o.get('moving_group',0)),m.name if m else 'default')
  if key not in groups:groups[key]=[]
  for vi,li in zip(tri.vertices,tri.loops):
   p=M@me.vertices[vi].co;n=normal@(me.corner_normals[li].vector if me.corner_normals else me.vertices[vi].normal);n.normalize()
   tex=uv[li].uv if uv else (0,0)
   groups[key].append((*p,*n,*tex))
  if key in meta:continue
  c=(.5,.5,.5);rough=.55;metal=0;tex=None;maps={}
  if m:
   c=tuple(m.diffuse_color[:3])
   if m.use_nodes:
    bs=m.node_tree.nodes.get('Principled BSDF')
    if bs:
     c=tuple(bs.inputs['Base Color'].default_value[:3]);rough=bs.inputs['Roughness'].default_value;metal=bs.inputs['Metallic'].default_value
     if bs.inputs['Base Color'].is_linked:
      node=bs.inputs['Base Color'].links[0].from_node
      if node.type=='TEX_IMAGE' and node.image:
       f=Path(bpy.path.abspath(node.image.filepath));tex=str(f) if f.exists() else None
   maps={}
   if mode not in ('hall','rollers') and m.name.startswith('M_'):
    folder=R/'ground/textures'/m.name.removeprefix('M_')
    fs=list(folder.glob('*BaseColor*'))
    if fs:tex=str(fs[0])
    for k,v in [('normal','Normal'),('roughmap','Roughness'),('metalmap','Metallic')]:
     fs=list(folder.glob('*'+v+'*'));maps[k]=str(fs[0]) if fs else None
  meta[key]=dict(group=key[0],material=key[1],color=c,roughness=rough,metallic=metal,texture=tex,**maps)
out=R/'work'; desc=[];arrays={}
for i,(key,v) in enumerate(groups.items()):
 k=f'm{i}';arrays[k]=np.asarray(v,dtype=np.float32);desc.append(dict(key=k,**meta[key]))
np.savez(out/(mode+'.npz'),**arrays);(out/(mode+'.json')).write_text(json.dumps(desc));print(mode,len(desc),sum(len(v)//3 for v in arrays.values()),flush=True)

