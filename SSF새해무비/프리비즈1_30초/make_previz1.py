"""SSF 새해 프리비즈 1. 변경표 '바꾸는 것'만 구현. 24fps, 확인 렌더 1280x720.

부분 / 컷 / 부분 안 시작-끝 (양 끝 포함, 카메라 이름=CAM_컷)
A: 1 1-60; 2a 61-96; 2b 97-108; 3 109-156;
   4a 157-180; 4b 181-192; 4c 193-210; 4d 211-228.
B: 5a 1-30; 5b 31-96; 6a 97-108; 6b 109-114; 6c 115-126;
   6d 127-144; 7a 145-174; 7b 175-192; 7c 193-210;
   7d 211-234; 7e 235-252; 7f 253-276.
C: 8a 1-30; 8b 31-48; 9a 49-90; 9b 91-120; 10 121-168; 11 169-216.

정한 세부: m 단위. 각 컷은 X로 100m 분리한 로컬 세트, only()로 컷별 표시.
인물 정면 -Y, 화면 오른쪽 +X. 몸통 높이=키의 0.76, 머리=0.24, 간격 없음.
몸통 폭=키*0.29, 깊이=키*0.18, 머리 폭=키*0.25, 깊이=키*0.23.
눈 반지름=키*0.012(앞면 원판 2개), 입=키*0.10 x 0.006m 직선.
RGB 빨강(.80,.035,.025), 노랑(.95,.65,.015), 초록(.035,.48,.08),
파랑(.025,.16,.80), 보라(.43,.045,.65), 청록(.015,.55,.52). 피부/머리도 같은 단색.
집 3.4x3.0x3.4m, 지붕 폭4.2 깊이3.8 높이0.8m, 끝들림0.18m.
선물상자 .42x.34x.32m(썰매 화물은 .72배), 썰매 1.1x.65m(앞끝은 중심X+.55),
쇼핑백 .42x.20x.36m, 손잡이 .06m. 착지 때 주인공 Y=.25로 얼굴 가림 방지.
썰매3: 109 시작, 145 감속끝, 중심X=-1.3012, 주인공X=0;
썰매 앞끝(-.7512)~주인공 몸통 앞면(-.1512) 간격0.60m(루트까지 .7512m).
속도 v=1.5*(1-t/1.5), 거리=1.5*t-0.5*t*t (0<=t<=1.5s).
쇼핑백5b: B31~86(55/24=2.291667s), 중심Z=5.0→1.1;
X=.25*sin(2*pi*t/1.2), 기울기15도*sin(2*pi*t/1.2), 마지막 6프레임만 감쇠.
낙하 중 깊이 Y=-1.45→0m. 고정 카메라에서 위쪽으로 들어와 가슴 앞으로 착지.
진폭 상한±.25m, 착지 때 흔들림0. 5a B25에 놓고 B30에서Z5.0, 5b와 접속.
상자4c A193~205(0.5s),6a B97~108,6b 이동없음(휩팬 B109~114),
6c B115~126,6d B127~139; 9b C91~110(19/24=.791667s).
클로시 B211~221(10/24=.416667s), 높이 .48m 상승.
스케이터7c B193~210 +X 4m/s,7f B253~276 -X 4m/s.
정자 4기둥, 폭4.8 깊이3.6, 처마Z3.2, 선물 7개. 스키1.5x.10m 두 판.
카메라 (위치 → 주시점 / mm, 컷 로컬 좌표):
1 (22,-38,27)→(0,6,5)/28; 2a 시작(-.675,-2.923,1.55)→(-1.25,0,1.35)/48,
  끝(.366,-2.978,1.55)→(.4,0,1.35); 2b(.1,-1.9,2.45)→(0,0,2.35)/60;
3(-1.8,-6,.4)→(-1.6,0,.7)/28; 4a(3.5,-7,1.6)→(0,.5,1)/35;
4b(.8,-2.1,1.65)→(.25,0,1.43)/65; 4c(0,-2.1,1.4)→(0,0,1)/58;
4d(1.05,-1.8,1.35)→(.1,0,1.01)/65;
5a(1,-10,.5)→(0,0,3.9)/30; 5b(0,-2.5,.67)→(0,0,5~1.25)/32;
6a/6d(0,-2.4,1.8)→(0,0,1)/48; 6b(0,-2.4,1.8)→(-1.5~1.5,0,1)/40;
6c(0,-2.4,1.8)→(0,0,1.35)/40; 7a(5,-8,3.4)→(0,0,1)/32;
7b(2.6,-4.5,1.7)→(2.6,0,1.35)/42; 7c(0,-8,2.5)→(0,0,1)/32;
7d(0,-2.4,2)→(0,0,1.55)/35; 7e(0,-1.6,2.55)→(0,0,1.43)/62;
7f(0,-7,2.3)→(0,.2,1)/30; 8a(20,-45,24)→(0,5,3)/28;
8b(1,-7,2.2)→(0,3,2)/32; 9a(6,-10,4)→(0,1,1.3)/32;
9b(2.4,-4,2.1)→(0,.6,1.05)/45; 10(0,0,10~12)→(0,0,0)/40;
11(0,0,9)→(0,0,0)/42。
1 전진3m, 2a 오른쪽 아크 약1.0m, 5b 초기고도각60도→착지점 추적,
10 수직고도10→12m. 엔딩은 글자가 아닌 한 곡선만 36프레임에 그린다.
시간대는 아침/낮/석양의 빛 방향과 색만 변경. Workbench는 실제 램프색을
지원하지 않으므로 오브젝트 색에 약한 시간대 색을 곱하고 light_direction을 설정.
인물 색은 모든 시간대에서 위 RGB 그대로 유지한다. DOF는 4d 아이2에만 약하게.
실행: blender -b --factory-startup --python make_previz1.py -- A|B|C
추가 인수 --preview: 중간 프레임만 PNG; --no-render: 저장+수치검사만.
"""
import bpy, math, os, sys, json, warnings
from mathutils import Vector
warnings.simplefilter('ignore', DeprecationWarning)
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
SHOTS = {
 'A':[('1',1,60),('2a',61,96),('2b',97,108),('3',109,156),('4a',157,180),('4b',181,192),('4c',193,210),('4d',211,228)],
 'B':[('5a',1,30),('5b',31,96),('6a',97,108),('6b',109,114),('6c',115,126),('6d',127,144),('7a',145,174),('7b',175,192),('7c',193,210),('7d',211,234),('7e',235,252),('7f',253,276)],
 'C':[('8a',1,30),('8b',31,48),('9a',49,90),('9b',91,120),('10',121,168),('11',169,216)]}
