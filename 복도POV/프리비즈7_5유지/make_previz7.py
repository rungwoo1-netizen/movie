"""복도POV 13초 8컷 상자 프리비즈. 1~7컷(0~10초)은 프리비즈5와 완전히 같다. 바꾼 것: 뒤쪽 블러 인물의 발 박자(분당 약 170보 → 100보), 8컷 골목 꺾기 추가(안내자 머리는 화면 밖).
다시 실행하면 previz7.blend를 덮어쓴다.  blender -b --factory-startup --python make_previz7.py"""
import bpy, math, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings()
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
S = bpy.context.scene; S.name = "BoxPreviz"
S.render.fps = 24; S.frame_start, S.frame_end = 1, 312
S.render.resolution_x, S.render.resolution_y = 1920, 1080
EYE, W, V = 1.50, .65, 2.0          # 눈높이, 통로 반폭(폭 1.3m), 걸음 m/s
SHOTS = [("S1_YANK",1,35,32),("S2_FACE",36,66,40),("S3_MAN",67,103,88),("S4_LEFT_PAIR",104,140,88),
         ("S5_SHUSH",141,169,40),("S6_RIGHT_PAIR",170,206,88),("S7_CROWD",207,240,34),("S8_BEND",241,312,25)]
PX = {"S3_MAN": (.40,3.85), "S4_LEFT_PAIR": (-.34,3.85), "S6_RIGHT_PAIR": (.22,3.85)}   # 클로즈업 대상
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
    elif n == "S8_BEND":                         # 외길이 오른쪽으로 꺾인다. 꺾은 뒤에도 좁은 벽 통로
        e = corridor(n, y0=-2, end=4.90, right_to=3.60)
        box("front", (14,.1,2.4), (6.3,4.95,1.2), WALL, SET, e); box("inner", (13,.1,2.4), (W+6.5,3.55,1.2), WALL, SET, e)
        box("floor2", (14,3,.1), (7,4.25,-.052), FLOOR, SET, e); box("ceil2", (14,3,.1), (7,4.25,2.352), TRIM, SET, e); box("dark2", (.1,1.4,2.4), (13.3,4.25,1.2), DARK, SET, e)
        for i in range(9):
            yy = 4.86 if i % 2 == 0 else 3.64; box("sconce", (.1,.1,.2), (1.5+i*1.15, yy, 1.78), (1,.8,.4), SET, e)
        box("sconce", (.1,.1,.2), (-.2,4.86,1.78), (1,.8,.4), SET, e)
    else: e = corridor(n)
    only(e, *RNG[n])
def path8(q):                                 # 8컷: 직진 → 오른쪽으로 꺾기 → 새 통로. (x, y, 진행각)
    L, R0 = 1.65, .70; y0 = 1.9; A = R0*math.pi/2
    if q < L: return 0.0, y0+q, 0.0
    if q < L+A:
        th = (q-L)/R0; return R0*(1-math.cos(th)), y0+L+R0*math.sin(th), th
    return R0+(q-L-A), y0+L+R0, math.pi/2

