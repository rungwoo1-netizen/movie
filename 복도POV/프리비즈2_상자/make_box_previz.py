"""복도POV 10초 7컷 상자 프리비즈. 다시 실행하면 box_previz.blend를 덮어쓴다.
blender -b --factory-startup --python make_box_previz.py"""
import bpy, math, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings()
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
S = bpy.context.scene; S.name = "BoxPreviz"
S.render.fps = 24; S.frame_start, S.frame_end = 1, 240
S.render.resolution_x, S.render.resolution_y = 1920, 1080
EYE, W, V = 1.50, .85, 1.5          # 눈높이, 통로 반폭, 걸음 m/s
SHOTS = [("S1_PULLED",1,40,40),("S2_HAND",41,76,40),("S3_MAN",77,112,85),("S4_LOOK_AROUND",113,136,85),
         ("S5_LEFT_PAIR",137,176,85),("S6_RIGHT_PAIR",177,206,85),("S7_CORNER",207,240,40)]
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
WALL, FLOOR, TRIM, GREY = (.80,.74,.64), (.34,.25,.18), (.66,.59,.48), (.50,.50,.50)
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def person(name, x, y, h, col, yaw, head=(.62,.5,.42), face=True, c=PPL, w=.44):
    r = bpy.data.objects.new(name, None); c.objects.link(r); r.location = (x, y, 0); r.rotation_euler.z = yaw
    r.empty_display_size = .1
    box(name+"_body", (w, .26, h-.30), (0,0,(h-.30)/2), col, c, r)
    box(name+"_neck", (.1,.1,.12), (0,0,h-.27), head, c, r)
    hd = box(name+"_head", (.17,.2,.24), (0,-.01,h-.13), head, c, r)
    if face: box(name+"_face", (.13,.02,.07), (0,-.105,.03), (.01,.01,.01), c, hd)
    return r

# ---------- 통로 ----------
def corridor(n, y0=-2, end=7.0, right_to=None, w=W):
    ox, oy = ORG[n]; e = bpy.data.objects.new("SET_"+n, None); SET.objects.link(e); e.location = (ox, oy, 0)
    L = end-y0; M = (end+y0)/2
    box("floor", (12,L+6,.1), (0,M,-.05), FLOOR, SET, e); box("ceiling", (12,L+6,.1), (0,M,2.4), TRIM, SET, e)
    box("wallL", (.2,L,2.4), (-w-.1,M,1.2), WALL, SET, e)
    re = right_to or end; box("wallR", (.2,re-y0,2.4), (w+.1,(re+y0)/2,1.2), WALL, SET, e)
    if right_to is None: box("end", (2*w,.1,2.4), (0,end,1.2), (.42,.36,.28), SET, e)    # 커튼 자리: 끝을 가림
    i, y = 0, y0+.6
    while y < end-.3:
        box("beam", (2*w,.2,.4), (0,y,2.2), TRIM, SET, e)
        for s in (-1,1):
            if s < 0 or y < re-.3:
                yy = y+.6+(.5 if s>0 else 0); box("sconce", (.1,.1,.2), (s*(w-.07),yy,1.78), (1,.8,.4), SET, e)
                if i % 2 == 0: box("frame", (.03,.36,.46), (s*(w-.015),yy+.55,1.55), (.35,.26,.12), SET, e)
        i += 1; y += 1.6
    return e
for n in RNG:
    if n == "S1_PULLED":
        # 로비에서 좁은 통로 입구로
        ox, _ = ORG[n]; e = corridor(n, y0=1.7, end=8.5)
        box("lobby_wall", (.2,8,2.8), (-2.4,0,1.4), WALL, SET, e)
        box("entry_L", (1.7,.2,2.8), (-W-.8,1.7,1.4), WALL, SET, e); box("entry_R", (1.7,.2,2.8), (W+.8,1.7,1.4), WALL, SET, e)
        box("lobby_floor", (10,10,.1), (0,-2,-.06), FLOOR, SET, e); box("lobby_frame", (.03,.9,1.1), (-2.28,-.3,1.5), (.35,.26,.12), SET, e)
        box("blue_door", (.1,3,2.4), (2.6,-1.2,1.2), (.25,.4,.7), SET, e)
    elif n == "S7_CORNER":
        e = corridor(n, end=4.5, right_to=3.0, w=.72)
        box("front", (6,.1,2.4), (2.2,4.5,1.2), WALL, SET, e); box("inner", (5,.1,2.4), (.72+2.5,3.0,1.2), WALL, SET, e)
        box("branch_end", (.1,1.6,2.4), (3.2,3.75,1.2), (.42,.36,.28), SET, e)
    else: e = corridor(n)
    only(e, *RNG[n])

