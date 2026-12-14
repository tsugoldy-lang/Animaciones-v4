"""Blender 4.3 -- ruta_poses ruta_salida"""
import bpy as b,sys
from math import sin,cos,pi,sqrt
from mathutils import Vector as V
from pathlib import Path
src,out=[Path(a).resolve() for a in sys.argv[-2:]]
out.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=False
s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100
s.render.filepath='//f_';s.render.fps=30;s.frame_end=150
s.view_settings.view_transform='Standard'
def mat(h):
 if h in b.data.materials:return b.data.materials[h]
 m=b.data.materials.new(h);m.use_nodes=True
 m.diffuse_color=tuple(((c/255+.055)/1.055)**2.4 for c in bytes.fromhex(h))+(1,)
 t=m.node_tree;n=t.nodes.new('ShaderNodeEmission');n.inputs[0].default_value=m.diffuse_color
 t.links.new(n.outputs[0],t.nodes['Material Output'].inputs[0]);return m
def key(o,a,v,f):
 setattr(o,a,v);o.keyframe_insert(a,frame=f)
def move(o,p,f):key(o,'location',p,f)
def box(p,r,h,name='Panel'):
 b.ops.mesh.primitive_cube_add(size=2,location=p)
 o=b.context.object;o.name=name;o.scale=r;o.data.materials.append(mat(h));return o
def ball(p,r,h,name='Articulación'):
 b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=p)
 o=b.context.object;o.name=name;o.scale=r;o.data.materials.append(mat(h));return o
ink='302438'
def wire(name,r,n=3,h=ink):
 c=b.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;c.resolution_u=8;c.use_fill_caps=True
 a=c.splines.new('NURBS');a.points.add(n-1);a.order_u=n;a.use_endpoint_u=True
 c.materials.append(mat(h));o=b.data.objects.new(name,c);s.collection.objects.link(o)
 return a.points
def bend(c,pts,f):
 for q,p in zip(c,pts):key(q,'co',(*p,1),f)
