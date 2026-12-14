"""Reconstrucción del empleado, Japón 5,500 s. Blender 4.3, escala en px de la plantilla."""
import bpy as b,sys,math
from pathlib import Path
from math import pi,sin,cos,sqrt
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(exist_ok=True,parents=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=8
s.cycles.use_denoising=False
s.render.resolution_x=1280
s.render.resolution_y=1836
s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
s.render.film_transparent=True
s.render.filepath='//empleado_'
s.frame_end=1
def xyz(x,y,d):return Vector(((x-160)/100,-d/100,(459-y)/100))
def link(o,parent,pos):
 s.collection.objects.link(o)
 o.location=xyz(*pos)
 if parent:
  o.parent=parent
  o.location-=Vector(parent['pivot'])
 return o
def ctrl(name,pos,p=None):
 o=link(b.data.objects.new('CTRL · '+name,None),p,pos)
 o['pivot']=list(xyz(*pos));o.empty_display_size=.06
 return o
root=ctrl('Empleado',(216,279,0))
torso=ctrl('Camisa',(216,277,0),root)
head=ctrl('Cabeza',(217,144,16),torso)
ink='2F2029'
def rgb(h):return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(h))+(1,)
def mat(h):
 if h in b.data.materials:return b.data.materials[h]
 m=b.data.materials.new(h);m.use_nodes=True;m.diffuse_color=rgb(h) if h!='Tono' else rgb('FFFFFA')
 t=m.node_tree;t.nodes.clear();em=t.nodes.new('ShaderNodeEmission')
 if h=='Tono':
  a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='Tono';t.links.new(a.outputs[0],em.inputs[0])
 else:em.inputs[0].default_value=rgb(h)
 end=t.nodes.new('ShaderNodeOutputMaterial');end.location.x=300;t.links.new(em.outputs[0],end.inputs[0])
 return m
def mesh(name,p,v,f,h):
 m=b.data.meshes.new(name);m.from_pydata([xyz(*a) for a in v],[],f);m.update()
 if callable(h):
  attr=m.color_attributes.new(name='Tono',type='FLOAT_COLOR',domain='POINT')
  for i,a in enumerate(v):attr.data[i].color=h(*a)
  h='Tono'
 m.materials.append(mat(h))
 for q in m.polygons:q.use_smooth=True
 return link(b.data.objects.new(name,m),p,(160,459,0))
def interp(rows,y):
 if y<=rows[0][0]:return rows[0][1:]
 for a,c in zip(rows,rows[1:]):
  if y<=c[0]:
   k=(y-a[0])/(c[0]-a[0]);return [u+(w-u)*k for u,w in zip(a[1:],c[1:])]
 return rows[-1][1:]
def loft(name,p,rows,d,h):
 v=[];f=[];n=64
 if len(rows)>5 and p in (head,torso) and rows[0][2]-rows[0][1]>1:
  smooth=[]
  for i,(a,c) in enumerate(zip(rows,rows[1:])):
   lead=rows[max(0,i-1)];tail=rows[min(len(rows)-1,i+2)]
   for t in (0,.25,.5,.75):
    smooth.append(tuple((1-3*t*t+2*t**3)*x+(3*t*t-2*t**3)*y+
     (c[0]-a[0])*(t*(1-t)**2*(y-u)/(c[0]-lead[0])-t*t*(1-t)*(v-x)/(tail[0]-a[0]))
     for x,y,u,v in zip(a,c,lead,tail)))
  rows=smooth+[rows[-1]]
 for j,(y,l,r,depth) in enumerate(rows):
  for i in range(n):
   t=i*2*pi/n
   v.append(((l+r+(r-l)*sin(t))/2,y,d+depth*cos(t)))
   k=j*n+i;u=j*n+(i+1)%n
   if j:f.append((k-n,k,u,u-n))
 f.extend([tuple(range(n)),tuple(range(len(v)-1,len(v)-n-1,-1))])
 mesh(name,p,v,f,h)
 def surface(x,y):
  l,r,z=interp(rows,y)
  return d+z*sqrt(max(0,1-((2*x-l-r)/(r-l))**2))
 return surface
def blend(a,c,k):
 k=min(1,max(0,k));return tuple(u+(v-u)*k for u,v in zip(rgb(a),rgb(c)))
