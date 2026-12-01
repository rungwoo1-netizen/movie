"""복도POV 10초 7컷 상자 프리비즈 (빠르고 경쾌하게). 다시 실행하면 previz4.blend를 덮어쓴다.
blender -b --factory-startup --python make_previz4.py"""
import bpy, math, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings()
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
S = bpy.context.scene; S.name = "BoxPreviz"
S.render.fps = 24; S.frame_start, S.frame_end = 1, 240
S.render.resolution_x, S.render.resolution_y = 1920, 1080
EYE, W, V = 1.50, .65, 2.8          # 눈높이, 통로 반폭(폭 1.3m), 걸음 m/s
SHOTS = [("S1_YANK",1,36,32),("S2_FACE",37,67,38),("S3_MAN",68,101,56),("S4_LEFT_PAIR",102,135,56),
         ("S5_SHUSH",136,164,38),("S6_RIGHT_PAIR",165,200,56),("S7_BEND",201,240,36)]
PX = {"S3_MAN": (.42,4.35), "S4_LEFT_PAIR": (-.38,4.35), "S6_RIGHT_PAIR": (.18,4.5)}   # 눈 마주치는 사람 위치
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
def corridor(n, y0=-2, end=15.0, right_to=None):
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
        i += 1; y += 1.15
    return e
for n in RNG:
    if n == "S1_YANK":
        e = corridor(n, y0=1.2)
        box("lobby_wall", (.2,5,2.8), (-2.0,-.6,1.4), WALL, SET, e); box("lobby_floor", (8,6,.1), (0,-1.7,-.06), FLOOR, SET, e)
        box("entry_L", (1.4,.2,2.8), (-W-.7,1.2,1.4), WALL, SET, e); box("entry_R", (1.4,.2,2.8), (W+.7,1.2,1.4), WALL, SET, e)
    elif n == "S7_BEND":                                   # 외길 자체가 오른쪽으로 꺾인다
        e = corridor(n, end=6.5, right_to=5.2)
        box("front", (6,.1,2.4), (2.2,6.5,1.2), DARK, SET, e); box("inner", (3,.1,2.4), (W+1.6,5.2,1.2), WALL, SET, e)
        box("bend_dark", (.1,1.4,2.4), (1.9,5.85,1.2), DARK, SET, e)
    else: e = corridor(n)
    only(e, *RNG[n])

# ---------- 카메라 경로 ----------
def cam_state(n, f):
    a, b = RNG[n]; t = (f-a)/24; T = (b-a+1)/24; u = t/T; ox, oy = ORG[n]
    st = (f/24)*V/.95*math.pi; bob = .034*abs(math.sin(st)); sw = .024*math.sin(st)
    dy, dp, ro = .7*math.sin(st+.6), .8*math.sin(2*st+.3), 1.3*math.sin(st)
    y, x = V*t, 0
    if n == "S1_YANK":                        # 휙 끌려 들어가며 손을 내려다본다
        y = -.1 + 3.4*max(0,t-.08); yaw = -72 + 76*sm(0,.42,t) + 9*math.exp(-((t-.50)/.12)**2); p = -3 - 22*sm(.22,.62,t) + 5*sm(1.1,1.5,t)
        ro += 9*math.exp(-((t-.30)/.16)**2) - 4*math.exp(-((t-.6)/.15)**2); bob -= .07*math.exp(-((t-.34)/.15)**2)
    elif n == "S2_FACE": x = -.14; yaw, p = 4, 3
    elif n == "S5_SHUSH": x = -.14; yaw, p = 3, 3
    elif n in PX:
        px, d = PX[n]; x = -.22 if px > 0 else .22; br = math.degrees(math.atan2(px-x, max(.3, d-y)))
        yaw, p = .62*br, 1 + 3*u
    else:
        y = 3.2*min(t,1.2) + 1.2*max(0,t-1.2); yaw, p = 3+30*sm(1.0,1.6,t), 2-18*sm(1.05,1.55,t)
    return Vector((ox+x+sw, oy+y, EYE+bob)), yaw+dy, p+dp, ro
