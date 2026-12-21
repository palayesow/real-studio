# REAL Studio • Airport V13
Incremental atelier for the 5-minute documentary pilot. No purchased assets.
## Rebuild
Keep V12 video and French SRT at the project root, extract the V12 atelier and this V13 atelier under that root. Required: Python 3, NumPy, Pillow, ModernGL/EGL, FFmpeg, Blender 4.3 or similar. The original Blender-authored bag mesh is in V12 atelier at airport_v8/v10/bag.npy.
- motion13.py: native motion, procedural detail, improved directional/reflection shading, camera paths; REAL_RENDER_SIZE=1280x720 for CPU previews rendered then scaled to 1080.
- export_hero.py: export scene meshes/camera to NPZ. cycles_hero.py: Blender Cycles materials, lights, original static cutaways. The installed Blender lacks OIDN; the final low-sample cutaways are denoised in post, not photoreal.
- graphics13.py: 1080p causal story and evidence graphics.
- montage13.py: frame-exact replace/reuse. The baseline V12 is required. New animation sources must be present. Fallback is marked in the shot plan rather than silently claiming a new render. Stream copy of baseline shots is accepted only when frame count and duration are exact.
- sound13.py: subtle original foley on the existing Romain mix. No new voice generation.
- validate13.py: technical validator, distinct from artistic rating.
- Rendered assets and project-level timeline included. Romain and real clips remain private in previous V12 file.
## Provenance
The licensed V12 extracts are maintained with their on-screen attribution and preexisting rights notes (CC0 and CC BY 4.0). The new models and diagrams are made procedurally; they are illustrations, not real equipment or archives. No new stock footage was acquired. Romain voice reused and no ElevenLabs credit spent. 
## Important limits
New native and reduced-resolution render sources are combined in 1920×1080 output; some source animations are 12/16 fps and duplicated to 24 fps. The photorealism target, voice timing by listening and audience retention have not been independently validated. The threshold 9.5/10 and top-two are targets, not automatically certified by technical tests.
