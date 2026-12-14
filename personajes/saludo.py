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
s.render.filepath='//f_';s.render.fps=60;s.frame_end=600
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
 # Los objetos aún no enlazados se recorren mediante sus referencias de padre.
 children={o:[a for a in objects if a.parent==o] for o in objects}
 def visit(o):
  if o.parent==root and o!=torso:return
  if o.parent==torso and o!=head and (o.animation_data or o.name.startswith('CTRL')):return
  if o.name.startswith('CTRL · Cara'):return
  o.animation_data_clear();o.hide_viewport=False;o.hide_render=False
  s.collection.objects.link(o)
  for q in children[o]:visit(q)
 visit(root)
 return root,torso,head
timeline=[1+i/2 for i in range(600)]
SHIFT=171  # Segundo acto: repetición desplazada del choque.
def pulse(t,a,b,c,d):
 return ramp(t,a,b)-ramp(t,c,d)

def flight(f,start,length):
 u=max(0,min(1,(f-start)/length))
 return 4*u*(1-u)

def expression(head,side,delay):
 # Reloj de actuación local. Todos los rasgos se mueven con la cabeza.
 glasses=side>0
 pigment='533936' if glasses else '695755'
 def spot(label,h):
  o=ball((0,0,0),(1,1,1),h,label);o.parent=head
  return o
 def curve(label,w,h):
  a=wire(label,w,3,h);s.objects[label].parent=head
  return a
 def dot(o,f,x,z,depth,rx,rz):
  move(o,(x,-depth,z),f)
  key(o,'scale',(rx,min(rx,rz)*.24,rz),f)
 eyes=[]
 for d in (-1,1):
  label=('Mateo' if glasses else 'Empleado')+str(d)
  eyes.append((d,spot('Pupila',pigment),spot('Brillo','FFFFFF'),
               curve('Párpado'+label,.018,pigment),curve('Ceja'+label,.018,pigment)))
 smile=curve('Sonrisa'+str(side),.018,pigment)
 mouth=spot('Boca','502739');teeth=spot('Dientes','FFFEF9');tongue=spot('Lengua','F47E74')
 for f in range(1,302):
  t=f-delay
  wow=pulse(t,29,37,42,51)+pulse(t,236,244,250,259)
  joy=ramp(t,41,57)
  laugh=joy*(.52+.48*sin((t-54)*.37))
  blink=sum(pulse(t,a,a+2,a+2,a+5) for a in (18,46,68,104,168,196,227,288))
  shut=max(blink,pulse(t,51,57,62,67),pulse(f,86,91,97,102),pulse(t,111,118,125,131),ramp(t,137,144)-ramp(t,157,163),pulse(f,86+SHIFT,91+SHIFT,97+SHIFT,102+SHIFT),pulse(t,276,283,290,296))
  gaze=-side*(.005+.029*pulse(t,18,34,99,122))
  for d,eye,glint,lid,brow in eyes:
   x=(.19*d-.065) if glasses else (.155*d-.075)
   z=.46 if glasses else .48
   depth=.694 if glasses else .671
   opening=.001+(1-shut)*(.071+.025*wow+.008*joy)
   dot(eye,f,x+gaze,z,depth,.054+.008*wow,opening)
   dot(glint,f,x+gaze-.016,z+.33*opening,depth+.017,.011*(1-shut)+.0001,opening*.16)
   w=.101-.018*shut
   y=z+(.071+.025*wow)*(1-shut)-.032*shut
   bend(lid,[(x-w,-depth,y),(x,-depth-.009,y+.014+.128*shut),(x+w,-depth,y)],f)
   arc=(.637 if glasses else .595)+.023*wow+.008*joy+.017*forehead(t,d)
   bend(brow,[(x-.086,-depth,arc-.013*d),(x,-depth,arc+.036+.023*joy),(x+.086,-depth,arc+.013*d)],f)
  x=-.069;w=.092+.061*joy-.042*wow
  opening=.002+.075*wow+joy*(.046+.053*laugh)
  y=(.191 if glasses else .229)-.014*wow+.006*laugh
  r=.037*(1-wow)*(1-joy)+.022*joy
  bend(smile,[(x-w,-.691,y+r),(x,-.691,y-r*.85),(x+w,-.691,y+r)],f)
  dot(mouth,f,x,y,.697,w*(.1+.90*min(1,opening/.045)),opening)
  dot(teeth,f,x,y+opening*.47,.725,w*.78*joy+.0001,.24*opening*joy+.0001)
  dot(tongue,f,x,y-opening*.56,.724,w*.52*joy+.0001,opening*.26*joy+.0001)