def line(name,p,pts,w,h=ink):
 c=b.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=w/100;c.bevel_resolution=4;c.resolution_u=12;c.use_fill_caps=True
 spl=c.splines.new('BEZIER');spl.bezier_points.add(len(pts)-1)
 for q,a in zip(spl.bezier_points,pts):
  q.co=xyz(*a[:3]);q.handle_left_type=q.handle_right_type='AUTO'
  if len(a)>3:q.radius=a[3]
 c.materials.append(mat(h));link(b.data.objects.new(name,c),p,(160,459,0))
def oval(name,p,x,y,d,w,r,z,h):
 loft(name,p,[(y-r*cos(t),x-max(.01,w*sin(t)),x+max(.01,w*sin(t)),z*sin(t)) for t in [i*pi/20 for i in range(21)]],d,h)
def patch(name,p,rows,surf,h):
 v=[];f=[];n=32
 if p==head:
  rows=[(y,*interp(rows,y)) for a,c in zip(rows,rows[1:]) for j in range(max(1,math.ceil((c[0]-a[0])*2))) for y in [a[0]+j*.5]]+[rows[-1]]
 for j,(y,l,r) in enumerate(rows):
  for i in range(n):
   x=l+(r-l)*i/(n-1);v.append((x,y,surf(x,y)))
   k=len(v)-1
   if j and i:f.append((k-n-1,k-1,k,k-n))
 mesh(name,p,v,f,h)
# Piernas y zapatos planos
for name,pts,foot in [('Apoyo',[(203,278,0),(196,314,8),(190,367,13),(189,439,19)],[(191,438,19),(179,438,19),(167,436,19)]),('Paso',[(227,278,-7),(225,321,-13),(228,369,-21),(235,409,-29)],[(233,409,-29),(244,409,-29)])]:
 p=ctrl(name,pts[0],root)
 line('Pierna',p,pts,3.65,'302633')
 oval('Talón',p,*foot[0],2.3,4.4,4,'281F30')
 line('Pie',p,foot,4.6,'281F30')
 oval('Punta',p,*foot[-1],4.2 if name=='Apoyo' else 1,4.6,4,'281F30')
loft('Borde camisa',torso,[(139,203,230,8),(149,186,246,19),(163,179,255,25),(186,176,260,29),(220,173,264,30),(249,175,263,28),(263,179,259,25),(273,186,251,19),(279,195,243,12),(282,211,230,6)],-13,ink)
shirt=loft('Camisa',torso,[(145,201,227,10),(154,186,243,19),(165,181,251,25),(187,178,255,29),(219,175.5,257,31),(246,177,257,29),(260,181,253,25),(268,187,246,21),(273,196,236,14),(274,213,223,9)],4,lambda x,y,d:blend('DDF4FF','60A2EF',(x-180)/57))
def flat(d):return lambda x,y:d
patch('Sombra cuello',torso,[(153,189,239),(166,195,231),(207,208,224),(214,216,221)],flat(34),'477BD0')
patch('Cuello blanco',torso,[(154,191,231),(161,193,228),(179,198,218),(185,201,207)],flat(35),'F8FAFC')
patch('Corbata',torso,[(158,199,224),(169,204,215),(200,208,220),(210,216,218)],flat(36),'16244B')
for j in range(4):
 line('Raya',torso,[(204+j,166+j*9,37),(215+j,169+j*9,37)],1.45,'225AC2')
line('Cinta',torso,[(198,158,37),(204,190,38),(215,216,38)],2.4,'0065DE')
line('Cinta',torso,[(230,159,37),(225,193,38),(219,215,38)],2.4,'105EC9')
for name,x,y,w,r,d,h in [('Marco',219,229,11.5,15.5,39,ink),('Tarjeta',219,229,9,13,40,'FCFDFB'),('Banda',219,219,9,2.4,41,'1384EF'),('Foto',214,230,3,5,41,'D3D6DB')]:
 patch(name,torso,[(y-r,x-w+1,x+w-1),(y-r+1,x-w,x+w),(y+r-1,x-w,x+w),(y+r,x-w+1,x+w-1)],flat(d),h)
for y in [226,229,233]:line('Texto',torso,[(221,y,42),(226,y,42)],.8,'6D737B')
for side,pts in [('D',[(196,163,34),(194,203,37),(193,244,36),(191,287,36)]),('I',[(243,152,34),(238,182,35),(246,222,39),(238,252,40),(222,278,42)])]:
 p=ctrl('Brazo '+side,pts[0],torso);line('Brazo',p,pts,3.8,'2A202C')
 oval('Mano',p,*pts[-1],7.9,8,6,'302430')
