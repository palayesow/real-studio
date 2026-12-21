import os, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
exec((ROOT/"v5base.py").read_text())
# V6: retain original V5 bag and conveyor, expand into a plausible illustrative network.
s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=False;
for layer in s.view_layers:layer.cycles.use_denoising=False
s.render.resolution_x=800;s.render.resolution_y=450;s.render.resolution_percentage=100
s.render.threads_mode='FIXED';s.render.threads=8
s.view_settings.exposure=.15
s.render.image_settings.file_format='PNG'
s.render.film_transparent=False
bag.animation_data_clear()
# Make the room readable, with illuminated ceiling panels and floor markings.
for o in s.objects:
 if o.type=='LIGHT': o.data.energy*=2.0
def emit(name,col,power=2):
 m=mat(name,col);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=power;return m
lightmat=emit("Cool ceiling diffuser",(.72,.86,1),2)
cyan=emit("Illustrative signal",(.01,.65,.95),2)
amber=emit("Illustrative active route",(.95,.39,.025),2)
for x in range(-7,8,2):
 for y in [-2.4,2.4]:box("Light diffuser",(x,y,4.52),(1.6,.25,.06),lightmat,.015)
for x in range(-7,8,2):
 box('Floor lane',(x,2.1,.008),(1.45,.045,.012),yellow,.001)
# Other conveyor paths and luggage of varying sizes.
def conveyor(y,angle=0):
 items=[]
 def b(n,l,sz,m,bevel=.02): 
  o=box(n,l,sz,m,bevel);items.append(o);return o
 b('Secondary belt',(0,y,1),(14,.9,.13),rubber)
 for d in [-.5,.5]:b('Secondary side rail',(0,y+d,.95),(14,.07,.24),steel)
 for x in range(-6,7,2):
  for d in [-.38,.38]:b('Secondary leg',(x,y+d,.45),(.09,.09,.9),steel)
 return items
conveyor(2.8);conveyor(-2.8)
navy=mat("Navy luggage",(.025,.055,.12),.05,.4)
sand=mat("Sand luggage",(.45,.34,.20),.05,.45)
for i,(x,y) in enumerate([(-5,2.8),(-1,2.8),(3,2.8),(5,-2.8),(1,-2.8),(-4,-2.8),(4,0)]):
 m=[navy,sand,black][i%3]
 box("Other luggage",(x,y,1.24),(.64,.42,.33),m,.055)
 box('Other luggage seam',(x,y,1.19),(.642,.425,.015),rubber,.006)
 for j in range(3):box('Luggage ridge',(x,y-.1+j*.1,1.414),(.49,.025,.02),m,.007)
# Reuse publisher CC0 assets if downloaded; procedural V5 substitutes otherwise.
if (ROOT/'cc0/carousel.glb').exists():
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'cc0/carousel.glb'))
 for o in set(bpy.data.objects)-before:
  if o.parent not in set(bpy.data.objects)-before:o.location.y+=6
if (ROOT/'cc0/diff.jpg').exists():
 nt=floor.node_tree;p=nt.nodes.get('Principled BSDF');t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(ROOT/'cc0/diff.jpg'));uv=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(uv.outputs['Generated'],t.inputs['Vector']);nt.links.new(t.outputs['Color'],p.inputs['Base Color'])
# Scanner cross-section: illustrative only; not a real scanner design.
cut=[]
def cb(n,l,sz,m,b=.02):
 o=box(n,l,sz,m,b);cut.append(o);return o
# build a stylized content sample, only visible during explanatory cut.
for name,l,sz,col in [
 ('Folded garment',(.68,-.08,1.25),(.25,.23,.09),cyan),
 ('Book',(1.03,.12,1.22),(.19,.13,.06),sand),
 ('Toiletry case',(1.18,-.12,1.25),(.16,.12,.11),amber)]:
 cb(name,l,sz,col,.015)
for x in [.65,.89,1.13,1.37]:
 cb('Diagram scan plane',(x,0,1.65),(.012,.98,.98),cyan,.001)
# scan planes are represented by thin perimeter frames (not filled).
for o in cut:
 if o.name.startswith('Diagram scan plane'):
  o.hide_render=True
  x=o.location.x
  for y in [-.50,.50]:cb('Plane border',(x,y,1.65),(.013,.015,.98),cyan,.001)
  for z in [1.16,2.14]:cb('Plane border',(x,0,z),(.013,1,.015),cyan,.001)
for o in cut:o.hide_render=True
# Camera tracks bag from low angle, overhead and macro.
shots=[
('01',-5.0,(-6.6,-1.7,1.75),(-4.2,0,1.25),40),
('02',-4.1,(-4.45,0,1.55),(1.5,0,1.55),24),
('03',-3.1,(-4.5,-1.6,1.5),(-2.7,0,1.13),36),
('04',-2.8,(6,-5.7,4.25),(-1,.1,1.1),25),
('05',-2.4,(-2.65,-.65,1.95),(-2.46,-.08,1.38),62),
('06',-1.6,(-1.5,-.05,3.8),(-1.5,0,1.02),45),
('07',-0.8,(-2.7,-1.8,1.75),(.7,0,1.45),32),
('08',1.0,(-.7,-2.9,2.85),(1,0,1.5),44),
('09',1.6,(3.4,-3.0,2.7),(1,0,1.55),44),
('10',3.3,(5.2,-4.1,3.9),(1.8,.4,1.06),31),
('11',4.8,(6.4,1.8,2.6),(3.1,0,1.2),36),
('12',5.2,(6.8,-1.7,1.8),(5.2,0,1.3),48)]
# Rendering a series of two camera positions per beat enables the edit to vary visuals.
for name,x,pos,tgt,lens in shots:
 if os.environ.get('ONLY') and name not in os.environ['ONLY'].split(','):continue
 bag.location=(x,0,1.06)
 for o in bag.children:o.hide_render=name=='08'
 for o in cut:o.hide_render=(name!='08' or o.name.startswith('Diagram scan plane'))
 # Remove front scanner panels for the cutaway.
 for o in s.objects:
  if (o.name.startswith(('Scanner side','Scanner cladding','Scanner safety trim','Panel seam','Panel bolt','Cooling slot','Scanner control panel','Display','Flexible curtain strip')) and o.location.y<.2) or (o.type=='FONT' and o.location.y<0):
   o.hide_render=name=='08'
 cam.location=pos;aim(cam,tgt);cam.data.lens=lens
 s.camera=cam
 s.render.filepath=str(ROOT/'frames'/f'{name}a.png');bpy.ops.render.render(write_still=True)
 # second camera angle; shift framing and bag but not explanatory internals
 shift=Vector((.35,.20,.12))
 if name not in ('05','08'):bag.location.x+=.38
 cam.location=Vector(pos)+shift;aim(cam,Vector(tgt)+Vector((.18,0,0)))
 s.render.filepath=str(ROOT/'frames'/f'{name}b.png');bpy.ops.render.render(write_still=True)
print('V6 images complete')
