"""Headless OpenGL ES renderer with shadow-map, textured meshes and camera paths.
Local software Mesa rendering; no third-party models in source distribution."""
import ctypes as C, math, json, sys, time, subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parent; W,H=1920,1080
E=C.CDLL('libEGL.so.1');G=C.CDLL('libGLESv2.so.2')
P=C.c_void_p;I=C.c_int;U=C.c_uint;F=C.c_float;B=C.c_ubyte
def b(lib,n,r,a):
 f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
d=b(E,'eglGetPlatformDisplay',P,[U,P,P])(0x31DD,None,None);assert b(E,'eglInitialize',U,[P,P,P])(d,None,None)
b(E,'eglBindAPI',U,[U])(0x30A0);attr=(I*13)(0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3025,24,0x3038);cfg=P();n=I();assert b(E,'eglChooseConfig',U,[P,P,P,I,P])(d,attr,C.byref(cfg),1,C.byref(n))
sa=(I*5)(0x3057,W,0x3056,H,0x3038);s=b(E,'eglCreatePbufferSurface',P,[P,P,P])(d,cfg,sa);ca=(I*3)(0x3098,3,0x3038);ctx=b(E,'eglCreateContext',P,[P,P,P,P])(d,cfg,None,ca);assert b(E,'eglMakeCurrent',U,[P,P,P,P])(d,s,s,ctx)
def gl(n,r,a):return b(G,'gl'+n,r,a)
def ptr(a):return a.ctypes.data_as(P)
create=gl('CreateShader',U,[U]);source=gl('ShaderSource',None,[U,I,P,P]);compile=gl('CompileShader',None,[U]);status=gl('GetShaderiv',None,[U,U,P]);slog=gl('GetShaderInfoLog',None,[U,I,P,P]);prog=gl('CreateProgram',U,[]);attach=gl('AttachShader',None,[U,U]);link=gl('LinkProgram',None,[U]);pstatus=gl('GetProgramiv',None,[U,U,P]);plog=gl('GetProgramInfoLog',None,[U,I,P,P])
def shader(t,src):
 k=create(t);st=C.c_char_p(src.encode());source(k,1,C.byref(st),None);compile(k);v=I();status(k,0x8B81,C.byref(v))
 if not v.value:
  buf=C.create_string_buffer(8192);slog(k,len(buf),None,buf);raise RuntimeError(buf.value)
 return k
def program(v,f):
 p=prog();attach(p,shader(0x8B31,v));attach(p,shader(0x8B30,f));link(p);a=I();pstatus(p,0x8B82,C.byref(a))
 if not a.value:
  buf=C.create_string_buffer(8192);plog(p,len(buf),None,buf);raise RuntimeError(buf.value)
 return p
