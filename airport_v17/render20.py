"""Native 1080p cinematic hall camera. Shares V17 mesh loader and raster path."""
from pathlib import Path
R=Path(__file__).resolve().parent
src=(R/'render_pro17.py').read_text()
# Change illumination only for indoor shots, keeping original source untouched.
src=src.replace('float fog=1.-exp(-length(eye-P)*(indoors>.5?.009:.003));', '''
// Light bouncing from the lit ceiling and low-level warm practicals.
if(indoors>.5){
 float lum=pow(max(n.z,0.),0.5);
 float bay=.5+.5*cos(P.x*1.57);
 lit+=diffuse*(vec3(.15,.19,.23)*lum+vec3(.14,.10,.065)*bay*.32);
}
float fog=1.-exp(-length(eye-P)*(indoors>.5?.018:.003));''')
src=src.replace("if variant=='hall_return':eye=(x+.7,3.4,3.4-.6*t);target=(x+.3,.05,.7)", """if variant=='hall_return':eye=(x+.7,3.4,3.4-.6*t);target=(x+.3,.05,.7)
  if variant=='hall20_pov':
   eye=(x-.57,-.23,1.23+.08*t);target=(x+2.75,.05,.82)
  if variant=='hall20_reveal':
   eye=(x-2.65,-2.65,1.45+1.20*t);target=(x+.8,.24,.80)""")
src=src.replace('return eye,target,49,model','return eye,target,(59 if variant=="hall20_pov" else 49),model')
src=src.replace('Reconstitution 3D","load"','Reconstitution 3D - vue de principe","load"')
exec(compile(src,str(R/'render_pro17.py'),'exec'))
