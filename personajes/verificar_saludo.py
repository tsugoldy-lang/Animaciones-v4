"""Pruebas sobre la escena generada de 600 cuadros."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
def find(name):
 return sorted([o for o in s.objects if o.name.split('.')[0]==name],key=lambda o:o.name)
feet=find('Zapato')
hands=find('Mano')
assert len(feet)==len(hands)==4
assert s.render.fps==60 and s.frame_end==600
assert len(find('CTRL · Camisa'))==2
for torso in find('CTRL · Camisa'):
 for part in torso.children:
  if part.name.startswith('CTRL · Cabeza'):
   assert tuple(part.scale)==(1.,1.,1.)
  else:
   assert abs(part.scale.x-.90)<1e-6 and abs(part.scale.z-1.05)<1e-6
torsos=find('CTRL · Camisa')
anchors=find('Hombro')
assert len(anchors)==4
bounds=[]
for torso in torsos:
 border=next(o for o in torso.children if o.name.startswith(('Chaleco · borde','Borde camisa')))
 transform=torso.matrix_world.inverted() @ border.matrix_world
 xs=[(transform @ vertex.co).x for vertex in border.data.vertices]
 bounds.append((min(xs),max(xs)))
holds=[None]*4
contacts=[]
arms=find('Brazo')
legs=find('Pierna')
eyes=find('Pupila')
assert len(arms)==len(legs)==len(eyes)==4
apertures=[[] for _ in eyes]
flights=[[],[]]
for f in range(1,601):
 s.frame_set(f)
 for i,torso in enumerate(torsos):
  local=torso.matrix_world.inverted()
  for j,d in enumerate((-1,1)):
   point=local @ anchors[2*i+j].location
   margin=d*(torso['costado'+str(d)]-point.x)
   assert abs(margin-.049)<1e-5,(f,margin)
   if f<=78:
    hand=local @ hands[2*i+j].location
    assert abs(d*(hand.x-bounds[i][j])-.113)<1e-5
   assert abs(point.z+torso.location.z-1.144)<1e-5
 gap=(hands[1].location-hands[2].location).length
 if gap<=.168:contacts.append(f)
 for j,o in enumerate(eyes):apertures[j].append(o.scale.z)
 for j,o in enumerate(arms):
  a,m,b=[q.co.xyz for q in o.data.splines[0].points]
  assert (a-b).length<1.201,(f,j)
  assert (b-hands[j].location).length<.001
 for j in range(2):
  air=all(o.data.splines[0].points[0].co.z>.053 for o in feet[2*j:2*j+2])
  if air and (not flights[j] or flights[j][-1][-1]<f-1):flights[j].append([])
  if air:flights[j][-1].append(f)
 for o in hands:
  pt=world_to_camera_view(s,s.camera,o.location)
  assert .01<pt.x<.99 and .01<pt.y<.99,(f,o.name,pt)
 for j,o in enumerate(feet):
  ankle=o.data.splines[0].points[0].co.xyz
  assert (legs[j].data.splines[0].points[-1].co.xyz-ankle).length<.001
  assert ankle.z>=.0519
  if ankle.z<.05201:
   if holds[j] is not None:assert (ankle-holds[j]).length<.001,(f,j)
   holds[j]=ankle.copy()
  else:holds[j]=None
assert all(len(jumps)==7 for jumps in flights)
assert all(min(values)<.005 and max(values)>.09 for values in apertures)
print('Saltos por personaje', [[(v[0],v[-1]) for v in jumps] for jumps in flights])
assert {183,191,525,533}<=set(contacts) and all(178<=f<=195 or 520<=f<=537 for f in contacts),contacts
print('Contacto de manos',contacts)
print('600 cuadros comprobados')
