# V18 — hybrid Cycles and raster path
Requires local licensed models and exact V17 master at /mnt/data/Airport_V17_Pilote_Romain_1080p.mp4. No third party files are distributed. See README_V17.md for model import and software requirements.
- `blender -b --python cycles18.py -- rollers roller_grade 1 960 24` creates one genuine Cycles frame (indirect lighting with area lamps; no native denoiser in local Blender build). `bash finish_cycles18.sh` applies external denoise and a digital push over 48 frames. This is not native animated Cycles.
- `blender -b --python cycles18.py -- uld uld_cut 0 960 16` exports the cut mesh with representative luggage and same texture maps. `python render_cut18.py uld 1.8333333333 uld18_ext`; `python render_cut18.py uld_cut 2 uld18_cut`. Locked same camera prevents geometric jump. Cut is illustrative, not an engineering loading plan.
- `python hook18.py` produces visual variants A and B from exact V17 footage; retains the same spoken text, no functional audience test.
- `python montage18.py` constructs V18 with original audio/subtitle hashes preserved, checks exact 7200 frames / 300s.
Production direction: Cycles with OIDN enabled or GPU and 64+ samples, full native resolution, frame-driven animation. Until available use raster motion preserved in master; never present digital zoom as 3D motion.
