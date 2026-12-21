"""Re-render generic cargo unloading using the V13 mesh and renderer, 1080p/24."""
import os,sys
from pathlib import Path
os.environ['REAL_RENDER_SIZE']='1920x1080'
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'v13'))
import motion13 as m
m.R=R
m.render('unload',5.5,24)