def forehead(t,d):
 return sin(t*.29+d*.7)*.65+d*pulse(t,18,25,30,37)

def animate(name,side):
 root,body,head=actor(name)
 # Escalar las piezas desde la cintura, dejando intacta la cabeza.
 for piece in body.children:
  if piece==head:
   piece.location.z*=1.05
  else:
   piece.location.x*=.9;piece.location.z*=1.05
   piece.scale.x*=.9;piece.scale.z*=1.05
 body['ancho']=.9;body['altura']=1.05
 # Usar los costados reales de la prenda, que no son simétricos.
 border=next(o for o in body.children if o.name.startswith(('Chaleco · borde','Borde camisa')))
 height=1.144-body.location.z
 points=[border.location+v.co*border.scale for v in border.data.vertices]
 crossing=[]
 for edge in border.data.edges:
  a,b=(points[i] for i in edge.vertices)
  if min(a.z,b.z)<=height<max(a.z,b.z):
   crossing.append(a.lerp(b,(height-a.z)/(b.z-a.z)).x)
 lateral={-1:min(crossing),1:max(crossing)}
 waist={-1:min(p.x for p in points),1:max(p.x for p in points)}
 for d in (-1,1):
  body['costado'+str(d)]=lateral[d]
 delay=0 if side<0 else 4
 expression(head,side,delay)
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
  walk=1-ramp(t,44,60)
  # Despegue compartido, luego dos saltos a destiempo.
  hop=flight(f,84,17)+flight(f,84+SHIFT,17)
  cheer=flight(f-delay,111,14)+flight(f-delay,172,14)+flight(f-delay,202,14)
  last=flight(f-delay,131,11)+flight(f-delay,224,11)
  air=.335*hop+.245*cheer+.15*last
  dip=sum(pulse(f-offset,a-7,a-2,a-2,a) for a,offset in [(84,0),(111,delay),(131,delay),(172,delay),(202,delay),(224,delay),(84+SHIFT,0)])
  land=sum(pulse(f-offset,a,a+2,a+2,a+6) for a,offset in [(101,0),(125,delay),(142,delay),(186,delay),(216,delay),(235,delay),(101+SHIFT,0)])
  fiesta=ramp(t,40,60)
  bounce=sin((t-46)*.34)*fiesta
  up=sum(ramp(f-o,65+delay,87)-ramp(f-o,102,126+delay) for o in (0,SHIFT))
  pos=center(t);pos.x+=side*(-.05*sin(phase)*walk+.06*bounce+.036*last)
  pos.z=1.596+.067*sin(phase)**2*walk+.023*bounce+air-.155*dip-.092*land
  move(root,pos,f);move(shadow,(pos.x,pos.y,.007),f)
  lean=side*(.036*sin(phase-.22)*walk-.028*up+.048*bounce+.035*cheer)
  yaw=-side*.053*cos(phase)*walk
  key(body,'rotation_euler',(0,lean,yaw),f)
  key(head,'rotation_euler',(.02*sin(phase*2)*walk+.06*dip-.062*hop+.034*bounce,side*(.067*sin(t*.17)+.11*cheer-.068*last),-side*(.028+.113*pulse(t,15,33,96,124))),f)
  for d,(leg,shoe,toe,arm,hand,contact) in limbs.items():
   # El anclaje permanece en el mundo hasta el siguiente paso del mismo pie.
   start=0 if d==side else 15
   foot=center(0);lift=0
   for a in (start,start+30):
    if t<a:break
    k=min(1,(t-a)/15);target=center(min(a+22.5,60) if a<30 else 60)
    foot=foot.lerp(target,ease(k));lift=.157*sin(pi*k)**2
   kick=hop*(.34 if d==side else .08)+cheer*(.25 if d!=side else .06)+last*.08
   foot.x+=d*(.17+air*.22+kick*.38)
   foot.y+=kick*1.65;foot.z=.052+lift+air+kick
   hip=pos+V((d*.109+.15*lean,.06,.162))
   knee=hip.lerp(foot,.52)+V((d*(.06+.36*dip+.2*land+.76*kick+.29*air),-.08-lift*2.35-.66*dip-.38*land-1.18*kick,0))
   bend(leg,[hip,knee,foot],f)
   tip=foot+V((d*(.1155+.08*air),-.18,-.34*lift*sin(2*pi*k) if t>=start else 0))
   bend(shoe,[foot,tip],f);move(toe,tip,f)
   move(contact,(foot.x,foot.y-.04,.015),f)
   rotation=body.rotation_euler.to_matrix()
   origin=pos+body.location
   shoulder=origin+rotation @ V((lateral[d]-d*.049,-.275,height))
   move(shoulders[d],shoulder,f)
   swing=d*side*cos(phase-.18)*walk
   wrist=origin+rotation @ V((waist[d]+d*.113,-.30+.36*swing,.004+.075*swing**2))
   # Manos arriba, con desfase entre ambos lados y recuperación del codo.
   outer=d==side
   cheer_up=pulse(t,40+(4 if outer else 0),54,55,68) if t<70 else 0
   if outer:
    strength=cheer_up*.87+pulse(t,70,85,97,106)*.82+pulse(t,103,113,117,126)+pulse(t,125,134,152,164)+pulse(t,168,176,190,198)+pulse(t,198,206,218,228)+pulse(t-SHIFT,70,85,97,106)*.82+pulse(t-SHIFT,103,113,117,126)+ramp(t,282,292)
    reach=V((d*(.55+.11*cos(t*.34)),-.26,.77+.145*sin(t*.36)))
   else:
    strength=cheer_up*.78+pulse(t,102,115,121,130)+pulse(t,129,137,152,164)+pulse(t,183,191,206,214)+pulse(t-SHIFT,102,115,121,130)+ramp(t,285,295)
    reach=V((d*(.39+.068*cos(t*.34)),-.34,.78+.135*sin(t*.36)))
   strength=min(1,strength)
   wrist=wrist.lerp(shoulder+reach,strength)+V((d*.14,-.54,0))*sin(pi*strength)
   if not outer:
    h=sum(ramp(f-o,61+delay,80+delay)-ramp(f-o,99,111+delay) for o in (0,SHIFT))
    ready=shoulder+V((d*(.39+.085*sin((f-70)*.37)),-.32,.48+.14*cos((f-74)*.39)))
    clap=sum(ramp(f-o,82,92)-ramp(f-o,96,104) for o in (0,SHIFT))
    target=ready.lerp(V((side*.074,-.61,3.55)),clap)
    wrist=wrist.lerp(target,h)+V((d*.10,-.42,0))*sin(pi*h)
   # Resolver la flexión según la distancia hombro-muñeca.
   axis=wrist-shoulder
   radius=min(1.20,axis.length)
   axis.normalize()
   wrist=shoulder+axis*radius
   pole=V((d*(.95 if outer else .19),.46,-.84))
   pole-=axis*pole.dot(axis)
   pole.normalize()
   flex=sqrt(max(0,1.20**2-radius**2))
   elbow=shoulder.lerp(wrist,.5)+pole*(.86*flex)
   # En reposo los dos brazos siguen la misma guía lateral.
   guide=origin+rotation @ V((waist[d]+d*.155,-.36+.17*swing,.56))
   elbow=guide.lerp(elbow,min(1,1.5*(strength+(0 if outer else h))))
   bend(arm,[shoulder,elbow,wrist],f);move(hand,wrist,f)
