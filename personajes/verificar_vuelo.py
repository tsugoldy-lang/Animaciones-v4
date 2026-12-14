"""Blender en segundo plano. Comprobar el recorrido sobre Vuelo.blend."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
cam=s.camera
def find(name):
 return sorted([o for o in s.objects if o.name.split('.')[0]==name],key=lambda o:o.name)
eyes=find('Pupila')
hands=find('Mano')
assert len(eyes)==len(hands)==4
assert s.frame_end==300 and s.render.fps==60
path=[]
for f in range(1,301):
 s.frame_set(f)
 pos=cam.location.copy();path.append(pos)
 assert .12<pos.z<6.5 and pos.y<0,(f,pos)
 if f>1:assert (pos-path[-2]).length<.24
 def screen(o):
  p=world_to_camera_view(s,cam,o.matrix_world.translation)
  assert p.z>0
  return p
 # La entrada revela primero al empleado de camisa azul.
 if f>=37:
  for eye in eyes:
   x,y,_=screen(eye)
   assert .09<x<.91 and .12<y<.93,(f,eye.name,x,y)
 if 180<=f<=193:
  for o in hands[1:3]:
   x,y,_=screen(o)
   assert .38<x<.62 and .4<y<.6,(f,x,y)
print('Longitud',sum((a-b).length for a,b in zip(path,path[1:])))
print('Alturas',min(p.z for p in path),max(p.z for p in path))
print('Encuadre verificado en los 300 cuadros')
