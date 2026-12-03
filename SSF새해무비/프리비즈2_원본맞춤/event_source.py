import os as _o; _SW=_o.path.abspath(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'../../..')).replace(chr(92),'/')  # 저장소 바깥 sw 폴더(원본 영상·원본프레임 위치)
import bpy,os,sys,json
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
OUT=os.path.abspath(os.path.join(HERE,'../../../원본프레임'))
S=bpy.context.scene;S.render.fps=60;S.render.use_sequencer=True;S.view_settings.view_transform='Standard'
S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.media_type='IMAGE'
ed=S.sequence_editor_create();v=ed.strips.new_movie('SOURCE',_SW+'/샤넬.mp4',1,1)
v.transform.scale_x=1280/1900;v.transform.scale_y=720/1080
rows=[]
for f in range(307,367):
 path=os.path.join(OUT,f'A4_event_{f/60:.5f}.png');S.frame_set(f+1);S.render.filepath=path;bpy.ops.render.render(write_still=True)
 im=bpy.data.images.load(path,check_existing=False);arr=np.array(im.pixels[:],dtype=float).reshape(720,1280,4)[::-1,:,:3];bpy.data.images.remove(im)
 roi=arr[455:660,:1000];r,g,b=roi[:,:,0],roi[:,:,1],roi[:,:,2]
 mask=(r>g*1.12)&(g>b*1.25)&(r>.03)&(g>.018)
 ys,xs=np.where(mask)
 rows.append({'frame':f,'time':f/60,'gold_x_percentile':np.percentile(xs,[1,10,50,90,99]).round(2).tolist() if len(xs) else [],'pixels':len(xs)})
with open(os.path.join(HERE,'sled_source_motion.json'),'w',encoding='utf-8') as fp:json.dump(rows,fp,indent=2)
