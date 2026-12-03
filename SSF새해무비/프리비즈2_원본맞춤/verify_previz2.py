import os as _o; _SW=_o.path.abspath(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'../../..')).replace(chr(92),'/')  # 저장소 바깥 sw 폴더(원본 영상·원본프레임 위치)
"""Reopen saved blend, inspect evaluated geometry, raster points and finished MP4.
Run: blender -b previz2_A.blend --python verify_previz2.py -- A
"""
import bpy,sys,os,json,math,re,warnings
warnings.filterwarnings('ignore')
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from shot_data import filename
from calibration import PEOPLE,PROPS
P=sys.argv[sys.argv.index('--')+1];S=bpy.context.scene
if bpy.data.texts.get('Previz2_Light.py'):exec(bpy.data.texts['Previz2_Light.py'].as_string(),{})
with open(os.path.join(HERE,'audit_'+P+'.json'),encoding='utf-8') as fp:D=json.load(fp)
OUT=os.path.abspath(os.path.join(HERE,'../../../원본프레임'))
R={'part':P,'points':[],'checks':[],'cameras':[],'motion':[],'comparison':[]}
def ck(item,expected,actual,ok=None):
 R['checks'].append({'item':item,'expected':expected,'actual':actual,'pass':expected==actual if ok is None else bool(ok)})
def proj(v):
 bpy.context.view_layer.update();p=world_to_camera_view(S,S.camera,Vector(v));return np.array([p.x*1280,(1-p.y)*720])
def bb(o):return np.array([proj(o.matrix_world@Vector(c)) for c in o.bound_box])
def person_covers(point,root):
 for person in root.children:
  if not person.get('role'):continue
  for ob in person.children:
   if ob.type!='MESH':continue
   q=bb(ob);mn=q.min(axis=0);mx=q.max(axis=0)
   if (np.array(point)>=mn).all() and (np.array(point)<=mx).all():return True
 return False
def propbb(o):
 pts=np.concatenate([bb(c) for c in o.children_recursive if c.type=='MESH']);mn=pts.min(axis=0);mx=pts.max(axis=0);return np.r_[(mn+mx)/2,mx-mn]
def maskcolor(arr,role):
 r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
 if role=='hero':return (r>g*2)&(r>b*1.8)&(r>.02)
 if role=='child':return (r>b*2)&(g>b*2)&(g>r*.4)&(g<r*1.1)&(r>.03)
 if role=='upstairs':return (b>r*2)&(b>g*1.5)&(b>.02)
 if role=='waiter':return (b>g*2)&(r>g*2)&(r>.02)
 if role=='skater':return (g>r*2)&(b>r*2)&(g>.02)
 return (r>g*1.3)&(g>b*1.3)
def visible(p):return 0<=p[0]<1280 and 0<=p[1]<720
GRAY={}
def gray_source(n,sf):
 k=(n,sf)
 if k not in GRAY:
  im=bpy.data.images.load(os.path.join(OUT,filename(n,sf)),check_existing=False)
  arr=np.array(im.pixels[:],dtype=np.float32).reshape(720,1280,4)[::-1,::4,:3][::4]
  GRAY[k]=arr@np.array([.2126,.7152,.0722],np.float32);bpy.data.images.remove(im)
 return GRAY[k]
def ncc_track(template,gray,previous):
 x,y=np.rint(np.array(previous)/4).astype(int);rad=24
 x0=max(2,x-rad);x1=min(317,x+rad);y0=max(2,y-rad);y1=min(177,y+rad)
 if x1<=x0 or y1<=y0:return np.array(previous),0
 patch=gray[y0-2:y1+3,x0-2:x1+3]
 wins=np.lib.stride_tricks.sliding_window_view(patch,(5,5));norm=wins-wins.mean(axis=(-1,-2),keepdims=True)
 t=template-template.mean();tn=float(np.sqrt((t*t).sum()))
 if tn<.008:return np.array(previous),0
 score=(norm*t).sum(axis=(-1,-2))/(np.sqrt((norm*norm).sum(axis=(-1,-2)))*tn+1e-8)
 yy,xx=np.mgrid[y0:y0+score.shape[0],x0:x0+score.shape[1]]
 biased=score-.0003*((xx-x)**2+(yy-y)**2);j,i=np.unravel_index(np.argmax(biased),score.shape)
 other=score.copy();other[max(0,j-3):j+4,max(0,i-3):i+4]=-1
 confidence=float(score[j,i])
 if float(score[j,i]-other.max())<.06:confidence=0
 return np.array([(i+x0)*4,(j+y0)*4],float),confidence