def ease(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def ramp(f,a,b):return ease((f-a)/(b-a))
# Pasillo, juntas del suelo y ventanales
box((0,1,-.09),(15,15,.08),'344D9D')
for i in range(-6,7):
 for j in range(-6,5):box((i*2,j*2,-.03),(.996,.996,.03),['537EE1','5985E6','507BDD'][(i+j)%3],'Baldosa')
box((0,8,4),(14,.1,5),'EBEFFA')
for z,h in [(.13,'384472'),(1.5,'53C7C3'),(6.1,'BBC9E2')]:box((0,7.8,z),(12,.08,.08),h)
for i in range(-3,4):
 x=i*2.2
 for w,h,y,col in [(1.11,1.86,7.7,'394766'),(1.055,1.8,7.64,'B4DDFB')]:box((x,y,3.83),(w,.03,h),col,'Ventanal')
 for j in range(4):
  z=.28+.26*((i*7+j*11)%5)
  box((x-.78+.51*j,7.56,2.04+z),(.247,.02,z),'8EB6E3')
 for j in [-.48,.45]:box((x+j,7.49,4.65),(.09,.015,.94),'D7F3FF').rotation_euler.y=.46
 box((x,7.43,3.81),(1.08,.03,.035),'526795')
box((0,2,6.8),(10,9,.1),'DCE6F4')
for i in range(-5,6):
 box((2*i,1,6.68),(.012,8,.02),'A6BCD7')
 box((0,i*2,6.68),(10,.012,.02),'A6BCD7')
for i in (-3,1,5):box((0,i,6.63),(.83,.69,.04),'FFFFFF')
for side in [-1,1]:
 x=side*3.2
 for y in [1.9,5.3]:
  box((x,y,.92),(.96,1.63,.92),ink)
  box((x,y-.03,.93),(.93,1.63,.87),'92AED9')
  box((x,y,1.86),(1,1.67,.055),ink)
  box((x,y,1.89),(.98,1.65,.04),'FFDAA5')
  for j,col in enumerate(['2D948C','FF8355','FFC457','30578A']):
   xx=x+side*(j*.215-.56)
   box((xx,y-.84,2.29),(.105,.35,.36),ink)
   box((xx,y-.86,2.29),(.09,.35,.34),col)
   box((xx,y-1.22,2.41),(.068,.012,.084),'FFFAE9')
   ball((xx,y-1.22,2.1),(.04,.016,.04),ink)
  box((x,y+.65,2.46),(.64,.09,.43),ink)
  box((x,y+.55,2.46),(.59,.015,.38),'49639C')
  box((x,y+.65,2.05),(.09,.07,.21),ink)
 ball((x,5.1,3),(.41,.38,.46),'438D75')
 for j in range(-2,3):ball((x+j*.19,5.05,3.22+cos(j)*.32),(.17,.17,.5),'6BB783').rotation_euler.y=j*.42
# Importar únicamente el torso, el rostro y sus expresiones.
def actor(name):
 with b.data.libraries.load(str(src/(name+'.blend'))) as (a,z):z.objects=a.objects
 objects=z.objects
 root=next(o for o in objects if o.name.startswith('CTRL · '+name.capitalize()))
 torso=next(o for o in objects if o.name.startswith('CTRL · Camisa'))
 head=next(o for o in objects if o.name.startswith('CTRL · Cabeza'))
 groups={}
 # Los objetos aún no enlazados se recorren mediante sus referencias de padre.
 children={o:[a for a in objects if a.parent==o] for o in objects}
 def visit(o,group=None):
  if o.parent==root and o!=torso:return
  if o.parent==torso and o!=head and (o.animation_data or o.name.startswith('CTRL')):return
  if o.name.startswith('CTRL · Cara'):group=o.name.split()[-1].split('.')[0]
  if group:groups.setdefault(group,[]).append(o)
  o.animation_data_clear();o.hide_viewport=False;o.hide_render=False
  s.collection.objects.link(o)
  for q in children[o]:visit(q,group)
 visit(root)
 return root,torso,head,groups
def animate(name,side):
 root,body,head,groups=actor(name)
 delay=0 if side<0 else 4
 moods=[(1,'paso' if side<0 else 'idea'),(39+delay,'asombro'),(49+delay,'idea'),(78+delay,'hola'),(95,'risa'),(122+delay,'hola'),(142,'idea')]
 for f,m in moods:
  assert m in groups,(m,groups.keys())
  for title,parts in groups.items():
   for o in parts:
    for prop in ('hide_render','hide_viewport'):key(o,prop,title!=m,f)
 limbs={}
 for d in [-1,1]:
  limbs[d]=(wire('Pierna',.038),wire('Zapato',.046,2),ball((0,0,0),(.046,)*3,ink),wire('Brazo',.039),ball((0,0,0),(.084,)*3,ink,'Mano'),ball((0,0,0),(.29,.14,.006),'355EB7','Contacto'))
 shadow=ball((0,0,0),(.66,.31,.005),'456BC8','Sombra')
 def center(t):
  u=min(1,max(0,t/60))
  return V((side*(1.57-.61*u),3.6*(1-u),0))
 for f in range(1,151):
  t=max(0,f-1-delay);phase=t*pi/15
  walk=1-ramp(t,48,60);jump=sin(pi*ramp(f,85,102))
  up=ramp(f,65+delay,87)-ramp(f,102,126+delay)
  pos=center(t);pos.z=1.62+.064*sin(phase)**2*walk+.011*sin(f*.17)+.065*jump-.055*sin(pi*ramp(f,76,86))
  move(root,pos,f);move(shadow,(pos.x,pos.y,.007),f)
  key(body,'rotation_euler',(0,side*(.034*sin(phase)*walk+.06*up),0),f)
  key(head,'rotation_euler',(.045*sin(phase*2)*walk+.09*sin(pi*ramp(f,105,118)),side*(.08*sin(f*.12)+.015*jump),-side*(.035+.126*ramp(f,26,51))),f)
  for d,(leg,shoe,toe,arm,hand,contact) in limbs.items():
   # El anclaje permanece en el mundo hasta el siguiente paso del mismo pie.
   start=0 if d==side else 15
   foot=center(0);lift=0
   for a in (start,start+30):
    if t<a:break
    k=min(1,(t-a)/15);target=center(min(a+22.5,60) if a<30 else 60)
    foot=foot.lerp(target,ease(k));lift=.19*sin(pi*k)
   foot.x+=d*.195;foot.z=.052+lift
   hip=pos+V((d*.13,0,.025))
   knee=hip.lerp(foot,.52)+V((d*.045,-.065-lift*1.6,0))
   bend(leg,[hip,knee,foot],f)
   tip=foot+V((d*.135,-.18,.03*sin(phase)*walk if lift>.01 else 0))
   bend(shoe,[foot,tip],f);move(toe,tip,f)
   move(contact,(foot.x,foot.y-.04,.015),f)
   shoulder=pos+V((d*.27+side*(.035*sin(phase)*walk+.06*up),-.35,1.09))
   wrist=shoulder+V((d*.19,-.24+d*side*.42*cos(phase)*walk,-1.01+.09*walk))
   if d==-side:
    h=ramp(f,62+delay,82+delay)
    wave=sin((f-74)*.36)*.14*(1-ramp(f,79,88))
    ready=V((side*(.28+wave),-.53,2.88))
    clap=ramp(f,83,92)-ramp(f,96,104)
    target=ready.lerp(V((side*.072,-.56,3.06)),clap)
    wrist=wrist.lerp(target,h-ramp(f,103,127+delay))
   else:
    wrist=wrist.lerp(pos+V((d*.36,-.49,.43)),.8*up)
   elbow=shoulder.lerp(wrist,.52)+V((d*(.18+.08*up),-.105,-.59*up if d==-side else 0))
   bend(arm,[shoulder,elbow,wrist],f);move(hand,wrist,f)
animate('empleado',-1);animate('mateo',1)
# Acento dibujado en el instante de contacto.
for i in (-1,0,1):
 ray=wire('Destello',.021,2,'FFB91F')
 for f in range(1,151):
  a=ramp(f,90,94);bump=ramp(f,94,99)
  origin=V((0,-.68,3.08));direction=V((.54*i,0,1-.27*abs(i)))
  bend(ray,[origin+direction*(.11+.12*a+.25*bump),origin+direction*(.11+.37*a)],f)
b.ops.object.camera_add()
cam=s.camera=b.context.object;cam.data.lens=41;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36
for f in range(1,151):
 x=-1.0+1.8*ramp(f,1,76)-1.68*ramp(f,93,150)
 dist=11.65-3.25*ramp(f,1,67)-.13*ramp(f,68,95)+.86*ramp(f,100,149)
 target=V((0,0,2.16+.55*ramp(f,65,90)-.55*ramp(f,100,144)))
 move(cam,(x,-dist,3.62-.82*ramp(f,8,88)),f)
 key(cam,'rotation_euler',(target-cam.location).to_track_quat('-Z','Y').to_euler(),f)
for f,title in [(1,'Entrada'),(39,'Se reconocen'),(65,'Saludo'),(92,'Contacto'),(105,'Risa')]:s.timeline_markers.new(title,frame=f)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(out/'Saludo.blend'),compress=True)
