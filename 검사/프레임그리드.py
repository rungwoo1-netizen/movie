"""영상에서 프레임 몇 장을 작은 칸으로 뽑아 이미지 한 장(그리드)으로 모은다. 블렌더만 쓴다(윈도우·맥 공용).
목적: Claude가 영상을 볼 때 토큰을 적게 쓰기. "그 장면에 무엇이 나오는지" 확인용이다.
속도감·컷 튐은 이 그리드로 판단하지 않는다(정지 화면으로는 알 수 없다).

쓰는 법 (블렌더 경로: 윈도우 "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe", 맥 blender):
  blender -b --factory-startup -P 검사/프레임그리드.py -- <영상.mp4> <출력.png> [옵션]
옵션:
  --every 1        몇 초마다 한 칸 (기본 1초)
  --start 0        시작 초 (기본 0)
  --end 10         끝 초 (기본 영상 끝)
  --times 3.5,4.25 특정 시각만 (쓰면 every/start/end 무시)
  --cell 256       칸 가로 픽셀 (기본 256. 이미지 토큰은 전체 픽셀 수에 비례하니 키우지 않는다)
  --cols 5         한 줄 칸 수 (기본 5)
칸마다 왼쪽 위에 시각(초)과 프레임 번호를 적는다.
영상 크기에 맞춰 칸 크기로 줄이므로, 예전처럼 화면 가운데가 확대돼 잘리는 일이 없다.
"""
import bpy, sys, os, math, warnings
warnings.simplefilter("ignore", DeprecationWarning)

a = sys.argv[sys.argv.index("--") + 1:]
video, out = os.path.abspath(a[0]), os.path.abspath(a[1])
opt = {a[i][2:]: a[i + 1] for i in range(2, len(a) - 1, 2)}
every = float(opt.get("every", 1)); cellw = int(opt.get("cell", 256)); cols = int(opt.get("cols", 5))

S = bpy.context.scene
ed = S.sequence_editor_create()
probe = ed.strips.new_movie("probe", video, 1, 1)
el = probe.elements[0]; vw, vh = el.orig_width, el.orig_height
vfps = probe.fps if getattr(probe, "fps", 0) else S.render.fps
nframes = probe.frame_final_end - probe.frame_final_start
ed.strips.remove(probe)

if "times" in opt:
    times = [float(t) for t in opt["times"].split(",") if t.strip()]
else:
    t0 = float(opt.get("start", 0)); t1 = float(opt.get("end", (nframes - 1) / vfps))
    times = [t0 + i * every for i in range(int(math.floor((t1 - t0) / every + 1e-6)) + 1)]
frames = [min(nframes - 1, max(0, round(t * vfps))) for t in times]   # 0부터 센 프레임

cellh = round(cellw * vh / vw); gap = 4
rows = math.ceil(len(frames) / cols); ncols = min(cols, len(frames))
W = ncols * cellw + (ncols - 1) * gap; H = rows * cellh + (rows - 1) * gap
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
S.render.use_sequencer = True; S.view_settings.view_transform = "Standard"
S.render.image_settings.media_type = "IMAGE"; S.render.image_settings.file_format = "PNG"
S.frame_start = S.frame_end = 1; S.frame_set(1)


for i, (t, f) in enumerate(zip(times, frames)):
    r, c = divmod(i, cols)
    cx = c * (cellw + gap) + cellw / 2; cy = H - (r * (cellh + gap) + cellh / 2)   # 칸 가운데(아래가 0)
    st = ed.strips.new_movie(f"v{i}", video, 1 + i, 1 - f)     # 장면 1프레임에 영상 f번째 프레임이 오도록
    if hasattr(st, "fit_method"): st.fit_method = "ORIGINAL"
    st.blend_type = "ALPHA_OVER"
    st.transform.scale_x = st.transform.scale_y = cellw / vw
    st.transform.offset_x = cx - W / 2; st.transform.offset_y = cy - H / 2
    tx = ed.strips.new_effect(f"t{i}", "TEXT", 64 + i, frame_start=1, length=1)   # 글자는 모든 영상 위 채널에
    tx.text = f"{t:.2f}s  #{f + 1}"; tx.font_size = 18; tx.blend_type = "ALPHA_OVER"
    tx.location = ((c * (cellw + gap) + 4) / W, (cy + cellh / 2 - 4) / H)
    for k, v in (("anchor_x", "LEFT"), ("anchor_y", "TOP"), ("align_x", "LEFT"), ("align_y", "TOP")):
        if hasattr(tx, k):
            try: setattr(tx, k, v)
            except Exception: pass
    tx.use_box = True; tx.box_color = (0, 0, 0, 0.7); tx.color = (1, 1, 1, 1)

os.makedirs(os.path.dirname(out), exist_ok=True)
S.render.filepath = out
bpy.ops.render.render(write_still=True)
print(f"그리드: {out}  ({W}x{H}, {len(frames)}칸, 영상 {vw}x{vh} {vfps:g}fps {nframes}프레임)")
