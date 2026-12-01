"""복도POV 10초 8컷 상자 프리비즈 (안내자 얼굴·손 분리, 좁은 외길). 다시 실행하면 previz3.blend를 덮어쓴다.
blender -b --factory-startup --python make_previz3.py"""
import bpy, math, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings()
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
S = bpy.context.scene; S.name = "BoxPreviz"
S.render.fps = 24; S.frame_start, S.frame_end = 1, 240
S.render.resolution_x, S.render.resolution_y = 1920, 1080
EYE, W, V = 1.50, .65, 1.5          # 눈높이, 통로 반폭(폭 1.3m), 걸음 m/s
SHOTS = [("S1_PULLED",1,29,40),("S2_FACE",30,60,65),("S3_HAND",61,84,50),("S4_MAN",85,120,85),
         ("S5_PROFILE",121,144,65),("S6_LEFT_PAIR",145,180,85),("S7_RIGHT_PAIR",181,209,85),("S8_FACE_TO_HAND",210,240,50)]
RNG = {n: (a, b) for n, a, b, _ in SHOTS}
ORG = {n: (i*30.0, 0.0) for i, (n, *_ ) in enumerate(SHOTS)}   # 컷마다 세트를 따로 둔다
def sm(a, b, x):
    t = max(0, min(1, (x-a)/(b-a))); return t*t*(3-2*t)
def coll(n):
    c = bpy.data.collections.new(n); S.collection.children.link(c); return c
