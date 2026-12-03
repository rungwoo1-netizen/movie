import os as _o; _SW=_o.path.abspath(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'../../..')).replace(chr(92),'/')  # 저장소 바깥 sw 폴더(원본 영상·원본프레임 위치)
import bpy,os,json,math,warnings
import numpy as np
warnings.filterwarnings('ignore')
ROOT=os.path.dirname(os.path.abspath(__file__))
OUT=_SW+'/원본프레임'
VIDEO=_SW+'/샤넬.mp4'
S=bpy.context.scene;S.render.fps=60;S.render.use_sequencer=True
S.view_settings.view_transform='Standard';S.render.image_settings.file_format='PNG';S.render.image_settings.media_type='IMAGE';S.render.image_settings.color_mode='RGB';S.render.resolution_percentage=100
ed=S.sequence_editor_create();st=ed.strips.new_movie('SOURCE_READONLY',VIDEO,1,1)
S.render.resolution_x=160;S.render.resolution_y=90
st.transform.scale_x=160/1900;st.transform.scale_y=90/1080
bounds=[0,2.68,4.60,5.12,6.12,7.57,7.88,8.05,9.88,11.20,12.92,16.80,17.65,18.68,19.57,20.28,21.08,23,25.63,27.20,28.93,30.48,32.28,33.4,35.75,36.37,37.23,37.97,38.8,39.48,40.12,41.33,44.65,45.8,52.97,54.82,57.03,57.68,61.13]
frames=set()
for t in bounds:frames.update(range(max(0,round(t*60)-12),min(3667,round(t*60)+12)+1))
frames.update(range(round(27.1*60),round(29.1*60)))
frames.update(range(round(7.5*60),round(8.2*60)))
rows=[];prev=None;pf=-2
path=os.path.join(OUT,'_경계검사.png')
for f in sorted(frames):
 S.frame_set(f+1);S.render.filepath=path;bpy.ops.render.render(write_still=True)
 im=bpy.data.images.load(path,check_existing=False);arr=np.array(im.pixels[:],dtype=np.float32).reshape(90,160,4)[:,:,:3];bpy.data.images.remove(im)
 if pf==f-1:rows.append([f,round(f/60,6),round(float(np.mean(np.abs(arr-prev)))*255,3)])
 prev=arr;pf=f
with open(os.path.join(ROOT,'boundary_diffs.json'),'w',encoding='utf-8') as fp:json.dump(rows,fp)
peaks=[]
for t in bounds:
 nearby=[r for r in rows if abs(r[1]-t)<.20]
 peaks.append({'requested':t,'largest':sorted(nearby,key=lambda r:-r[2])[:4]})
with open(os.path.join(ROOT,'boundary_peaks.json'),'w',encoding='utf-8') as fp:json.dump(peaks,fp,ensure_ascii=False,indent=2)
print('DONE_ANALYSIS',flush=True)
