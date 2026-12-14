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
fb.use()
ctx.enable(gl.DEPTH_TEST)
prog=ctx.program(vertex_shader="""#version 330
uniform mat4 mvp;
in vec3 vertex;
in vec3 tint;
out vec3 color;
void main(){gl_Position=mvp*vec4(vertex,1.);color=tint;}
""",fragment_shader="""#version 330
in vec3 color;
out vec4 pixel;
void main(){
 vec3 srgb=mix(12.92*color,1.055*pow(color,vec3(1./2.4))-.055,greaterThan(color,vec3(.0031308)));
 pixel=vec4(srgb,1.);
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
cache={}
def draw(f):
 s.frame_set(f)
 deps=bpy.context.evaluated_depsgraph_get()
 cam=s.camera
 projection=cam.calc_matrix_camera(deps,x=w,y=h) @ cam.matrix_world.inverted()
 fb.clear(.95,.97,1)
 for ob in s.objects:
  if ob.hide_render or ob.type not in ('MESH','CURVE'):continue
  dynamic=ob.type=='CURVE' and ob.data.animation_data is not None
  if ob.name not in cache:
   obj=ob.evaluated_get(deps)
   mesh=obj.to_mesh()
   cache[ob.name]=build(mesh)
   obj.to_mesh_clear()
  buf=cache[ob.name]
  if buf:
   prog['mvp'].write(np.asarray((projection @ ob.matrix_world).transposed(),dtype='f4'))
   buf[0].render()
  if dynamic:
   del cache[ob.name]
   if buf:
    for block in buf:block.release()
 return fb.read(components=4,alignment=1)
args=['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(s.render.fps),'-i','-']
vf=['-vf',f'vflip,scale={w//2}:{h//2}:flags=lanczos:out_color_matrix=bt709']
if '--prueba' in sys.argv:
 for f in (1,70,107,128,156,185,209,237,271,299):
  subprocess.run(args+vf+['-frames:v','1',str(out/f'prueba{f:03}.png')],input=draw(f),check=True)
else:
 cmd=args+['-i',str(out/'saludo.wav')]+vf+['-c:v','libx264','-threads','3','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out/(Path(bpy.data.filepath).stem+'.mp4'))]
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
  for f in range(1,s.frame_end+1):
   proc.stdin.write(draw(f))
   if f%20==0:print('Cuadro',f,flush=True)
  proc.stdin.close()
  if proc.wait():raise RuntimeError('Error de codificación')