CAMERA = { # position, look-at, lens(mm)
 '1':((22,-38,27),(0,6,5),28), '2a':((-.7,-3.0,1.55),(-1.25,0,1.35),48),
 '2b':((.1,-1.9,2.45),(0,0,2.35),60), '3':((-1.8,-6,.4),(-1.6,0,.7),28),
 '4a':((3.5,-7,1.6),(0,.5,1),35), '4b':((.8,-2.1,1.65),(.25,0,1.43),65),
 '4c':((0,-2.1,1.4),(0,0,1),58), '4d':((1.05,-1.8,1.35),(.1,0,1.01),65),
 '5a':((1,-10,.5),(0,0,3.9),30), '5b':((0,-2.5,.67),(0,0,5),32),
 '6a':((0,-2.4,1.8),(0,0,1),48), '6b':((0,-2.4,1.8),(0,0,1),40),
 '6c':((0,-2.4,1.8),(0,0,1.35),40), '6d':((0,-2.4,1.8),(0,0,1),48),
 '7a':((5,-8,3.4),(0,0,1),32), '7b':((2.6,-4.5,1.7),(2.6,0,1.35),42),
 '7c':((0,-8,2.5),(0,0,1),32), '7d':((0,-2.4,2.0),(0,0,1.55),35),
 '7e':((0,-1.6,2.55),(0,0,1.43),62), '7f':((0,-7,2.3),(0,.2,1),30),
 '8a':((20,-45,24),(0,5,3),28), '8b':((1,-7,2.2),(0,3,2),32),
 '9a':((6,-10,4),(0,1,1.3),32), '9b':((2.4,-4,2.1),(0,.6,1.05),45),
 '10':((0,0,10),(0,0,0),40), '11':((0,0,9),(0,0,0),42)}
COLORS = {'hero':(.80,.035,.025),'child1':(.95,.65,.015),'child2':(.035,.48,.08),'upstairs':(.025,.16,.80),'waiter':(.43,.045,.65),'skater':(.015,.55,.52)}
HEIGHTS = dict(hero=1.68, child1=1.10, child2=1.20, upstairs=1.70, waiter=1.82, skater=1.72)
SNOW=(.87,.91,.95); WOOD=(.26,.13,.075); ROOF=(.12,.19,.23); DARK=(.014,.01,.012)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['A']
PART=args[0].upper(); assert PART in SHOTS
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.name='SSF_PREVIZ1_'+PART
S.render.fps=24; S.frame_start=1; S.frame_end={'A':228,'B':276,'C':216}[PART]
S.render.resolution_x=1280; S.render.resolution_y=720; S.render.resolution_percentage=100
S.render.engine='BLENDER_WORKBENCH'; S.render.film_transparent=False
S.display.shading.light='STUDIO'; S.display.shading.studio_light='paint.sl'
S.display.shading.color_type='OBJECT'; S.display.shading.show_shadows=True
S.display.shading.show_cavity=True; S.display.shading.cavity_type='BOTH'
S.display.shading.show_specular_highlight=False; S.display.shading.show_object_outline=True
S.display.shading.background_type='WORLD'; S.display.shading.use_dof=True
S.display.render_aa='8'; S.view_settings.view_transform='Standard'
S.world=bpy.data.worlds.new('TimeOfDay'); S.world.color=(.36,.48,.63)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.context.preferences.filepaths.recent_files=0
bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
bpy.context.preferences.filepaths.temporary_directory=HERE
EVENTS=[]; PEOPLE=[]; ROOT=None; n=''; a=b=0; phase='morning'

def key(o,p,f): o.keyframe_insert(data_path=p,frame=f)
def empty(name,parent=None,loc=(0,0,0)):
 o=bpy.data.objects.new(name,None); S.collection.objects.link(o); o.parent=parent; o.location=loc; return o
