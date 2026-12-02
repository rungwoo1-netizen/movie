"""모션블러 렌더(윈도우·맥 공용, 블렌더만 사용): 프레임마다 셔터 180도 동안 SUB장을 그려 평균한 뒤 mp4로 묶는다.
blender -b previz8.blend --python render_blur_win.py -- 작업폴더 출력.mp4
프리비즈6·7의 render_blur.py + average_frames.swift(맥 전용)와 같은 방식(1280x720, 프레임당 6장)."""
import bpy, sys, os, numpy as np
tmp, out = sys.argv[sys.argv.index("--")+1:]; os.makedirs(tmp, exist_ok=True)
S = bpy.context.scene; SUB = 6; WD, HT = 1280, 720
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = WD, HT, 100
S.render.image_settings.media_type = "IMAGE"; S.render.image_settings.file_format = "PNG"
marks = sorted(((m.frame, m.camera) for m in S.timeline_markers if m.camera), key=lambda x: x[0])
for m in list(S.timeline_markers): m.camera = None
f0, f1 = S.frame_start, S.frame_end
for f in range(f0, f1+1):
    if os.path.exists(os.path.join(tmp, f"{f:04d}.png")): continue   # 이미 그린 프레임은 건너뜀
    S.camera = [c for a, c in marks if a <= f][-1]; acc = np.zeros(WD*HT*4, np.float32)
    for i in range(SUB):
        S.frame_set(f, subframe=min(.499, .5*i/SUB)); p = os.path.join(tmp, "sub.png"); S.render.filepath = p
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); a = np.empty(WD*HT*4, np.float32); im.pixels.foreach_get(a); acc += a; bpy.data.images.remove(im)
    img = bpy.data.images.new("avg", WD, HT); img.pixels.foreach_set(acc/SUB)
    img.filepath_raw = os.path.join(tmp, f"{f:04d}.png"); img.file_format = "PNG"; img.save(); bpy.data.images.remove(img)
# 묶기: 새 장면의 시퀀서에 이미지들을 올려 H.264로
V = bpy.data.scenes.new("encode"); V.render.fps = 24; V.frame_start, V.frame_end = 1, f1-f0+1
V.render.resolution_x, V.render.resolution_y, V.render.resolution_percentage = WD, HT, 100
V.view_settings.view_transform = "Standard"
ed = V.sequence_editor_create(); files = [f"{f:04d}.png" for f in range(f0, f1+1)]
st = ed.strips.new_image("frames", os.path.join(tmp, files[0]), 1, 1)
for fn in files[1:]: st.elements.append(fn)
V.render.image_settings.media_type = "VIDEO"; V.render.image_settings.file_format = "FFMPEG"
V.render.ffmpeg.format, V.render.ffmpeg.codec, V.render.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
V.render.filepath = out
bpy.ops.render.render(animation=True, scene=V.name)