# ---------- 카메라 경로 ----------
def cam_state(n, f):
    a, b = RNG[n]; t = (f-a)/24; T = (b-a+1)/24; u = t/T; ox, oy = ORG[n]
    st = (f/24)*V/.80*math.pi; bob = .024*abs(math.sin(st)); sw = .018*math.sin(st)
    dy, dp, ro = .5*math.sin(st+.6), .55*math.sin(2*st+.3), .9*math.sin(st)
    y, x = V*t, 0
    if n == "S1_YANK":                        # 휙 끌려 들어가며 손을 내려다본다
        y = -.1 + 2.0*t + .5*sm(.05,.5,t); yaw = -72 + 76*sm(0,.42,t) + 9*math.exp(-((t-.50)/.12)**2); p = -3 - 22*sm(.22,.62,t) + 5*sm(1.1,1.5,t)
        ro += 9*math.exp(-((t-.30)/.16)**2) - 4*math.exp(-((t-.6)/.15)**2); bob -= .07*math.exp(-((t-.34)/.15)**2)
    elif n == "S2_FACE": x = -.14; yaw, p = 4, 3
    elif n == "S5_SHUSH": x = -.14; yaw, p = 3, 3
    elif n in PX:
        px, d = PX[n]; x = -.22 if px > 0 else .22; br = math.degrees(math.atan2(px-x, max(.3, d-y)))
        yaw, p = .86*min(abs(br),27)*(1 if br > 0 else -1), .3 + 2.6*sm(.2,1.4,t)
    elif n == "S8_BEND":                      # 7컷처럼 맞잡은 손을 조금 내려다본다(안내자 머리는 화면 밖). 흔들림은 1~7컷과 같다
        px8, py8, h8 = path8(V*t); yaw = math.degrees(path8(V*t+.62)[2]) + 5; p = -17
        return Vector((ox+px8+(sw-.16)*math.cos(h8), oy+py8-(sw-.16)*math.sin(h8), EYE+bob)), yaw+dy, p+dp, ro
    else:
        y = V*t; yaw, p = 3, -14-3*sm(.5,1.3,t)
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
for n, ahead, side, arms in (("S1_YANK",1.30,.30,True),("S2_FACE",1.12,.20,False),("S5_SHUSH",1.08,.20,False),("S7_CROWD",1.30,.16,True),("S8_BEND",1.30,.10,True)):
    a, b = RNG[n]; ld = person("LEADER_"+n[:2], 0, 0, 1.80, COAT, math.pi, head=(.55,.42,.33), c=LEAD, w=.44)
    hd = next(o for o in ld.children if "_head" in o.name); box("hair", (.19,.21,.09), (0,.01,.10), (.12,.07,.04), LEAD, hd)
    box("collar", (.30,.24,.10), (0,0,1.50), (.24,.21,.18), LEAD, ld); bd = next(o for o in ld.children if "_body" in o.name)
    if n == "S5_SHUSH":                       # 쉿: 검지를 입술에
        box("shush_finger", (.025,.03,.13), (0,-.135,-.055), (.8,.58,.46), LEAD, hd); box("shush_fist", (.09,.07,.09), (0,-.16,-.16), (.8,.58,.46), LEAD, hd)
    if arms: up, hand, me, mh = limb("leader_arm"+n[:2], COAT, .12), limb("leader_hand"+n[:2], SKIN, .085), limb("my_sleeve"+n[:2], SLEEVE, .11), limb("my_hand"+n[:2], SKIN, .075)
    for f in range(a-1, b+2):
        c0, *_ = cam_state(n, f); t = (f-a)/24; ox, oy = ORG[n]; bx = Vector((c0.x, c0.y, 0)); st = (f/24)*V/.80*math.pi
        # 사람 걸음: 좌우 무게 이동, 어깨 비틀림, 앞뒤 간격 변화
        pos = bx + Vector((side+.045*math.sin(st), ahead+.07*math.sin(st*.5+1), .045*abs(math.sin(st)))); tw = .09*math.sin(st+.4)
        rz, hz, hx = math.pi+tw, -.6*tw, 0.0
        if n == "S2_FACE": g = sm(0,.28,t); rz -= 1.15*g; hz -= 1.45*g      # 돌아보고 한쪽 입꼬리
        elif n == "S5_SHUSH": g = sm(0,.22,t) - .75*sm(.92,1.15,t); rz -= 1.1*g; hz -= 1.45*g
        elif n == "S7_CROWD": pos = bx + Vector((.24+.20*sm(.25,.8,t), 1.35+.30*sm(.25,.9,t), .03*abs(math.sin(st))))
        elif n == "S8_BEND":                  # 먼저 모퉁이를 돈다. 돌아보지 않는다
            lx, ly, lh = path8(V*t+1.42); rv = Vector((math.cos(lh), -math.sin(lh), 0))
            pos = Vector((ox+lx, oy+ly, .045*abs(math.sin(st)))) + rv*(.36+.025*math.sin(st)); rz = math.pi+tw-lh
        ld.location = pos; ld.rotation_euler = (0, .025*math.sin(st), rz); k(ld,"location",f); k(ld,"rotation_euler",f)
        hd.rotation_euler = (hx, 0, hz); k(hd,"rotation_euler",f)
        if arms:
            H = bx + Vector((.12+.015*math.sin(st), .74+.02*math.sin(st*.5), 1.17+.018*math.sin(2*st)))
            if n == "S8_BEND":
                ch = math.atan2(lx-(c0.x-ox), ly-(c0.y-oy)); FW = Vector((math.sin(ch), math.cos(ch), 0)); RT = Vector((math.cos(ch), -math.sin(ch), 0))
                H = bx + FW*(.74+.02*math.sin(st*.5)) + RT*.20 + Vector((0,0,1.15+.018*math.sin(2*st)))
            if n == "S1_YANK":
                g = math.exp(-((t-.75)/.1)**2) + math.exp(-((t-1.2)/.1)**2); H += Vector((.02, .09*g, .05*g))   # 탁탁 잡아당김
            if n == "S7_CROWD": H += Vector((.04*sm(.6,1.2,t), .10*sm(.5,1.1,t), .0))
            R = Vector((math.cos(rz+math.pi), math.sin(rz+math.pi), 0)); sh = pos + R*.22 + Vector((0,0,1.34))
            if n == "S7_CROWD": sh.x = min(sh.x, ox+.78)      # 팔이 벽을 뚫지 않게
            dr = (sh-H).normalized(); place(hand, H-dr*.06, H+dr*.10, f); place(up, H+dr*.08, sh, f)
            m0 = bx + (RT*.20+FW*.12+Vector((0,0,1.02)) if n == "S8_BEND" else Vector((.20,.12,1.02))); dm = (H-m0).normalized(); place(me, m0, H-dm*.10, f); place(mh, H-dm*.11, H+dm*.02, f)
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
def glance(o, n, x, d, base, f1, f2):           # f1까지 옆(앞서 지나간 안내자)을 보다가 f2부터 주인공을 본다
    a, b = RNG[n]; ox, oy = ORG[n]; side = yaw_to(-x*1.6, -1.6)
    for f in range(a-1, b+2):
        g = sm(f1, f2, f-a); o.rotation_euler.z = side*(1-g) + facecam(n, x, d, (f-a)/24)*g - base; k(o,"rotation_euler",f)
