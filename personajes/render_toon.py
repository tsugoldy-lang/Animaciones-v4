"""Rasteriza las mallas evaluadas y sus colores de emisión en Blender 4.3."""
import bpy, numpy as np, sys, subprocess
from pathlib import Path
out=Path(bpy.data.filepath).parent
sys.path.insert(0,str(out/'lib'))
import moderngl as gl
s=bpy.context.scene
w,h=2*s.render.resolution_x,2*s.render.resolution_y
ctx=gl.create_standalone_context(backend='egl')
fb=ctx.simple_framebuffer((w,h),components=4)
cine=bool(s.get('cine'))
fb.use()
ctx.enable(gl.DEPTH_TEST)
prog=ctx.program(vertex_shader="""#version 330
uniform mat4 mvp;
uniform mat4 model;
out vec3 world;
in vec3 vertex;
in vec3 tint;
out vec3 color;
void main(){gl_Position=mvp*vec4(vertex,1.);color=tint;world=(model*vec4(vertex,1.)).xyz;}
""",fragment_shader="""#version 330
in vec3 color;
in vec3 world;
uniform int stage;
uniform float focus;
uniform vec2 size;
out vec4 pixel;
void main(){
 vec3 srgb=mix(12.92*color,1.055*pow(color,vec3(1./2.4))-.055,greaterThan(color,vec3(.0031308)));
 float blur=0.;
 if(stage==-1){
  vec2 uv=gl_FragCoord.xy/size;
  float halo=length((uv-vec2(.49,.977))*vec2(.5625,1.));
  float cone=1.-smoothstep(.06,.27,abs(uv.x-.49)/(.39+1.-uv.y));
  float light=.67+.40*cone+.11*uv.y;
  srgb*=light*vec3(1.,.945,.88);
  srgb+=vec3(1.,.76,.41)*(.45*exp(-halo*23.)+.09*cone*uv.y);
  srgb*=1.-.8*dot(uv-.5,uv-.5);
 }
 if(stage>0){
  vec2 uv=gl_FragCoord.xy/size;
  float distanceZ=1./gl_FragCoord.w;
  float sun=world.x+.53*world.y+.66*world.z;
  float stripe=smoothstep(.13,.32,fract((sun+.5)/4.6))*(1.-smoothstep(.66,.87,fract((sun+.5)/4.6)));
  float edge=dot(uv-.5,uv-.5);
  float glow=exp(-4.*dot(uv-vec2(.06,.81),uv-vec2(.06,.81)));
  if(stage==1){
   srgb=srgb*mix(vec3(.77,.84,.99),vec3(1.09,1.02,.87),stripe*.79);
   srgb+=vec3(.28,.15,.052)*glow+vec3(.024,.02,.035);
   blur=smoothstep(.035,.65,abs(focus/distanceZ-1.));
   srgb*=1.-.42*edge;
  }else{
   srgb=srgb*vec3(1.025,1.,.984)+vec3(.102,.056,.018)*glow;
   srgb*=1.-.16*edge;
  }
 }
 pixel=vec4(srgb,stage==1 ? blur : 1.);
}
""")
def build(mesh):
 n=len(mesh.vertices)
 v=np.empty(n*3,'f4')
 mesh.vertices.foreach_get('co',v)
 attr=mesh.color_attributes.get('Tono')
 if attr:
  c=np.empty(4*n,'f4')
  attr.data.foreach_get('color',c)
  colors=c.reshape(-1,4)[:,:3]
 else:
  colors=np.broadcast_to(mesh.materials[0].diffuse_color[:3],(n,3))
 coords=np.concatenate((v.reshape(n,3),colors),axis=1,dtype='f4')
 faces=np.empty(3*len(mesh.loop_triangles),'i4')
 mesh.loop_triangles.foreach_get('vertices',faces)
 if not len(faces):return None
 vb=ctx.buffer(coords);ib=ctx.buffer(faces)
 return ctx.vertex_array(prog,[(vb,'3f 3f','vertex','tint')],ib),vb,ib
# Conservar el búfer de profundidad para las oclusiones del mobiliario.
if cine:
 tex=ctx.texture((w,h),4)
 tex.repeat_x=tex.repeat_y=False
 layer=ctx.framebuffer([tex])
 post=ctx.program(vertex_shader="""#version 330
 out vec2 uv;
 void main(){
 uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(uv*2.-1.,0,1);
 }""",fragment_shader="""#version 330
 uniform sampler2D frame;
 in vec2 uv;
 out vec4 pixel;
 void main(){
 float radius=textureLod(frame,uv,0.).a;
 float lod=log2(1.+radius*min(22.,float(textureSize(frame,0).x)*.012));
 vec3 col=textureLod(frame,uv,lod).rgb;
 vec3 bloom=textureLod(frame,uv,6.).rgb;
 pixel=vec4(col+.16*max(bloom-vec3(.68),vec3(0)),1.);
 }""")
 screen=ctx.vertex_array(post,[])
cache={}
def draw(f):
 s.frame_set(f)
 deps=bpy.context.evaluated_depsgraph_get()
 cam=s.camera
 projection=cam.calc_matrix_camera(deps,x=w,y=h) @ cam.matrix_world.inverted()
 fb.clear(.95,.97,1)
 prog['size'].value=(w,h)
 prog['focus'].value=cam.data.dof.focus_distance
 for stage in ((1,2) if cine else (0,)):
  draw_layer(stage,projection,deps)
  if stage==1:
   ctx.copy_framebuffer(layer,fb)
   fb.use()
   tex.build_mipmaps()
   tex.use(0)
   ctx.disable(gl.DEPTH_TEST)
   screen.render(vertices=3)
   ctx.enable(gl.DEPTH_TEST)
 return fb.read(components=4,alignment=1)
def draw_layer(stage,projection,deps):
 prog['stage'].value=-1 if s.get('estudio') else stage
 for ob in s.objects:
  if ob.hide_render or ob.type not in ('MESH','CURVE'):continue
  if stage and (stage==2)!=bool(ob.parent or ob.animation_data or ob.type=='CURVE'):continue
  dynamic=ob.type=='CURVE' and ob.data.animation_data is not None
  if ob.name not in cache:
   obj=ob.evaluated_get(deps)
   mesh=obj.to_mesh()
   cache[ob.name]=build(mesh)
   obj.to_mesh_clear()
  buf=cache[ob.name]
  if buf:
   prog['model'].write(np.asarray(ob.matrix_world.transposed(),dtype='f4'))
   prog['mvp'].write(np.asarray((projection @ ob.matrix_world).transposed(),dtype='f4'))
   buf[0].render()
  if dynamic:
   del cache[ob.name]
   if buf:
    for block in buf:block.release()
args=['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(s.render.fps),'-i','-']
vf=['-vf',f'vflip,scale={w//2}:{h//2}:flags=lanczos:out_color_matrix=bt709']
if '--prueba' in sys.argv:
 for f in (1,70,107,128,156,185,209,237,271,299):
  subprocess.run(args+vf+['-frames:v','1',str(out/f'prueba{f:03}.png')],input=draw(f),check=True)
else:
 audio=[] if s.get('estudio') else ['-i',str(out/'saludo.wav')]
 cmd=args+audio+vf+['-c:v','libx264','-threads','3','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out/(Path(bpy.data.filepath).stem+'.mp4'))]
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
  for f in range(1,s.frame_end+1):
   proc.stdin.write(draw(f))
   if f%20==0:print('Cuadro',f,flush=True)
  proc.stdin.close()
  if proc.wait():raise RuntimeError('Error de codificación')