animate('empleado',-1);animate('mateo',1)
# Acento dibujado en el instante de contacto.
for i in (-1,0,1):
 ray=wire('Destello',.021,2,'FFB91F')
 for f in timeline:
  o=SHIFT if f>170 else 0
  a=ramp(f-o,90,94);bump=ramp(f-o,94,99)
  origin=V((0,-.68,3.58));direction=V((.54*i,0,1-.27*abs(i)))
  bend(ray,[origin+direction*(.11+.12*a+.25*bump),origin+direction*(.11+.37*a)],f)
b.ops.object.camera_add()
cam=s.camera=b.context.object;cam.data.lens=41;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36
for f in timeline:
 x=-.48+.96*ramp(f,1,88)-.89*ramp(f,88,151)+.75*ramp(f,151,240)-.34*ramp(f,240,301)
 dist=11.45-1.72*ramp(f,1,86)+.28*ramp(f,96,151)-.3*ramp(f,226,257)+.9*ramp(f,268,301)
 target=V((0,0,2.22+.24*ramp(f,55,90)-.24*ramp(f,97,146)+.24*ramp(f,226,261)-.24*ramp(f,268,298)))
 move(cam,(x,-dist,3.62-.82*ramp(f,8,88)),f)
 key(cam,'rotation_euler',(target-cam.location).to_track_quat('-Z','Y').to_euler(),f)
for f,title in [(1,'Entrada'),(39,'Se reconocen'),(65,'Saludo'),(92,'Contacto'),(105,'Risa'),(168,'Baile'),(255,'Segundo choque'),(282,'Final')]:s.timeline_markers.new(title,frame=round(2*f-1))
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(out/'Saludo.blend'),compress=True)