def prop(name, size, col, parent, keys, f0):
    o = box(name, size, keys[0][1], col, PPL, parent)
    for df, loc in keys: o.location = loc; k(o,"location",f0+df)
    return o
HANDC = (.8,.58,.46)
# 긴 머리 남자: 지나간 안내자를 보다 깜짝, 잔을 번쩍 들고 벽에 붙는다
n = "S3_MAN"; a,b = RNG[n]; m = add(n,"MAN_LONGHAIR",.40,3.85,1.80,(.05,.08,.28),-.3)
for f, x in ((a,.22),(a+6,.24),(a+14,.42),(b+1,.44)): m.location.x = ORG[n][0]+x; k(m,"location",f)
glance(head(m), n, .40, 3.85, -.3, 3, 9)
prop("champagne",(.05,.05,.2),(1,.8,.25),m,((0,(-.22,-.22,1.34)),(6,(-.22,-.22,1.36)),(14,(-.27,-.20,1.74)),(38,(-.25,-.20,1.70))),a); only(m,a,b)
# 왼쪽 쌍: 곱슬머리가 등진 채 있다가 휙 돌아서며 비켜서고, 손을 입에 댔다가 웃음이 터진다. 친구는 팔을 잡아 끈다
n = "S4_LEFT_PAIR"; a,b = RNG[n]
c = add(n,"WOMAN_CURLY",-.34,3.85,1.70,(.50,.36,.24),2.2); box("fur",(.4,.3,.12),(0,0,1.38),(.85,.6,.2),PPL,c)
for f, z, x in ((a,2.0,-.16),(a+4,1.9,-.16),(a+14,.45,-.36),(b+1,.35,-.40)): c.rotation_euler.z = z; c.location.x = ORG[n][0]+x; k(c,"rotation_euler",f); k(c,"location",f)
hd = head(c)
for f in range(a-1,b+2):
    q = f-a; bz = 2.0-1.55*sm(3,14,q); hd.rotation_euler.z = (1.9*(1-sm(1,9,q)) + facecam(n,-.34,3.85,q/24)*sm(1,9,q)) - bz; k(hd,"rotation_euler",f)
