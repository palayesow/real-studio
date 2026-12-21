"""REAL Studio V13: reusable mechanical visualization renderer.
Native 1080p EGL, procedural assets, Blender-authored bag geometry,
metal/roughness shader, contact shadows, continuous 3D camera paths.
No paid assets. Geometries intentionally explanatory, not OEM replicas.
"""
import os,sys,math,time,subprocess as sp
os.environ['LP_NUM_THREADS']='5';os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, moderngl as gl
from pathlib import Path
R=Path(__file__).resolve().parent; W,H=map(int,os.environ.get('REAL_RENDER_SIZE','1920x1080').split('x')); FPS=24
V=np.array; pi=math.pi
def norm(v): return v/max(np.linalg.norm(v),1e-8)
def rot(a):return V([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
def transform(p=(0,0,0),a=0,s=1):
 m=np.eye(4,dtype='f');m[:3,:3]=rot(a)*s;m[:3,3]=p;return m
# material colors in linear RGB, kind: matte/metal/light/rubber/red/translucent-style.
STEEL=(.29,.34,.38,1); EDGE=(.35,.42,.46,1); BLACK=(.012,.017,.021,3); FLOOR=(.19,.19,.17,0); WALL=(.30,.32,.31,0)
AMBER=(.78,.34,.045,0); CYAN=(.025,.43,.57,2); WHITE=(.68,.70,.69,0); RED=(.52,.017,.025,4); GLASS=(.015,.15,.23,5)
class Mesh:
 def __init__(self):self.parts=[]
 def tri(self,a,b,c,m,n=None):
  a,b,c=map(V,(a,b,c));n=norm(np.cross(b-a,c-a)) if n is None else n
  self.parts.extend([(*p,*n,*m) for p in (a,b,c)])
 def quad(self,a,b,c,d,m,n=None):
  self.tri(a,b,c,m,n);self.tri(a,c,d,m,n)
 def cube(self,p,s,m,a=0):
  q=V([(x,y,z) for x in [-.5,.5] for y in [-.5,.5] for z in [-.5,.5]])*V(s);q=q@rot(a).T+V(p)
  for f in [(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)]:self.quad(*(q[i] for i in f),m)
 def cylinder(self,p,r,l,m,axis=(0,0,1),n=20,r2=None):
  axis=norm(V(axis,dtype=float));u=norm(np.cross(axis,[0,1,0] if abs(axis[1])<.9 else [1,0,0]));v=np.cross(axis,u);p=V(p);r2=r if r2 is None else r2; bot=p-axis*l/2;top=p+axis*l/2
  for i in range(n):
   a,b=2*pi*i/n,2*pi*(i+1)/n;d1=u*math.cos(a)+v*math.sin(a);d2=u*math.cos(b)+v*math.sin(b)
   self.quad(bot+r*d1,bot+r*d2,top+r2*d2,top+r2*d1,m,norm(d1+d2))
   self.tri(bot,bot+r*d2,bot+r*d1,m,-axis);self.tri(top,top+r2*d1,top+r2*d2,m,axis)
 def torus(self,p,r,t,m,axis=(1,0,0),n=64,seg=12):
  axis=norm(V(axis,dtype=float));u=norm(np.cross(axis,[0,1,0] if abs(axis[1])<.9 else [1,0,0]));v=np.cross(axis,u);p=V(p)
  def pt(a,b):d=u*math.cos(a)+v*math.sin(a);return p+(r+t*math.cos(b))*d+t*math.sin(b)*axis
  for i in range(n):
   for j in range(seg):
    a,b=2*pi*i/n,2*pi*j/seg;d,e=2*pi*(i+1)/n,2*pi*(j+1)/seg
    self.quad(pt(a,b),pt(d,b),pt(d,e),pt(a,e),m)
 def beam(self,a,b,w,h,m):
  a,b=V(a),V(b);d=b-a;s=norm(np.cross([0,0,1],d));up=norm(np.cross(d,s));pts=[p+i*w/2*s+j*h/2*up for p in [a,b] for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]]
  for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:self.quad(*(pts[i] for i in f),m)
 def arr(self):return V(self.parts,dtype='f').reshape(-1,10)
def belt(m,points,w=1.16,roller=True):
 for j,(a,b) in enumerate(zip(points,points[1:])):
  a,b=V(a,dtype=float),V(b,dtype=float);d=b-a;side=norm(np.cross([0,0,1],d));length=np.linalg.norm(d);angle=math.atan2(d[1],d[0])
  m.beam(a,b,w,.12,BLACK)
  for s in [-1,1]:
   m.beam(a+side*s*(w/2+.045)+[0,0,-.055],b+side*s*(w/2+.045)+[0,0,-.055],.09,.28,EDGE)
   m.beam(a+side*s*(w/2+.07)+[0,0,.09],b+side*s*(w/2+.07)+[0,0,.09],.04,.06,STEEL)
  count=max(1,round(length/.23))
  if roller:
   for i in range(count):
    p=a+d*(i+.5)/count; m.cylinder(p+[0,0,.015],.046,w-.10,EDGE,side,n=10)
  for i in range(max(1,round(length/1.8)) if length>1.2 or j%5==0 else 0):
   p=a+d*(i+.4)/max(1,round(length/1.8))
   for s in [-1,1]:
    q=p+side*s*.47;m.cube((q[0],q[1],q[2]/2),(.09,.09,q[2]),STEEL);m.cube((q[0],q[1],.035),(.24,.21,.07),EDGE)
   m.beam(p-side*.48+[0,0,-.4],p+side*.48+[0,0,-.4],.065,.065,STEEL)
   m.cube(p+side*.70+[0,0,-.18],(.35,.32,.30),(.12,.18,.20,0),angle)
   m.cylinder(p+side*.88+[0,0,-.18],.10,.13,STEEL,side,n=16)
   for kk in range(5):m.cube(p+side*(.70+kk*.027)+[0,0,-.18],(.37,.012,.31),EDGE,angle)
   if j%5==0 and i==0:
    m.cube(p+side*.71+[0,0,.11],(.17,.10,.10),AMBER,angle)
    m.cylinder(p+side*.71+[0,0,.19],.036,.055,RED,n=12)
def hall(m,roof=True):
 m.cube((0,0,-.14),(32,24,.28),FLOOR)
 for x in range(-15,16,3):
  m.cube((x,0,.006),(.015,23,.012),(.026,.037,.042,0))
 for y in range(-11,12,3):m.cube((0,y,.007),(31,.016,.013),(.026,.037,.042,0))
 for y in [-9.5,9.5]:
  for x in range(-14,15,4):
   m.cube((x,y,3),(.28,.38,6),STEEL);m.cube((x,y,.14),(.7,.7,.28),EDGE)
 for y in ([-10,10] if roof else []):
  m.cube((0,y,3),(32,.14,6),WALL)
  for x in range(-15,16,2):m.cube((x,y-.08*np.sign(y),3),(.055,.10,6),EDGE)
 for x in (range(-15,16,4) if roof else []):
  m.cube((x,0,5.8),(.22,20,.35),STEEL)
  for y in [-5,0,5]:m.cube((x,y,5.55),(3.20,.23,.10),(.88,.90,.86,2))
 if roof:
  m.cube((0,0,6.04),(32,20,.12),WALL)
  for x in [-15.9,15.9]:m.cube((x,0,3),(.15,20,6),WALL)
  for y in [-8.8,8.8]:
   m.cylinder((0,y,4.80),.075,31,(.40,.13,.07,0),(1,0,0),16)
   m.cylinder((0,y+.27,4.52),.06,31,STEEL,(1,0,0),16)
   m.beam((-14,y,4.25),(14,y,4.25),.24,.12,EDGE)
   for x in range(-14,15,3):
    m.cube((x,y,3.2),(.12,.30,.14),STEEL)
    m.cube((x,y,1.3),(.18,.18,1.25),AMBER)
  for x in [-10,-3,4,11]:
   m.cube((x,-9.78,2.1),(2.1,.12,2.7),(.08,.12,.14,0))
   for j in range(8):m.cube((x,-9.68,1.0+j*.3),(2.05,.07,.05),EDGE)
 for x in range(-14,15,2):m.cube((x,-7,.012),(1.4,.065,.017),AMBER)
def path_sample(points,u):
 p=V(points);dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.clip(u,0,dist[-1]);return V([np.interp(u,dist,p[:,i]) for i in range(3)])
route=[(-11,-2,1.0),(-5,-2,1.0)]
route += [(-5+2.3*math.sin(a),.3-2.3*math.cos(a),1+.65*a/(pi/2)) for a in np.linspace(.10,pi/2,13)]
route += [(-2.7,3,1.85),(2,3,1.85),(10,3,1.85)]
branch=[(-5,-2,1.),(0,-2,1.),(2,-5,1.),(10,-5,1.)]
def smoothstep(f):return f*f*(3-2*f)
def track(u):
 p=path_sample(route,u);q=path_sample(route,u+.30);return p,math.atan2(q[1]-p[1],q[0]-p[0])
def mesh_hall(roof):
 m=Mesh();hall(m,roof);belt(m,route);belt(m,branch);belt(m,[(-12,6,1.05),(10,6,1.05)]);
 if not roof:belt(m,[(-12,-.2,2.85),(10,-.2,2.85)],roller=False)
 # barcode arch and marker lights
 for y in [-2.8,-1.2]:m.cube((-8,y,1.85),(.21,.25,1.65),EDGE)
 m.cube((-8,-2,2.63),(.25,1.85,.29),STEEL);m.cube((-8,-2,2.48),(.17,1.4,.06),CYAN)
 return m.arr()
def scanner():
 m=Mesh();m.cube((0,0,-.14),(15,12,.28),FLOOR);belt(m,[(-6,0,1.0),(6,0,1.0)]);m.cube((0,0,.44),(2.5,2.3,.8),STEEL)
 # open gantry with layered casing, scan ring and detector arc
 for x in [-.8,.8]:
  m.torus((x,0,1.70),.92,.12,EDGE);m.torus((x,0,1.70),.77,.045,(.06,.32,.39,1))
 for idx in range(32):
  a=2*pi*idx/32;y=.94*math.cos(a);z=1.70+.94*math.sin(a)
  m.cube((0,y,z),(.23,.11,.11),STEEL)
 for y in [-1.2,1.2]:m.cube((0,y,.70),(2.2,.23,.40),WHITE)
 m.cube((0,1.17,2.17),(2.2,.28,1.9),WHITE);m.cube((0,.52,2.81),(2.3,1.51,.18),WHITE)
 for x in [-1.08,1.08]:
  m.cube((x,0,2.86),(.12,2.38,.08),EDGE)
 for z in np.arange(1.20,2.55,.19):m.cube((0,1.33,z),(1.7,.045,.052),STEEL)
 m.cube((-.65,-1.24,1.03),(.70,.10,.45),(.05,.08,.10,0))
 for x in np.arange(-.94,-.40,.10):m.cube((x,-1.31,1.04),(.025,.035,.36),EDGE)
 for x in [-.9,.9]:
  m.cube((x,-1.24,.84),(.12,.11,.13),AMBER);m.cylinder((x,-1.30,.86),.034,.05,RED,axis=(0,1,0),n=12)
 m.cube((1.37,-1.29,1.63),(.14,.48,.62),STEEL);m.cube((1.28,-1.29,1.70),(.04,.41,.37),GLASS)
 return m.arr()
def storage():
 m=Mesh();m.cube((0,0,-.14),(20,13,.28),FLOOR)
 for x in range(-8,9,2):m.cube((x,-5.4,.014),(1.60,.08,.02),AMBER)
 for y in [-3.4,0,3.4]:
  for z in [1.05,2.25,3.45]:
   belt(m,[(-8,y,z),(8,y,z)],roller=True)
  for x in [-7.8,-4,0,4,7.8]:
   for dy in [-.72,.72]:m.cube((x,y+dy,2.1),(.12,.12,4.2),EDGE)
  for s in [-1,1]:
   m.beam((-8,y+s*.72,4.15),(8,y+s*.72,4.15),.10,.12,AMBER)
 return m.arr()
def aircraft():
 # Complete generic aircraft: fuselage ends, wings, twin engines, tail,
 # near-side lower cargo cutaway, no claim of specific OEM scale.
 m=Mesh();m.cube((0,0,-.15),(44,34,.3),FLOOR)
 for x in range(-18,19,3):m.cube((x,-7,.01),(2,.09,.02),AMBER)
 xs=[-15,-14.6,-13.9,-12.8,-11.6,-9,-6,-3,0,3,6,9,11,13,14.5,15.3]
 rs=[.08,.50,1.05,1.60,1.95,2.10,2.10,2.10,2.10,2.10,2.10,2.0,1.78,1.36,.80,.09]
 zc=4.25
 for j in range(len(xs)-1):
  for i in range(72):
   a,b=2*pi*i/72,2*pi*(i+1)/72
   # open near side in forward and aft cargo compartments, retain cabin
   if -9<=xs[j] and xs[j+1]<=9 and math.cos((a+b)/2)<-.18 and math.sin((a+b)/2)<-.04:continue
   p=lambda x,r,t:(x,r*math.cos(t),zc+r*math.sin(t))
   m.quad(p(xs[j],rs[j],a),p(xs[j+1],rs[j+1],a),p(xs[j+1],rs[j+1],b),p(xs[j],rs[j],b),WHITE)
 m.cube((0,0,4.02),(23,3.75,.12),EDGE);m.cube((0,0,2.8),(20,3.0,.12),STEEL)
 for x in np.arange(-10,11,.85):
  for sign in [-1,1]:m.cube((x,sign*2.03,4.67),(.36,.055,.23),GLASS)
 for x in [-8,-6,-4,4,6,8]:
  for y in [-.69,.69]:m.cube((x,y,3.29),(1.6,1.25,.85),STEEL)
 # wings / horizontal stabilizers
 for s in [-1,1]:
  a,b,c,d=(-4,s*1.2,3.72),(4,s*1.5,3.66),(7.7,s*13.9,4.22),(5.9,s*13.9,4.27)
  m.quad(a,b,c,d,EDGE);m.quad(V(a)-[0,0,.18],V(d)-[0,0,.09],V(c)-[0,0,.09],V(b)-[0,0,.18],WHITE)
  m.quad(a,d,V(d)-[0,0,.09],V(a)-[0,0,.18],WHITE)
  m.cylinder((-.6,s*5.2,2.84),.92,3.7,EDGE,(1,0,0),40);m.torus((-2.45,s*5.2,2.84),.71,.14,STEEL,axis=(1,0,0));m.cylinder((-2.47,s*5.2,2.84),.59,.04,BLACK,(1,0,0),40)
  m.quad((9.3,s*.55,4.8),(13.5,s*.65,4.75),(15.4,s*5.8,5.4),(13.7,s*5.8,5.5),EDGE)
 m.tri((10,0,5.1),(14.7,0,5.0),(13.6,0,10.0),WHITE);m.tri((10,0,5.1),(13.6,0,10.0),(14.7,0,5.0),WHITE)
 # wheels and cargo ramp
 for x,y in [(-10,0),(2,-1.65),(2,1.65)]:
  m.cube((x,y,1.25),(.15,.18,2.5),EDGE)
  for dy in [-.22,.22]:m.cylinder((x,y+dy,.48),.47,.28,BLACK,(0,1,0),28);m.cylinder((x,y+dy,.48),.22,.29,EDGE,(0,1,0),24)
 belt(m,[(-5,-8,.80),(-5,-4.0,2.16),(-5,-1.6,2.9)],w=1.1)
 m.cube((-5,-6,.38),(1.9,3.2,.48),AMBER)
 for x in [-5.8,-4.2]:
  for y in [-7,-5]:m.cylinder((x,y,.40),.39,.25,BLACK,(1,0,0),24)
 return m.arr()
ctx=gl.create_standalone_context(backend='egl');fb=ctx.simple_framebuffer((W,H));fb.use();ctx.enable(gl.DEPTH_TEST)
depth=ctx.depth_texture((1536,1536)); sf=ctx.framebuffer(depth_attachment=depth)
depth.compare_func='';depth.repeat_x=False;depth.repeat_y=False;depth.filter=(gl.NEAREST,gl.NEAREST)
vs='''#version 330
uniform mat4 vp,M,lightVP; in vec3 pos,nor,col; in float kind;out vec3 P,N,C;flat out int k;out vec4 L;
void main(){vec4 p=M*vec4(pos,1);P=p.xyz;N=mat3(M)*nor;C=col;k=int(kind+.1);L=lightVP*p;gl_Position=vp*p;}'''
fs='''#version 330
in vec3 P,N,C;flat in int k;in vec4 L;out vec4 frag;uniform vec3 eye,tint;uniform float tm;uniform int overrideColor;uniform sampler2D shadows;
float hash(vec2 p){vec3 h=fract(vec3(p.xyx)*.1031);h+=dot(h,h.yzx+33.33);return fract((h.x+h.y)*h.z);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
float shadow(vec3 n){vec3 p=L.xyz/L.w*.5+.5;if(p.x<0||p.x>1||p.y<0||p.y>1||p.z>1)return 1.;float z=p.z-.0019;float s=0.;for(int i=0;i<2;i++)for(int j=0;j<2;j++)s+=z<=texture(shadows,p.xy+(vec2(i,j)-.5)/1536.).r?1.:0.;return s*.25;}
vec3 directBRDF(vec3 n,vec3 v,vec3 l,vec3 c,float metal,float rough,vec3 energy){float nl=max(dot(n,l),0.);vec3 h=normalize(v+l);float nh=max(dot(n,h),0.),nv=max(dot(n,v),.03),vh=max(dot(v,h),0.);float a2=pow(rough,4.);float d=a2/(3.1416*pow(nh*nh*(a2-1.)+1.,2.));float gk=pow(rough+1.,2.)/8.;float g=nl/(nl*(1.-gk)+gk)*nv/(nv*(1.-gk)+gk);vec3 f0=mix(vec3(.04),c,metal);vec3 f=f0+(1.-f0)*pow(1.-vh,5.);return ((1.-f)*(1.-metal)*c/3.1416+d*g*f/max(.001,4.*nl*nv))*nl*energy;}
void main(){vec3 n=normalize(N),v=normalize(eye-P);if(dot(n,v)<0.)n=-n;vec3 c=C;if(k==4&&overrideColor==1)c=tint;
float metal=k==1?.78:0.,rough=k==1?.28:k==4?.27:k==3?.74:.65;
float grime=noise(P.xy*2.+P.z)*.08;float grain=hash(floor(P.xy*320.+P.z*173.));
if(k==1)c*=.87+.09*sin(P.x*195.+P.z*90.)+.04*grain;
else if(k==3)c*=.75+.16*noise(P.xy*70.)+.09*grain;
else if(k==4)c*=.90+.1*grain;
else c*=.94+grime;
vec3 l=normalize(vec3(-.45,-.52,.88)),r=reflect(-v,n);
float sh=shadow(n);
vec3 color=directBRDF(n,v,l,c,metal,rough,vec3(3.2,3.04,2.75))*mix(.14,1.,sh);
color+=c*(.18+.26*max(dot(n,normalize(vec3(.3,.7,.85))),0.))*(1.-metal);
float fres=pow(1.-max(dot(n,v),0.),5.);
vec3 env=vec3(.10,.14,.17)+vec3(.28,.32,.34)*max(r.z,0.);
float strip=exp(-pow((r.z-.57)*14.,2.))*smoothstep(-.8,.2,-r.y);
float strip2=exp(-pow((r.z-.80)*23.,2.))*.6;
env+=vec3(1.30,1.24,1.15)*(strip+strip2);
color+=env*mix(c*.40+vec3(.04)*fres,mix(c,vec3(.8),.20),metal);
if(k==4)color+=env*.10+fres*.17;
if(k==2)color=c*2.9+vec3(.12);
if(k==5)color=c*.7+env*.3;
if(k==3&&n.z>.75)color*=.78+.22*smoothstep(.025,.1,fract(P.x*12.-tm*2.7));
if(P.z<.035)color*=.86+.12*noise(P.xy*1.1)+.05*grain;
float fog=1.-exp(-length(P-eye)*.011);
color=mix(color,vec3(.10,.13,.16),fog*.35);
color=color*(2.51*color+.03)/(color*(2.43*color+.59)+.14);
color=pow(clamp(color,0.,1.),vec3(.4545));frag=vec4(color,1.);}
'''
pg=ctx.program(vertex_shader=vs,fragment_shader=fs)
dp=ctx.program(vertex_shader='#version 330\nuniform mat4 M,lightVP;in vec3 pos;void main(){gl_Position=lightVP*M*vec4(pos,1);}',fragment_shader='#version 330\nvoid main(){}')
objs={}; meshes={}
def register(n,arr):
 meshes[n]=arr
 b=ctx.buffer(arr.astype('f').tobytes());objs[n]=(ctx.vertex_array(pg,[(b,'3f 3f 3f 1f','pos','nor','col','kind')]),ctx.vertex_array(dp,[(b,'3f 28x','pos')]))
def view(eye,target):
 f=norm(V(target)-V(eye));r=norm(np.cross(f,[0,0,1.]));u=np.cross(r,f);v=V([r,u,-f]);return np.vstack((np.c_[v,-v@V(eye)],[0,0,0,1]))
def perspective(eye,target,lens):
 return V([[lens,0,0,0],[0,lens*16/9,0,0],[0,0,-1.001,-.10],[0,0,-1,0]])@view(eye,target)
def lightmat(target,span):
 p=V(target)+V([-15,-17,30]);return V([[1/span,0,0,0],[0,1/span,0,0],[0,0,-2/100,-1],[0,0,0,1]])@view(p,target)
def drawlist(scene,items,eye,target,lens,tm,span=16):
 L=lightmat(target,span).T.astype('f').tobytes();sf.use();sf.clear(depth=1);dp['lightVP'].write(L)
 all=[(scene,transform(),None)]+items
 for n,m,tint in all:
  dp['M'].write(m.T.tobytes());objs[n][1].render()
 fb.use();fb.clear(.047,.066,.079,1);depth.use(0);pg['shadows'].value=0;pg['lightVP'].write(L);pg['vp'].write(perspective(eye,target,lens).T.astype('f').tobytes());pg['eye'].value=tuple(eye);pg['tm'].value=tm
 for n,m,tint in all:
  pg['M'].write(m.T.tobytes());pg['overrideColor'].value=int(tint is not None);pg['tint'].value=tint or (.57,.018,.025);objs[n][0].render()
 return fb.read(alignment=1)
def setup(mode):
 register('bag',np.load(R.parent/'v10/bag.npy'))
 proxy=Mesh();proxy.cube((0,0,.16),(.72,.43,.29),RED);proxy.cube((0,0,.32),(.71,.42,.037),BLACK);proxy.cube((0,0,.36),(.23,.05,.041),STEEL)
 for x in [-.27,.27]:
  for y in [-.15,.15]:proxy.cylinder((x,y,.045),.05,.06,BLACK,(0,1,0),10)
 register('bag_proxy',proxy.arr())
 if mode in ['pov','network','sort','follow','hook']:register('hall',mesh_hall(mode in ['pov','follow']))
 if mode=='sort':
  gate=Mesh();gate.cube((.45,0,0),(.9,.12,.14),AMBER);gate.cylinder((0,0,0),.13,.22,EDGE);register('gate',gate.arr())
 if mode.startswith('scan'): 
  register('scanner',scanner());m=Mesh();m.torus((0,0,0),.72,.024,CYAN,axis=(1,0,0));register('ring',m.arr())
  m=Mesh();m.cube((0,0,.17),(.42,.30,.20),(.045,.37,.55,5));m.cube((-.20,.05,.20),(.15,.22,.25),(.67,.32,.04,0));m.cylinder((.20,-.10,.20),.065,.33,(.30,.63,.68,5));register('contents',m.arr())
 if mode in ['storage','release']:register('storage',storage())
 if mode in ['plane','load','unload']:register('aircraft',aircraft())
def frame(mode,t,d):
 f=t/d;items=[]
 def bag(p,a=0,s=1,tint=None):items.append(('bag_proxy' if s<.95 else 'bag',transform(p,a,s),tint or (.55,.014,.022)))
 if mode in ['pov','network','sort','follow','hook']:
  u=1+15*f;p,a=track(u);p[2]+=.075
  if mode=='pov':
   eye=p+V([0,0,.40]);q=path_sample(route,u+2.6);target=q+V([0,0,.44]);lens=1.10
  elif mode=='follow':
   eye=p+V([-2.1*math.cos(a)+1.45*math.sin(a),-2.1*math.sin(a)-1.45*math.cos(a),1.3]);target=p+V([.35,0,.3]);lens=1.3
  elif mode in ['hook','sort']:
   p=path_sample(branch,5.4+4.5*f);q=path_sample(branch,5.7+4.5*f);p[2]+=.075;a=math.atan2(q[1]-p[1],q[0]-p[0]);eye=(1.0+2*f,-6.7-.7*f,4.4);target=(0.1+1.0*f,-2.7-.9*f,1.20);lens=1.38
   if mode=='sort':items.append(('gate',transform((-.04,-1.52,1.18),-.2-.80*smoothstep(f)),None))
  else:eye=(10-2*f,-12+1.9*f,12.0);target=(-1,0,1.5);lens=1.26
  if mode!='pov':bag(p,a)
  for i in range(3):
   q,a2=track((u+4.1+i*5)%22);q[2]+=.075;bag(q,a2,.85,[(.018,.055,.13),(.095,.11,.12),(.20,.16,.095)][i])
  for i in range(3):
   q=path_sample(branch,(i*5+2+4*f)%18);q[2]+=.075;bag(q,0,.84,(.022,.055,.11))
  return drawlist('hall',items,eye,target,lens,t,17)
 if mode.startswith('scan'):
  x=-3.0+6*f if mode=='scanner' else -.75+1.5*f
  if mode=='scanreveal':
   items.append(('contents',transform((x,0,1.08)),None));items.append(('ring',transform((x,0,1.70)),None))
  else:bag((x,0,1.075))
  eye=(-3.0+2.0*f,-4.8+.7*f,3.3-.45*f);target=(x*.35,0,1.45);return drawlist('scanner',items,eye,target,1.63,t,7)
 if mode in ['storage','release']:
  for y in [-3.4,0,3.4]:
   for z in [1.125,2.325,3.525]:
    for x in [-6,-3,0,3,6]:
     if y==-3.4 and z==2.325:continue
     bag((x,y,z),0,.80,(.035,.075,.12) if x%2 else (.16,.13,.075))
  bag((-2+5*f if mode=='release' else -2,-3.4,2.325));eye=(5-2*f,-9.0,4.6) if mode=='release' else (8-2*f,-11+1.5*f,7.2-1.4*f);target=(0,-3.1,2.3) if mode=='release' else (0,0,2.0);return drawlist('storage',items,eye,target,1.45,t,12)
 for x in [-9,-7,-3,3,5,7,9]:
  for y in [-.65,.65]:bag((x,y,2.89),0,.84,(.033,.065,.105))
 u=f if mode!='unload' else 1-f;bag(path_sample([(-5,-8,.88),(-5,-4,2.24),(-5,-1.6,2.98)],6.5*u),pi/2)
 if mode=='plane':eye=(22-2*f,-27+2*f,11.5);target=(0,0,4);lens=1.35
 else:eye=(-10+2*f,-12+1.3*f,6.2);target=(-5,-2.3,3.15);lens=1.50
 return drawlist('aircraft',items,eye,target,lens,t,23)
def render(mode,d,fps=24):
 setup(mode);out=R/(mode+'.new.mp4');p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(fps),'-i','-','-vf','vflip,scale=1920:1080:flags=lanczos,fps=24','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(out)],stdin=sp.PIPE);start=time.time()
 for i in range(round(d*fps)):
  p.stdin.write(frame(mode,i/fps,d))
 p.stdin.close();assert p.wait()==0;out.replace(R/(mode+'.mp4'));print(mode,'done',round(time.time()-start,1),flush=True)
if __name__=='__main__':
 mode=sys.argv[1];render(mode,float(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 24)
