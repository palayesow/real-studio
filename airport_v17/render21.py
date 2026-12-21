"""Cinema framing and physically legible industrial details, 1080p native raster."""
from pathlib import Path
R=Path(__file__).resolve().parent
s=(R/'render20.py').read_text()
# render20 dynamically loads render_pro17; replace source lookup with preprocessed copy.
s=s.replace("src=(R/'render_pro17.py').read_text()", """src=(R/'render_pro17.py').read_text()
src=src.replace("f'{mode}.json'","'hall21.json'").replace("f'{mode}.npz'","'hall21.npz'")
# tone down excessive flat fill and preserve stronger material contrast.
src=src.replace('(.12+.23*max(n.z,0.))','(.08+.19*max(n.z,0.))')
src=src.replace('a*=.96+.08*detail;', 'a*=.92+.16*detail;')""")
s=s.replace('vec3(.15,.19,.23)*lum','vec3(.095,.12,.16)*lum')
s=s.replace('hall20_pov','hall21_pov').replace('hall20_reveal','hall21_reveal')
s=s.replace('eye=(x-2.65,-2.65,1.45+1.20*t);target=(x+.8,.24,.80)','eye=(x-3.4,-3.65,1.8+2.0*t);target=(x+.7,.24,.73)')
exec(compile(s,str(R/'render20.py'),'exec'))