# ---------- 카메라 경로 (위치, yaw 오른쪽+, pitch) ----------
def cam_state(n, f):
    a, b = RNG[n]; t = (f-a)/24; T = (b-a+1)/24; u = t/T; ox, oy = ORG[n]
    st = (f/24)*V/.68*math.pi; bob = .015*abs(math.sin(st)); sw = .016*math.sin(st)
    dy, dp, ro = .35*math.sin(st+.6), .35*math.sin(2*st+.3), .6*math.sin(st)
    y, x = V*t, 0
    if n == "S1_PULLED":
        y = -.1 + 2.5*sm(.12, 2.1, t)*1.0; y += .0
        yaw = -78 + 78*sm(.10,.80,t) + 6*math.exp(-((t-.95)/.18)**2); p = -2 - 5*math.exp(-((t-.45)/.25)**2) - 1
        ro += 6*math.exp(-((t-.40)/.22)**2) - 3*math.exp(-((t-.95)/.2)**2); bob -= .05*math.exp(-((t-.45)/.2)**2)
    elif n == "S2_HAND": yaw, p = 3-4*u, -25 + 22*sm(.45, 1.35, t)
    elif n == "S3_MAN": x = -.15; yaw, p = 4+13*sm(.1,1.45,t), 2+3.2*u
    elif n == "S4_LOOK_AROUND": x = .08; yaw, p = 4-15*sm(.05,.95,t), 1+3*sm(.1,.8,t)
    elif n == "S5_LEFT_PAIR": x = .15; yaw, p = -4-14*sm(.15,1.6,t), .4+1.0*u
    elif n == "S6_RIGHT_PAIR": x = -.15; yaw, p = 7+6*sm(.1,1.2,t), 1.5+1.5*u
    else: yaw, p = 24*sm(.5,1.3,t), -6+4*u
    return Vector((ox+x+sw, oy+y, EYE+bob)), yaw+dy, p+dp, ro
for n, a, b, lens in SHOTS:
    d = bpy.data.cameras.new(n); d.lens = lens; d.clip_start = .03; d.passepartout_alpha = .9
    o = bpy.data.objects.new(n, d); CAM.objects.link(o)
    for f in range(a-1, b+2):
        loc, yaw, p, ro = cam_state(n, f); o.location = loc
        o.rotation_euler = (math.pi/2+math.radians(p), math.radians(ro), -math.radians(yaw)); k(o,"location",f); k(o,"rotation_euler",f)
    S.timeline_markers.new(n, frame=a).camera = o
S.camera = bpy.data.objects["S1_PULLED"]

# ---------- 이끄는 사람 (얼굴 판 없음) + 두 사람의 팔 ----------
COAT, SLEEVE, SKIN = (.30,.27,.24), (.13,.075,.05), (.8,.58,.46)
def limb(name, col, c=LEAD, t=.1):
    return box(name, (t, 1, t), (0,0,0), col, c)
def place(o, p, q, f):
    d = q-p; o.location = (p+q)/2; o.scale = (1, d.length, 1); o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Y","Z"); k(o,"location",f); k(o,"scale",f); k(o,"rotation_quaternion",f)
for n, ahead, side in (("S1_PULLED",1.15,.12),("S2_HAND",1.25,.06),("S3_MAN",1.35,-.30),("S5_LEFT_PAIR",1.35,.30),("S6_RIGHT_PAIR",1.35,-.30),("S7_CORNER",1.35,.04)):
    a, b = RNG[n]; ld = person("LEADER_"+n[:2], 0, 0, 1.84, COAT, math.pi, head=(.16,.11,.08), face=False, c=LEAD, w=.48)
    arms = n in ("S1_PULLED","S2_HAND","S7_CORNER")
    if arms: up, hand, me, mh = limb("leader_arm"+n[:2], COAT, t=.12), limb("leader_hand"+n[:2], SKIN, t=.085), limb("my_sleeve"+n[:2], SLEEVE, t=.11), limb("my_hand"+n[:2], SKIN, t=.075)
    for f in range(a-1, b+2):
        c0, yaw, _, _ = cam_state(n, f); t = (f-a)/24; ox, oy = ORG[n]; bx = Vector((c0.x, c0.y, 0))
        st = (f/24)*V/.72*math.pi; pos = bx + Vector((side, ahead + (.25*math.exp(-((t-.3)/.3)**2) if n=="S1_PULLED" else 0), .015*abs(math.sin(st))))
        rz = math.pi
        if n == "S7_CORNER":
            y = oy + 1.6 + 2.2*t; turn = oy+3.62; over = max(0, y-turn)
            pos = Vector((ox+.04+over*1.05, min(y, turn), pos.z)); rz = math.pi - 1.35*sm(.95, 1.4, t)*1.0
            rz = math.pi - (math.pi/2)*sm(.82,1.15,t)
        ld.location = pos; ld.rotation_euler.z = rz; k(ld,"location",f); k(ld,"rotation_euler",f)
        if arms:
            H = bx + Vector((.10+.01*math.sin(st), .74, 1.17+.012*math.sin(2*st)))
            if n == "S7_CORNER": H += Vector((.22*sm(.9,1.4,t), .16*sm(.6,1.4,t), .02))
            R = Vector((math.cos(rz+math.pi), math.sin(rz+math.pi), 0)); sh = pos + R*.22 + Vector((0,0,1.34))
            dirn = (sh-H).normalized(); place(hand, H-dirn*.06, H+dirn*.10, f); place(up, H+dirn*.08, sh, f)
            me0 = bx + Vector((.20,.12,1.02)); dm = (H-me0).normalized(); place(me, me0, H-dm*.10, f); place(mh, H-dm*.11, H+dm*.02, f)
    only(ld, a, b)
    if arms:
        for o in (up, hand, me, mh): only(o, a, b)