def tint(c):
 if c in COLORS.values() or c==DARK: return c
 m={'morning':(1,.93,.83),'day':(1,1,1),'sunset':(1,.74,.51)}[phase]
 return tuple(v*t for v,t in zip(c,m))
def box(name,size,loc,col=WOOD,parent=None):
 x,y,z=[q/2 for q in size]; v=[(i*x,j*y,k*z) for i in (-1,1) for j in (-1,1) for k in (-1,1)]
 mesh=bpy.data.meshes.new(name); mesh.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
 o=bpy.data.objects.new(n+'_'+name,mesh); S.collection.objects.link(o); o.location=loc; o.parent=parent or ROOT; o.color=(*tint(col),1); return o
def only(root,start,end):
 for o in [root,*root.children_recursive]:
  for f,h in [(0,True),(start,False),(end+1,True)]:
   o.hide_render=o.hide_viewport=h; key(o,'hide_render',f); key(o,'hide_viewport',f)
def animate(o,fn,start=None,end=None,rotation=False):
 for f in range(a if start is None else start,(b if end is None else end)+1):
  if rotation: o.rotation_euler=fn(f); key(o,'rotation_euler',f)
  else: o.location=fn(f); key(o,'location',f)
 return o
def mix(p,q,t): return Vector(p).lerp(Vector(q),max(0,min(1,t)))
def smooth(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def person(role,loc=(0,0,0),yaw=0):
 h=HEIGHTS[role]; c=COLORS[role]; r=empty(n+'_'+role,ROOT,loc); r.rotation_euler.z=math.radians(yaw)
 r['role']=role; r['height']=h; PEOPLE.append(r)
 box(role+'_body',(h*.29,h*.18,h*.76),(0,0,h*.38),c,r)
 head=box(role+'_head',(h*.25,h*.23,h*.24),(0,0,h*.88),c,r)
 for x in (-h*.065,h*.065):
  # 머리 앞면(-Y)의 점눈 원판. 인체는 머리/몸통 두 블록뿐.
  bpy.ops.mesh.primitive_circle_add(vertices=16,radius=h*.012,fill_type='NGON')
  o=bpy.context.object; o.name=n+'_'+role+'_eye'; o.parent=head; o.location=(x,-h*.115-.002,h*.025); o.rotation_euler=(math.pi/2,0,0); o.color=(*DARK,1)
 box(role+'_mouth',(h*.1,.003,.006),(0,-h*.115-.003,-h*.055),DARK,head)
 return r,head
def gift(loc=(0,0,1),parent=None,name='gift'):
 r=empty(n+'_'+name,parent or ROOT,loc); r['prop']='gift'
 box(name+'_box',(.42,.34,.32),(0,0,0),(.64,.24,.12),r)
 box(name+'_ribbon',(.05,.345,.325),(0,0,0),(.93,.65,.15),r)
 box(name+'_ribbon2',(.425,.05,.325),(0,0,0),(.93,.65,.15),r); return r
def sleigh(loc=(0,0,0),loaded=True):
 r=empty(n+'_sleigh',ROOT,loc); r['prop']='sleigh'
 box('sleigh_deck',(1.1,.65,.10),(0,0,.21),WOOD,r)
 for y in (-.25,.25): box('runner',(1.1,.055,.06),(0,y,.07),(.18,.12,.075),r)
 if loaded:
  for i in range(3):
   g=gift((-.35+i*.34,0,.39),r,'cargo'+str(i)); g.scale=(.72,.72,.72)
 return r
def bag(loc):
 r=empty(n+'_bag',ROOT,loc); r['prop']='bag'
 box('bag',(.42,.20,.36),(0,0,0),(.66,.43,.18),r)
 for x in (-.12,.12): box('bag_handle',(.025,.025,.06),(x,0,.21),(.28,.16,.07),r)
 box('bag_handle_top',(.265,.025,.02),(0,0,.24),(.28,.16,.07),r); return r
def cone(name,loc,radius,depth,col,parent=None,vertices=8):
 bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=radius,radius2=0,depth=depth)
 o=bpy.context.object; o.name=n+'_'+name; o.parent=parent or ROOT; o.location=loc; o.color=(*tint(col),1); return o
def roof(parent,z,w,d):
 # 두 경사면의 처마 끝을 0.18m 올린 단순 블록 지붕.
 for side in (-1,1):
  o=box('roof',(w/2+.05,d,.17),(side*w/4,0,z+.4),ROOF,parent); o.rotation_euler.y=side*math.radians(18)
  o=box('upturned_eave',(.35,d+.12,.13),(side*(w/2-.12),0,z+.20),ROOF,parent); o.rotation_euler.y=-side*math.radians(12)
def house(loc,twostory=False):
 r=empty(n+'_house',ROOT,loc); h=6 if twostory else 3.4
 box('house_mass',(3.4,3,h),(0,0,h/2),(.49,.39,.28),r); roof(r,h,4.2,3.8)
 for x in (-1,0,1):
  box('window',(.65,.035,1.1),(x,-1.52,2),(.16,.24,.26),r)
 if twostory:
  box('balcony',(3.6,1.2,.18),(0,-2,3.4),WOOD,r)
  box('balcony_rail',(3.6,.08,.15),(0,-2.55,4.05),WOOD,r)
  for x in (-1.65,0,1.65): box('balcony_post',(.08,.08,.75),(x,-2.55,3.8),WOOD,r)
 return r