def addpt(n,sf,f,label,ref,model,raster=None,status=None):
 ref=np.array(ref,float);model=np.array(model,float)
 obs=np.array(raster,float) if raster is not None else model
 distance=float(np.linalg.norm(obs-ref))
 if status is None:status='어긋남' if distance>30 else '30px 이내'
 if not visible(ref):status='화면 밖: 추정값, 판정 제외'
 if n=='E2':status='새 장면: 원본 대응점 없음'
 R['points'].append({'shot':n,'source':round(sf/60,6),'frame':f,'point':label,'source_xy':ref.round(2).tolist(),'model_xy':model.round(2).tolist(),'raster_xy':None if raster is None else obs.round(2).tolist(),'error_px':round(distance,2),'status':status})
def motion(o,a,b):
 pp=[]
 for f in range(a,b+1):
  S.frame_set(f);pp.append((f,np.array(o.location[:]),np.array(o.scale[:])))
 changed=[p[0] for p,q in zip(pp,pp[1:]) if np.linalg.norm(p[1]-q[1])+np.linalg.norm(p[2]-q[2])>1e-5]
 return [min(changed),max(changed)+1] if changed else []
S.render.image_settings.media_type='IMAGE';S.render.image_settings.file_format='PNG';S.render.use_sequencer=False
for shot in D['shots']:
 n=shot['shot'];a,b=shot['frames'];root=bpy.data.objects['SET_'+n];camera=bpy.data.objects['CAM_'+n]
 S.frame_set(a);S.camera=camera;bpy.context.view_layer.update();trackers=[]
 firstgray=gray_source(n,shot['samples'][0][0])
 if n!='E2':
  for old in D['landmarks']:
   if old['shot']!=n or old['frame']!=a or not ('건물' in old['label'] or '산능선' in old['label']):continue
   ref=np.array(old['source_xy']);x,y=np.rint(ref/4).astype(int)
   if not (8<x<312 and 8<y<172):continue
   if person_covers(ref,root):continue
   if '건물' in old['label']:
    ix,jx=map(int,re.findall(r'\d+',old['label']));ob=bpy.data.objects[n+'_building_'+str(ix-1)]
   else:jx=int(re.findall(r'\d+',old['label'])[0]);ob=bpy.data.objects[n+'_mountain_silhouette']
   trackers.append({'label':old['label']+'_원본추적','object':ob,'local':Vector(ob.data.vertices[jx].co),'previous':ref,'template':firstgray[y-2:y+3,x-2:x+3].copy()})
   if len(trackers)==2:break
  if n=='C1':
   references=[[(928,102),(938,118),(949,134),(960,152),(967,165)],[(318,409),(300,406),(279,403),(259,400),(245,398)],[(389,180),(382,184),(375,188),(368,192),(363,194)]]
   for i,refs in enumerate(references):
    ob=bpy.data.objects[n+'_junction_'+str(i)];trackers.append({'label':'발코니_접점'+str(i+1)+'_수동대조','object':ob,'local':Vector((0,0,0)),'previous':np.array(refs[0],float),'manual':refs})
  if n=='B3':
   for ix,ey in [(1,583),(3,570)]:
    ob=bpy.data.objects[n+'_building_'+str(ix)];local=ob.data.vertices[0].co.lerp(ob.data.vertices[3].co,120/ey);ref=proj(ob.matrix_world@local)
    if person_covers(ref,root):continue
    x,y=np.rint(ref/4).astype(int);trackers.append({'label':'건물수직모서리'+str(ix),'object':ob,'local':local,'previous':ref,'template':firstgray[y-2:y+3,x-2:x+3].copy()})
 for role in PEOPLE.get(n,{}):
  ob=next(o for o in root.children if o.get('role')==role);body=next(o for o in ob.children if o.name.endswith('_body'));head=next(o for o in ob.children if o.name.endswith('_head'))
  actualh=(max(v.co.z for v in body.data.vertices)-min(v.co.z for v in body.data.vertices))+(max(v.co.z for v in head.data.vertices)-min(v.co.z for v in head.data.vertices))
  expected_height={'hero':1.68,'child':1.10,'upstairs':1.70,'waiter':1.82,'skater':1.72,'extra':1.75}[role]
  ck(n+' '+role+' 키(m)',expected_height,round(actualh,5),abs(actualh-expected_height)<1e-5)
  ck(n+' '+role+' 몸통·머리 색',list(body.color),list(head.color),all(abs(x-y)<1e-6 for x,y in zip(body.color,head.color)))
  cr,cg,cb=body.color[:3]
  correct={'hero':cr>cg*3 and cr>cb*3,'child':cr>cg and cg>cb*3,'upstairs':cb>cr*3 and cb>cg*3,'waiter':cr>cg*3 and cb>cg*3,'skater':cg>cr*3 and cb>cr*3}.get(role,True)
  ck(n+' '+role+' 지정 색 계열',role,list(body.color),correct)
  ck(n+' '+role+' 구성','몸통1+머리1+점눈2+직선입1',len([c for c in ob.children_recursive if c.type=='MESH' and '_ski' not in c.name]),len([c for c in ob.children_recursive if c.type=='MESH' and '_ski' not in c.name])==5)
 for sf,f in shot['samples']:
  S.frame_set(f);S.camera=camera;bpy.context.view_layer.update()
  ck(n+f' f{f} 반투명 원본 배경 한 장',1,sum(1 for bg in camera.data.background_images if abs(bg.alpha-.5)<.001))
  gray=gray_source(n,sf)
  for tr in trackers:
   projected=proj(tr['object'].matrix_world@tr['local'])
   if person_covers(projected,root):
    addpt(n,sf,f,tr['label'],tr['previous'],projected,None,'가림: 인물 뒤 모서리, 판정 제외');continue
   if 'manual' in tr:reference=np.array(tr['manual'][shot['samples'].index([sf,f])],float);correlation=1
   elif f==a:reference=tr['previous'];correlation=1
   else:reference,correlation=ncc_track(tr['template'],gray,tr['previous'])
   tr['previous']=reference;measured=proj(tr['object'].matrix_world@tr['local'])
   status=None
   if correlation<.5:status='추적 근거 약함'+(' / 어긋남' if np.linalg.norm(reference-measured)>30 else '')
   addpt(n,sf,f,tr['label'],reference,measured,None,status)
  img=bpy.data.images.load(os.path.join(HERE,'검증렌더',f'{n}_{f:04d}.png'),check_existing=False)
  arr=np.array(img.pixels[:],dtype=np.float32).reshape(720,1280,4)[::-1,:,:3];bpy.data.images.remove(img)
  for role,rows in PEOPLE.get(n,{}).items():
   i=shot['samples'].index([sf,f]);ref=rows[min(i,len(rows)-1)]
   ob=next(o for o in root.children if o.get('role')==role);body=next(o for o in ob.children if o.name.endswith('_body'));head=next(o for o in ob.children if o.name.endswith('_head'))
   h=ob['height_m'];topcoords=bb(head)
   top=np.array([(topcoords[:,0].min()+topcoords[:,0].max())/2,topcoords[:,1].min()]);center=proj(body.matrix_world.translation)
   hc=bb(head);x0,y0=np.maximum(np.floor(hc.min(axis=0)).astype(int)-4,[0,0]);x1,y1=np.minimum(np.ceil(hc.max(axis=0)).astype(int)+5,[1280,720])
   raster=None;mask=maskcolor(arr,role)
   if x1>x0 and y1>y0 and visible(top):
    ys,xs=np.where(mask[y0:y1,x0:x1])
    if len(xs):raster=[(int(xs.min())+int(xs.max()))/2+x0,int(ys.min())+y0]
   status='가림/투영값만 확인' if visible(top) and raster is None else None
   if hc[:,0].min()<0 or hc[:,0].max()>1280:status='머리 일부가 프레임 밖: 전체 외곽은 추정'
   addpt(n,sf,f,role+'_머리위',ref[:2],top,raster,status)
   status=None
   if visible(center):
    x,y=np.rint(center).astype(int);x=min(1279,x);y=min(719,y)
    if not mask[max(0,y-3):min(720,y+4),max(0,x-3):min(1280,x+4)].any():status='가림: 소품/다른 블록 뒤, 투영값'
   addpt(n,sf,f,role+'_몸통중심',ref[2:],center,None,status)
  for kind,rows in PROPS.get(n,{}).items():
   if n=='D6' and kind=='gift' and f<a+6:continue
   ob=next(o for o in root.children if o.get('prop')==kind);i=shot['samples'].index([sf,f]);rect=rows[min(i,len(rows)-1)];actual=propbb(ob)
   addpt(n,sf,f,kind+'_외곽중심',rect[:2],actual[:2],None,'가림: 뚜껑 아래' if n=='D6' and kind=='gift' and f<a+6 else None)
   for ax,k in [('폭',2),('높이',3)]:
    dif=abs(float(actual[k])-rect[k]);status='어긋남' if dif>30 else '30px 이내'
    if n=='D6' and kind=='gift' and f<a+6:status='가림: 뚜껑 아래, 판정 제외'
    if n=='E2':status='새 장면: 원본 대응점 없음'
    R['points'].append({'shot':n,'source':round(sf/60,6),'frame':f,'point':kind+'_'+ax,'source_xy':[rect[k]],'model_xy':[round(float(actual[k]),2)],'raster_xy':None,'error_px':round(dif,2),'status':status})
  # Previously annotated actual mesh corners, evaluated from the saved file.
  for old in D['landmarks']:
   if old['shot']==n and old['frame']==f and ('건물' in old['label'] or '산능선' in old['label']):
    if '건물' in old['label']:
     ix,jx=map(int,re.findall(r'\d+',old['label']));o=bpy.data.objects[n+'_building_'+str(ix-1)]
    else:
     jx=int(re.findall(r'\d+',old['label'])[0]);o=bpy.data.objects[n+'_mountain_silhouette']
    measured=proj(o.matrix_world@o.data.vertices[jx].co)
    addpt(n,sf,f,old['label'],old['source_xy'],measured,None,'가림: 인물 뒤 모서리, 판정 제외' if person_covers(measured,root) else None)
  R['cameras'].append({'shot':n,'frame':f,'source':sf/60,'location':[round(v,5) for v in camera.location],'rotation_deg':[round(math.degrees(v),4) for v in camera.rotation_euler],'lens':round(camera.data.lens,4)})
 # Exact middle output frame for each final comparison grid row.
 middle=(a+b)//2;S.frame_set(middle);S.camera=camera;S.render.filepath=os.path.join(HERE,'검증렌더',f'{n}_{middle:04d}.png');bpy.ops.render.render(write_still=True)
 compare=[]
 for f in sorted(set([a,middle,b])):
  sf=round(float(np.interp(f,[p[1] for p in shot['samples']],[p[0] for p in shot['samples']])))
  compare.append([sf,f])
 R['comparison'].append({'shot':n,'pairs':compare})
 for ob in root.children:
  if ob.get('prop') in ('sleigh','bag','gift','cloche') or ob.get('role')=='skater':
   R['motion'].append({'shot':n,'object':ob.name,'kind':ob.get('prop',ob.get('role')),'changed_frames':motion(ob,a,b),'source_cut':shot['source_seconds']})
 for f in [a,(a+b)//2,b]:
  S.frame_set(f);visiblechildren=[o for o in bpy.data.objects if o.get('role')=='child' and not o.hide_render];ck(n+f' f{f} 아이 수',1 if n in ('B5','B8') else 0,len(visiblechildren))
  if 'light_dir' in root:ck(n+f' f{f} 컷별 그림자 방향',list(root['light_dir']),[float(x) for x in S.display.light_direction],max(abs(x-y) for x,y in zip(root['light_dir'],S.display.light_direction))<1e-5)
  for ob in root.children:
   if ob.get('role'):ck(n+f' f{f} '+ob['role']+' 인물 스케일',[1,1,1],[round(v,6) for v in ob.scale])
  if n=='E3':
   ck('E3 썰매',0,len([o for o in bpy.data.objects if o.get('prop')=='sleigh' and not o.hide_render]))
   ck('E3 스키',2,len([o for o in root.children_recursive if o.type=='MESH' and '_ski' in o.name]))
ck('카메라 배경 모두 상대경로/외부 파일',True,all(im.filepath.replace('\\','/').startswith('//../../../원본프레임/') and im.packed_file is None for im in bpy.data.images if im.source=='FILE'))
ck('Workbench', 'BLENDER_WORKBENCH',S.render.engine);ck('오브젝트 색','OBJECT',S.display.shading.color_type);ck('그림자 켬',True,S.display.shading.show_shadows)
mp4=os.path.join(HERE,'previz2_'+P+'.mp4');S.render.use_sequencer=False
ed=S.sequence_editor_create();video=ed.strips.new_movie('VERIFY_MP4',mp4,1,1)
actual={'frames':video.frame_final_end-video.frame_final_start,'fps':video.fps,'size':[video.elements[0].orig_width,video.elements[0].orig_height]}
expected={'frames':S.frame_end,'fps':24.0,'size':[1280,720]};ck('최종 MP4 디코드',expected,actual)
with open(mp4,'rb') as fp:ck('H.264 avc1',True,b'avc1' in fp.read())
ed.strips.remove(video)
with open(os.path.join(HERE,'verified_'+P+'.json'),'w',encoding='utf-8') as fp:json.dump(R,fp,ensure_ascii=False,indent=2)
# Source | previz, same source time; original imagery only in OUT.
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.use_sequencer=True;S.render.fps=60;S.view_settings.view_transform='Standard'
S.render.image_settings.media_type='IMAGE';S.render.image_settings.file_format='PNG';S.render.resolution_percentage=100
ed=S.sequence_editor_create();W=1536;H=168*len(R['comparison']);S.render.resolution_x=W;S.render.resolution_y=H
for r,row in enumerate(R['comparison']):
 n=row['shot']
 for j,(sf,f) in enumerate(row['pairs']):
  for k in (0,1):
   c=j*2+k;i=r*6+c+1
   if k==0:
    v=ed.strips.new_movie(str(i),_SW+'/샤넬.mp4',i,1-sf);v.transform.scale_x=256/1900;v.transform.scale_y=144/1080
   else:
    v=ed.strips.new_image(str(i),os.path.join(HERE,'검증렌더',f'{n}_{f:04d}.png'),i,1);v.frame_final_duration=1;v.transform.scale_x=.2;v.transform.scale_y=.2
   v.transform.offset_x=(c+.5)*256-W/2;v.transform.offset_y=H/2-r*168-72
   tx=ed.strips.new_effect('label'+str(i),'TEXT',300+i,frame_start=1,length=1);tx.font_size=15
   label=('원본 트리(참고)' if n in ('E1','E2') else '원본') if k==0 else ('프리비즈(새컷)' if n in ('E1','E2') else f'프리비즈 f{f}')
   tx.text=f'{n} {sf/60:.3f}s '+label;tx.location=((c+.5)/6,(H-r*168-156)/H)
S.frame_set(1);S.render.filepath=os.path.join(OUT,'비교_'+P+'.png');bpy.ops.render.render(write_still=True)
print('VERIFIED',P,flush=True)
