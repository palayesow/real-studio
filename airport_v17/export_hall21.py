"""Augment the existing licensed kit with original procedural industrial detail."""
from pathlib import Path
R=Path(__file__).resolve().parent
s=(R/'export_pro17.py').read_text()
s=s.replace("mode=sys.argv[sys.argv.index('--')+1]","mode='hall'")
a=s.index('bpy.context.view_layer.update()\n# material/texture attributes')
detail='''
# Original environmental detail; not a real airport layout.
matrack=mat('galvanized frame',(.26,.29,.31),.35,.63)
matpipe=mat('service conduits',(.22,.25,.27),.38,.55)
matcable=mat('cable tray',(.065,.085,.10),.6,.3)
matpanel=mat('control cabinet paint',(.30,.34,.34),.5,.25)
matfloor=mat('lane marking',(.76,.56,.065),.52)
matdark=mat('grille',(.055,.066,.076),.61,.4)
# service routes above roof cross beams
for y in [-6.2,-1.8,2.1,6.3]:
 for dx in [-.17,.17]:
  o=cylinder('service pipe',(0,y+dx,4.78),.045,40,matpipe);o.rotation_euler.y=math.pi/2
 for x in range(-18,19,3):
  cube('pipe support',(x,y,4.64),(.09,.47,.07),matrack)
  cube('ceiling hanger',(x,y,4.97),(.04,.04,.54),matrack)
for y in [-3.8,3.8]:
 cube('suspended cable tray',(0,y,4.41),(40,.25,.12),matcable)
 for x in range(-18,19,3):cube('tray hanger',(x,y,4.83),(.05,.05,.75),matrack)
# perimeter service cabinets and ventilation details
for x in [-15,-9,-3,3,9,15]:
 for y in [-8.8,8.8]:
  cube('electrical cabinet',(x,y,.95),(.92,.48,1.86),matpanel)
  cube('door seam',(x,y-.26 if y>0 else y+.26,.95),(.018,.02,1.72),matdark)
  for k in range(7):
   cube('vent slat',(x,y-.25 if y>0 else y+.25,1.44+k*.037),(.54,.026,.017),matdark)
  cube('cabinet footing',(x,y,.065),(1.03,.58,.1),matdark)
# walking lanes, directional markings and guard rails
for y in [-5.35,5.35]:
 for x in range(-18,19,3):
  cube('painted lane dash',(x,y,.014),(1.3,.07,.018),matfloor)
 for x in range(-18,19,3):
  cube('guard stanchion',(x,y,.54),(.075,.075,1.08),yellow)
 cube('guard top',(0,y,1.04),(39,.075,.075),yellow)
 cube('guard mid',(0,y,.56),(39,.05,.06),yellow)
# column feet and overhead bracing help read industrial scale
for x in range(-18,19,6):
 for y in [-7.5,7.5]:
  cube('baseplate',(x,y,.035),(.74,.74,.07),matrack)
  for dx in [-.27,.27]:
   for dy in [-.27,.27]:cylinder('anchor bolt',(x+dx,y+dy,.086),.025,.045,matrack)
'''
s=s[:a]+detail+s[a:]
s=s.replace("out/(mode+'.npz')","out/('hall21.npz')").replace("out/(mode+'.json')","out/('hall21.json')")
exec(compile(s,str(R/'export_pro17.py'),'exec'))