def snow(size=50): return box('snow',(size,size,.12),(0,0,-.10),SNOW)
def mountains():
 for x,y,z,r,h in [(-12,17,4,9,12),(0,22,5,10,15),(13,20,4,8,12)]:
  cone('mountain',(x,y,z),r,h,(.60,.70,.78)); cone('snowcap',(x,y,z+h*.30+.025),r*.40+.025,h*.4,SNOW)
def village():
 snow(100); mountains()
 for x,y in [(-6,3),(0,6),(6,3),(-5,10),(5,11),(-11,7),(11,8)]: house((x,y,0))
 # 산 위 역광 해의 위치 표시만. 추가 사물/자막 없음.
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1.1)
 o=bpy.context.object; o.name=n+'_sun'; o.parent=ROOT; o.location=(-3,24,17); o.color=(1,.83,.43,1)
def gate():
 for x in (-1.3,1.3): box('gate_post',(.20,.3,2.8),(x,.45,1.4))
 box('gate_lintel',(2.8,.35,.18),(0,.45,2.72))
 for x in [i*.25 for i in range(-4,5)]: box('gate_bar',(.045,.06,2.2),(x,.48,1.2),ROOF)
def bar():
 snow(60); box('ice',(25,25,.08),(0,4,-.005),(.40,.64,.73))
 box('bar_top',(4,.8,.12),(0,.4,1.05),WOOD)
 for x in (-1.6,1.6): box('bar_leg',(.15,.5,1),(x,.4,.5))
 for x in (-2.2,2.2):
  box('chair_seat',(.5,.5,.12),(x,-.8,.55)); box('chair_stem',(.14,.14,.5),(x,-.8,.25))
  box('chair_back',(.5,.1,.55),(x,-.56,.85))
def cloche(loc=(0,0,1.16)):
 r=empty(n+'_cloche',ROOT,loc); r['prop']='cloche'
 # 반구(뚜껑)와 손잡이만. 받은 상자는 뚜껑 아래.
 verts=[]; faces=[]; rings=8; sides=24
 for j in range(rings+1):
  th=(math.pi/2)*j/rings
  for i in range(sides):
   ang=2*math.pi*i/sides; verts.append((.38*math.sin(th)*math.cos(ang),.38*math.sin(th)*math.sin(ang),.33*math.cos(th)))
 for j in range(rings):
  for i in range(sides): p=j*sides+i; q=j*sides+(i+1)%sides; faces.append((p,q,q+sides,p+sides))
 mesh=bpy.data.meshes.new('dome'); mesh.from_pydata(verts,[],faces)
 o=bpy.data.objects.new(n+'_cloche_dome',mesh); S.collection.objects.link(o); o.parent=r; o.color=(.65,.49,.23,1)
 box('cloche_knob',(.09,.09,.09),(0,0,.36),(.4,.26,.10),r); return r