oval('Nudo',torso,238,183,37,8,8.5,6,'271B28')
# Perfiles de la silueta y de la piel, con borde asimétrico
outer=[(35,207,215,4),(36,199,221,11),(39,190,230,20),(44,181,242,28),(51,172,255,35),(60,164,266,41),(70,157,275,47),(81,153,281,51),(92,151,284,53),(100,152,284,53),(113,155,280,51),(125,160,274,47),(137,168,266,42),(147,177,255,34),(155,188,243,25),(161,201,229,15),(163,212,221,6)]
base=loft('Silueta cabeza',head,[(y,l,r,d*.60) for y,l,r,d in outer],22,lambda x,y,d:blend('90817C','2B1921',(x-151)/35))
inner=[(39,203,215,4),(43,189,230,18),(51,176,250,31),(60,166,262,39),(72,158,271,47),(84,154,276,50),(93,153.5,277,51),(102,154.5,275,51),(112,157.5,272,49),(123,162,266,46),(135,169,257,41),(144,178,247,34),(151,190,233,24),(154,199,222,15),(155,205,214,10)]
def skin(x,y,d):
 return blend('FFFCFA','E4D3DA',max((x-244)/40,(y-133)/36,(51-d)/34)*.64)
face=loft('Piel',head,inner,29,skin)
def surface(x,y):return max(face(x,y),base(x,y),55 if y<88 else 0)
# Casquete y raya
hair=[(35.5,207,215),(36.5,199,221),(39,190,230),(44,181,242),(51,172,255),(60,164,266),(70,157,275),(72,156,276),(73,155.9,277),(73.35,155.72,189),(75,155,181),(80,153.4,168),(84,152.5,161),(87,152,156),(90,152,153)]
def cap(x,y):return surface(x,y)+1.5
def tint(x,y,d):return blend('554D50','24191E',(x-163)/92)
patch('Cabello',head,hair,cap,tint)
patch('Sien',head,[(73,222,277),(75,230,278),(79,242,280),(84,255,281),(90,266,282),(97,277,283),(101,282,283)],cap,tint)
def trace(name,pts,w,h,extra=2):
 line(name,head,[(x,y,surface(x,y)+extra,r) for x,y,r in pts],w,h)
patch('Entrada',head,[(69.6,191,191.5),(72,188,195),(74,185,198)],lambda x,y:surface(x,y)+3.4,'FFFCFA')
patch('Entrada',head,[(70.3,205,214),(71.8,208,212),(74,209,212)],lambda x,y:surface(x,y)+3.4,'FFFCFA')
trace('Raya clara',[(196,44,.1),(212,43,1),(236,48,.7),(263,65,.3),(276,87,.1)],1.25,'CCC6C9',4)
trace('Fleco',[(178,76,.1),(189,73,1),(194,71,.2)],2,'53484B',3)
trace('Fleco',[(213,73,1),(226,72,.3)],1.8,'372C2F',3)
for a in [[(175,54,.2),(199,50,1),(226,52,.8),(249,60,.1)],[(193,44,.25),(218,44,1),(246,53,.7),(269,72,.1)],[(172,63,.1),(200,59,1),(233,62,.8),(264,75,.1)],[(189,64,.1),(198,45,1),(205,37,.15)]]:
 trace('Reflejo',a,1.55,'746F76' if a[0][0]!=189 else '31252B',3.1)
for x,y in [(194,96),(225,96.5)]:
 oval('Ojo',head,x,y,face(x,y)+1.2,5.55,7.1,3.3,'897F7C')
 trace('Ceja',[(x-11,89,.6),(x-9,88.2,1),(x,87.4,1),(x+10,88.2,1),(x+11,89,.6)],1.84,'807571',3)
patch('Boca',head,[(117.5,216,219),(118.5,201,218.8),(120,201.7,217.5),(122,204.5,214.5),(123.2,207,211)],lambda x,y:face(x,y)+1,'988F8B')
head.location.y-=.205
b.ops.object.camera_add(location=(0,-11,2.295),rotation=(pi/2,0,0))
cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=4.59
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA'
  area.spaces.active.overlay.show_overlays=False
  area.spaces.active.shading.color_type='MATERIAL'
if __name__=='__main__':b.ops.wm.save_as_mainfile(filepath=str(out/'Empleado.blend'),compress=True)
