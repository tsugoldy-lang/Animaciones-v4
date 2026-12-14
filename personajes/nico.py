"""Nico — personaje modular para Blender 4.3. Ejecutar en un proceso nuevo."""
import bpy as b, sys, math
from pathlib import Path
from math import sin,cos,pi,sqrt,radians
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(exist_ok=True, parents=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=False
s.render.resolution_x=800
s.render.resolution_y=1100
s.render.resolution_percentage=100
s.render.fps=30
s.view_settings.view_transform='Standard'
s.render.film_transparent=True
s.render.filepath=str(out/'nico_')
s.frame_end=61
def color(h):
 return tuple(((c/255+.055)/1.055)**2.4 for c in bytes.fromhex(h))+(1,)
def material(name,h,shaded=False,shell=False):
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=color(h)
 tree=m.node_tree;tree.nodes.clear()
 def node(kind,x,y=0):
  n=tree.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
 wire=tree.links.new
 output=node('OutputMaterial',620)
 e=node('Emission',160);e.inputs[0].default_value=color(h)
 if shaded:
  geo=node('NewGeometry',-860)
  dot=node('VectorMath',-650);dot.operation='DOT_PRODUCT'
  dot.inputs[1].default_value=(-.54,-.61,.58)
  wire(geo.outputs['Normal'],dot.inputs[0])
  r=node('ValToRGB',-430)
  wire(dot.outputs['Value'],r.inputs[0])
  ramp=r.color_ramp
  ramp.elements[0].color=(.61,.54,.63,1)
  ramp.elements.new(.12).color=(.86,.82,.87,1)
  ramp.elements.new(.64).color=(.98,.96,.97,1)
  ramp.elements[1].position=.065
  ramp.elements[1].color=(.65,.58,.67,1)
  mix=node('MixRGB',-110);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
  mix.inputs[1].default_value=color(h);wire(r.outputs[0],mix.inputs[2]);wire(mix.outputs[0],e.inputs[0])
 if shell:
  mix=node('MixShader',410);g=node('NewGeometry',100,380);t=node('BsdfTransparent',140,190)
  wire(g.outputs['Backfacing'],mix.inputs[0]);wire(t.outputs[0],mix.inputs[1]);wire(e.outputs[0],mix.inputs[2])
  wire(mix.outputs[0],output.inputs[0])
 else:wire(e.outputs[0],output.inputs[0])
 return m
ink=material('Tinta','231928')
edge=material('Contorno interior','231928',shell=True)
skin=material('Miel','FFDA91',True)
hair=material('Castaño','573025',True)
shine=material('Pelo · reflejo','995739')
shirt=material('Jade','04B6AD',True)
trim=material('Cuello','096066',True)
boot=material('Cuero','B56839',True)
sole=material('Goma','452936')
white=material('Marfil','FFF9E9')
def obj(name,parent,pos,o=None):
 if o is None:
  o=b.data.objects.new(name,None);s.collection.objects.link(o)
  o.empty_display_type='CIRCLE';o.empty_display_size=.09
 o.name=name;o.parent=parent;o.location=pos
 return o
def paint(o,m):
 o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
def ball(name,p,pos,r,m,line=0):
 b.ops.mesh.primitive_uv_sphere_add(segments=48 if max(r)>.2 else 24,ring_count=28 if max(r)>.2 else 14)
 o=obj(name,p,pos,b.context.object);o.scale=r;paint(o,m)
 if line:ball(name+' · borde',p,pos,tuple(v+line for v in r),edge)
 return o
def stroke(p,pts,w,m=ink,name='Trazo'):
 c=b.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=w;c.bevel_resolution=4;c.use_fill_caps=True
 spl=c.splines.new('POLY');spl.points.add(len(pts)-1)
 for v,pt in zip(spl.points,pts):v.co=(*pt,1)
 c.materials.append(m)
 o=b.data.objects.new(name,c);s.collection.objects.link(o);obj(name,p,(0,0,0),o)
 for pt in [pts[0],pts[-1]]:ball(name+' · punta',p,pt,(w,)*3,m)
 return o
def keys(o,values,prop='rotation_euler'):
 for f,v in zip((1,31,61),values):
  setattr(o,prop,v);o.keyframe_insert(prop,frame=f)
root=obj('CTRL · Nico',None,(0,0,0))
body=obj('CTRL · Torso',root,(0,0,.94))
ball('Polo',body,(0,0,.42),(.318,.244,.517),shirt,.024)
stroke(body,[(-.15,-.168,.753),(0,-.211,.682),(.15,-.168,.753)],.021,trim,'Cuello')
for z in [.635,.55]:ball('Botón',body,(0,-.242,z),(.021,.014,.021),white)
head=obj('CTRL · Cabeza',body,(0,-.018,1.36))
keys(head,[(0,0,0),(.03,-.115,.36),(-.08,.09,-.48)])
ball('Cara',head,(0,0,0),(.529,.456,.51),skin,.032)
def cap(t,k,extra=0):
 a=(1.145+.105*cos(t-1.1)+.67*(1-cos(t))*.5+.085*sin(2*t))*k
 return ((.562+extra)*sin(a)*sin(t),-(.49+extra)*sin(a)*cos(t),(.556+extra)*cos(a))
verts=[cap(0,0)]+[cap(j*2*pi/96,i/24) for i in range(1,25) for j in range(96)]
faces=[(0,1+j,1+(j+1)%96) for j in range(96)]
for i in range(23):
 for j in range(96):
  a=1+i*96+j;d=1+i*96+(j+1)%96;faces.append((a,a+96,d+96,d))
mesh=b.data.meshes.new('Flequillo');mesh.from_pydata(verts,[],faces)
o=b.data.objects.new('Pelo',mesh);s.collection.objects.link(o);obj('Pelo',head,(0,0,0),o);paint(o,hair)
rim=mesh.copy()
rim.materials.clear();rim.materials.append(edge)
shell=b.data.objects.new('Borde del cabello',rim);s.collection.objects.link(shell)
obj('Borde del cabello',head,(0,0,0),shell);shell.scale=(1.045,)*3
stroke(head,[cap(2*pi*j/128,1) for j in range(129)],.018)
for k,a,d,w in [(.78,-1.08,.74,.014),(.64,-.81,.34,.009),(.78,.9,1.12,.012)]:
 stroke(head,[cap(a+(d-a)*j/40,k,.003) for j in range(41)],w,shine,'Mecha')
for z in [0,.05]:
 stroke(head,[(-.045,0,.51),(.07+z,-.008,.603-z),(.16+z,-.012,.584-z)],.025,ink,'Remolino')
def face(x,z,offset=.008):
 return (x,-.456*sqrt(max(0,1-(x/.529)**2-(z/.51)**2))-offset,z)
def arc(p,x,z,a,h,w,m=ink,slope=0):
 stroke(p,[face(x+a*t,z+h*(1-t*t)+slope*t) for t in [j/12-1 for j in range(25)]],w,m)
for n,title in enumerate(['Calma','Alegría','Sorpresa']):
 p=obj('EXP · '+title,head,(0,0,0))
 keys(p,[(1,)*3 if i==n else (.0001,)*3 for i in range(3)],'scale')
 for fc in p.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
 for side in [-1,1]:
  x=.173*side
  arc(p,x,[.091,.102,.134][n],.079,.016,.014,slope=-side*.012)
  if n==1:arc(p,x,-.049,.067,.054,.019)
  elif n==0:
   ball('Ojo',p,face(x,-.021),(.035,.02,.055),ink)
   arc(p,x,.017,.073,.002,.018)
  else:
   ball('Ojo',p,face(x,-.012),(.09,.039,.102),white,.014)
   ball('Pupila',p,face(x,-.012,.056),(.036,.02,.043),ink)
 if n==0:arc(p,0,-.143,.084,-.036,.015,slope=.012)
 if n==1:
  ball('Sonrisa',p,face(0,-.176),(.137,.044,.076),ink)
  ball('Dientes',p,face(0,-.159,.036),(.115,.02,.039),white)
 if n==2:ball('Boca',p,face(0,-.19),(.062,.026,.076),ink)
for side in [-1,1]:
 label='D' if side<0 else 'I'
 arm=obj('CTRL · Hombro '+label,body,(side*.295,0,.673))
 keys(arm,[(0,-side*.34,0),(-.32,-side*(.38 if side<0 else 1.99),0),(-.32,-side*1.04,0)])
 stroke(arm,[(0,0,0),(0,0,-.353)],.034)
 elbow=obj('CTRL · Codo '+label,arm,(0,0,-.353))
 keys(elbow,[(-.25,side*.21,0),(-.37,side*(1.35 if side<0 else -.71),0),(-.43,-side*1.56,0)])
 stroke(elbow,[(0,0,0),(0,0,-.305)],.034)
 ball('Mano',elbow,(0,0,-.326),(.077,.073,.083),ink)
 leg=obj('CTRL · Cadera '+label,root,(side*.145,0,.948))
 keys(leg,[(0,-side*.08,0),(.12*side,-side*.16,0),(side*.09,-side*.13,0)])
 stroke(leg,[(0,0,0),(0,0,-.409)],.041)
 knee=obj('CTRL · Rodilla '+label,leg,(0,0,-.409))
 stroke(knee,[(0,0,0),(0,0,-.352)],.041)
 foot=obj('CTRL · Pie '+label,knee,(0,0,-.36))
 foot.rotation_euler.z=side*.29
 ball('Suela',foot,(0,-.071,-.106),(.132,.208,.052),sole,.017)
 ball('Bota',foot,(0,-.068,-.052),(.134,.206,.093),boot,.017)
 ball('Caña',foot,(0,0,.007),(.106,.117,.125),boot,.014)
 stroke(foot,[(-.073,-.101,.051),(0,-.121,.048),(.073,-.101,.051)],.011,sole)
for f,t in [(1,'Calma'),(31,'Saludo'),(61,'Sorpresa')]:s.timeline_markers.new(t,frame=f)
b.ops.object.camera_add(location=(0,-9,2.13))
cam=s.camera=b.context.object;cam.name='Retrato'
cam.rotation_euler=(Vector((0,0,1.49))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=3.5
for part in s.objects:
 if part.type=='MESH' and part.active_material==edge:part.display_type='WIRE'
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA'
  area.spaces.active.overlay.show_overlays=False
  area.spaces.active.shading.color_type='MATERIAL'
s.frame_set(1)
b.ops.object.select_all(action='DESELECT')
root.select_set(True);b.context.view_layer.objects.active=root
b.ops.wm.save_as_mainfile(compress=True,filepath=str(out/'Nico.blend'))