def pavilion():
 snow(50); mountains()
 for x in (-2.1,2.1):
  for y in (0,3): box('pavilion_pillar',(.19,.19,3.2),(x,y,1.6))
 r=empty(n+'_pavilion_roof',ROOT,(0,1.5,0)); roof(r,3.2,4.8,3.8)
 box('lantern_place',(.2,.2,.3),(1.8,.25,2.85),(.95,.56,.12))
 for i in range(7): gift((-.65+(i%3)*.48,1.0+(i//3)*.30,.16+(i//3)*.30),name='pile'+str(i))
def point_camera(cam,pos,target,f=None):
 cam.location=Vector(pos)+ROOT.location; cam.rotation_euler=(Vector(target)+ROOT.location-cam.location).to_track_quat('-Z','Y').to_euler()
 if f is not None: key(cam,'location',f); key(cam,'rotation_euler',f)
def event(label,obj,start,end,expected): EVENTS.append((label,obj.name if obj else None,start,end,expected))

for idx,(n,a,b) in enumerate(SHOTS[PART]):
 phase='sunset' if n.startswith(('9','10','11')) else 'day' if n.startswith(('6','7','8')) else 'morning'
 ROOT=empty('SET_'+n,loc=(idx*100,0,0)); ROOT['phase']=phase
 d=bpy.data.cameras.new('CAM_'+n); cam=bpy.data.objects.new('CAM_'+n,d); S.collection.objects.link(cam)
 pos,target,lens=CAMERA[n]; d.lens=lens; d.clip_end=250; d.clip_start=.03
 point_camera(cam,pos,target); S.timeline_markers.new(n,frame=a).camera=cam
 if n=='1':
  village()
  direction=(Vector(target)-Vector(pos)).normalized()
  for f in range(a,b+1): point_camera(cam,Vector(pos)+direction*3*(f-a)/(b-a),Vector(target)+direction*3*(f-a)/(b-a),f)
 elif n=='2a':
  snow(); gate(); hero,hd=person('hero'); hd.rotation_euler=(math.radians(-15),0,math.radians(20))
  # 카메라는 오른쪽으로 아크, 동시에 시선 중심을 오른쪽으로 이동해 인물이 화면을 가로지름.
  for f in range(a,b+1):
   q=(f-a)/(b-a); ang=math.radians(-13+20*q); p=(3*math.sin(ang),-3*math.cos(ang),1.55)
   point_camera(cam,p,mix((-1.25,0,1.35),(.40,0,1.35),q),f)
 elif n=='2b':
  snow(); gate(); pivot=empty(n+'_bell_pivot',ROOT,(0,0,2.65))
  cone('bell',(0,0,-.25),.17,.24,(.62,.40,.13),pivot,24)
  box('bell_hanger',(.035,.035,.18),(0,0,-.09),WOOD,pivot)
  animate(pivot,lambda f:(0,math.radians(20)*math.sin(2*math.pi*(f-a)/12),0),rotation=True)
 elif n=='3':
  snow(); house((-4,3,0)); house((3,4,0)); hero,hd=person('hero',(0,0,0),-90)
  sled=sleigh(); xend=-1.3012; xstart=xend-1.125
  def sledpos(f):
   t=min(1.5,max(0,(f-a)/24)); return (xstart+1.5*t-.5*t*t,0,0)
  animate(sled,sledpos); event('썰매 감속',sled,a,a+36,{'v0':1.5,'end_front_x':-.7512,'hero_front_x':-.1512,'distance':.6})
 elif n=='4a':
  snow(); house((-4,5,0)); house((4,6,0))
  for x in (-3.0,0,3): box('foreground_window_mullion',(.11,.12,3.4),(x,-3,1.7),WOOD)
  for z in (.4,2.8): box('foreground_window_frame',(6.2,.12,.12),(0,-3,z),WOOD)
  hero,hd=person('hero',yaw=90); c1,h1=person('child1',yaw=-90); c2,h2=person('child2',yaw=-90)
  animate(hero,lambda f:mix((-1.2,0,0),(-.4,0,0),smooth((f-a)/(b-a))))
  animate(c1,lambda f:mix((2.6,1.2,0),(.4,-.50,0),smooth((f-a)/18)))
  animate(c2,lambda f:mix((3.1,1.5,0),(.4,.50,0),smooth((f-a)/18)))
 elif n=='4b':
  snow(); hero,hd=person('hero',yaw=90); hd.rotation_euler.x=math.radians(25)
 elif n=='4c':
  snow(); g=gift(); animate(g,lambda f:mix((-.65,0,1.05),(.65,0,1.05),(f-a)/12)); event('4c 상자',g,a,a+12,{'duration':.5})
 elif n=='4d':
  snow(); c1,hd=person('child1'); c2,h2=person('child2',(.42,.48,0)); hd.rotation_euler=(math.radians(-25),0,math.radians(-25)); h2.rotation_euler=hd.rotation_euler
  d.dof.use_dof=True; d.dof.focus_distance=(Vector(pos)-Vector((0,0,.98))).length; d.dof.aperture_fstop=.6
 elif n=='5a':
  snow(); house((0,1.5,0),True); p,hd=person('upstairs',(0,-.5,3.5)); g=bag((0,-.65,4.6))
  animate(g,lambda f:mix((0,-.65,4.6),(0,-.65,5.45),smooth((f-a)/18)) if f<a+24 else mix((0,-.65,5.45),(0,-.65,5),(f-(a+24))/5))
  event('5a 쇼핑백 놓음',g,25,30,{'release':25,'end_height':5})
 elif n=='5b':
  snow(); hero,hd=person('hero',(0,.25,0)); g=bag((0,0,5))
  T=55/24
  def fall(f):
   t=min(T,max(0,(f-a)/24)); q=t/T; damp=1-smooth((f-a-49)/6); return (.25*math.sin(2*math.pi*t/1.2)*damp,-1.45*(1-smooth(q)),5-3.9*smooth(q))
  animate(g,fall)
  animate(g,lambda f:(0,math.radians(15)*math.sin(2*math.pi*min(T,(f-a)/24)/1.2)*(1-smooth((f-a-49)/6)),0),rotation=True)
  animate(hd,lambda f:(math.radians(-35)*(1-smooth((f-a)/55)),0,0),rotation=True)
  for f in range(a,b+1):
   q=smooth((f-a)/55); p=Vector(pos); point_camera(cam,p,(fall(f)[0]*.25,0,5-3.75*q),f)
  event('5b 낙하',g,a,a+55,{'start_z':5,'end_z':1.1,'amplitude_bound':.25,'period':1.2})
 elif n.startswith('6'):
  snow()
  if n=='6b':
   # 눈 평면 자체는 흰색. 원근/조명에 의한 미세 명암만 휩팬으로 이동.
   for f in range(a,b+1): point_camera(cam,pos,(3*(f-a)/(b-a)-1.5,0,1),f)
   event('6b 휩팬(상자 없음)',None,a,b,{'box_motion':False})
  else:
   p0,p1={'6a':((.85,0,1),(-.65,0,1)),'6c':((0,0,2.25),(0,0,.95)),'6d':((1.05,0,1),(0,0,1))}[n]
   end=b if n!='6d' else a+12; g=gift(); animate(g,lambda f:mix(p0,p1,smooth((f-a)/(end-a))))
   event(n+' 상자',g,a,end,{'p0':p0,'p1':p1})
 elif n in ('7a','7b','7c','7f'):
  bar(); hero,hd=person('hero',(-.9,-.5,0),180); waiter,wh=person('waiter',(0,1,0)); lid=cloche((0,.1,1.15))
  if n=='7b':
   animate(waiter,lambda f:mix((2.6,.3,0),(2.6,-.7,0),(f-a)/(b-a)))
   animate(lid,lambda f:mix((2.6,-.15,1.15),(2.6,-1.15,1.15),(f-a)/(b-a)))
   event('7b 웨이터 전진',waiter,a,b,{'distance':1})
  if n in ('7c','7f'):
   sk,sh=person('skater',yaw=90 if n=='7c' else -90); sign=1 if n=='7c' else -1; y=-1.6 if n=='7c' else -3.3
   animate(sk,lambda f:(sign*(-1.5+4*(f-a)/24),y,0))
   event(n+' 스케이터',sk,a,b,{'speed':4,'direction':sign})
 elif n=='7d':
  snow(); box('bar_surface',(3,2,.1),(0,.5,.88)); g=gift((0,0,1.09)); lid=cloche((0,0,.92))
  animate(lid,lambda f:mix((0,0,.92),(0,0,1.4),smooth((f-a)/10))); event('7d 클로시',lid,a,a+10,{'rise':.48})
 elif n=='7e':
  snow(); hero,hd=person('hero'); hd.rotation_euler.x=math.radians(25)
 elif n in ('8a','8b'):
  snow(100); mountains(); slope=box('slope',(60,60,.20),(0,1,.5),SNOW); slope.rotation_euler.y=math.radians(-6)
  hero,hd=person('hero',yaw=90 if n=='8a' else 180); sled=sleigh()
  if n=='8a':
   animate(hero,lambda f:(-2+2*(f-a)/(b-a),0,(-2+2*(f-a)/(b-a))*.105+.62))
   animate(sled,lambda f:(-3.4+2*(f-a)/(b-a),0,(-3.4+2*(f-a)/(b-a))*.105+.62))
  else:
   animate(hero,lambda f:(0,.7*(f-a)/(b-a),.64)); animate(sled,lambda f:(0,-1.4+.7*(f-a)/(b-a),.64)); sled.rotation_euler.z=math.pi/2
  # 얇은 끌줄 한 개는 썰매 소품이며 인체 일부가 아님.
  rope=box('sleigh_rope',(.85,.025,.025),(.92,0,.45),WOOD,sled)
 elif n=='9a':
  pavilion(); hero,hd=person('hero',yaw=180); sled=sleigh()
  animate(hero,lambda f:mix((-.8,-3,0),(-.8,.25,0),smooth((f-a)/(b-a))))
  animate(sled,lambda f:mix((-.8,-4.4,0),(-.8,-1.15,0),smooth((f-a)/(b-a))))
  sled.rotation_euler.z=math.pi/2; box('sleigh_rope',(.85,.025,.025),(.92,0,.45),WOOD,sled)
 elif n=='9b':
  pavilion(); hero,hd=person('hero',(-.8,-.25,0),180); g=gift()
  animate(g,lambda f:mix((-.8,.05,1.05),(-.65,1.6,1.08),smooth((f-a)/19))); event('9b 상자 놓기',g,a,a+19,{'duration':.8})
 elif n=='10':
  snow(80); hero,hd=person('hero',yaw=45)
  for x in (-.17,.17): box('ski',(.10,1.5,.05),(x,0,.03),(.16,.28,.42),hero)
  animate(hero,lambda f:mix((-2,1.8,.06),(2,-1.8,.06),(f-a)/(b-a)))
  for f in range(a,b+1): point_camera(cam,(0,0,10+2*(f-a)/(b-a)),(0,0,0),f)
 elif n=='11':
  snow(); cu=bpy.data.curves.new('nonletter_cursive_placeholder','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.025; cu.bevel_resolution=2
  sp=cu.splines.new('POLY'); N=120; sp.points.add(N-1)
  for i,p in enumerate(sp.points):
   t=i/(N-1); p.co=(-2+4*t,.65*math.sin(t*math.pi*3)*math.sin(t*math.pi),.005,1)
  o=bpy.data.objects.new('11_nonletter_curve',cu); S.collection.objects.link(o); o.parent=ROOT; o.color=(.19,.16,.14,1)
  for f in range(a,b+1): cu.bevel_factor_end=min(1,(f-a)/36); key(cu,'bevel_factor_end',f)
 only(ROOT,a,b)
 # Workbench의 방향광/배경을 컷 시간대에 맞춰 키프레임.
 direction={'morning':(-.15,.45,.12),'day':(-.4,-.3,1),'sunset':(.5,.3,.12)}[phase]
 # Workbench light_direction은 키프레임 불가. 아래 frame handler로 설정한다.
 S.display.light_direction=direction
 S.world.color={'morning':(.40,.52,.64),'day':(.48,.62,.73),'sunset':(.59,.36,.22)}[phase]; key(S.world,'color',a)

# 정수 프레임을 베이크했으므로 위치/회전은 선형, 숨김/시간대는 계단 보간.
for action in bpy.data.actions:
 for layer in action.layers:
  for strip in layer.strips:
   for bag_slot in strip.channelbags:
    for fc in bag_slot.fcurves:
     constant=fc.data_path in ('hide_render','hide_viewport','light_direction','color')
     for kp in fc.keyframe_points: kp.interpolation='CONSTANT' if constant else 'LINEAR'
TIME_CODE='''import bpy
from bpy.app.handlers import persistent
@persistent
def ssf_time(scene, depsgraph=None):
    shot = max((m for m in scene.timeline_markers if m.frame <= scene.frame_current), key=lambda m:m.frame, default=None)
    if not shot: return
    n=shot.name
    phase='sunset' if n.startswith(('9','10','11')) else 'day' if n.startswith(('6','7','8')) else 'morning'
    scene.display.light_direction={'morning':(-.15,.45,.12),'day':(-.4,-.3,1),'sunset':(.5,.3,.12)}[phase]
for h in list(bpy.app.handlers.frame_change_pre):
    if h.__name__=='ssf_time': bpy.app.handlers.frame_change_pre.remove(h)
bpy.app.handlers.frame_change_pre.append(ssf_time)
'''
exec(TIME_CODE)
txt=bpy.data.texts.new('SSF_TimeOfDay.py'); txt.write(TIME_CODE); txt.use_module=True
S.camera=bpy.data.objects['CAM_'+SHOTS[PART][0][0]]; S.frame_set(1)
S.render.image_settings.media_type='VIDEO'; S.render.image_settings.file_format='FFMPEG'
S.render.ffmpeg.format='MPEG4'; S.render.ffmpeg.codec='H264'; S.render.ffmpeg.constant_rate_factor='HIGH'; S.render.ffmpeg.ffmpeg_preset='GOOD'
S.render.ffmpeg.audio_codec='NONE'; S.render.filepath=os.path.join(HERE,'previz1_'+PART+'.mp4')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'previz1_'+PART+'.blend'))

def localpos(name,f):
 S.frame_set(f); return tuple(round(v,6) for v in bpy.data.objects[name].location)
def audit():
 rows=[]
 def row(label,expected,actual,ok=True):
  rows.append({'항목':label,'명세/기대':expected,'측정':actual,'판정':'일치' if ok else '불일치'})
 row('부분 총 프레임',{'A':228,'B':276,'C':216}[PART],S.frame_end,S.frame_start==1 and S.frame_end=={'A':228,'B':276,'C':216}[PART])
 for shot,start,end in SHOTS[PART]:
  names=[]
  for f in range(start,end+1): S.frame_set(f); names.append(S.camera.name)
  row('컷 '+shot,f'{start}~{end} / CAM_{shot}',f'{start}~{end} / '+','.join(sorted(set(names))),set(names)=={'CAM_'+shot})
 for role,h in HEIGHTS.items():
  obs=[o for o in PEOPLE if o['role']==role]
  if not obs: continue
  measured=[]
  for o in obs:
   body=next(c for c in o.children if c.name.endswith('_body')); hd=next(c for c in o.children if c.name.endswith('_head'))
   measured.append(max(v.co.z for v in body.data.vertices)-min(v.co.z for v in body.data.vertices)+max(v.co.z for v in hd.data.vertices)-min(v.co.z for v in hd.data.vertices))
  row('인물 키 '+role,h,round(measured[0],4),all(abs(v-h)<1e-4 for v in measured))
  anatomy=lambda o:[c for c in o.children_recursive if c.type=='MESH' and '_ski' not in c.name]
  row('인물 구성 '+role,'몸통1+머리1+눈2+입1 (스키 소품 제외)',[len(anatomy(o)) for o in obs],all(len(anatomy(o))==5 for o in obs))
 for label,name,start,end,expected in EVENTS:
  if not name: row(label,expected,{'시작':start,'끝':end,'상자':0}); continue
  p0,p1=localpos(name,start),localpos(name,end)
  obj=bpy.data.objects[name]; parent=obj.parent; span=next((v for v in SHOTS[PART] if v[0]==parent.name.replace('SET_','')),None)
  actual={'시작':start,'끝':end,'초':round((end-start)/24,6),'시작위치':p0,'끝위치':p1}; ok=True
  if span:
   states=[(f,Vector(localpos(name,f))) for f in range(span[1],span[2]+1)]
   changes=[f for (f,p),(g,q) in zip(states,states[1:]) if (p-q).length>1e-5]
   actual['측정이동시작']=min(changes) if changes else None
   actual['측정이동끝']=max(changes)+1 if changes else None
   ok=bool(changes) and min(changes)==start and max(changes)+1==end
  if label=='썰매 감속':
   # 시작 도함수는 첫 3샘플의 2차 전진차분. 첫 프레임부터 속도가 있음.
   x0=localpos(name,start)[0]; x1=localpos(name,start+1)[0]; x2=localpos(name,start+2)[0]
   v0=(-3*x0+4*x1-x2)*12; distance=-.1512-(p1[0]+.55)
   stop=max(abs(localpos(name,f)[0]-p1[0]) for f in range(end,157))
   actual.update(초기속도=round(v0,4),주인공몸통까지_앞끝거리=round(distance,4),주인공루트까지_앞끝거리=round(-p1[0]-.55,4),정지후최대변위=stop,정지구간='145~156')
   ok=ok and abs(v0-1.5)<.001 and abs(distance-.6)<.001 and stop<1e-5
  elif label=='5b 낙하':
   xs=[localpos(name,f)[0] for f in range(start,end+1)]; zs=[localpos(name,f)[2] for f in range(end,97)]
   actual.update(X최소=min(xs),X최대=max(xs),흔들림전폭=max(xs)-min(xs),정지구간='86~96',정지높이편차=max(zs)-min(zs))
   angles=[]
   for f in range(start,end+1): S.frame_set(f); angles.append(math.degrees(obj.rotation_euler.y))
   actual.update(기울기최소=round(min(angles),5),기울기최대=round(max(angles),5))
   ok=ok and abs(p0[2]-5)<1e-5 and abs(p1[2]-1.1)<1e-5 and max(abs(x) for x in xs)<=.250001
  elif '스케이터' in label:
   velocity=(Vector(p1)-Vector(p0)).length/((end-start)/24); actual['속도']=round(velocity,5); ok=ok and abs(velocity-4)<1e-4
  elif label=='7d 클로시':
   actual['상승량']=round(p1[2]-p0[2],5); actual['원문대비_초차이']=round((end-start)/24-.4,6)
   ok=ok and abs(p1[2]-p0[2]-.48)<1e-5
  elif label=='5a 쇼핑백 놓음':
   # 들기 동작과 놓은 뒤 낙하를 구분: Z 최대 후 처음 감소하는 프레임.
   zs=[(f,localpos(name,f)[2]) for f in range(1,31)]
   release=next(f for (f,z),(g,w) in zip(zs,zs[1:]) if w<z-1e-5)
   actual['측정놓음']=release; ok=release==25 and abs(p1[2]-5)<1e-5
  if label=='9b 상자 놓기': actual['원문대비_초차이']=round((end-start)/24-.8,6)
  row(label,expected,actual,ok)
  if label in ('7d 클로시','9b 상자 놓기'):
   rows[-1]['판정']='불일치(원문 초수와 차이; 24fps에서 가장 가까운 정수 프레임)'
 if PART=='C':
  visible=[]
  for f in range(121,169):
   S.frame_set(f)
   visible.extend(o.name for o in bpy.data.objects if o.get('prop')=='sleigh' and not o.hide_render)
  row('10번 썰매 표시','0개',sorted(set(visible)),not visible)
 row('렌더','1280x720 / 24fps / Workbench / object / shadows / H264',{'해상도':[S.render.resolution_x,S.render.resolution_y],'fps':S.render.fps,'engine':S.render.engine,'color':S.display.shading.color_type,'shadow':S.display.shading.show_shadows,'codec':S.render.ffmpeg.codec})
 camera_actual={}
 for shot,start,end in SHOTS[PART]:
  c=bpy.data.objects['CAM_'+shot]; pts=[]
  for f in (start,end):
   S.frame_set(f); pts.append({'frame':f,'position':list(c.location-bpy.data.objects['SET_'+shot].location),'rotation_deg':[round(math.degrees(x),4) for x in c.rotation_euler]})
  camera_actual[shot]={'lens':c.data.lens,'endpoint':pts,'target_reference':CAMERA[shot][1]}
 out={'부분':PART,'검사':rows,'카메라':camera_actual,'중간초':[(start+end-1)/48 for _,start,end in SHOTS[PART]]}
 with open(os.path.join(HERE,'audit_'+PART+'.json'),'w',encoding='utf-8') as fp: json.dump(out,fp,ensure_ascii=False,indent=2)
 print('NUMERIC_AUDIT '+json.dumps(out,ensure_ascii=False))
 S.frame_set(1)
audit()
if '--preview' in args:
 S.render.image_settings.media_type='IMAGE'; S.render.image_settings.file_format='PNG'
 for shot,start,end in SHOTS[PART]:
  S.frame_set((start+end)//2); S.render.filepath=os.path.join(HERE,'preview_'+PART+'_'+shot+'.png'); bpy.ops.render.render(write_still=True)
elif '--no-render' not in args:
 bpy.ops.render.render(animation=True)
 ed=S.sequence_editor_create(); st=ed.strips.new_movie('VERIFY_VIDEO',os.path.join(HERE,'previz1_'+PART+'.mp4'),1,1)
 actual={'frames':st.frame_final_end-st.frame_final_start,'fps':st.fps,'width':st.elements[0].orig_width,'height':st.elements[0].orig_height}
 with open(os.path.join(HERE,'previz1_'+PART+'.mp4'),'rb') as fp: actual['H264_avc1']=b'avc1' in fp.read()
 expected={'frames':S.frame_end,'fps':24.0,'width':1280,'height':720,'H264_avc1':True}
 fpname=os.path.join(HERE,'audit_'+PART+'.json')
 with open(fpname,encoding='utf-8') as fp: out=json.load(fp)
 out['검사'].append({'항목':'완성 MP4 디코드','명세/기대':expected,'측정':actual,'판정':'일치' if actual==expected else '불일치'})
 with open(fpname,'w',encoding='utf-8') as fp: json.dump(out,fp,ensure_ascii=False,indent=2)
 print('VIDEO_AUDIT '+json.dumps(out['검사'][-1],ensure_ascii=False))
 ed.strips.remove(st)