# ---------- 사람들 ----------
def add(n, name, x, d, h, col, yaw, **kw):
    ox, oy = ORG[n]; p = person(name, ox+x, oy+d, h, col, yaw, **kw); return p
def facecam(n, x, d, t):  # t초 때 카메라를 보는 방향
    a, _ = RNG[n]; c0 = cam_state(n, a+round(t*24))[0]; ox, oy = ORG[n]; return yaw_to(c0.x-(ox+x), c0.y-(oy+d))
# S3 긴 머리 남자(네이비): 길을 비켜 주며 눈인사
m = add("S3_MAN","MAN_LONGHAIR",.36,3.7,1.84,(.05,.08,.28),-.1); a,b = RNG["S3_MAN"]
for f, x, z in ((a,.34,-.1),(a+8,.36,.1),(a+20,.56,facecam("S3_MAN",.55,3.7,.9)),(b+1,.58,facecam("S3_MAN",.55,3.7,1.4))):
    m.location.x = ORG["S3_MAN"][0]+x; m.rotation_euler.z = z; k(m,"location",f); k(m,"rotation_euler",f)
gl = box("champagne", (.05,.05,.2), (-.20,-.22,1.46), (1,.8,.25), PPL, m); only(m, a, b)
# S4 좁아서 몸을 비켜 주는 손님(회색)
g = add("S4_LOOK_AROUND","GUEST_SIDE",-.50,3.0,1.70,GREY,math.pi/2); a,b = RNG["S4_LOOK_AROUND"]
for f, x, z in ((a,-.36,.3),(a+12,-.56,1.2),(b+1,-.6,math.pi/2)):
    g.location.x = ORG["S4_LOOK_AROUND"][0]+x; g.rotation_euler.z = z; k(g,"location",f); k(g,"rotation_euler",f)
only(g, a, b)
# S5 왼쪽 쌍: 검정+빨강(옆모습 유지) / 곱슬머리 갈색+노란 깃(눈인사)
n = "S5_LEFT_PAIR"; a,b = RNG[n]
c = add(n,"WOMAN_CURLY",-.45,3.8,1.70,(.50,.36,.24),-.8); box("fur",(.4,.3,.12),(0,0,1.38),(.85,.6,.2),PPL,c)
s = add(n,"WOMAN_SHORT",-.64,3.3,1.74,(.03,.03,.03),yaw_to(.19,.5),head=(.14,.08,.06)); box("red",(.16,.18,.08),(0,0,1.46),(.8,.05,.05),PPL,s)
hd = next(o for o in c.children if o.name.startswith("WOMAN_CURLY_head"))
for f, z in ((a,.2),(a+9,.2),(a+20,.8+facecam(n,-.45,3.8,.95)),(b+1,.8+facecam(n,-.45,3.8,1.5))):
    hd.rotation_euler.z = z; k(hd,"rotation_euler",f)
only(c,a,b); only(s,a,b)
# S6 오른쪽 쌍: 서로만 본다
n = "S6_RIGHT_PAIR"; a,b = RNG[n]
w1 = add(n,"WOMAN_SHADES",.28,3.7,1.72,(.35,.5,.75),yaw_to(1,-.15)); t1 = add(n,"MAN_TALL",.68,3.64,1.88,(.9,.82,.66),yaw_to(-1,.15),head=(.14,.08,.06))
only(w1,a,b); only(t1,a,b)
# 드문드문 선 배경 손님: 복도 끝을 가린다
for n, lst in {"S1_PULLED":[(-.45,6.4),(.5,7.2),(.0,7.8)],"S2_HAND":[(-.5,4.6),(.5,5.6),(.0,6.3)],"S3_MAN":[(-.45,5.6),(.55,5.9),(.02,6.3)],"S4_LOOK_AROUND":[(-.5,5.6),(.45,4.9),(.0,6.2)],
               "S5_LEFT_PAIR":[(.5,5.5),(-.5,6.1),(.05,6.4)],"S6_RIGHT_PAIR":[(-.5,5.4),(.35,6.0),(-.1,6.4)],"S7_CORNER":[]}.items():
    for i,(x,d) in enumerate(lst):
        p = add(n, f"BG_{n[:2]}_{i}", x, d, 1.68+.08*i, GREY, math.pi*(.75+.25*i)+(0 if i else .3), face=False); only(p,*RNG[n])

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
S.render.filepath = "//box_previz.mp4"
for sc in bpy.data.screens:
    for ar in sc.areas:
        if ar.type == "VIEW_3D":
            sp = ar.spaces.active; sp.region_3d.view_perspective = "CAMERA"; sp.shading.type = "SOLID"; look(sp.shading); sp.overlay.show_relationship_lines = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "box_previz.blend"))
