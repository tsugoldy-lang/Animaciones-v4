"""Pruebas sobre la escena generada de 300 cuadros."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
def find(name):
 return sorted([o for o in s.objects if o.name.split('.')[0]==name],key=lambda o:o.name)
feet=find('Zapato')
hands=find('Mano')
assert len(feet)==len(hands)==4
assert s.render.fps==60 and s.frame_end==300
assert len(find('CTRL · Camisa'))==2
for torso in find('CTRL · Camisa'):
 for part in torso.children:
  if part.name.startswith('CTRL · Cabeza'):
   assert tuple(part.scale)==(1.,1.,1.)
  else:
   assert abs(part.scale.x-.90)<1e-6 and abs(part.scale.z-1.05)<1e-6
holds=[None]*4
contacts=[]
for f in range(1,301):
 s.frame_set(f)
 gap=(hands[1].location-hands[2].location).length
 if gap<=.168:contacts.append(f)
 for o in hands:
  pt=world_to_camera_view(s,s.camera,o.location)
  assert .01<pt.x<.99 and .01<pt.y<.99,(f,o.name,pt)
 for j,o in enumerate(feet):
  ankle=o.data.splines[0].points[0].co.xyz
  assert ankle.z>=.0519
  if ankle.z<.05201:
   if holds[j] is not None:assert (ankle-holds[j]).length<.001,(f,j)
   holds[j]=ankle.copy()
  else:holds[j]=None
assert 183 in contacts and 191 in contacts,contacts
print('Contacto de manos',contacts)
print('300 cuadros comprobados')