V='''#version 300 es
precision highp float;
layout(location=0) in vec3 pos;layout(location=1) in vec3 norm;layout(location=2) in vec2 uv;
uniform mat4 model,vp,lightVP;out vec3 P,N;out vec2 UV;out vec4 shadow;
void main(){vec4 w=model*vec4(pos,1.);P=w.xyz;N=mat3(model)*norm;UV=uv;shadow=lightVP*w;gl_Position=vp*w;}'''
FR='''#version 300 es
precision highp float;
in vec3 P,N;in vec2 UV;in vec4 shadow;uniform vec3 base,eye,lightDir;uniform float rough,metal,texOn,indoors;uniform sampler2D tex,depthMap,normalTex,roughTex,metalTex;uniform float normalOn,roughOn,metalOn;uniform float bagX,rollerScene;out vec4 color;
float shade(){vec3 p=shadow.xyz/shadow.w*.5+.5;if(p.x<0.||p.x>1.||p.y<0.||p.y>1.||p.z>1.)return 1.;float val=0.;float bias=max(.0007,.002*(1.-max(dot(normalize(N),lightDir),0.)));for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){float z=texture(depthMap,p.xy+vec2(float(i),float(j))/2048.).r;val+=p.z-bias<z?1.:.24;}return val/9.;}
void main(){
vec3 n=normalize(N);vec3 a=mix(base,pow(texture(tex,UV).rgb,vec3(2.2)),texOn);
vec3 v=normalize(eye-P);vec3 h=normalize(lightDir+v);
if(normalOn>.5){vec3 dp1=dFdx(P),dp2=dFdy(P);vec2 du1=dFdx(UV),du2=dFdy(UV);vec3 t=cross(dp2,n)*du1.x+cross(n,dp1)*du2.x;vec3 b=cross(dp2,n)*du1.y+cross(n,dp1)*du2.y;float scale=inversesqrt(max(max(dot(t,t),dot(b,b)),.00001));vec3 mapped=texture(normalTex,UV).rgb*2.-1.;n=normalize(mat3(t*scale,b*scale,n)*mapped);}
float r=clamp(mix(rough,texture(roughTex,UV).r,roughOn),.12,.95);
float m=clamp(mix(metal,texture(metalTex,UV).r,metalOn),0.,1.);
float nd=max(dot(n,lightDir),0.),nv=max(dot(n,v),.01),nh=max(dot(n,h),0.),hv=max(dot(h,v),0.);
float alpha=r*r;float a2=alpha*alpha;float d=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.));
float k=(r+1.)*(r+1.)/8.;float g=nd/(nd*(1.-k)+k)*nv/(nv*(1.-k)+k);
vec3 f0=mix(vec3(.04),a,m),f=f0+(1.-f0)*pow(1.-hv,5.);
vec3 spec=d*g*f/max(4.*nd*nv,.01);float sh=shade();
vec3 refl=reflect(-v,n);float sky=smoothstep(-.4,.85,refl.z);
vec3 env=mix(vec3(.08,.10,.12),vec3(.63,.75,.90),sky);
if(indoors>.5){float strip=pow(max(0.,cos((P.y+refl.y*2.)*1.57)),14.);env=mix(vec3(.07,.09,.115),vec3(.95,1.,1.07),clamp(strip*max(refl.z,0.)+.16*sky,0.,1.));}
float detail=fract(sin(dot(floor(P*180.),vec3(12.9898,78.233,37.719)))*43758.5453);
a*=.96+.08*detail;
vec3 diffuse=a*(1.-m);vec3 lit=diffuse*(.12+.23*max(n.z,0.)) + (diffuse/3.14159+spec)*nd*sh*(indoors>.5?2.5:3.6) + env*(f0+(1.-f0)*pow(1.-nv,5.))*(1.-.45*r);
if(rollerScene>.5 && P.z<.671 && P.z>.48){float contact=exp(-pow((P.x-bagX)/.54,4.)-pow(P.y/.39,4.));lit*=1.-.65*contact;}
float fog=1.-exp(-length(eye-P)*(indoors>.5?.009:.003));lit=mix(lit,indoors>.5?vec3(.12,.15,.18):vec3(.4,.48,.57),fog);lit=clamp((lit*(2.51*lit+.03))/(lit*(2.43*lit+.59)+.14),0.,1.);color=vec4(pow(lit,vec3(1./2.2)),1.);}'''
DV='''#version 300 es
layout(location=0) in vec3 pos;uniform mat4 model,vp;void main(){gl_Position=vp*model*vec4(pos,1.);}'''
DF='''#version 300 es
precision highp float;void main(){}'''
main=program(V,FR);dep=program(DV,DF)
use=gl('UseProgram',None,[U]);loc=gl('GetUniformLocation',I,[U,C.c_char_p]);uMat=gl('UniformMatrix4fv',None,[I,I,B,P]);u3=gl('Uniform3f',None,[I,F,F,F]);u1=gl('Uniform1f',None,[I,F]);ui=gl('Uniform1i',None,[I,I])
def mat(p,k,v):
 a=np.ascontiguousarray(v.T,dtype=np.float32);uMat(loc(p,k.encode()),1,0,ptr(a))
