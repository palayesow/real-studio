"""Prevent silently mixing Cycles cached frames across rendering settings."""
from pathlib import Path
import hashlib,json,sys,subprocess as sp
from PIL import Image
R=Path(__file__).resolve().parent
def config(mode,variant,n,w,samples):
 inputs=[R/'cycles19.py',R/'export_pro17.py',R/('kit_import.blend' if mode in ('hall','rollers') else 'ground_import.blend')]
 return dict(mode=mode,variant=variant,frames=n,width=w,height=w*9//16,samples=samples,inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs})
def prepare(mode,variant,n,w,samples):
 assert variant.isidentifier(),'safe variant name required'
 folder=R/'v19'/variant;folder.mkdir(parents=True,exist_ok=True);manifest=folder/'config.json'
 cfg=config(mode,variant,n,w,samples)
 if manifest.exists():
  assert json.loads(manifest.read_text())==cfg,'different configuration; choose a new variant'
 elif list(folder.glob('*.png')):
  raise RuntimeError('unqualified cached frames; choose a fresh variant')
 else:manifest.write_text(json.dumps(cfg,indent=2))
 for img in folder.glob('*.png'):
  assert img.stem.isdigit() and int(img.stem)<n
  with Image.open(img) as im:
   assert im.size==(w,w*9//16)
   im.verify()
 return cfg
if __name__=='__main__':
 mode,variant,n,w,samples=sys.argv[1:6];n,w,samples=map(int,(n,w,samples));prepare(mode,variant,n,w,samples)
 if '--check-only' not in sys.argv:sp.run(['blender','-b','-P',str(R/'cycles19.py'),'--',mode,variant,str(n),str(w),str(samples)],check=True)