prop("hand_to_mouth",(.09,.06,.09),HANDC,c,((0,(.12,-.25,1.0)),(8,(.12,-.25,1.1)),(14,(.02,-.24,1.49)),(22,(.04,-.26,1.48)),(28,(.16,-.28,1.22)),(38,(.18,-.28,1.15))),a)
s = add(n,"WOMAN_SHORT",-.56,3.52,1.74,(.03,.03,.03),1.9,head=(.14,.08,.06)); box("red",(.16,.18,.08),(0,0,1.46),(.8,.05,.05),PPL,s)
for f, x, z in ((a,-.36,1.9),(a+6,-.38,1.9),(a+16,-.60,1.4),(b+1,-.62,1.3)): s.location.x = ORG[n][0]+x; s.rotation_euler.z = z; k(s,"location",f); k(s,"rotation_euler",f)
only(c,a,b); only(s,a,b)
# 오른쪽 커플: 여자는 첫 프레임부터 끝까지 카메라만 본다. 벽에서 몸을 떼 내밀고, 손가락으로 선글라스를 내린다. 남자는 놀라 한 발 물러나며 여자를 본다
n = "S6_RIGHT_PAIR"; a,b = RNG[n]
w1 = add(n,"WOMAN_SHADES",.22,3.85,1.72,(.35,.5,.75),-.35); t1 = add(n,"MAN_TALL",.52,4.12,1.86,(.9,.82,.66),yaw_to(-.38,-.25),head=(.14,.08,.06))
for f, x, y, lean in ((a,.36,3.95,0),(a+4,.36,3.95,0),(a+15,.17,3.77,.13),(b+1,.20,3.75,.10)):
    w1.location = (ORG[n][0]+x, ORG[n][1]+y, 0); w1.rotation_euler.x = lean; k(w1,"location",f); k(w1,"rotation_euler",f)
