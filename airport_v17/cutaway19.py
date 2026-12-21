"""Non-destructive, world-coordinate plane cut for a Blender mesh.
Keeps positive half-space (or negative when keep_positive=False).
Optional flat cap only on cut boundary; inspect open or complex shell meshes.
"""
import bpy,bmesh
from mathutils import Vector

def section_mesh(source, origin, normal, *, keep_positive=True, cap=False, cap_material=None, name=None, tolerance=1e-5):
    if source.type != 'MESH': raise TypeError('section_mesh expects a mesh')
    n=Vector(normal)
    if n.length < 1e-8: raise ValueError('plane normal cannot be zero')
    n.normalize()
    p=Vector(origin)
    mesh=source.data.copy()
    target=source.copy();target.data=mesh;target.name=name or source.name+'_SECTION'
    bpy.context.scene.collection.objects.link(target)
    target.matrix_world=source.matrix_world.copy()
    local_p=target.matrix_world.inverted()@p
    local_n=target.matrix_world.to_3x3().transposed()@n
    local_n.normalize()
    bm=bmesh.new();bm.from_mesh(mesh);before=len(bm.verts)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=tolerance,plane_co=local_p,plane_no=local_n,clear_inner=keep_positive,clear_outer=not keep_positive)
    caps=0
    if cap:
        boundary=[e for e in bm.edges if e.is_boundary and all(abs((v.co-local_p).dot(local_n))<=tolerance*5 for v in e.verts)]
        if boundary:
            result=bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
            faces=result.get('faces',[]);caps=len(faces)
            if cap_material is not None:
                mesh.materials.append(cap_material)
                for f in faces:f.material_index=len(mesh.materials)-1
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh);bm.free();mesh.update()
    # preserve source; return actual validation data
    distances=[(target.matrix_world@v.co-p).dot(n) for v in mesh.vertices]
    valid=bool(distances) and (min(distances)>=-tolerance*8 if keep_positive else max(distances)<=tolerance*8)
    if not valid:
        bpy.data.objects.remove(target,do_unlink=True)
        raise ValueError('Invalid or empty retained half-space')
    return target,{'before_vertices':before,'after_vertices':len(mesh.vertices),'faces':len(mesh.polygons),'cap_faces':caps,'min_signed_distance':min(distances),'max_signed_distance':max(distances),'kept_positive':keep_positive}
