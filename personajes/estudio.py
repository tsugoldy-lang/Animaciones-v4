"""Estudio de pose, 5.80 a 9.13 s. Coordenadas de pantalla sobre 190 × 338."""
import bpy as b
from pathlib import Path
from math import pi
import numpy as np
s=b.context.scene
s.frame_end=200
s['estudio']=True
s.timeline_markers.clear()
s.frame_set(1)
body=b.data.objects['CTRL · Camisa']
head=next(o for o in body.children if o.name.startswith('CTRL · Cabeza'))
keep={body,head,*head.children_recursive}
for o in body.children:
 if o.name in ('Camisa','Borde camisa'):keep.add(o)
for o in list(s.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
body.parent=None
body.animation_data_clear()
head.animation_data_clear()
head.rotation_euler=(0,0,0)
body.rotation_euler=(0,0,0)
shirt=b.data.objects['Camisa']
for c in shirt.data.color_attributes['Tono'].data:
 v=c.color[0]
 c.color=(.019+.044*v,.038+.071*v,.101+.15*v,1)
def paint(o,h):
 m=b.data.materials.get(h)
 if not m:
  m=b.data.materials.new(h)
  m.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(h))+(1,)
 o.data.materials.append(m)
 return o
def oval(x,y,z,w,h,color):
 b.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(x,z,-y))
 o=paint(b.context.object,color)
 o.scale=(w,min(h,1),h)
 return o
ink='261B20'
def rod(name,r,h=ink):
 c=b.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;c.use_fill_caps=True
 p=c.splines.new('POLY');p.points.add(1)
 o=b.data.objects.new(name,c);s.collection.objects.link(o)
 paint(o,h)
 return p.points
def line(pair,a,b,z,f=None):
 for q,(x,y) in zip(pair,(a,b)):
  q.co=(x,z,-y,1)
  if f:q.keyframe_insert('co',frame=f)
def key(o,k,v,f):
 setattr(o,k,v);o.keyframe_insert(k,frame=f)
def place(o,x,y,z,f):key(o,'location',(x,z,-y),f)
b.ops.object.camera_add(location=(95,-500,-169),rotation=(pi/2,0,0))
cam=s.camera=b.context.object
cam.data.type='ORTHO';cam.data.ortho_scale=338;cam.data.clip_end=1000
# Fondo de ensayo y apoyos fijos.
for y,h,col in [(169,190,'3D3830'),(161,32,'302F26'),(267,75,'493126')]:
 b.ops.mesh.primitive_cube_add(location=(95,140 if h==190 else 120,-y))
 paint(b.context.object,col).scale=(120,1,h)
for i,(w,col) in enumerate([(120,'241916'),(100,'CA925B'),(80,'492B1F'),(60,'E7B277'),(40,'37231D')]):
 oval(95,264,101-i*3,w,w*.52,col)
oval(95,271,80,38,9,'251919')
for x in [73,118]:
 line(rod('Silla',2,'93562F'),(x,128),(x,254),51)
 line(rod('Silla',2,'714023'),(x-6,205),(x-6,269),49)
line(rod('Respaldo',3,'915631'),(72,128),(119,128),50)
line(rod('Asiento',5,'B57641'),(63,205),(117,205),45)
for x in [29,173]:
 for dx in [-12,12]:line(rod('Pata',1.5,'78482E'),(x+dx,193),(x+dx*1.4,253),61)
 oval(x,194,55,23,5,'A16840')
 oval(x,191,53,23,4,'C88748')
for x in [50,141]:
 oval(x,267,40,19,8,'EDCBA3')
 oval(x,267,38,15,6,'FFF3CF')
oval(93,7,70,6,8,'FFF1BF')
# Tiempo, centro de cabeza, diámetro, borde inferior de la camiseta.
pose=[(5.8,88,68,86,183),(6.1,89,67,89,187),(6.2,91,74,87,190),
 (6.267,93,84,83,196),(6.3,95,88,80,198),(6.367,96,94,77,202),
 (6.467,97,97,77,204),(6.9,97,99,79,207),(7.1,97,95,82,207),
 (7.3,97,99,79,207),(7.8,96,98,80,207),(8.5,96,98,80,208),
 (8.8,96,100,82,211),(9.133,96,97,90,218)]
# Codo y mano de cada lado de la pantalla.
left=[(5.8,55,150,45,182),(6.13,55,150,45,186),(6.4,66,181,54,211),
 (8.1,65,179,54,213),(8.2,56,166,47,202),(8.3,43,147,33,181),
 (8.46,41,140,27,175),(8.7,41,144,29,179),(8.8,43,155,35,194),
 (8.9,54,171,44,212),(9.133,61,185,45,221)]
right=[(5.8,121,153,133,187),(6.13,122,155,135,192),(6.4,127,178,137,210),
 (7,128,181,139,213),(7.13,136,167,151,203),(7.3,147,154,171,181),
 (7.46,148,152,175,178),(7.6,147,151,175,178),(7.7,146,153,166,185),
 (7.8,139,165,152,199),(7.9,128,177,139,211),(8.7,129,179,139,214),(9.133,130,184,143,222)]
def sample(table,t):
 a,*values=zip(*table)
 return [float(np.interp(t,a,v)) for v in values]
for d,table in [(-1,left),(1,right)]:
 arm,fore,thigh,shin,foot=[rod(n,r) for n,r in [('Brazo',2.33),('Antebrazo',2.33),('Muslo',2.46),('Pierna',2.46),('Pie',2.6)]]
 joints=[oval(0,0,0,r,r,ink) for r in (2.36,2.36,4.55,2.52,2.6,2.6)]
 metal=[(oval(0,0,0,w,h,c),dx,dy) for w,h,c,dx,dy in [(10,9,'251E24',0,0),(9,7,'68524B',0,-1),(8,2,'D3A477',0,1),(6,3,'B6A798',0,4),(2,1,'FFF7D9',-3,-4)]]
 for f in range(1,201):
  t=5.8+(f-1)/60
  x,y,w,base=sample(pose,t)
  if d<0:
   sy=(base-y-.32*w)/1.50
   place(body,x,base,0,f)
   key(body,'scale',(w*.65/.821,55,sy),f)
   key(head,'location',(0,-.365,(base-y)/sy-.45*w/128/sy*100),f)
   key(head,'scale',(w/133*100/body.scale.x,1,w/128*100/sy),f)
  ex,ey,hx,hy=sample(table,t)
  shoulder=(x+d*.245*w,y+.516*w)
  elbow=(ex,ey);hand=(hx,hy)
  u=min(1,max(0,(t-6.1)/.30))
  k=max(0,t-8.6)*17
  knee=(x-25-14*u if d<0 else x+14+3*u,201+16*u+k)
  heel=(68 if d<0 else 105+6*u,271+6*u+k)
  toe=(heel[0]-7,heel[1]+13)
  for seg,a,z,depth in [(arm,shoulder,elbow,-20),(fore,elbow,hand,-20),(thigh,(x+d*13,base-10),knee,6),(shin,knee,heel,6),(foot,heel,toe,6)]:
   line(seg,a,z,depth,f)
  for j,p in enumerate((shoulder,elbow,hand,knee,heel,toe)):place(joints[j],*p,-20 if j<3 else 6,f)
  grabbed=t>=(8.46 if d<0 else 7.46)
  for j,(o,dx,dy) in enumerate(metal):
   place(o,(hx if grabbed else 27 if d<0 else 175)+dx,(hy+8 if grabbed else 183 if d<0 else 186)+dy,-15-j,f)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(Path(b.data.filepath).with_name('Estudio.blend')),compress=True)
