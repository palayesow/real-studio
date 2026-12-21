"""Export procedural assets and pose to neutral NPZ for Blender Cycles."""
from pathlib import Path
import sys,json,numpy as np
import motion13 as m
R=Path(__file__).resolve().parent
mode=sys.argv[1];fraction=float(sys.argv[2]) if len(sys.argv)>2 else .34
m.setup(mode)
def capture(scene,items,eye,target,lens,tm,span=16):
 data={n:a for n,a in m.meshes.items()}
 desc={'scene':scene,'items':[(n,np.asarray(t).tolist(),c) for n,t,c in items],'eye':np.asarray(eye).tolist(),'target':np.asarray(target).tolist(),'lens':lens,'span':span}
 np.savez_compressed(R/(mode+'_scene.npz'),desc=json.dumps(desc),**data)
m.drawlist=capture;m.frame(mode,fraction*10,10)
