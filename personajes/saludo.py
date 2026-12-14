"""Blender 4.3 -- ruta_poses ruta_salida"""
import bpy as b,sys
from math import sin,cos,pi,sqrt
from mathutils import Vector as V
from pathlib import Path
src,out=[Path(a).resolve() for a in sys.argv[-2:]]
out.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100
s.render.filepath='//f_';s.render.fps=60;s.frame_end=300
s.view_settings.view_transform='Standard'
def mat(h):
 if h in b.data.materials:return b.data.materials[h]
 m=b.data.materials.new(h);m.use_nodes=True
 m.diffuse_color=tuple(((c/255+.055)/1.055)**2.4 for c in bytes.fromhex(h))+(1,)
 t=m.node_tree;n=t.nodes.new('ShaderNodeEmission');n.inputs[0].default_value=m.diffuse_color
 t.links.new(n.outputs[0],t.nodes['Material Output'].inputs[0]);return m
def key(o,a,v,f):
 setattr(o,a,v);o.keyframe_insert(a,frame=round(2*f-1))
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
  # Los laterales claros separan la silueta de manos y piernas.
  for level in range(3):
   z=.38+.56*level
   box((x-side*.962,y,z),(.012,1.59,.264),'849FCE')
   for k in (-.79,.79):
    box((x-side*.983,y+k,z+.06),(.023,.19,.031),'465278')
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
timeline=[1+i/2 for i in range(300)]
def animate(name,side):
 root,body,head,groups=actor(name)
 # Escalar las piezas desde la cintura, dejando intacta la cabeza.
 for piece in body.children:
  if piece==head:
   piece.location.z*=1.05
  else:
   piece.location.x*=.9;piece.location.z*=1.05
   piece.scale.x*=.9;piece.scale.z*=1.05
 body['ancho']=.9;body['altura']=1.05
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
 shoulders={d:ball((0,0,0),(.039,)*3,ink,'Hombro') for d in limbs}
 shadow=ball((0,0,0),(.66,.31,.005),'456BC8','Sombra')
 def center(t):
  # Aceleración y frenado progresivos de la pelvis.
  t=min(60,max(0,t))
  u=(t*t/16 if t<8 else 52-(60-t)**2/16 if t>52 else t-4)/52
  return V((side*(1.57-.61*u),3.6*(1-u),0))
 for f in timeline:
  t=max(0,f-1-delay);phase=t*pi/15
  walk=1-ramp(t,44,60);jump=sin(pi*ramp(f,85,102))
  up=ramp(f,65+delay,87)-ramp(f,102,126+delay)
  pos=center(t);pos.x-=side*.034*sin(phase)*walk
  pos.z=1.605+.051*sin(phase)**2*walk+.009*sin((f-delay)*.15)+.044*jump-.039*sin(pi*ramp(f,73,86))
  move(root,pos,f);move(shadow,(pos.x,pos.y,.007),f)
  lean=side*(.024*sin(phase-.22)*walk+.045*up)
  yaw=-side*.053*cos(phase)*walk
  key(body,'rotation_euler',(0,lean,yaw),f)
  key(head,'rotation_euler',(.022*sin(phase*2-.5)*walk+.075*sin(pi*ramp(f,103+delay,121+delay)),side*(.047*sin((f-delay)*.103)+.015*jump),-side*(.035+.126*ramp(f,26,51))),f)
  for d,(leg,shoe,toe,arm,hand,contact) in limbs.items():
   # El anclaje permanece en el mundo hasta el siguiente paso del mismo pie.
   start=0 if d==side else 15
   foot=center(0);lift=0
   for a in (start,start+30):
    if t<a:break
    k=min(1,(t-a)/15);target=center(min(a+22.5,60) if a<30 else 60)
    foot=foot.lerp(target,ease(k));lift=.157*sin(pi*k)**2
   foot.x+=d*.17;foot.z=.052+lift
   hip=pos+V((d*.115,0,.025))
   knee=hip.lerp(foot,.52)+V((d*.045,-.045-lift*2.1,0))
   bend(leg,[hip,knee,foot],f)
   tip=foot+V((d*.1155,-.18,-.34*lift*sin(2*pi*k) if t>=start else 0))
   bend(shoe,[foot,tip],f);move(toe,tip,f)
   move(contact,(foot.x,foot.y-.04,.015),f)
   shoulder=pos+V((d*.243+lean*1.14+.34*yaw,-.35+d*.24*yaw,1.144))
   move(shoulders[d],shoulder,f)
   wrist=shoulder+V((d*(.172+.048*sin(phase)**2*walk),-.18+d*side*.395*cos(phase-.18)*walk,-1.085+.084*cos(phase-.18)**2*walk))
   if d==-side:
    h=ramp(f,59+delay,82+delay)-ramp(f,103,130+delay)
    wave=.095*sin((f-73)*.29)*(1-ramp(f,78,87))
    ready=V((side*(.28+wave),-.60,2.93))
    clap=ramp(f,83,92)-ramp(f,96,104)
    target=ready.lerp(V((side*.072,-.56,3.06)),clap)
    # El antebrazo pasa hacia la cámara antes de llegar al saludo.
    arc=sin(pi*h)
    wrist=wrist.lerp(target,h)+V((d*.18*arc,-.52*arc,-.095*arc))
   else:
    wrist=wrist.lerp(pos+V((d*.36,-.49,.43)),.8*up)
   elbow=shoulder.lerp(wrist,.52)+V((d*(.16+.1*up),-.105,-.49*up if d==-side else -.045))
   bend(arm,[shoulder,elbow,wrist],f);move(hand,wrist,f)
animate('empleado',-1);animate('mateo',1)
# Acento dibujado en el instante de contacto.
for i in (-1,0,1):
 ray=wire('Destello',.021,2,'FFB91F')
 for f in timeline:
  a=ramp(f,90,94);bump=ramp(f,94,99)
  origin=V((0,-.68,3.08));direction=V((.54*i,0,1-.27*abs(i)))
  bend(ray,[origin+direction*(.11+.12*a+.25*bump),origin+direction*(.11+.37*a)],f)
b.ops.object.camera_add()
cam=s.camera=b.context.object;cam.data.lens=41;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36
for f in timeline:
 x=-.82+1.53*ramp(f,1,88)-1.38*ramp(f,88,151)
 dist=11.36-2.87*ramp(f,1,86)+.86*ramp(f,96,151)
 target=V((0,0,2.22+.24*ramp(f,55,90)-.24*ramp(f,97,146)))
 move(cam,(x,-dist,3.62-.82*ramp(f,8,88)),f)
 key(cam,'rotation_euler',(target-cam.location).to_track_quat('-Z','Y').to_euler(),f)
for f,title in [(1,'Entrada'),(39,'Se reconocen'),(65,'Saludo'),(92,'Contacto'),(105,'Risa')]:s.timeline_markers.new(title,frame=round(2*f-1))
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(out/'Saludo.blend'),compress=True)
