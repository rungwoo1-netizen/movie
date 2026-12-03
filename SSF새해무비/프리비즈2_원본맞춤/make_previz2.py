"""Blender 5.3: -b --factory-startup --python make_previz2.py -- A|B|C|D|E
Optional --no-render (build only), --samples (reference-time PNGs only).
All source pixels remain outside this project. No image is packed into a blend.
"""
import bpy, os, sys, math, json, warnings
import numpy as np
from mathutils import Vector,Quaternion
from bpy_extras.object_utils import world_to_camera_view
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from shot_data import SHOTS,count,samples,filename
from calibration import PEOPLE,PROPS,CAMERAS,FACADES,SKYLINES,YAW,BODY_YAW,HEAD_PITCH
OUT=os.path.abspath(os.path.join(HERE,'../../../원본프레임'))
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['A']
PART=ARGS[0].upper();assert PART in SHOTS
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.name='SSF_PREVIZ2_'+PART;S.render.fps=24;S.render.fps_base=1
S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.engine='BLENDER_WORKBENCH';S.render.film_transparent=False;S.render.use_sequencer=False
S.display.shading.light='STUDIO';S.display.shading.studiolight_rotate_z=math.radians(30)
S.display.shading.color_type='OBJECT';S.display.shading.show_shadows=True;S.display.shading.show_cavity=True
S.display.shading.cavity_type='BOTH';S.display.shading.show_specular_highlight=False
S.display.shading.background_type='VIEWPORT';S.display.shading.background_color=(.37,.48,.60)
S.world=bpy.data.worlds.new('World');S.world.color=(.37,.48,.60)
S.view_settings.view_transform='Standard';S.view_settings.look='None'
S.render.image_settings.media_type='VIDEO';S.render.image_settings.file_format='FFMPEG'
S.render.ffmpeg.format='MPEG4';S.render.ffmpeg.codec='H264';S.render.ffmpeg.constant_rate_factor='HIGH'
S.render.ffmpeg.ffmpeg_preset='GOOD';S.render.ffmpeg.audio_codec='NONE'
S.render.filepath=os.path.join(HERE,'previz2_'+PART+'.mp4')
S.render.use_file_extension=True;S.render.fps=24;S.render.threads_mode='FIXED';S.render.threads=8
bpy.context.preferences.filepaths.save_version=0
HEIGHT={'hero':1.68,'child':1.10,'upstairs':1.70,'waiter':1.82,'skater':1.72,'extra':1.75}
COLOR={'hero':(.80,.035,.025,1),'child':(.95,.65,.015,1),'upstairs':(.025,.16,.80,1),'waiter':(.43,.045,.65,1),'skater':(.015,.55,.52,1),'extra':(.95,.31,.035,1)}
SNOW=(.84,.89,.94,1);WOOD=(.25,.14,.08,1);DARK=(.013,.012,.013,1);ROOF=(.15,.22,.28,1)
AUDIT={'part':PART,'shots':[],'people':[],'events':[],'landmarks':[],'camera':[],'render':{}}
C1_WORLD=[];C1_CACHE={}
def key(o,p,f):o.keyframe_insert(data_path=p,frame=f)
def empty(name,parent=None,loc=(0,0,0)):
 o=bpy.data.objects.new(name,None);S.collection.objects.link(o);o.parent=parent;o.location=loc;return o
def mesh(name,verts,faces,col,parent=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 o=bpy.data.objects.new(N+'_'+name,me);S.collection.objects.link(o);o.parent=parent or ROOT;o.color=col;return o
def box(name,size,loc,col=WOOD,parent=None):
 x,y,z=[v/2 for v in size];verts=[(i*x,j*y,k*z) for i in (-1,1) for j in (-1,1) for k in (-1,1)]
 o=mesh(name,verts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],col,parent);o.location=loc;return o
def cyl(name,radius,depth,loc,col,parent=None,vertices=24,r2=None):
 bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=radius,radius2=radius if r2 is None else r2,depth=depth)
 o=bpy.context.object;o.name=N+'_'+name;o.parent=parent or ROOT;o.location=loc;o.color=col;return o
def project(p):
 bpy.context.view_layer.update();v=world_to_camera_view(S,CAM,Vector(p));return np.array([v.x*1280,(1-v.y)*720],dtype=float)
def unproject(x,y,depth):
 # Camera sensor fit is horizontal; scene aspect ratio is 16:9.
 v=Vector(((x/1280-.5)*36/CAM.data.lens*depth,(.5-y/720)*36/CAM.data.lens*depth*720/1280,-depth))
 return CAM.matrix_world@v
