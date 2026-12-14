"""Blender 4.3. Usar -- directorio empleado o -- directorio mateo."""
import runpy,sys
from pathlib import Path
actor=sys.argv[-1]
assert actor in ('empleado','mateo')
mateo=actor=='mateo'
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('empleado.py'))).items() if not k.startswith('_')})
# Conservar las piezas comunes y separar las partes intercambiables.
def remove(o):
 for child in list(o.children):remove(child)
 b.data.objects.remove(o,do_unlink=True)
for o in list(root.children):
 if o!=torso:remove(o)
for o in list(torso.children):
 if o.name.startswith(('CTRL · Brazo','Nudo')) or (mateo and o!=head):remove(o)
for o in list(head.children):
 if mateo or o.name.startswith(('Ojo','Ceja','Boca')):remove(o)
def path(p,coords,d,w,h=ink,name='Trazo'):
 line(name,p,[(x,y,d) for x,y in coords],w,h)
def rect(p,x,y,w,h,d,col,r=2):
 patch('Detalle',p,[(y,x+r,x+w-r),(y+r,x,x+w),(y+h-r,x,x+w),(y+h,x+r,x+w-r)],flat(d),col)
def ring(p,x,y,r,d,w,h):
 path(p,[(x+r*cos(t*pi/8),y+r*sin(t*pi/8)) for t in range(17)],d,w,h,'Montura')
if mateo:
 root.name='CTRL · Mateo'
 # Perfil propio, chaleco verde, camisa de cuello abierto y bolsillo.
 loft('Chaleco · borde',torso,[(144,203,225,8),(153,178,252,18),(175,168,262,26),(225,167,265,31),(260,170,263,24),(277,184,249,12),(281,201,227,4)],-12,ink)
 loft('Chaleco',torso,[(147,202,224,9),(156,181,250,19),(176,171,257,25),(225,170,258,31),(258,173,256,26),(272,185,245,15),(275,203,225,5)],3,lambda x,y,d:blend('86D8BD','15867E',(x-175)/76))
 patch('Camisa',torso,[(150,186,242),(165,189,237),(205,211,213)],flat(36),'FFF7DF')
 path(torso,[(184,157),(211,207),(240,157)],37,3,'145661')
 patch('Corbata',torso,[(158,199,225),(172,207,216),(185,205,220),(200,211,213)],flat(38),'C75935')
 for x,h in [(229,'FDC04B'),(236,'22455A')]:rect(torso,x,198,4,25,38,h,1)
 rect(torso,223,211,21,19,39,'14655D')
 path(torso,[(223,212),(244,212)],40,1.6,'BCEDDA')
 for y in (222,243,264):oval('Botón',torso,211,y,37,2.4,2.4,1,'194E4D')
 loft('Perfil',head,[(35,207,223,5),(42,184,249,18),(65,159,277,34),(94,151,285,40),(123,160,276,36),(147,181,257,24),(160,205,235,8),(162,216,224,3)],19,ink)
 face=loft('Rostro',head,[(41,206,221,5),(48,181,244,18),(68,160,269,39),(95,154,277,49),(122,162,270,46),(144,182,251,33),(154,204,230,16),(155,213,219,5)],30,lambda x,y,d:blend('FFF7E9','ECCBB4',max(0,(x-224)/55)))
 # Mechones superpuestos con raya lateral.
 for x,y,w,h,a in [(169,68,21,26,0),(253,58,30,27,0),(218,46,40,25,0),(183,49,32,24,1),(163,57,20,17,2),(197,44,34,23,3),(226,45,25,19,4),(258,62,24,19,5)]:
  oval('Rizo · borde',head,x,y,75+a*3,w,h,2,'392228')
  oval('Rizo cobre',head,x,y,77+a*3,w-3,h-3,2,'A9502B' if a!=5 else '813C27')
  path(head,[(x-w*.62,y-3),(x-3,y-h*.6),(x+w*.46,y-h*.48)],79+a*3,1.5,'E89455')
 for x in (191,230):
  ring(head,x,98,16.5,95,2.25,'362A31')
  path(head,[(x-12,95),(x-10,91),(x-7,89)],96,1.2,'FFFFFF')
 path(head,[(207,97),(210,95),(214,97)],95,2)
 path(head,[(247,95),(275,86)],92,2)
 path(head,[(175,95),(155,88)],92,2)
def expression(p,mood):
 col='55413D' if mateo else '807573'
 def stroke(points,w=1.8,h=col):
  line('Gesto',p,[(x,y,face(x,y)+4) for x,y in points],w,h)
 for side,x in zip((-1,1),[191,230] if mateo else [194,225]):
  y=98 if mateo else 96
  if mood in ('hola','risa'):
   stroke([(x-8,y+3),(x,y-3),(x+8,y+3)],2.1)
  elif mood=='asombro':
   for r,h,d in [(10,col,1),(8,'FFFFFF',3),(3.3,ink,6)]:oval('Ojo',p,x,y,face(x,y)+d,r,r,2,h)
  elif mood=='cansado':
   stroke([(x-9,y),(x,y+4),(x+9,y)],2)
  else:
   dx={'duda':-3,'idea':4,'lee':-3}.get(mood,0)
   oval('Ojo',p,x+dx,y+(3 if mood=='lee' else 0),face(x+dx,y)+1.5,5.5,7,3.4,col)
  brow=y-(19 if mateo else 9)
  if mood in ('hola','risa','asombro'):brow-=5
  if mood=='duda' and side<0:brow-=7
  tilt={'enfado':-5,'duda':2,'lee':-3,'cansado':3}.get(mood,0)*side
  stroke([(x-10,brow-tilt),(x,brow-(2.8 if mood in ('hola','risa','asombro') else 1)),(x+10,brow+tilt)])
 if mood=='asombro':oval('Boca',p,210,123,face(210,123)+2,6,8,3,col)
 elif mood in ('hola','enfado'):
  rect(p,197,117,26,15,84,col,4);rect(p,199,119,22,11,85,'FFFEFA',3)
  for x in (205,211,217):path(p,[(x,119),(x,130)],86,.75,col)
  path(p,[(199,124),(221,124)],86,.8,col)
 elif mood=='risa':
  oval('Sonrisa',p,211,124,84,15,9,2,ink)
  oval('Lengua',p,211,129,87,8,3,2,'ED8977')
  rect(p,200,116,22,5,87,'FFFFFF')
 elif mood=='paso':
  patch('Boca',p,[(117.5,216,219),(118.5,201,218.8),(120,201.7,217.5),(122,204.5,214.5),(123.2,207,211)],lambda x,y:face(x,y)+1,'988F8B')
 else:
  stroke({'duda':[(202,124),(209,121),(219,122)],'enfado':[(199,125),(221,125)],'lee':[(202,123),(216,123)],'idea':[(201,121),(213,125),(224,118)],'cansado':[(201,126),(211,123),(220,126)]}[mood],1.8)
