"""Ejecutar en un proceso nuevo de Blender 4.3 con --factory-startup."""
import bpy as b, json,sys,pathlib,math
from mathutils import Vector
src,out=sys.argv[sys.argv.index('--')+1:]
data=json.loads(pathlib.Path(src).read_text())
out=pathlib.Path(out).resolve()
out.mkdir(parents=True,exist_ok=True)
s=b.context.scene
b.ops.object.select_all(action='SELECT')
b.ops.object.delete(use_global=False)
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.use_denoising=False
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1080,1920,25
s.render.fps=30
s.render.filepath=str(out/'f_')
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='Standard'
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.42,.48,.65,1)
ink='20182A'
def mat(c):
 m=b.data.materials.get(c)
 if m:return m
 m=b.data.materials.new(c);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 rgba=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,)
 p.inputs['Base Color'].default_value=rgba
 p.inputs['Roughness'].default_value=.84
 p.inputs['Specular IOR Level'].default_value=.1
 return m
def shape(pos,r,c,box=False):
 if box:b.ops.mesh.primitive_cube_add(size=2,location=pos)
 else:
  b.ops.mesh.primitive_uv_sphere_add(location=pos)
  b.ops.object.shade_smooth()
 o=b.context.object;o.scale=r;o.data.materials.append(mat(c));return o
shape((0,1.3,1.6),(5,.1,4),'70B69E',True)
for k in range(12):shape((0,1.19,k*.28), (4,.01,.006),'497976',True)
shape((0,0,.95),(.34,.23,.52),'008F99')
shape((0,0,1.67),(.47,.33,.46),ink)
shape((0,-.038,1.67),(.443,.321,.43),'FFF3D9')
for x in [-.14,.14]:
 shape((x,-.344,1.70),(.026,.018,.046),ink)
 shape((x,-.325,1.81),(.077,.018,.014),ink)
 shape((x*2.45,-.15,1.07),(.045,.05,.28),ink)
shape((0,-.4,.84),(2,.61,.1),'ECC07D',True)
shape((0,-.66,.968),(.19,.19,.04),ink)
button=shape((0,-.66,1.025),(.15,.15,.08),'FF3525')
mouth=shape((0,-.346,1.56),(.07,.017,.015),ink)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,col in [((-2,-3,4),270,(1,.81,.6)),((2,-2,2),95,(.65,.78,1))]:
 b.ops.object.light_add(type='AREA',location=pos)
 l=b.context.object;l.data.energy=power;l.data.size=3;l.data.color=col;aim(l,(0,0,1.5))
def tc(f):
 ms=round(f*1000/30)
 return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
n=0;subs=''
for i,p in enumerate(data['planos'],1):
 d=p['frames'];assert isinstance(d,int) and d>1
 b.ops.object.camera_add()
 cam=b.context.object;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.lens=p['mm']
 if i==1:s.camera=cam
 s.timeline_markers.new('P%02d'%i,frame=n+1).camera=cam
 for f,key in [(n+1,'desde'),(n+d,'hasta')]:
  cam.location=p[key];aim(cam,p['mira'])
  for attr in ['location','rotation_euler']:cam.keyframe_insert(attr,frame=f)
  mouth.scale.z=.069 if p['sorpresa'] else .015
  mouth.keyframe_insert('scale',frame=f)
  button.location.z=.982 if p['sorpresa'] else 1.025
  button.keyframe_insert('location',frame=f)
 subs+=f"{i}\n{tc(n)} --> {tc(n+d)}\n{p['texto']}\n\n";n+=d
s.frame_end=n;s.frame_set(1)
(out/'voz.srt').write_text(subs,encoding='utf8')
b.ops.wm.save_as_mainfile(filepath=str(out/'escena.blend'))