for n, a, b, lens in SHOTS:
    d = bpy.data.cameras.new(n); d.lens = lens; d.clip_start = .03; d.passepartout_alpha = .9
    o = bpy.data.objects.new(n, d); CAM.objects.link(o)
    for f in range(a-1, b+2):
        loc, yaw, p, ro = cam_state(n, f); o.location = loc
        o.rotation_euler = (math.pi/2+math.radians(p), math.radians(ro), -math.radians(yaw)); k(o,"location",f); k(o,"rotation_euler",f)
    S.timeline_markers.new(n, frame=a).camera = o
S.camera = bpy.data.objects["S1_YANK"]

# ---------- 안내자: 컷마다 얼굴 또는 손만. 항상 오른쪽 어깨 너머로 돌아본다 ----------
COAT, SLEEVE, SKIN = (.30,.27,.24), (.13,.075,.05), (.8,.58,.46)
def limb(name, col, t=.1): return box(name, (t, 1, t), (0,0,0), col, LEAD)
def place(o, p, q, f):
    d = q-p; o.location = (p+q)/2; o.scale = (1, d.length, 1); o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Y","Z"); k(o,"location",f); k(o,"scale",f); k(o,"rotation_quaternion",f)
for n, ahead, side, arms in (("S1_YANK",1.30,.30,True),("S2_FACE",1.12,.20,False),("S5_SHUSH",1.08,.20,False),("S7_BEND",1.10,.06,True)):
    a, b = RNG[n]; ld = person("LEADER_"+n[:2], 0, 0, 1.80, COAT, math.pi, head=(.55,.42,.33), c=LEAD, w=.44)
    hd = next(o for o in ld.children if "_head" in o.name); box("hair", (.19,.21,.09), (0,.01,.10), (.12,.07,.04), LEAD, hd)
    box("collar", (.30,.24,.10), (0,0,1.50), (.24,.21,.18), LEAD, ld); bd = next(o for o in ld.children if "_body" in o.name)
    if n == "S5_SHUSH":                       # 쉿: 검지를 입술에
        box("shush_finger", (.025,.03,.13), (0,-.135,-.055), (.8,.58,.46), LEAD, hd); box("shush_fist", (.09,.07,.09), (0,-.16,-.16), (.8,.58,.46), LEAD, hd)
    if arms: up, hand, me, mh = limb("leader_arm"+n[:2], COAT, .12), limb("leader_hand"+n[:2], SKIN, .085), limb("my_sleeve"+n[:2], SLEEVE, .11), limb("my_hand"+n[:2], SKIN, .075)
    for f in range(a-1, b+2):
        c0, *_ = cam_state(n, f); t = (f-a)/24; ox, oy = ORG[n]; bx = Vector((c0.x, c0.y, 0)); st = (f/24)*V/.95*math.pi
        # 사람 걸음: 좌우 무게 이동, 어깨 비틀림, 앞뒤 간격 변화
        pos = bx + Vector((side+.045*math.sin(st), ahead+.07*math.sin(st*.5+1), .045*abs(math.sin(st)))); tw = .09*math.sin(st+.4)
        rz, hz, hx = math.pi+tw, -.6*tw, 0.0
        if n == "S2_FACE": g = sm(0,.28,t); rz -= 1.15*g; hz -= 1.45*g; hx = .09*math.sin(t*9)      # 휙 돌아보고 웃음
        elif n == "S5_SHUSH": g = sm(0,.22,t) - .75*sm(.92,1.15,t); rz -= 1.1*g; hz -= 1.45*g
        elif n == "S7_BEND":
            y = oy + 1.12 + 3.35*t; tn = oy + 5.80; over = max(0, y-tn)
            pos = Vector((ox+.06+.14*sm(.5,1.2,t)+over*2.2, min(y, tn), pos.z)); rz -= .95*sm(0,.25,t) + .5*sm(1.1,1.4,t)
            hz -= 1.45*(sm(0,.25,t) - .8*sm(1.15,1.4,t))
        ld.location = pos; ld.rotation_euler = (0, .025*math.sin(st), rz); k(ld,"location",f); k(ld,"rotation_euler",f)
        hd.rotation_euler = (hx, 0, hz); k(hd,"rotation_euler",f)
        if arms:
            H = bx + Vector((.12+.015*math.sin(st), .74+.02*math.sin(st*.5), 1.17+.018*math.sin(2*st)))
            if n == "S1_YANK":
                g = math.exp(-((t-.75)/.1)**2) + math.exp(-((t-1.2)/.1)**2); H += Vector((.02, .09*g, .05*g))   # 탁탁 잡아당김
            if n == "S7_BEND": H += Vector((.20*sm(1.1,1.6,t), .10*sm(.9,1.3,t), .0))
            R = Vector((math.cos(rz+math.pi), math.sin(rz+math.pi), 0)); sh = pos + R*.22 + Vector((0,0,1.34))
            if n == "S7_BEND": sh.x = min(sh.x, ox+.78)      # 팔이 벽을 뚫지 않게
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
def look_at_cam(o, n, x, d, base=0.0, f0=0):   # 컷 첫 프레임부터 끝까지 카메라(주인공)를 본다
    a, b = RNG[n]
    for f in range(a-1, b+2):
        o.rotation_euler.z = facecam(n, x, d, (f-a)/24) - base; k(o,"rotation_euler",f)
