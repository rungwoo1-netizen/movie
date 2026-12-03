import os as _o; _SW=_o.path.abspath(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'../../..')).replace(chr(92),'/')  # 저장소 바깥 sw 폴더(원본 영상·원본프레임 위치)
import bpy,os,sys,warnings,math,json
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from shot_data import *
OUT=_SW+'/원본프레임';VIDEO=_SW+'/샤넬.mp4'
S=bpy.context.scene;S.render.fps=60;S.render.use_sequencer=True;S.view_settings.view_transform='Standard'
S.render.image_settings.media_type='IMAGE';S.render.image_settings.file_format='PNG';S.render.resolution_percentage=100
ed=S.sequence_editor_create()
def reset():
 for v in list(ed.strips):ed.strips.remove(v)
reset();v=ed.strips.new_movie('SOURCE',VIDEO,1,1);v.transform.scale_x=1280/1900;v.transform.scale_y=720/1080
S.render.resolution_x=1280;S.render.resolution_y=720
manifest=[]
for part,shots in SHOTS.items():
 for shot in shots:
  n,a,b=shot
  for f in samples(shot):
   path=os.path.join(OUT,filename(n,f));S.frame_set(f+1);S.render.filepath=path;bpy.ops.render.render(write_still=True)
   manifest.append({'shot':n,'source_frame':f,'source_seconds':f/60,'file':filename(n,f)})
for f in [3178,3208,3238,3268,3288]:
 S.frame_set(f+1);S.render.filepath=os.path.join(OUT,filename('TREE',f));bpy.ops.render.render(write_still=True)
with open(os.path.join(HERE,'source_manifest.json'),'w',encoding='utf-8') as fp:json.dump(manifest,fp,ensure_ascii=False,indent=2)
for part,shots in SHOTS.items():
 reset();cells=[(shot[0],f) for shot in shots for f in samples(shot)]
 if part=='C':cells.extend([('C4_detail',f) for f in range(1632,1736,8)])
 cols=5;w=320;h=180;label=24;rows=math.ceil(len(cells)/cols);W=cols*w;H=rows*(h+label)
 S.render.resolution_x=W;S.render.resolution_y=H
 for i,(n,f) in enumerate(cells):
  r,c=divmod(i,cols);v=ed.strips.new_movie(str(i),VIDEO,i+1,1-f);v.transform.scale_x=w/1900;v.transform.scale_y=h/1080
  v.transform.offset_x=(c+.5)*w-W/2;v.transform.offset_y=H/2-r*(h+label)-h/2
  tx=ed.strips.new_effect('txt'+str(i),'TEXT',len(cells)+i+1,frame_start=1,length=1)
  tx.text=f'{n}  {f/60:.5f}s';tx.font_size=17;tx.location=((c+.5)/cols,(H-r*(h+label)-h-label/2)/H)
 S.frame_set(1);S.render.filepath=os.path.join(OUT,'분석_'+part+'.png');bpy.ops.render.render(write_still=True)
print('EXTRACTION_COMPLETE',flush=True)
