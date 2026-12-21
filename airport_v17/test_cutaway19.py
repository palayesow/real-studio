import bpy,sys,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cutaway19 import section_mesh
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2,location=(2,-1,.7))
src=bpy.context.object;src.rotation_euler.z=.4;src.scale=(1.5,.75,1.2);bpy.context.view_layer.update()
original_n=len(src.data.vertices)
a,qa=section_mesh(src,(2,-1,.7),(1,0,0),cap=True)
b,qb=section_mesh(src,(2,-1,.7),(0,1,0),keep_positive=False,cap=True)
assert len(src.data.vertices)==original_n and qa['cap_faces']>=1 and qb['cap_faces']>=1
assert qa['min_signed_distance']>=-1e-4 and qb['max_signed_distance']<=1e-4
# The original object, materials and transform remain intact.
assert a.data!=src.data and b.data!=src.data
print('CUTAWAY_TEST_PASS',json.dumps({'positive':qa,'negative':qb}))
