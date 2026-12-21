# REAL Studio — Airport V16 local renderer (code only)
Tested with Blender 4.3.2, Python 3 + NumPy/Pillow, FFmpeg, Mesa EGL + GLES 3 (llvmpipe), Linux. No discrete GPU required. No proprietary assets or private analytics are included in this branch.
## Local preparation
Keep purchased FBX, RAR, textures, BLEND, NPZ buffers, JSON inventories, reference master, and resulting renders out of Git. Use licensed inputs in a private directory. Previous qualification module supplies import and RAR extraction scripts. Place kit_import.blend and ground_import.blend beside these files, with external images in ground/textures. Create work/ locally.
## Repro
```sh
mkdir -p work
for m in hall load uld; do blender -b -t 4 --python export_pro16.py -- "$m"; done
export LP_NUM_THREADS=4
python render_pro16.py hall 6.4166666667 hall_identity
python render_pro16.py hall 5.1666666667 hall_return
python render_pro16.py uld 1.8333333333 cargo_uld
python render_pro16.py load 3.0416666667 cargo_loader
python montage16.py
```
The montage expects the licensed previous master under ../recovery and outputs to /mnt/data; adapt paths for local use. Four clips replace 366 frames out of 7200; original narration and embedded subtitles stream-copy.
## Limits
GLES renderer: textured triangle meshes, per-material constants, geometric transforms, shadow-map, specular and filmic tone mapping. Base-color textures only; roughness/metal constants and no normal map or indirect light. The model geometry and hall are illustrative; no validated airport/OEM scene. Luggage path uses a measured straight belt segment and a fixed inclined belt. No belt-material animation, hydraulic rig, contact simulation, or wheel animation. This is not a replacement for Cycles production rendering.
