"""Aplicar a la escena Saludo.blend con -- directorio_de_salida."""
import bpy as b,sys
from mathutils import Vector, Quaternion
from math import radians
from pathlib import Path
out=Path(sys.argv[-1]).resolve()
out.mkdir(exist_ok=True,parents=True)
s=b.context.scene
# Cuadro, posición XYZ, mirada XYZ, alabeo (grados), focal vertical en mm.
flight=[
 (1, -3.05,-.64,2.33, -2.59,.84,2.48, -10,26),
 (17,-2.25,-1.28,2.94, -1.18,2.55,3.28,-6,25),
 (39,-.34,-3.65,4.63, -.14,2.65,2.67,7,23),
 (65,1.82,-5.05,4.39, -.09,1.84,2.44,8,25),
 (90,2.48,-5.22,2.12, -.13,1.02,2.35,-1,25),
 (119,.61,-5.96,.47, -.08,.15,1.90,-7,23),
 (145,-1.69,-5.95,1.57, -.13,0,2.39,-6,25),
 (163,-1.91,-5.57,2.89, -.04,-.25,2.92,4,25),
 (186,-.06,-4.73,3.84,0,-.55,3.53,1,24),
 (207,1.74,-5.46,4.48,.06,0,2.96,-7,25),
 (235,2.72,-6.65,3.54,-.05,0,2.44,-4,27),
 (265,1.05,-7.05,1.59,.04,0,2.19,5,28),
 (300,-1.78,-7.66,2.84,-.10,0,2.25,0,30)]
def sample(t):
 i=next(i for i in range(len(flight)-1) if flight[i+1][0]>=t)
 prev,a,c,nxt=[flight[max(0,min(len(flight)-1,j))] for j in (i-1,i,i+1,i+2)]
 dt=c[0]-a[0];u=(t-a[0])/dt
 return [x*(1-3*u*u+2*u**3)+y*(3*u*u-2*u**3)+dt*(
   (y-p)/(c[0]-prev[0])*u*(1-u)**2+(q-x)/(nxt[0]-a[0])*u*u*(u-1))
   for p,x,y,q in list(zip(prev,a,c,nxt))[1:]]
old=s.camera;old.name='Cámara · Frontal'
cam=old.copy();cam.data=old.data.copy()
cam.animation_data_clear();cam.data.animation_data_clear()
s.collection.objects.link(cam);s.camera=cam;cam.name='Cámara · Vuelo'
cam.rotation_mode='QUATERNION'
for f in range(1,301):
 v=sample(f)
 cam.location=v[:3]
 cam.rotation_quaternion=(Vector(v[3:6])-cam.location).to_track_quat('-Z','Y') @ Quaternion((0,0,1),radians(v[6]))
 cam.data.lens=v[7]
 for a in ('location','rotation_quaternion'):cam.keyframe_insert(a,frame=f)
 cam.data.keyframe_insert('lens',frame=f)
# Compensación parcial de perspectiva para las capas gráficas de la cara.
# Se gira el conjunto alrededor de la mejilla, no del punto en el cuello.
heads=[o for o in s.objects if o.name.startswith('CTRL · Cabeza')]
samples=[]
for f in range(1,301):
 s.frame_set(f)
 for head in heads:
  parent=head.parent.matrix_world
  anchor=Vector((0,-.075,.455))
  center=head.matrix_world @ anchor
  a=(old.matrix_world.translation-center).normalized()
  z=(cam.matrix_world.translation-center).normalized()
  q=Quaternion().slerp(a.rotation_difference(z),.77)
  r=parent.to_quaternion().inverted() @ q @ head.matrix_world.to_quaternion()
  pos=parent.inverted() @ center-r @ anchor
  samples.append((f,head,pos,r))
for head in heads:
 head.animation_data_clear()
 head.rotation_mode='QUATERNION'
for f,head,pos,r in samples:
 head.location=pos;head.rotation_quaternion=r
 for prop in ('location','rotation_quaternion'):head.keyframe_insert(prop,frame=f)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(out/'Vuelo.blend'),compress=True)
