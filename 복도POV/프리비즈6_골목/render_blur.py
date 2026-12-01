"""모션블러 렌더: 한 프레임을 셔터 180도 동안 SUB장으로 나눠 그린다. blender -b previz6.blend --python render_blur.py -- 출력폴더 시작 끝"""
import bpy, sys
out, f0, f1 = sys.argv[sys.argv.index("--")+1:]; S = bpy.context.scene; SUB = 6
S.render.image_settings.media_type = "IMAGE"; S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 95
marks = sorted(((m.frame, m.camera) for m in S.timeline_markers if m.camera), key=lambda x: x[0])
for m in list(S.timeline_markers): m.camera = None
S.render.resolution_x, S.render.resolution_y = 1280, 720
for f in range(int(f0), int(f1)+1):
    S.camera = [c for a, c in marks if a <= f][-1]
    for i in range(SUB):
        S.frame_set(f, subframe=min(.499, .5*i/SUB)); S.render.filepath = f"{out}/{f:04d}_{i}.jpg"; bpy.ops.render.render(write_still=True)