def vec(p,k,v):u3(loc(p,k.encode()),*map(float,v))
def scalar(p,k,v):u1(loc(p,k.encode()),v)
def integer(p,k,v):ui(loc(p,k.encode()),v)
genbuf=gl('GenBuffers',None,[I,P]);bindbuf=gl('BindBuffer',None,[U,U]);bufdata=gl('BufferData',None,[U,C.c_ssize_t,P,U]);genvao=gl('GenVertexArrays',None,[I,P]);bindvao=gl('BindVertexArray',None,[U]);enableattr=gl('EnableVertexAttribArray',None,[U]);attrib=gl('VertexAttribPointer',None,[U,I,U,B,I,P]);draw=gl('DrawArrays',None,[U,I,I])
gentex=gl('GenTextures',None,[I,P]);bindtex=gl('BindTexture',None,[U,U]);texparam=gl('TexParameteri',None,[U,U,I]);teximg=gl('TexImage2D',None,[U,I,I,I,I,I,U,U,P]);active=gl('ActiveTexture',None,[U]);mipmap=gl('GenerateMipmap',None,[U]);pixel=gl('PixelStorei',None,[U,I]);pixel(0x0CF5,1);pixel(0x0D05,1)
def tex(path):
 t=U();gentex(1,C.byref(t));bindtex(0x0DE1,t.value)
 arr=np.asarray(Image.open(path).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS).transpose(Image.Transpose.FLIP_TOP_BOTTOM)) if path else np.full((1,1,3),255,np.uint8)
 arr=np.ascontiguousarray(arr);teximg(0x0DE1,0,0x1907,arr.shape[1],arr.shape[0],0,0x1907,0x1401,ptr(arr));texparam(0x0DE1,0x2801,0x2703);texparam(0x0DE1,0x2800,0x2601);mipmap(0x0DE1);return t.value
genfb=gl('GenFramebuffers',None,[I,P]);bindfb=gl('BindFramebuffer',None,[U,U]);attachfb=gl('FramebufferTexture2D',None,[U,U,U,U,I]);check=gl('CheckFramebufferStatus',U,[U]);viewport=gl('Viewport',None,[I,I,I,I]);clear=gl('Clear',None,[U]);clearcol=gl('ClearColor',None,[F,F,F,F]);enable=gl('Enable',None,[U]);read=gl('ReadPixels',None,[I,I,I,I,U,U,P]);finish=gl('Finish',None,[])
depth=U();gentex(1,C.byref(depth));bindtex(0x0DE1,depth.value);teximg(0x0DE1,0,0x81A6,2048,2048,0,0x1902,0x1405,None)
for k,v in [(0x2801,0x2600),(0x2800,0x2600),(0x2802,0x812F),(0x2803,0x812F)]:texparam(0x0DE1,k,v)
fb=U();genfb(1,C.byref(fb));bindfb(0x8D40,fb.value);attachfb(0x8D40,0x8D00,0x0DE1,depth.value,0);assert check(0x8D40)==0x8CD5
enable(0x0B71)
def unit(a):a=np.asarray(a,dtype=float);return a/np.linalg.norm(a)
def view(e,t):
 e=np.array(e);f=unit(np.array(t)-e);r=unit(np.cross(f,[0,0,1]));u=np.cross(r,f);v=np.eye(4);v[:3,:3]=[r,u,-f];v[:3,3]=-v[:3,:3]@e;return v
def perspective(fov,aspect,n=.08,f=130):
 a=1/math.tan(math.radians(fov)/2);return np.array([[a/aspect,0,0,0],[0,a,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0]])
def ortho(r,n=.1,f=120):return np.array([[1/r,0,0,0],[0,1/r,0,0],[0,0,-2/(f-n),-(f+n)/(f-n)],[0,0,0,1]])
def transform(x,y,z,a=0,scale=1):
 c=math.cos(a);s=math.sin(a);return np.array([[c*scale,0,s*scale,x],[0,scale,0,y],[-s*scale,0,c*scale,z],[0,0,0,1]])
mode=sys.argv[1];dur=float(sys.argv[2]);frames=int(round(dur*24));variant=sys.argv[3] if len(sys.argv)>3 else mode;desc=json.loads((R/'work'/f'{mode}.json').read_text());npz=np.load(R/'work'/f'{mode}.npz')
meshes=[]
for m in desc:
 a=np.ascontiguousarray(npz[m['key']]);vao=U();vbo=U();genvao(1,C.byref(vao));bindvao(vao.value);genbuf(1,C.byref(vbo));bindbuf(0x8892,vbo.value);bufdata(0x8892,a.nbytes,ptr(a),0x88E4)
 for idx,n,off in [(0,3,0),(1,3,12),(2,2,24)]:enableattr(idx);attrib(idx,n,0x1406,0,32,P(off))
 m.update(vao=vao.value,count=len(a),tid=tex(m['texture']),nid=tex(m.get('normal')),rid=tex(m.get('roughmap')),mid=tex(m.get('metalmap')));meshes.append(m)
