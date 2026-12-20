import bpy
from pathlib import Path
out=Path("artifacts").resolve()
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=False)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=32
scene.cycles.use_denoising=False
for layer in scene.view_layers:
    layer.cycles.use_denoising=False
scene.render.resolution_x=320
scene.render.resolution_y=240
scene.render.resolution_percentage=100
scene.render.filepath=str(out/'blender.png')
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'smoke.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'smoke.glb'),export_format='GLB')
assert all((out/f).stat().st_size>100 for f in ['blender.png','smoke.blend','smoke.glb'])
