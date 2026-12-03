import os as _o; _SW=_o.path.abspath(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'../../..')).replace(chr(92),'/')  # 저장소 바깥 sw 폴더(원본 영상·원본프레임 위치)
import bpy,os,numpy as np
OUT=_SW+'/원본프레임'
for name in ('C1_21.08333.png','C1_22.98333.png'):
 im=bpy.data.images.load(os.path.join(OUT,name),check_existing=False)
 p=np.array(im.pixels[:],np.float32).reshape(720,1280,4)
 for x in range(0,1280,128):p[:,x:x+2,:3]=(.8,.02,.02)
 for y in range(0,720,128):p[719-y:721-y,:,:3]=(.8,.02,.02)
 for x,y in [(928,102),(1240,685),(389,180),(288,414),(955,196),(1175,648),(363,194),(286,532)]:
  p[719-y-5:719-y+6,x-5:x+6,:3]=(.01,1,.8)
 im.pixels.foreach_set(p.ravel());im.filepath_raw=os.path.join(OUT,'좌표_'+name);im.file_format='PNG';im.save();bpy.data.images.remove(im)
