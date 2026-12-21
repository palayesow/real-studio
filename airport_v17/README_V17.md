# REAL Studio – V17 native 3D renderer
Incremental upgrade over airport-v16-renderer. Blender 4.3.2 exports triangle buffers; headless EGL/GLES3 with Mesa renders 1920×1080/24fps. Uses GGX direct lighting, tangent-frame normal maps derived from screen-space derivatives, roughness and metallic textures, approximate environment reflection, shadow map and localized bag contact shadow. No actual ray tracing or global illumination. Rollers rotate around their individual Y axes at distance/radius, with corresponding bag displacement. This is a simplified visual reconstruction, not an exact certified airport installation.
 
Local inputs (do not commit assets): follow V16 qualification and import steps, store kit_import.blend, ground_import.blend, ground/textures and work directory beside scripts. Copy the V16 master to ../recovery. Export using `blender -b --python export_pro17.py -- MODE` for hall/rollers/uld/load. Render exact clips:
 
- `python render_pro17.py hall 6.4166666667 hall_identity`
- `python render_pro17.py rollers 3.625 roller_macro`
- `python render_pro17.py hall 5.1666666667 hall_return`
- `python render_pro17.py uld 1.8333333333 cargo_uld`
- `python render_pro17.py load 1.8333333333 cargo_loader`
- `python montage17.py` (output /mnt/data; editable path). Original audio and captions are copied.
 
Private audience metrics must remain outside the repository. audience_gate.py consumes JSON containing numeric targets and observed fields, and explicitly returns null for missing measurements. Editorial grades are subjective and separate from observed analytics. No CI invocation required for this local test.