for f, x, y in ((a,.50,4.04),(a+8,.50,4.04),(a+17,.56,4.27),(b+1,.56,4.27)): t1.location = (ORG[n][0]+x, ORG[n][1]+y, 0); k(t1,"location",f)
hd = head(w1); look_at_cam(hd, n, .22, 3.85, -.35)
prop("sunglasses",(.15,.03,.035),(.75,.6,.25),hd,((0,(0,-.12,.03)),(9,(0,-.12,.03)),(17,(0,-.125,-.035)),(38,(0,-.125,-.035))),a)
prop("finger",(.035,.05,.10),HANDC,hd,((0,(.12,-.16,-.40)),(5,(.12,-.16,-.30)),(9,(.07,-.15,-.02)),(17,(.07,-.15,-.09)),(25,(.12,-.17,-.28)),(38,(.14,-.17,-.34))),a)
only(w1,a,b); only(t1,a,b)
# ---------- 블러 인물 (보라 상자, 얼굴판 없음): 복도 끝을 가리는 뒷모습 + 앞을 스치는 한 명 ----------
BLUR = (.36,.16,.46)
def ghost(name, n, h, yaw=math.pi): return person("BLUR_"+name, *ORG[n], h, BLUR, yaw, head=BLUR, face=False)
for n,(a,b) in RNG.items():
    if n == "S8_BEND":                           # 꺾은 뒤의 통로에도 앞서 걷는 블러 인물들
        for i,(x,yy,h) in enumerate(((.80,4.50,1.80),(1.20,4.02,1.86),(1.65,4.35,1.78),(3.6,4.5,1.84),(4.1,4.0,1.80),(4.4,4.3,1.90),(4.9,4.65,1.86),(5.2,4.05,1.9))):
            g = ghost(f"bend{i}", n, h, math.pi/2); ox, oy = ORG[n]
            for f in range(a-1,b+2):
                t = (f-a)/24; st = t*5.2+i*1.7
                g.location = (ox+x+1.3+1.2*t+(.25*t if i < 3 else 0), oy+yy+.025*math.sin(st), .02*abs(math.sin(st))); g.rotation_euler.z = math.pi/2+.12*math.sin(st); k(g,"location",f); k(g,"rotation_euler",f)
            only(g,a,b)
        continue
    d0 ={"S1_YANK":6.2,"S7_CROWD":2.1}.get(n, 7.0); ox, oy = ORG[n]
    for i,(x,dd,h) in enumerate(((-.40,0,1.80),(.02,.35,1.88),(.42,.1,1.76),(-.20,1.0,1.90),(.25,1.2,1.92))):
        g = ghost(f"end{i}_{n[:2]}", n, h); v = 1.0 if n != "S7_CROWD" else 1.3
        for f in range(a-1,b+2):
            t = (f-a)/24; st = t*5.2+i*1.7      # 블러 인물: 자연스러운 발 박자(분당 약 100보). 프리비즈5는 t*9(약 170보)
            xx = x
            if n == "S7_CROWD" and i == 1: xx = .02-.10*sm(.5,1.2,t)
            g.location = (ox+xx+.025*math.sin(st), oy+d0+dd+v*t, .02*abs(math.sin(st))); g.rotation_euler.z = math.pi+.12*math.sin(st); k(g,"location",f); k(g,"rotation_euler",f)
        only(g,a,b)
    if n in PX or n == "S7_CROWD":               # 앞을 흐리게 스치는 한 명: 화면 가장자리에서 밖으로
        sgn = -1 if n in ("S3_MAN","S6_RIGHT_PAIR","S7_CROWD") else 1; delay = {"S3_MAN":0,"S4_LEFT_PAIR":.12,"S6_RIGHT_PAIR":.05,"S7_CROWD":.25}[n]
        g = ghost("pass_"+n[:2], n, 1.76, math.pi)
        for f in range(a-1,b+2):
            t = (f-a)/24; c0, yaw, *_ = cam_state(n, f); q = sm(delay, delay+.65, t); d = 1.7-1.25*q; ang = math.radians(yaw + sgn*((9 if n in PX else 20) + (34 if n in PX else 30)*q))
            g.location = (c0.x+d*math.sin(ang), c0.y+d*math.cos(ang), 0); k(g,"location",f)
        only(g, a, min(b, a+round((delay+.7)*24)))
# 블러: 초점은 주인공이 보는 사람에게
S.display.shading.use_dof = True
FOC = {"S1_YANK":1.0,"S2_FACE":1.1,"S5_SHUSH":1.1,"S7_CROWD":1.0,"S8_BEND":1.0}
for n,(a,b) in RNG.items():
    cd = bpy.data.cameras[n]; cd.dof.use_dof = True; cd.dof.aperture_fstop = 1.2 if n in PX else .3 if n == "S8_BEND" else .9
    for f in range(a-1,b+2):
        if n in PX: c0 = cam_state(n,f)[0]; px,d = PX[n]; d -= .24 if n == "S6_RIGHT_PAIR" else 0; cd.dof.focus_distance = max(.35,(Vector((px+ORG[n][0],d,1.5))-c0).length)
        else: cd.dof.focus_distance = FOC[n]
        cd.dof.keyframe_insert("focus_distance", frame=f)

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
S.render.filepath = "//previz7.mp4"
for sc in bpy.data.screens:
    for ar in sc.areas:
        if ar.type == "VIEW_3D":
            sp = ar.spaces.active; sp.region_3d.view_perspective = "CAMERA"; sp.shading.type = "SOLID"; look(sp.shading); sp.overlay.show_relationship_lines = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "previz7.blend"))