SET, PPL, LEAD, CAM = coll("01_SET"), coll("02_PEOPLE"), coll("03_LEADER_HANDS"), coll("04_CAMERAS")
def box(name, size, loc, col, c, parent=None):
    x, y, z = (s/2 for s in size)
    v = [(a*x,b*y,d*z) for a in (-1,1) for b in (-1,1) for d in (-1,1)]
    m = bpy.data.meshes.new(name); m.from_pydata(v, [], [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    o = bpy.data.objects.new(name, m); c.objects.link(o); o.location, o.color, o.parent = loc, (*col, 1), parent; return o
def k(o, p, f): o.keyframe_insert(p, frame=f)
def only(o, a, b):
    for ob in [o, *o.children_recursive]:
        for f, h in ([(0, True)] if a > 1 else []) + [(a, False), (b+1, True)]:
            ob.hide_render = ob.hide_viewport = h; k(ob, "hide_render", f); k(ob, "hide_viewport", f)
WALL, FLOOR, TRIM, DARK = (.40,.34,.27), (.16,.11,.08), (.28,.23,.18), (.02,.018,.015)
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def person(name, x, y, h, col, yaw, head=(.62,.5,.42), face=True, c=PPL, w=.44):
    r = bpy.data.objects.new(name, None); c.objects.link(r); r.location = (x, y, 0); r.rotation_euler.z = yaw
    r.empty_display_size = .1
    box(name+"_body", (w, .26, h-.30), (0,0,(h-.30)/2), col, c, r)
    box(name+"_neck", (.1,.1,.12), (0,0,h-.27), head, c, r)
    hd = box(name+"_head", (.17,.2,.24), (0,-.01,h-.13), head, c, r)
    if face: box(name+"_face", (.13,.02,.07), (0,-.105,.03), (.01,.01,.01), c, hd)
    return r

# ---------- 통로: 옆길 없는 외길, 벽은 끊김이 없다 ----------
def corridor(n, y0=-2, end=9.0, right_to=None):
    ox, oy = ORG[n]; e = bpy.data.objects.new("SET_"+n, None); SET.objects.link(e); e.location = (ox, oy, 0)
    L, M, re = end-y0, (end+y0)/2, right_to or end
    box("floor", (8,L,.1), (0,M,-.05), FLOOR, SET, e); box("ceiling", (8,L,.1), (0,M,2.35), TRIM, SET, e)
    box("wallL", (.2,L,2.4), (-W-.1,M,1.2), WALL, SET, e); box("wallR", (.2,re-y0,2.4), (W+.1,(re+y0)/2,1.2), WALL, SET, e)
    if right_to is None: box("dark_end", (2*W,.1,2.4), (0,end,1.2), DARK, SET, e)      # 끝은 어둠
    y, i = y0+1.0, 0
    while y < end-.5:
        box("beam", (2*W,.18,.22), (0,y+.8,2.24), TRIM, SET, e)
        sd = 1 if i % 2 else -1
        if sd < 0 or y < re-.4: box("sconce", (.1,.1,.2), (sd*(W-.06),y,1.78), (1,.8,.4), SET, e)
        i += 1; y += 1.7
    return e
for n in RNG:
    if n == "S1_PULLED":
        e = corridor(n, y0=1.2)
        box("lobby_wall", (.2,5,2.8), (-2.0,-.6,1.4), WALL, SET, e); box("lobby_floor", (8,6,.1), (0,-1.7,-.06), FLOOR, SET, e)
        box("entry_L", (1.4,.2,2.8), (-W-.7,1.2,1.4), WALL, SET, e); box("entry_R", (1.4,.2,2.8), (W+.7,1.2,1.4), WALL, SET, e)
    elif n == "S8_FACE_TO_HAND":                                   # 외길 자체가 오른쪽으로 꺾인다
        e = corridor(n, end=4.5, right_to=3.2)
        box("front", (6,.1,2.4), (2.2,4.5,1.2), DARK, SET, e); box("inner", (3,.1,2.4), (W+1.6,3.2,1.2), WALL, SET, e)
        box("bend_dark", (.1,1.4,2.4), (1.9,3.85,1.2), DARK, SET, e)
    else: e = corridor(n)
    only(e, *RNG[n])

# ---------- 카메라 경로 ----------
def cam_state(n, f):
    a, b = RNG[n]; t = (f-a)/24; T = (b-a+1)/24; u = t/T; ox, oy = ORG[n]
    st = (f/24)*V/.68*math.pi; bob = .016*abs(math.sin(st)); sw = .018*math.sin(st)
    dy, dp, ro = .4*math.sin(st+.6), .4*math.sin(2*st+.3), .7*math.sin(st)
    y, x = V*t, 0
    if n == "S1_PULLED":
        y = -.1 + 1.9*sm(.1, 1.5, t); yaw = -74 + 78*sm(.06,.72,t) + 4*math.exp(-((t-.85)/.16)**2); p = -4 - 5*math.exp(-((t-.4)/.25)**2)
        ro += 6*math.exp(-((t-.36)/.2)**2); bob -= .05*math.exp(-((t-.4)/.2)**2)
    elif n == "S2_FACE": x = -.12; yaw, p = 13-2*u, 5.5+1.0*u
    elif n == "S3_HAND": x = -.05; yaw, p = 9-2*u, -27+3*u
    elif n == "S4_MAN": x = -.20; yaw, p = 5+11*sm(.1,1.4,t), 2+3.2*u
    elif n == "S5_PROFILE": x = -.16; yaw, p = 13+2*u, 6.5
    elif n == "S6_LEFT_PAIR": x = .20; yaw, p = -4-13*sm(.1,1.4,t), .6+1.0*u
    elif n == "S7_RIGHT_PAIR": x = -.22; yaw, p = 8+5*sm(.1,1.1,t), 1.2+1.6*u
    else: y = 1.15*t; yaw, p = 4+16*sm(.45,1.15,t), 1-15*sm(.6,1.15,t)
    return Vector((ox+x+sw, oy+y, EYE+bob)), yaw+dy, p+dp, ro
for n, a, b, lens in SHOTS:
    d = bpy.data.cameras.new(n); d.lens = lens; d.clip_start = .03; d.passepartout_alpha = .9
    o = bpy.data.objects.new(n, d); CAM.objects.link(o)
    for f in range(a-1, b+2):
        loc, yaw, p, ro = cam_state(n, f); o.location = loc
        o.rotation_euler = (math.pi/2+math.radians(p), math.radians(ro), -math.radians(yaw)); k(o,"location",f); k(o,"rotation_euler",f)
    S.timeline_markers.new(n, frame=a).camera = o
S.camera = bpy.data.objects["S1_PULLED"]

# ---------- 안내자: 컷마다 얼굴 또는 손만. 항상 오른쪽 어깨 너머로 돌아본다 ----------
COAT, SLEEVE, SKIN = (.30,.27,.24), (.13,.075,.05), (.8,.58,.46)
def limb(name, col, t=.1): return box(name, (t, 1, t), (0,0,0), col, LEAD)
def place(o, p, q, f):
    d = q-p; o.location = (p+q)/2; o.scale = (1, d.length, 1); o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Y","Z"); k(o,"location",f); k(o,"scale",f); k(o,"rotation_quaternion",f)
for n, ahead, side, arms in (("S1_PULLED",.95,.46,True),("S2_FACE",1.45,.22,False),("S3_HAND",1.35,.30,True),("S5_PROFILE",1.30,.20,False),("S8_FACE_TO_HAND",1.35,.04,True)):
    a, b = RNG[n]; ld = person("LEADER_"+n[:2], 0, 0, 1.80, COAT, math.pi, head=(.55,.42,.33), c=LEAD, w=.44)
    hd = next(o for o in ld.children if "_head" in o.name); box("hair", (.19,.21,.09), (0,.01,.10), (.12,.07,.04), LEAD, hd)
    box("collar", (.30,.24,.10), (0,0,1.50), (.24,.21,.18), LEAD, ld); bd = next(o for o in ld.children if "_body" in o.name)
    if arms: up, hand, me, mh = limb("leader_arm"+n[:2], COAT, .12), limb("leader_hand"+n[:2], SKIN, .085), limb("my_sleeve"+n[:2], SLEEVE, .11), limb("my_hand"+n[:2], SKIN, .075)
    for f in range(a-1, b+2):
        c0, *_ = cam_state(n, f); t = (f-a)/24; ox, oy = ORG[n]; bx = Vector((c0.x, c0.y, 0)); st = (f/24)*V/.74*math.pi
        # 사람 걸음: 좌우 무게 이동, 어깨 비틀림, 앞뒤 간격 변화
        pos = bx + Vector((side+.030*math.sin(st), ahead+.05*math.sin(st*.5+1), .020*abs(math.sin(st)))); tw = .09*math.sin(st+.4)
        rz, hz, hx = math.pi+tw, -.6*tw, 0.0
        if n == "S2_FACE": g = sm(.05,.45,t); rz -= .85*g; hz -= 1.95*g; hx = .06*math.sin(t*5)
        elif n == "S5_PROFILE": g = .75+.25*sm(0,.35,t); rz -= .35*g; hz -= 1.95*g - .3*sm(.75,1.0,t)
        elif n == "S8_FACE_TO_HAND":
            y = oy+1.55+2.5*t; turn = oy+3.78; over = max(0, y-turn)
            pos = Vector((ox+.10+.22*sm(0,.7,t)+over*2.4, min(y, turn), pos.z)); rz = math.pi+tw - .75 - .82*sm(.25,.7,t)
            hz = -1.5 + .35*sm(.25,.7,t) + .9*sm(.80,1.1,t)
        ld.location = pos; ld.rotation_euler = (0, .025*math.sin(st), rz); k(ld,"location",f); k(ld,"rotation_euler",f)
        hd.rotation_euler = (hx, 0, hz); k(hd,"rotation_euler",f)
        if arms:
            H = bx + Vector((.12+.015*math.sin(st), .74+.02*math.sin(st*.5), 1.17+.018*math.sin(2*st)))
            if n == "S1_PULLED": H += Vector((.10, -.05, .03))
            if n == "S3_HAND": H += Vector((.0, .07*math.exp(-((t-.5)/.13)**2), .03*math.exp(-((t-.5)/.13)**2)))   # 한 번 더 당김
            if n == "S8_FACE_TO_HAND": H += Vector((.08*sm(.7,1.2,t), .14*sm(.5,1.2,t), .03))
            R = Vector((math.cos(rz+math.pi), math.sin(rz+math.pi), 0)); sh = pos + R*.22 + Vector((0,0,1.34))
            if n == "S8_FACE_TO_HAND": sh.x = min(sh.x, ox+.78)      # 팔이 벽을 뚫지 않게
            dr = (sh-H).normalized(); place(hand, H-dr*.06, H+dr*.10, f); place(up, H+dr*.08, sh, f)
            m0 = bx + Vector((.20,.12,1.02)); dm = (H-m0).normalized(); place(me, m0, H-dm*.10, f); place(mh, H-dm*.11, H+dm*.02, f)
    only(ld, a, b)
    if arms:
        for o in (up, hand, me, mh): only(o, a, b)

# ---------- 사람들 (이름 있는 다섯 명만) ----------
def add(n, name, x, d, h, col, yaw, **kw):
    ox, oy = ORG[n]; return person(name, ox+x, oy+d, h, col, yaw, **kw)
def facecam(n, x, d, t):
    a, _ = RNG[n]; c0 = cam_state(n, a+round(t*24))[0]; ox, oy = ORG[n]; return yaw_to(c0.x-(ox+x), c0.y-(oy+d))
def turn(hd, n, a, b, keys):
    for f, z in keys: hd.rotation_euler.z = z; k(hd,"rotation_euler",f)
n = "S4_MAN"; a,b = RNG[n]; m = add(n,"MAN_LONGHAIR",.28,3.7,1.84,(.05,.08,.28),-.1)
for f, x, z in ((a,.24,-.1),(a+8,.28,.1),(a+20,.42,facecam(n,.42,3.7,.9)),(b+1,.44,facecam(n,.44,3.7,1.4))):
    m.location.x = ORG[n][0]+x; m.rotation_euler.z = z; k(m,"location",f); k(m,"rotation_euler",f)
box("champagne", (.05,.05,.2), (-.20,-.22,1.46), (1,.8,.25), PPL, m); only(m, a, b)
# 왼쪽 쌍: 곱슬머리만 눈인사
n = "S6_LEFT_PAIR"; a,b = RNG[n]
c = add(n,"WOMAN_CURLY",-.36,3.8,1.70,(.50,.36,.24),-.8); box("fur",(.4,.3,.12),(0,0,1.38),(.85,.6,.2),PPL,c)
s = add(n,"WOMAN_SHORT",-.47,3.3,1.74,(.03,.03,.03),yaw_to(.12,.5),head=(.14,.08,.06)); box("red",(.16,.18,.08),(0,0,1.46),(.8,.05,.05),PPL,s)
hd = next(o for o in c.children if "_head" in o.name)
turn(hd,n,a,b,((a,.2),(a+8,.2),(a+18,.8+facecam(n,-.36,3.8,.8)),(b+1,.8+facecam(n,-.36,3.8,1.4)))); only(c,a,b); only(s,a,b)
# 오른쪽 쌍: 여자만 카메라를 본다
n = "S7_RIGHT_PAIR"; a,b = RNG[n]
w1 = add(n,"WOMAN_SHADES",.24,3.75,1.72,(.35,.5,.75),.5); t1 = add(n,"MAN_TALL",.46,3.35,1.86,(.9,.82,.66),yaw_to(-1,.75),head=(.14,.08,.06))
hd = next(o for o in w1.children if "_head" in o.name)
turn(hd,n,a,b,((a,.45),(a+5,.45),(a+14,facecam(n,.24,3.75,.6)-.5),(b+1,facecam(n,.24,3.75,1.2)-.5))); only(w1,a,b); only(t1,a,b)

# ---------- 보간·렌더 ----------
for act in bpy.data.actions:
    for l in act.layers:
        for st in l.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    ip = "CONSTANT" if "hide" in fc.data_path else ("BEZIER" if len(fc.keyframe_points) < 7 else "LINEAR")
                    for kp in fc.keyframe_points: kp.interpolation = ip
def look(sh):
    sh.light, sh.color_type = "STUDIO", "OBJECT"; sh.show_cavity = True; sh.show_shadows = False
S.render.engine = "BLENDER_WORKBENCH"; look(S.display.shading); S.display.render_aa = "8"
S.view_settings.view_transform = "Standard"
S.render.image_settings.media_type = "VIDEO"; S.render.image_settings.file_format = "FFMPEG"
S.render.ffmpeg.format, S.render.ffmpeg.codec, S.render.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
S.render.filepath = "//previz3.mp4"
for sc in bpy.data.screens:
    for ar in sc.areas:
        if ar.type == "VIEW_3D":
            sp = ar.spaces.active; sp.region_3d.view_perspective = "CAMERA"; sp.shading.type = "SOLID"; look(sp.shading); sp.overlay.show_relationship_lines = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "previz3.blend"))
