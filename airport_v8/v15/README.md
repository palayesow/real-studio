# Airport V15 — REAL Studio
Incremental scene and montage module. Original generic explanatory equipment, no professional asset bought or tested here. Not an OEM reconstruction.
## Build
Extract into airport_v8 of V14 atelier; V14 edit clips and V13 edit clips must be available. Set AIRPORT_V14 and AIRPORT_V15_OUT when not using the default master paths.
1. `blender -b -t 4 --python cargo15.py -- uld` and `blender -b -t 4 --python cargo15.py -- bulk` create full-HD Cycles stills + editable Blender scenes. Uses 16 samples, no denoise in Blender; edit pipeline applies mild image post denoising and a slow crop. Stills are not native moving 3D.
2. `python unload15.py` renders the generic cutaway in motion, native 1080p at 24 fps, using V13.
3. `python edit15.py` creates the passenger schematic and timeline, removes selected V14 redundant annotations, normalizes each clip to no-B-frame H.264, same video pixel format/timebase, and packet timestamps before final mux. Preserves full V14 audio and subtitle. Validates exact 7200 frames and 300 s.
4. `blender -b --disable-autoexec --python inspect_asset15.py -- uld15.blend audit_uld15.json` demonstrates the asset inventory; repeat on legally supplied local demos. Does not establish licensing, animation, UV overlap, visual quality, evaluated triangle count or manufacturer accuracy. Use an isolated workspace and no untrusted add-ons. Source assets from third-party marketplaces must remain private.
## Acceptance
Separate technical render pass from editorial pass. 9.5 and top two per criterion; Clio E-Tech parity separately. Conditional internal 0.2 tolerance only after repeated iterations and authorized pro models trial. No purchases, no new audio/vidIQ costs, no publishing. 