lightdir=unit([-7,-9,13] if mode not in ('hall','rollers') else [2,-4,12]);lightvp=ortho(5 if mode=='rollers' else (21 if mode=='hall' else 13))@view(lightdir*34,[0,0,0])
def pose(t):
 if mode=='rollers':
  x=-1.55+2.80*t; model=transform(x,0,.67)
  if variant=='roller_macro':return (x-.95,-1.25,1.37),(x+.22,0,.78),44,model
  return (x-1.65,-2.1,1.65),(x+.35,0,.85),47,model
 if mode=='hall':
  x=-3.03+2.42*t; model=transform(x,0,.62)
  # camera tracks hero, rotates from close trailing view to side perspective.
  eye=(x-1.9,-1.46,1.48+0.25*t);target=(x+.48,.03,.77)
  if variant=='hall_return':eye=(x+.7,3.4,3.4-.6*t);target=(x+.3,.05,.7)
  return eye,target,49,model
 if mode=='load':
  x=-2.9+5.6*t;z=.798+(x+3.484)*.3083+.045
  return (5.2-2.6*t,-7.7,6.5),(0.15,0,1.5),41,transform(x-.0225,0,z,-math.atan(.3083),.91)
 tt=t*.5 if mode=="uld" else .5+t*.5
 return (3.3-.6*tt,-4.55+.43*tt,2.9-.18*tt),(0,0,1.14),39,np.eye(4)
def model_for(m,bag,t):
 g=m["group"]
 if g==1:return bag
 if g>=100:
  x=(g-100-22)*.145;ang=2.8*t/.07;return transform(x,0,.6,ang)@transform(-x,0,-.6)
 return np.eye(4)
def frame(i):
 t=i/max(frames-1,1);eye,target,fov,bag=pose(t);vp=perspective(fov,W/H)@view(eye,target)
 bindfb(0x8D40,fb.value);viewport(0,0,2048,2048);clear(0x100);use(dep);mat(dep,'vp',lightvp)
 for m in meshes:
  if m['material'] in ('ceiling panels','light strips'):continue
  mat(dep,'model',model_for(m,bag,t));bindvao(m['vao']);draw(4,0,m['count'])
 bindfb(0x8D40,0);viewport(0,0,W,H);clearcol(.43,.51,.61,1);clear(0x4100);use(main);mat(main,'vp',vp);mat(main,'lightVP',lightvp);vec(main,'eye',eye);vec(main,'lightDir',lightdir);scalar(main,'indoors',int(mode in ('hall','rollers')));scalar(main,'bagX',bag[0,3]);scalar(main,'rollerScene',int(mode=='rollers'));integer(main,'tex',0);integer(main,'depthMap',1);active(0x84C1);bindtex(0x0DE1,depth.value);active(0x84C0)
 for m in meshes:
  mat(main,'model',model_for(m,bag,t));vec(main,'base',m['color']);scalar(main,'rough',m['roughness']);scalar(main,'metal',m['metallic']);scalar(main,'texOn',int(bool(m['texture'])));bindtex(0x0DE1,m['tid']);
  for unitno,key,flag,sampler,tid in [(2,'normal','normalOn','normalTex','nid'),(3,'roughmap','roughOn','roughTex','rid'),(4,'metalmap','metalOn','metalTex','mid')]:
   integer(main,sampler,unitno);scalar(main,flag,int(bool(m.get(key))));active(0x84C0+unitno);bindtex(0x0DE1,m[tid])
  active(0x84C0);bindvao(m['vao']);draw(4,0,m['count'])
 a=np.empty((H,W,4),np.uint8);read(0,0,W,H,0x1908,0x1401,ptr(a));return np.ascontiguousarray(a[::-1,:,:3])
if 'still' in sys.argv:
 Image.fromarray(frame(frames//2)).save(R/'work'/f'{variant}_gl.png')
else:
 name=variant
 p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-vf',"format=yuv420p,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text="+({"rollers":"Reconstitution 3D - rouleaux motorises","hall":"Reconstitution 3D","load":"Chargement direct - vue de principe","uld":"Conteneur de soute LD3 - vue de principe","uld_cut":"Vue en coupe - chargement illustratif","uld_cut19":"Vue en coupe - chargement illustratif"}[mode])+":fontsize=32:fontcolor=white:box=1:boxcolor=0x101a24@0.82:boxborderw=11:x=(w-tw)/2:y=h-106",'-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-bf','0','-video_track_timescale','12288',str(R/'work'/f'{name}.mp4')],stdin=sp.PIPE)
 for i in range(frames):
  p.stdin.write(frame(i).tobytes())
  if i%24==0:print(mode,i,'/',frames,flush=True)
 p.stdin.close();assert p.wait()==0

