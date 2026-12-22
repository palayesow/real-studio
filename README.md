# REAL Studio
Runtime validation for Blender and Three.js. No private assets or credentials belong in this repository.

## Production standard — videos and Shorts
Read [AGENTS.md](AGENTS.md) and [the hook standard](studio/HOOK_STANDARD.md) before writing or rendering.
- `studio/hook_gate.py`: create and audit hook manifests, then pilot reviews.
- `studio/illustration_gate.py`: existing shot-manifest review.
- `studio/production_gate.py`: joint release gate for new workflows.
- Run `python3 -m unittest discover -s tests -p 'test_hook_gate.py'` for the editorial preflight regression suite.