def prism(name,points,depth,col,thickness=4):
 front=[tuple(unproject(x,y,depth)) for x,y in points];back=[tuple(unproject(x,y,depth+thickness)) for x,y in points]
 k=len(points);faces=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]
 faces += [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
 return mesh(name,front+back,faces,col)
def line(name,points,depth,radius,col,parent=None):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=radius;cu.bevel_resolution=1
 sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for p,(x,y) in zip(sp.points,points):p.co=(*unproject(x,y,depth),1)
 o=bpy.data.objects.new(N+'_'+name,cu);S.collection.objects.link(o);o.parent=parent or ROOT;o.color=col;return o
def hide_range(root,a,b):
 for o in [root,*root.children_recursive]:
  for f,h in [(0,True),(a,False),(b+1,True)]:
   o.hide_render=o.hide_viewport=h;key(o,'hide_render',f);key(o,'hide_viewport',f)
def camera_pose(q):
 lens,tilt,height,yaw,travel=CAMERAS[N]
 if N=='A2':tilt-=2.2*q
 if N=='C2':tilt=-42+43*q
 pitch=math.radians(tilt);heading=math.radians(yaw*q)
 CAM.location=(math.sin(heading)*travel*q,-travel*q,height)
 forward=Vector((math.sin(heading)*math.cos(pitch),math.cos(heading)*math.cos(pitch),-math.sin(pitch)))
 CAM.rotation_euler=forward.to_track_quat('-Z','Y').to_euler();CAM.data.lens=lens;bpy.context.view_layer.update()
 if N=='C1':
  # Same three physical timber junctions, rechecked on a 128px source grid.
  first=np.array([(928,102),(318,409),(389,180)],float)
  last=np.array([(967,165),(245,398),(363,194)],float)
  if not C1_WORLD:
   C1_WORLD.extend(unproject(x,y,12.8) for x,y in first)
  if round(q,6) in C1_CACHE:
   pos,rot,fl=C1_CACHE[round(q,6)];CAM.location=pos;CAM.rotation_euler=rot;CAM.data.lens=fl;bpy.context.view_layer.update();return
  target=(first*(1-q)+last*q).ravel();v=np.array([*CAM.rotation_euler,lens])
  def measure(v):
   CAM.location=(0,0,height);CAM.rotation_euler=v[:3];CAM.data.lens=float(v[3]);bpy.context.view_layer.update()
   return np.array([project(p) for p in C1_WORLD]).ravel()
  for _ in range(35):
   actual=measure(v);res=target-actual
   if np.linalg.norm(res)<.1:break
   J=np.zeros((len(target),4))
   for j in range(4):
    dv=np.zeros(4);dv[j]=.0005 if j<3 else .01;J[:,j]=(measure(v+dv)-actual)/dv[j]
   step=np.linalg.lstsq(J.T@J+np.diag([2,2,2,.01]),J.T@res,rcond=None)[0]
   v+=np.clip(step,[-.035,-.035,-.035,-1],[.035,.035,.035,1]);v[3]=np.clip(v[3],24,32)
  measure(v);C1_CACHE[round(q,6)]=(list(CAM.location),list(CAM.rotation_euler),CAM.data.lens)
def person(role):
 h=HEIGHT[role];r=empty(N+'_'+role,ROOT);r['role']=role;r['height_m']=h
 wide=N in ('A4','B2','B5','C1','D2','D4','D5','D8','D9','D10','E1','E2','E3')
 bf=.76 if wide else .52;hf=1-bf;hw=.25 if wide else .42;hd=.23 if wide else .28
 r['body_fraction']=bf;r['head_fraction']=hf
 body=box(role+'_body',(h*(.36 if wide else .58),h*(.18 if wide else .25),h*bf),(0,0,h*bf/2),COLOR[role],r)
 head=box(role+'_head',(h*hw,h*hd,h*hf),(0,0,h*(bf+hf/2)),COLOR[role],r)
 for x in (-h*hw*.19,h*hw*.19):
  e=cyl(role+'_eye',h*.012,.002,(x,-h*hd/2-.002,h*hf*.115),DARK,head,16)
  e.rotation_euler.x=math.pi/2
 box(role+'_mouth',(h*.10,.003,.006),(0,-h*hd/2-.003,-h*hf*.23),DARK,head)
 return r,body,head
def fit_person(r,body,head,xy,yaw=0):
 h=r['height_m'];target=np.array(xy,dtype=float)
 d=CAM.data.lens/36*1280*h*(1-r['body_fraction']/2)/max(40,abs(target[3]-target[1]))
 mid=unproject(target[2],target[3],d);initial=mid-Vector((0,0,h*r['body_fraction']/2))
 v=np.array([*initial,0.0],dtype=float)
 axis=CAM.rotation_euler.to_quaternion()@Vector((0,0,-1))
 def place(v):
  r.location=v[:3];r.rotation_mode='QUATERNION';r.rotation_quaternion=Quaternion(axis,float(v[3]))@Quaternion((0,0,1),math.radians(yaw));bpy.context.view_layer.update()
 def measure(v):
  place(v)
  top=np.array([project(head.matrix_world@Vector(c)) for c in head.bound_box])
  return np.r_[(top[:,0].min()+top[:,0].max())/2,top[:,1].min(),project(body.matrix_world.translation)]
 for _ in range(24):
  actual=measure(v);res=target-actual
  if np.linalg.norm(res)<.03:break
  J=np.zeros((4,4))
  for j in range(4):
   dv=np.zeros(4);dv[j]=.0005;J[:,j]=(measure(v+dv)-actual)/.0005
  step=np.linalg.lstsq(J,res,rcond=None)[0];v+=np.clip(step,[-2,-2,-2,-.20],[2,2,2,.20])
 place(v);return measure(v)
def prop(kind):
 r=empty(N+'_'+kind,ROOT);r['prop']=kind
 if kind=='gift':
  box('gift_box',(.42,.34,.32),(0,0,0),(.76,.50,.21,1),r)
  box('ribbon',(.055,.345,.325),(0,0,0),(.96,.91,.68,1),r)
  box('ribbon_cross',(.425,.045,.325),(0,0,0),(.96,.91,.68,1),r)
 elif kind=='bag':
  box('shopping_bag',(.42,.14,.30),(0,0,-.035),(.85,.83,.70,1),r)
  for x in (-.11,.11):box('handle',(.025,.035,.10),(x,0,.16),WOOD,r)
  box('handle_top',(.245,.035,.025),(0,0,.21),WOOD,r)
 elif kind=='sleigh':
  box('sleigh_deck',(1.1,.65,.065),(0,0,.13),WOOD,r)
  for y in (-.26,.26):
   box('runner',(1.22,.045,.055),(0,y,-.12),(.45,.30,.12,1),r)
   for x in (-.4,.4):box('sled_support',(.06,.055,.25),(x,y,0),WOOD,r)
  for x in [i*.18 for i in range(-2,3)]:box('slat',(.07,.65,.04),(x,0,.185),(.63,.43,.20,1),r)
 elif kind=='bell':
  cyl('bell',.22,.30,(0,0,0),(.32,.28,.22,1),r,24,.075)
  box('bell_mount',(.06,.06,.23),(0,0,.26),WOOD,r)
 elif kind=='cloche':
  verts=[];faces=[];rings=8;ns=32
  for j in range(rings+1):
   a=j/rings*math.pi/2
   for i in range(ns):
    t=2*math.pi*i/ns;verts.append((.38*math.sin(a)*math.cos(t),.38*math.sin(a)*math.sin(t),.30*math.cos(a)))
  for j in range(rings):
   for i in range(ns):k=j*ns+i;l=j*ns+(i+1)%ns;faces.append((k,l,l+ns,k+ns))
  mesh('cloche_lid',verts,faces,(.62,.68,.73,1),r)
  cyl('cloche_knob',.04,.055,(0,0,.327),(.55,.43,.19,1),r)
 return r
def bbox(r):
 coords=[]
 for ob in r.children_recursive:
  if ob.type=='MESH':coords.extend(project(ob.matrix_world@Vector(c)) for c in ob.bound_box)
 p=np.array(coords);mn=p.min(axis=0);mx=p.max(axis=0);return np.r_[(mn+mx)/2,mx-mn]
def fit_prop(r,rect,angle=0):
 target=np.array(rect,float)
 # Shape dimensions fit the source silhouette; prop dimensions are unconstrained.
 # Size correction is static within a shot, motion is object translation/rotation.
 r.rotation_euler=(0,0,math.radians(angle));r.scale=(1,1,1)
 r.location=unproject(target[0],target[1],.8 if r.get('prop') in ('bag','gift') else .6 if r.get('prop')=='cloche' else 2.0);bpy.context.view_layer.update()
 initial=bbox(r);r.scale.x*=target[2]/max(1,initial[2]);r.scale.z*=target[3]/max(1,initial[3]);r.scale.y*=min(target[2]/max(1,initial[2]),target[3]/max(1,initial[3]));bpy.context.view_layer.update()
 for _ in range(14):
  actual=bbox(r)
  J=np.zeros((2,3));base=np.array(r.scale[:])
  for j in range(3):
   varied=base.copy();varied[j]*=math.exp(.002);r.scale=varied;bpy.context.view_layer.update();J[:,j]=(bbox(r)[2:]-actual[2:])/.002
  r.scale=base;bpy.context.view_layer.update()
  delta=np.linalg.lstsq(J,target[2:]-actual[2:],rcond=None)[0]
  r.scale=base*np.exp(np.clip(delta,-.4,.4));bpy.context.view_layer.update()
  actual=bbox(r);depth=-(CAM.matrix_world.inverted()@r.matrix_world.translation).z
  p=unproject(target[0],target[1],depth);old=unproject(actual[0],actual[1],depth);r.location+=p-old;bpy.context.view_layer.update()
  if np.linalg.norm(bbox(r)-target)<.15:break
 return bbox(r)
def architecture():
 for i,quad in enumerate(FACADES.get(N,[])):
  pts=list(zip(quad[::2],quad[1::2]));col=[(.49,.43,.34,1),(.66,.59,.44,1),(.75,.66,.49,1)][i%3]
  if N in ('B4','B6','B8'):col=(.59,.62,.63,1)
  ob=prism('building_'+str(i),pts,18+i*1.5,col,5)
  # Selected original corner locations for independent projection audit.
  for j in (0,3):
   landmarks.append({'label':f'건물{i+1}_모서리{j}','object':ob,'local':Vector(ob.data.vertices[j].co),'reference':np.array(pts[j],float),'first':True})
 if N=='A2':
  prism('door_panel',[(316,99),(600,111),(588,720),(290,720)],17.8,(.74,.72,.61,1),.12)
  line('door_frame',[(316,99),(290,720)],17.6,.045,WOOD)
  line('door_frame',[(600,111),(588,720)],17.6,.045,WOOD)
 if N=='A3':
  line('eave',[(0,20),(1280,520)],17,.13,WOOD)
  line('bell_bracket',[(120,0),(530,174),(765,119)],3.8,.035,WOOD)
 if N=='A4':
  pts=[(365,452),(365,220),(396,110),(452,41),(511,31),(569,82),(616,212),(622,455)]
  prism('arched_doorway',pts,17.8,(.13,.14,.15,1),.15)
  line('arch_stone',pts,17.65,.12,(.67,.65,.59,1))
  for x,y in [(61,190),(734,185),(923,225),(1020,265)]:
   prism('window',[(x-30,y-60),(x+30,y-60),(x+30,y+45),(x-30,y+45)],17.5,(.19,.28,.31,1),.1)
 if N=='B1':
  line('wall_diagonal',[(0,360),(1260,720)],17.6,.13,(.67,.64,.55,1))
  line('downpipe',[(922,0),(972,720)],17.4,.06,(.28,.33,.35,1))
 if N=='B2':
  prism('foreground_window',[(179,99),(363,142),(364,382),(174,365)],17.6,(.36,.46,.53,1),.18)
  for x in (179,315,363):line('window_frame',[(x,99+(x-179)*43/184),(x,365+(x-179)*17/184)],17.4,.055,(.78,.82,.83,1))
  for y in (99,365):line('window_frame',[(179,y),(363,y+22)],17.4,.055,(.78,.82,.83,1))
  line('gutter',[(427,0),(427,720)],17.5,.05,(.24,.28,.30,1))
  for x,y in [(905,170),(1065,230),(1190,370)]:prism('right_window',[(x,y),(x+50,y-30),(x+50,y+80),(x,y+110)],18,(.24,.30,.30,1),.05)
 if N=='B3':
  prism('door',[(70,180),(300,130),(300,688),(70,720)],17.5,WOOD,.1)
  for x,y in [(120,190),(450,80),(845,240),(1050,350)]:line('garland',[(x,y),(x+15,y+270)],17.3,.10,(.08,.18,.13,1))
 if N=='B5':
  for x in (112,767):prism('far_door',[(x,60),(x+200,60),(x+200,445),(x,445)],17.5,WOOD,.1)
  for x in (440,1010):prism('far_window',[(x,155),(x+100,155),(x+100,350),(x,350)],17.3,(.22,.31,.33,1),.1)
  for x in (0,590,1280):line('window_mullion',[(x,0),(x,720)],1.1,.012,WOOD)
  line('window_crossbar',[(0,553),(1280,604)],1.05,.014,WOOD)
 if N=='C1':
  prism('balcony_front',[(240,720),(930,100),(1000,330),(460,720)],13,(.18,.22,.20,1),1.5)
  for pts in [[(0,658),(550,0)],[(252,708),(928,102)],[(460,720),(1000,330)],[(318,409),(220,650)],[(928,102),(1250,693)],[(389,180),(610,390)]]:
   line('balcony_beam',pts,12.8,.11,WOOD)
  line('balcony_garland',[(252,708),(928,102)],12.5,.15,(.08,.18,.12,1))
  for i,xy in enumerate([(928,102),(318,409),(389,180)]):
   tr=empty(N+'_junction_'+str(i),ROOT,unproject(*xy,12.8));tr['source_xy']=list(xy)
 if N=='D1':
  prism('roof',[(0,226),(1280,229),(1280,331),(0,325)],17.6,ROOF,.4)
  for x in range(20,1280,100):prism('window',[(x,365),(x+42,365),(x+42,500),(x,500)],17.5,(.24,.31,.34,1),.1)
def landscapes():
 sky=(.48,.60,.73,1)
 if N in ('E1','E2'):sky=(.25,.20,.25,1)
 if N!='C2':prism('sky_background',[(-1000,-1500),(2280,-1500),(2280,1700),(-1000,1700)],270,sky,1)
 if N=='C2':camera_pose(1)
 if N in SKYLINES:
  points=SKYLINES[N];col=(.28,.39,.42,1) if N in ('C2','D2','D3','D4','D5') else (.58,.67,.75,1)
  if N.startswith('E'):col=(.20,.24,.34,1)
  ob=prism('mountain_silhouette',points+[(1420,1000),(-100,1000)],100,col,25)
  for j in [min(2,len(points)-1),min(5,len(points)-1)]:landmarks.append({'label':'산능선'+str(j),'object':ob,'local':Vector(ob.data.vertices[j].co),'reference':np.array(points[j],float),'first':N!='C2','last':N=='C2'})
  if N in ('A1','D8','D9','D10','E1','E2'):
   for j in range(len(points)-1):
    p,q=points[j],points[j+1]
    prism('snow_slope'+str(j),[p,q,(q[0]+80,min(690,q[1]+160)),(p[0]+65,min(690,p[1]+115))],99.8,(.76,.83,.89,1) if not N.startswith('E') else (.32,.36,.45,1),.08)
 if N=='A1':
  # Town footprint follows the lower-left to lower-right diagonal of the source.
  prism('village_ground',[(-40,399),(1280,459),(1340,740),(-40,740)],65,SNOW,4)
  for i,(x,y,w,h) in enumerate([(40,458,62,43),(133,479,67,45),(225,493,75,48),(334,518,92,46),(442,522,72,48),(536,565,85,48),(634,565,103,53),(756,588,106,55),(890,621,115,58),(1040,672,142,68),(146,611,125,58),(290,646,144,67),(427,665,103,55),(55,702,130,68),(1100,560,91,47),(901,536,80,42),(745,513,65,36),(524,494,64,36),(368,463,55,33),(195,440,45,30)]):
   prism('village_house'+str(i),[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],48+(i%4)*2,(.51,.45,.36,1),2)
   prism('village_roof'+str(i),[(x-w*.6,y-h*.45),(x,y-h*.9),(x+w*.6,y-h*.3),(x,y-h*.05)],47.7+(i%4)*2,(.87,.90,.92,1),.35)
 if N in ('D2','D3','D4','D5'):
  y={'D2':352,'D3':399,'D4':472,'D5':356}[N]
  prism('ice_ground',[(-100,y),(1380,y),(1380,900),(-100,900)],55,(.67,.77,.80,1),4)
  for i in range(11):
   x=i*128+20;top=(110+40*(i%3)) if N=='D2' else (180+15*(i%3))
   prism('forest_mass'+str(i),[(x-80,420),(x-60,top+30),(x-20,top),(x+25,top+50),(x+75,top+15),(x+90,420)],80,(.12,.20,.20,1),8)
 if N in ('D8','D9','D10'):
  ground={'D8':[(0,620),(1280,503)],'D9':[(0,480),(1280,440)],'D10':[(0,425),(1280,520)]}[N]
  prism('foreground_snow',ground+[(1380,900),(-100,900)],32,SNOW,8)
  if N in ('D9','D10'):
   line('snow_ridge',[(0,660),(400,576),(700,610),(1100,537),(1280,550)],31.9,.10,(.68,.77,.84,1))
 if N in ('A4','A5','B2','B3','B5','B7','C4','E3','E4'):
  if N in ('A4','B2','B3','B5'):
   y={'A4':430,'B2':532,'B3':425,'B5':390}[N];pts=[(-100,y),(1380,y),(1380,1100),(-100,1100)]
  else:pts=[(-600,-400),(1880,-400),(1880,1200),(-600,1200)]
  prism('snow_ground',pts,45 if N not in ('E3','E4') else 25,SNOW,2)
 if N=='C2':
  prism('lake_ice',[(-100,580),(1380,580),(1380,1200),(-100,1200)],60,(.91,.93,.94,1),3)
  camera_pose(0)
def details():
 if N=='D1':prism('foreground_ice',[(-40,591),(1320,550),(1320,900),(-40,900)],4,SNOW,1)
 if N=='A5':
  for y in (430,500,570,640,710,780):line('sled_slat',[(80,y+150),(1280,y-180)],5.5,.028,(.52,.36,.18,1))
  for x in (280,1100):line('sled_runner',[(x-160,720),(x+20,405)],5.6,.045,WOOD)
 if N=='D2':
  prism('ice_bar',[(280,362),(925,362),(925,537),(280,537)],6.5,(.91,.94,.95,1),.8)
  for x in (300,493,1020):
   line('stool_seat',[(x-34,450),(x+34,450)],6,.025,WOOD)
   for dx in (-23,23):line('stool_leg',[(x+dx,450),(x+dx*1.5,600)],6,.018,WOOD)
   line('stool_back',[(x-30,450),(x-33,380),(x+33,380),(x+30,450)],6,.018,WOOD)
 if N in ('D3','D5','D6'):
  rect=PROPS[N]['cloche'][0];y=rect[1]+rect[3]/2
  prism('serving_tray',[(rect[0]-rect[2]*.62,y-12),(rect[0]+rect[2]*.62,y-12),(rect[0]+rect[2]*.62,y+8),(rect[0]-rect[2]*.62,y+8)],3.5,(.30,.34,.37,1),.035)
 if N in ('E1','E2'):
  prism('sunset_snow',[(-100,650 if N=='E1' else 520),(1380,650 if N=='E1' else 520),(1380,1000),(-100,1000)],40,(.67,.55,.51,1),3)
  if N=='E1':L,R,T,bottom=426,899,194,693
  else:L,R,T,bottom=70,1240,-220,760
  prism('pavilion_floor',[(L-25,bottom-15),(R+25,bottom-15),(R+45,bottom+8),(L-45,bottom+8)],10,(.32,.23,.16,1),.15)
  for x in (L+32,R-32):line('pavilion_column',[(x,T+130),(x,bottom)],9.6,.060,WOOD)
  prism('pavilion_roof',[(L-50,T+125),((L+R)/2,T),(R+50,T+125),(R+5,T+170),(L-5,T+170)],9.3,ROOF,.5)
  line('roof_edge',[(L-50,T+125),(L-5,T+170),(R+5,T+170),(R+50,T+125)],9.2,.035,WOOD)
  prism('lantern_place',[(R-90,T+177),(R-55,T+177),(R-55,T+220),(R-90,T+220)],9.0,(.95,.58,.18,1),.12)
  for i in range(7):
   g=prop('gift');g.name=N+'_pile_'+str(i)
   if N=='E1':x=(L+R)/2-40+(i%3)*42;y=bottom-24-(i//3)*33;rect=[x,y,55,42]
   else:rect=[650+(i%3)*73 if i<6 else 723,705-(i//3)*45,105,80]
   fit_prop(g,rect);g['prop']='pile_gift'
 if N=='E4':
  # A hand-drawn placeholder curve occupies the original handwritten word area.
  pts=[(300,431),(288,469),(311,485),(357,462),(380,429),(390,392),(410,360),(403,412),(382,470),(411,473),(438,439),(454,458),(464,475),(490,446),(507,467),(531,454),(546,441),(550,467),(577,453),(596,438),(586,463),(612,461),(654,437),(676,416),(675,445),(657,463),(691,462),(729,449),(755,418),(782,382),(826,348),(868,309),(900,266),(918,251),(920,290),(899,335),(860,380),(813,419),(778,447),(796,481),(862,510),(936,543),(1000,553)]
  # Start as a ski curve matching the first source frame, then reveal writing.
  stroke=line('handwriting_curve',pts,12,.011,(.48,.56,.63,1));stroke.data.bevel_factor_end=0;key(stroke.data,'bevel_factor_end',A)
  stroke.data.bevel_factor_end=1;key(stroke.data,'bevel_factor_end',min(B,A+37))
  line('ski_track',[(901,-40),(935,40),(995,140),(996,244),(957,315),(823,351),(638,367),(468,395),(307,430),(266,480),(300,510),(487,515),(702,505)],12.1,.008,(.65,.73,.80,1))
def set_linear():
 for act in bpy.data.actions:
  for layer in act.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for p in fc.keyframe_points:p.interpolation='CONSTANT' if fc.data_path in ('hide_render','hide_viewport','alpha') or 'background_images' in fc.data_path else 'LINEAR'

A=1
for shot in SHOTS[PART]:
 N,src0,src1=shot;B=A+count(shot)-1;ROOT=empty('SET_'+N);ROOT['source_start_frame']=src0;ROOT['source_end_exclusive']=src1
 ca=bpy.data.cameras.new('CAM_'+N);CAM=bpy.data.objects.new('CAM_'+N,ca);S.collection.objects.link(CAM)
 CAM.data.clip_start=.01;CAM.data.clip_end=400;CAM.data.sensor_width=36;CAM.data.sensor_fit='HORIZONTAL'
 S.camera=CAM;camera_pose(0);S.timeline_markers.new(N,frame=A).camera=CAM
 # Camera-relative observed key-light direction (Workbench shadows).
 phase='sunset' if N in ('E1','E2') else 'morning' if N.startswith('A') else 'day'
 local_light=(-.85,.18,-.40) if phase=='sunset' else (.85,.75,-.65) if N in ('A1','A4','D9') else (-.65,.80,-.55) if N in ('C2','C3','D4','D7') else (.65,.80,.55)
 light=CAM.rotation_euler.to_quaternion()@Vector(local_light).normalized();ROOT['light_dir']=list(light);ROOT['phase']=phase
 source_samples=samples(shot);key_frames=[min(B,A+round((f-src0)*24/60)) for f in source_samples]
 if N in ('E1','E2'):key_frames=[A+round((f-src0)/(src1-src0-1)*(B-A)) for f in source_samples]
 # Every moving camera has keys at 0.5 second intervals and the final frame.
 camera_keys=sorted(set([*range(A,B+1,12),B,*key_frames]))
 for f in camera_keys:
  camera_pose((f-A)/max(1,B-A));key(CAM,'location',f);key(CAM,'rotation_euler',f);key(CAM.data,'lens',f)
 S.frame_set(A);camera_pose(0);landmarks=[]
 landscapes();architecture();details()
 people={}
 for role,rows in PEOPLE.get(N,{}).items():
  r,body,head=person(role);people[role]=r
  while len(rows)<len(source_samples):rows=rows+[rows[-1]]
  for i,(sf,f) in enumerate(zip(source_samples,key_frames)):
   S.frame_set(f);camera_pose((f-A)/max(1,B-A))
   def angle(table):
    values=table.get(N,[0]);return values[min(i,len(values)-1)]
   faceyaw=angle(YAW);bodyyaw=angle(BODY_YAW);pitch=angle(HEAD_PITCH)
   if N=='B5':faceyaw=(-50 if role=='child' else 75);bodyyaw=(-45 if role=='child' else 70)
   if N=='D2':faceyaw=(0 if role=='waiter' else 55);bodyyaw=(0 if role=='waiter' else 75)
   head.rotation_euler=(math.radians(pitch),0,math.radians(faceyaw-bodyyaw));key(head,'rotation_euler',f)
   actual=fit_person(r,body,head,rows[i],bodyyaw)
   key(r,'location',f);key(r,'rotation_quaternion',f)
   for label,ref,measured in [('머리위',rows[i][:2],actual[:2]),('몸통중심',rows[i][2:],actual[2:])]:
    AUDIT['landmarks'].append({'shot':N,'frame':f,'source':sf/60,'label':role+'_'+label,'source_xy':list(ref),'render_xy':measured.round(2).tolist(),'distance':round(float(np.linalg.norm(np.array(ref)-measured)),2),'method':'수동 원본 주석 / 3D 렌더 투영점'})
  AUDIT['people'].append({'shot':N,'role':role,'height':r['height_m'],'color':list(COLOR[role]),'body_head_meshes':2,'face_meshes':3,'limbs':0})
  if N=='E3' and role=='hero':
   for x in (-.16,.16):box('ski',(.09,1.5,.035),(x,0,-.02),(.17,.22,.24,1),r)
 for kind,rows in PROPS.get(N,{}).items():
  ob=prop(kind)
  for i,(sf,f) in enumerate(zip(source_samples,key_frames)):
   S.frame_set(f);camera_pose((f-A)/max(1,B-A));rect=rows[min(i,len(rows)-1)]
   angle=0
   if kind=='gift' and N in ('B7','C4'):angle=-18 if N=='B7' else 15
   actual=fit_prop(ob,rect,angle);key(ob,'location',f);key(ob,'rotation_euler',f);key(ob,'scale',f)
   AUDIT['landmarks'].append({'shot':N,'frame':f,'source':sf/60,'label':kind+'_中心','source_xy':list(rect[:2]),'render_xy':actual[:2].round(2).tolist(),'distance':round(float(np.linalg.norm(np.array(rect[:2])-actual[:2])),2),'method':'수동 원본 주석 / 렌더 소품 외곽 중심'})
  if N=='A4' and kind=='sleigh':
   # Last samples show a stopped sled: quadratic ease-out and a final hold.
   S.frame_set(B);stop=ob.location.copy();stopscale=ob.scale.copy();S.frame_set(A);p0=ob.location.copy();sc0=ob.scale.copy();stopf=B
   for f in range(A,B+1):
    t=min(1,(f-A)/max(1,stopf-A));q=1-(1-t)**2;S.frame_set(f);camera_pose(t)
    initial=PROPS[N]['sleigh'][0];final=PROPS[N]['sleigh'][-1]
    cx=initial[0]+q*(final[0]-initial[0]);cy=initial[1]+q*(final[1]-initial[1])
    ww=float(np.interp(f,key_frames,[r[2] for r in PROPS[N]['sleigh']]))
    hh=float(np.interp(f,key_frames,[r[3] for r in PROPS[N]['sleigh']]))
    fit_prop(ob,[cx,cy,ww,hh]);key(ob,'location',f);key(ob,'scale',f)
   AUDIT['events'].append({'shot':N,'event':'썰매 감속·멈춤','source_interval':[src0/60,(src1-1)/60],'render_frames':[A,stopf],'note':'원본 마지막 고유 프레임에서도 황금색 썰매 영역 중앙이 약 4px 움직임. 원본 정지 시각은 확인 불가. 지시대로 컷 마지막에 감속 완료.'})
  else:AUDIT['events'].append({'shot':N,'event':kind,'source_interval':[src0/60,(src1-1)/60],'render_frames':[A,B]})
 # Four source handoffs inside C4; whip-pan gaps contain no hands or people.
 if N=='C4':
  ob=next(o for o in ROOT.children if o.get('prop')=='gift')
  transfers=[(1632,1663),(1663,1681),(1681,1702),(1702,1736)]
  for j,(s0,s1) in enumerate(transfers):
   f0=A+math.ceil((s0-src0)*24/60);f1=min(B,A+math.ceil((s1-src0)*24/60)-1)
   p0=[(1240,470,233,358),(610,-300,500,570),(720,100,500,570),(1100,250,360,680)][j]
   p1=[(770,320,340,330),(650,240,500,570),(760,430,500,570),(640,337,363,696)][j]
   for f,rect in [(f0,p0),(f1,p1)]:
    S.frame_set(f);camera_pose((f-A)/max(1,B-A));fit_prop(ob,rect,-15 if j in (1,2) else 10);key(ob,'location',f);key(ob,'scale',f);key(ob,'rotation_euler',f)
   AUDIT['events'].append({'shot':N,'event':'상자 넘김'+str(j+1),'source_interval':[s0/60,s1/60],'render_frames':[f0,f1],'note':'전환 포함; 원본 손 제외'})
  for i,(sf,f) in enumerate(zip(source_samples,key_frames)):
   S.frame_set(f);camera_pose((f-A)/max(1,B-A));fit_prop(ob,PROPS[N]['gift'][i],-15 if i==2 else 10)
   key(ob,'location',f);key(ob,'scale',f);key(ob,'rotation_euler',f)
 S.frame_set(A);camera_pose(0)
 for lm in landmarks:
  for i,(sf,f) in enumerate(zip(source_samples,key_frames)):
   if (lm.get('first') and i!=0) or (lm.get('last') and i!=len(source_samples)-1):continue
   S.frame_set(f);camera_pose((f-A)/max(1,B-A));actual=project(lm['object'].matrix_world@lm['local']);ref=lm['reference']
   AUDIT['landmarks'].append({'shot':N,'frame':f,'source':sf/60,'label':lm['label'],'source_xy':ref.tolist(),'render_xy':actual.round(2).tolist(),'distance':round(float(np.linalg.norm(actual-ref)),2),'method':'수동 원본 모서리 / 실제 메쉬 꼭짓점 투영'})
 # Camera overlays: every extracted frame is available, alpha is stepped by time.
 CAM.data.show_background_images=True
 for i,(sf,f) in enumerate(zip(source_samples,key_frames)):
  img=bpy.data.images.load(os.path.join(OUT,filename(N,sf)),check_existing=True)
  img.filepath='//../../../원본프레임/'+filename(N,sf)
  bg=CAM.data.background_images.new();bg.image=img;bg.display_depth='FRONT';bg.frame_method='STRETCH'
  for k,v in [(0,0.0),(f,.5),(key_frames[i+1] if i+1<len(key_frames) else B+1,0.0)]:bg.alpha=v;bg.keyframe_insert(data_path='alpha',frame=k)
 hide_range(ROOT,A,B)
 if N=='D6':
  giftroot=next(o for o in ROOT.children if o.get('prop')=='gift')
  for o in [giftroot,*giftroot.children_recursive]:
   for f,h in [(A,True),(A+6,False),(B+1,True)]:
    o.hide_render=o.hide_viewport=h;key(o,'hide_render',f);key(o,'hide_viewport',f)
 AUDIT['shots'].append({'shot':N,'source_frames':[src0,src1],'source_seconds':[src0/60,src1/60],'frames':[A,B],'frames_count':B-A+1,'duration':(B-A+1)/24,'source_duration':(src1-src0)/60,'difference':(B-A+1)/24-(src1-src0)/60 if N not in ('E1','E2') else None,'samples':list(zip(source_samples,key_frames)),'camera_keys':camera_keys,'phase':phase,'light_dir':list(light)})
 endpoints=[]
 for f in (A,B):
  S.frame_set(f);endpoints.append({'frame':f,'position':list(CAM.location),'rotation_deg':[math.degrees(v) for v in CAM.rotation_euler],'lens':CAM.data.lens})
 AUDIT['camera'].append({'shot':N,'keys':camera_keys,'endpoints':endpoints,'interpretation':'원본 단안영상으로 역산한 작업 카메라; 실제 촬영 렌즈·절대높이는 확인 불가'})
 A=B+1
LIGHT_CODE='''import bpy
from bpy.app.handlers import persistent
@persistent
def previz2_light(scene, depsgraph=None):
    markers=[m for m in scene.timeline_markers if m.frame<=scene.frame_current]
    if not markers:return
    marker=max(markers,key=lambda m:m.frame)
    root=bpy.data.objects.get('SET_'+marker.name)
    if root and 'light_dir' in root:scene.display.light_direction=tuple(root['light_dir'])
for handler in list(bpy.app.handlers.frame_change_pre):
    if handler.__name__=='previz2_light':bpy.app.handlers.frame_change_pre.remove(handler)
bpy.app.handlers.frame_change_pre.append(previz2_light)
'''
exec(LIGHT_CODE)
txt=bpy.data.texts.new('Previz2_Light.py');txt.write(LIGHT_CODE);txt.use_module=True
S.frame_start=1;S.frame_end=B;set_linear();S.frame_set(1);S.camera=bpy.data.objects['CAM_'+SHOTS[PART][0][0]]
S['source_video']='READ ONLY: ../../../샤넬.mp4 (저장소 밖)'
S['overlay_instruction']='Camera view + overlays: source alpha 0.5; external paths only. Renders exclude backgrounds.'
AUDIT['render']={'engine':S.render.engine,'size':[1280,720],'fps':24,'frames':B,'duration':B/24,'object_colors':S.display.shading.color_type,'shadows':S.display.shading.show_shadows,'H264':S.render.ffmpeg.codec}
with open(os.path.join(HERE,'audit_'+PART+'.json'),'w',encoding='utf-8') as fp:json.dump(AUDIT,fp,ensure_ascii=False,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'previz2_'+PART+'.blend'))
def render_samples():
 S.render.image_settings.media_type='IMAGE';S.render.image_settings.file_format='PNG'
 path=os.path.join(HERE,'검증렌더');os.makedirs(path,exist_ok=True)
 for row in AUDIT['shots']:
  for sf,f in row['samples']:
   S.frame_set(f);S.render.filepath=os.path.join(path,f'{row["shot"]}_{f:04d}.png');bpy.ops.render.render(write_still=True)
 S.render.image_settings.media_type='VIDEO';S.render.image_settings.file_format='FFMPEG';S.render.filepath=os.path.join(HERE,'previz2_'+PART+'.mp4')
if '--no-render' not in ARGS:
 render_samples()
 if '--samples' not in ARGS:bpy.ops.render.render(animation=True)
print('PART_FINISHED',PART,flush=True)