# Gesto, inclinación de cabeza y torso, manos a través de los codos, piernas.
poses=[
 ('paso',0,0,[(194,203),(193,244),(191,287)],[(238,182),(246,222),(238,252),(222,278)],'paso'),
 ('hola',-7,-3,[(159,215),(176,276)],[(299,188),(316,130)],'abierta'),
 ('duda',12,4,[(147,215),(202,231)],[(259,217),(209,149)],'cruce'),
 ('asombro',-6,-5,[(141,189),(161,119)],[(290,187),(271,123)],'abierta'),
 ('enfado',6,0,[(156,220),(237,223)],[(275,237),(181,214)],'abierta'),
 ('lee',-10,-4,[(147,227),(136,191)],[(259,216),(171,214)],'silla'),
 ('idea',8,4,[(146,223),(188,251)],[(294,182),(350,155)],'paso'),
 ('risa',-9,-3,[(157,224),(210,230)],[(268,207),(224,139)],'cruce'),
 ('cansado',15,5,[(154,202),(169,119)],[(258,229),(247,287)],'silla')]
if mateo:poses=[poses[i] for i in (6,7,5,1,2,3)]
def switch(o,f):
 for prop in ['hide_render','hide_viewport']:
  for i,v in [(1,True),(f,False),(f+1,True)]:
   setattr(o,prop,v);o.keyframe_insert(prop,frame=i)
for f,(mood,tilt,lean,left,right,legs) in enumerate(poses,1):
 before=set(s.objects)
 p=ctrl('Cara '+mood,(211,99,75),head)
 expression(p,mood)
 for x,pts in [(196,left),(243,right)]:
  p=ctrl('Brazo '+mood,(x,163,49),torso)
  hand_depth=118 if (mood in ('asombro','cansado') or (mood in ('duda','risa') and x==243)) else 49
  path(p,[(x,166 if x==196 else 162)]+pts,hand_depth,3.8,'2A202C','Brazo')
  oval('Mano',p,*pts[-1],hand_depth+3,7.9,8,6,'302430')
 if mood=='paso':oval('Nudo',torso,238,183,50,8,8.5,6,ink)
 if mood=='lee':
  rect(torso,112,142,34,60,46,ink,4);rect(torso,115,145,28,53,47,'354764',3)
  oval('Lente',torso,121,151,48,3,3,1,'A8E4F5')
 if legs=='silla':
  rect(root,152,269,134,19,-45,ink,5);rect(root,155,272,128,12,-44,'647B9E')
  path(root,[(219,288),(219,381)],-46,6)
  path(root,[(168,391),(219,381),(275,391)],-46,4)
  for x in (168,275):oval('Rueda',root,x,391,-45,7,6,4,ink)
  root.location.z=-.46
 else:root.location.z=0
 # La raíz conserva el origen original en Z.
 root.location.z+=root['pivot'][2]
 root.keyframe_insert('location',frame=f)
 for side,pts in enumerate({'paso':[[(196,314),(190,367),(189,438)],[(225,321),(228,369),(235,409)]],
 'abierta':[[(187,354),(178,438)],[(240,354),(253,438)]],
 'cruce':[[(230,358),(261,434)],[(207,359),(193,438)]],
 'silla':[[(137,292),(119,389)],[(179,298),(166,391)]]}[legs]):
  p=ctrl('Pierna '+mood,(203+24*side,277,0),root)
  d=9 if not side else -9
  path(p,[(203+24*side,277)]+pts,d,3.7,'302633','Pierna')
  x,y=pts[-1];dx=-22 if not side or legs=='silla' else 16
  if mood=='paso' and side:dx=9
  path(p,[(x,y),(x+dx,y-2)],d,4.6,'281F30','Pie')
  for a in (x,x+dx):oval('Zapato',p,a,y-(2 if a!=x else 0),d,4.4,4.6,4,'281F30')
 for o in set(s.objects)-before:
  if o.type!='EMPTY':switch(o,f)
 for o,angle in [(head,tilt),(torso,lean)]:
  o.rotation_euler.y=math.radians(angle);o.keyframe_insert('rotation_euler',frame=f)
 s.timeline_markers.new(mood,frame=f)
s.frame_end=len(poses)
cam.location.x=.56
cam.data.ortho_scale=4.82
s.render.resolution_x=680;s.render.resolution_y=964
s.render.filepath='//'+actor+'_'
s.cycles.samples=5
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(out/(actor+'.blend')),compress=True)