def head(r): return next(o for o in r.children if "_head" in o.name)
# 긴 머리 남자: 잔을 번쩍 들고 벽에 붙으며 눈을 마주친다
n = "S3_MAN"; a,b = RNG[n]; m = add(n,"MAN_LONGHAIR",.42,4.35,1.84,(.05,.08,.28),-.3)
for f, x in ((a,.18),(a+7,.20),(a+14,.44),(b+1,.46)): m.location.x = ORG[n][0]+x; k(m,"location",f)
look_at_cam(head(m), n, .42, 4.35, -.3)
g = box("champagne", (.05,.05,.2), (-.24,-.22,1.36), (1,.8,.25), PPL, m)
for f, z in ((a,1.36),(a+7,1.36),(a+14,1.74),(b+1,1.70)): g.location.z = z; k(g,"location",f)
only(m, a, b)
# 왼쪽 쌍: 곱슬머리만 본다. 짧은 머리는 앞쪽에서 등지고 있다
n = "S4_LEFT_PAIR"; a,b = RNG[n]
c = add(n,"WOMAN_CURLY",-.38,4.35,1.70,(.50,.36,.24),.5); box("fur",(.4,.3,.12),(0,0,1.38),(.85,.6,.2),PPL,c)
s = add(n,"WOMAN_SHORT",-.54,3.8,1.74,(.03,.03,.03),math.pi+.35,head=(.14,.08,.06)); box("red",(.16,.18,.08),(0,0,1.46),(.8,.05,.05),PPL,s)
look_at_cam(head(c), n, -.38, 4.35, .5); only(c,a,b); only(s,a,b)
# 오른쪽 커플: 여자는 처음부터 끝까지 카메라(주인공)만 본다. 남자만 여자를 본다. 남자는 여자 뒤쪽이라 얼굴을 가리지 않는다
n = "S6_RIGHT_PAIR"; a,b = RNG[n]
w1 = add(n,"WOMAN_SHADES",.18,4.5,1.72,(.35,.5,.75),-.3); t1 = add(n,"MAN_TALL",.56,4.75,1.86,(.9,.82,.66),yaw_to(-.38,-.25),head=(.14,.08,.06))
look_at_cam(head(w1), n, .18, 4.5, -.3); head(t1).rotation_euler.z = 0
box("sunglasses_lowered",(.15,.03,.035),(0,-.12,-.03),(.75,.6,.25),PPL,head(w1)); only(w1,a,b); only(t1,a,b)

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
S.render.filepath = "//previz4.mp4"
for sc in bpy.data.screens:
    for ar in sc.areas:
        if ar.type == "VIEW_3D":
            sp = ar.spaces.active; sp.region_3d.view_perspective = "CAMERA"; sp.shading.type = "SOLID"; look(sp.shading); sp.overlay.show_relationship_lines = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "previz4.blend"))
