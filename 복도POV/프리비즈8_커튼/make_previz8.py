"""복도POV 프리비즈8: 골목 꺾기 + 커튼, 5초 2컷. 0~10초 프리비즈5 결과 뒤에 편집으로 붙인다.
S8_BEND (0~2초, 1~48프레임): 프리비즈7의 8컷을 그대로 가져온다(경로·회전·안내자·블러 인물·흔들림·발 박자 위상).
    바꾼 것: 렌즈 25 → 28mm(사용자 선택), 길이 3초 → 2초(Codex 상의).
S9_CURTAIN (2~5초, 49~120프레임): 새로 만듦. 커튼 앞에서 감속 → 머뭇거림 → 다시 한 발. 안내자가 암막커튼을 걷고 신사처럼 안내. 커튼 안은 검정.
    속도(컷 시작 기준): 0~0.25초 2m/s, 0.25~1.5초 2→0(반 코사인), 1.5~2.125초 정지(몸 4cm 앞으로), 2.125~2.375초 0→0.6m/s, 이후 0.6m/s.
    2.75초 이후 0.25초는 편집 여유.
다시 실행하면 previz8.blend를 덮어쓴다.  blender -b --factory-startup --python make_previz8.py"""
import bpy, math, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings()
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
S = bpy.context.scene; S.name = "BoxPreviz"
S.render.fps = 24; S.frame_start, S.frame_end = 1, 120
S.render.resolution_x, S.render.resolution_y = 1920, 1080
EYE, W, V = 1.50, .65, 2.0          # 눈높이, 통로 반폭(폭 1.3m), 걸음 m/s
SHOTS = [("S8_BEND",1,48,28),("S9_CURTAIN",49,120,40)]
FOFF = {"S8_BEND": 240, "S9_CURTAIN": 0}   # 8컷 발 박자 위상을 프리비즈7(241프레임 시작)과 같게
RNG = {n: (a, b) for n, a, b, _ in SHOTS}
ORG = {n: (i*30.0, 0.0) for i, (n, *_ ) in enumerate(SHOTS)}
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
VOID, CURT, BRASS = (0,0,0), (.055,.035,.045), (.55,.42,.2)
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
def corridor(n, y0=-2, end=15.0, right_to=None, end_cap=True):
    ox, oy = ORG[n]; e = bpy.data.objects.new("SET_"+n, None); SET.objects.link(e); e.location = (ox, oy, 0)
    L, M, re = end-y0, (end+y0)/2, right_to or end
    box("floor", (8,L,.1), (0,M,-.05), FLOOR, SET, e); box("ceiling", (8,L,.1), (0,M,2.35), TRIM, SET, e)
    box("wallL", (.2,L,2.4), (-W-.1,M,1.2), WALL, SET, e); box("wallR", (.2,re-y0,2.4), (W+.1,(re+y0)/2,1.2), WALL, SET, e)
    if right_to is None and end_cap: box("dark_end", (2*W,.1,2.4), (0,end,1.2), DARK, SET, e)
    y, i = y0+1.0, 0
    while y < end-.5:
        box("beam", (2*W,.18,.22), (0,y+.8,2.24), TRIM, SET, e)
        sd = 1 if i % 2 else -1
        if sd < 0 or y < re-.4: box("sconce", (.1,.1,.2), (sd*(W-.06),y,1.78), (1,.8,.4), SET, e)
        i += 1; y += 1.15
    return e
C9 = 3.55                                    # 9컷: 카메라 출발점(y=0)에서 커튼까지 거리
DOOR = .50                                   # 문 반폭(폭 1.0m), 높이 2.1m
n = "S8_BEND"                                # 프리비즈7과 같은 세트
e = corridor(n, y0=-2, end=4.90, right_to=3.60)
box("front", (14,.1,2.4), (6.3,4.95,1.2), WALL, SET, e); box("inner", (13,.1,2.4), (W+6.5,3.55,1.2), WALL, SET, e)
box("floor2", (14,3,.1), (7,4.25,-.052), FLOOR, SET, e); box("ceil2", (14,3,.1), (7,4.25,2.352), TRIM, SET, e); box("dark2", (.1,1.4,2.4), (13.3,4.25,1.2), DARK, SET, e)
for i in range(9):
    yy = 4.86 if i % 2 == 0 else 3.64; box("sconce", (.1,.1,.2), (1.5+i*1.15, yy, 1.78), (1,.8,.4), SET, e)
box("sconce", (.1,.1,.2), (-.2,4.86,1.78), (1,.8,.4), SET, e)
only(e, *RNG[n])
n = "S9_CURTAIN"                             # 짧은 통로 끝 벽에 문, 문에 암막커튼, 그 안은 빛 없는 검정
e = corridor(n, y0=-2, end=C9+.10, end_cap=False)
jw = W-DOOR
box("jambL", (jw,.2,2.4), (-DOOR-jw/2,C9+.06,1.2), WALL, SET, e); box("jambR", (jw,.2,2.4), (DOOR+jw/2,C9+.06,1.2), WALL, SET, e)
box("lintel", (2*DOOR,.2,.30), (0,C9+.06,2.25), WALL, SET, e)
for sx in (-1, 1): box("frame", (.05,.06,2.12), (sx*(DOOR+.02),C9-.06,1.06), BRASS, SET, e)
box("frame_top", (2*DOOR+.09,.06,.05), (0,C9-.06,2.12), BRASS, SET, e)
for sx in (-1, 1): box("sconce_door", (.1,.1,.2), (sx*(DOOR+.11),C9-.06,1.85), (1,.8,.4), SET, e)
wd = bpy.data.worlds.new("VOID"); wd.color = VOID; S.world = wd   # 문 안쪽에는 물체가 없다: 빛 없는 검정(배경색)
only(e, *RNG[n])

# ---------- 8컷 경로 (프리비즈7과 같음) ----------
def path8(q):                                 # 직진 → 오른쪽으로 꺾기 → 새 통로. (x, y, 진행각)
    L, R0 = 1.65, .70; y0 = 1.9; A = R0*math.pi/2
    if q < L: return 0.0, y0+q, 0.0
    if q < L+A:
        th = (q-L)/R0; return R0*(1-math.cos(th)), y0+L+R0*math.sin(th), th
    return R0+(q-L-A), y0+L+R0, math.pi/2

# ---------- 9컷 속도 곡선 ----------
def v9(t):
    if t < .25: return V
    if t < 1.5: return V*.5*(1+math.cos(math.pi*(t-.25)/1.25))
    if t < 2.125: return 0.0
    if t < 2.375: return .6*.5*(1-math.cos(math.pi*(t-2.125)/.25))
    return .6
def d9(t, N=400):                             # 이동 거리(적분)
    if t <= 0: return V*t
    h = t/N; return sum(v9((i+.5)*h) for i in range(N))*h
def lean9(t): return .04*sm(1.5,2.1,t)          # 멈춘 동안 몸이 앞으로 4cm

# ---------- 카메라 ----------
def cam_state(n, f):
    a, b = RNG[n]; t = (f-a)/24; ox, oy = ORG[n]
    if n == "S8_BEND":                        # 프리비즈7 8컷 그대로: 맞잡은 손을 조금 내려다본다(안내자 머리는 화면 밖)
        st = ((f+FOFF[n])/24)*V/.80*math.pi; bob = .024*abs(math.sin(st)); sw = .018*math.sin(st)
        dy, dp, ro = .5*math.sin(st+.6), .55*math.sin(2*st+.3), .9*math.sin(st)
        px8, py8, h8 = path8(V*t); yaw = math.degrees(path8(V*t+.62)[2]) + 5; p = -17
        return Vector((ox+px8+(sw-.16)*math.cos(h8), oy+py8-(sw-.16)*math.sin(h8), EYE+bob)), yaw+dy, p+dp, ro
    # S9_CURTAIN: 발 박자는 이동 거리에 묶인다(느려지면 걸음도 느려지고, 멈추면 흔들림이 숨 정도로 줄어든다)
    y = d9(t); r = v9(t)/V; st = y/.80*math.pi
    bob = .024*abs(math.sin(st))*r + .0025*math.sin(2*math.pi*.3*t); sw = .018*math.sin(st)*r
    calm = 1-r
    dy = .5*math.sin(st+.6)*r + .25*math.sin(2*math.pi*.31*t+1)*calm
    dp = .55*math.sin(2*st+.3)*r + .2*math.sin(2*math.pi*.27*t)*calm
    ro = .9*math.sin(st)*r + .2*math.sin(2*math.pi*.4*t)*calm
    x = -.04*sm(.5,1.5,t)
    yaw = 3 - 3*sm(.6,1.2,t) - 8*sm(2.15,2.9,t)   # 정면(안내자는 오른쪽 3분의 1). 머뭇거림 동안 안내자 쪽 그대로 → 다시 걸을 때 문 안쪽으로
    p = -14 + 15*sm(.55,1.15,t) + 1*sm(1.5,1.9,t) - 2*sm(2.15,2.9,t)
    return Vector((ox+x+sw, oy+y+lean9(t), EYE+bob)), yaw+dy, p+dp, ro
for n, a, b, lens in SHOTS:
    d = bpy.data.cameras.new(n); d.lens = lens; d.clip_start = .03; d.passepartout_alpha = .9
    o = bpy.data.objects.new(n, d); CAM.objects.link(o)
    for f in range(a-1, b+2):
        loc, yaw, p, ro = cam_state(n, f); o.location = loc
        o.rotation_euler = (math.pi/2+math.radians(p), math.radians(ro), -math.radians(yaw)); k(o,"location",f); k(o,"rotation_euler",f)
    S.timeline_markers.new(n, frame=a).camera = o
S.camera = bpy.data.objects["S8_BEND"]

# ---------- 안내자 ----------
COAT, SLEEVE, SKIN = (.30,.27,.24), (.13,.075,.05), (.8,.58,.46)
def limb(name, col, t=.1): return box(name, (t, 1, t), (0,0,0), col, LEAD)
def place(o, p, q, f):
    d = q-p; o.location = (p+q)/2; o.scale = (1, d.length, 1); o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Y","Z"); k(o,"location",f); k(o,"scale",f); k(o,"rotation_quaternion",f)
def lerp(p, q, g): return p*(1-g) + q*g
def mk_leader(n):
    ld = person("LEADER_"+n[:2], 0, 0, 1.80, COAT, math.pi, head=(.55,.42,.33), c=LEAD, w=.44)
    hd = next(o for o in ld.children if "_head" in o.name); box("hair", (.19,.21,.09), (0,.01,.10), (.12,.07,.04), LEAD, hd)
    box("collar", (.30,.24,.10), (0,0,1.50), (.24,.21,.18), LEAD, ld); return ld, hd

# 8컷: 프리비즈7과 같음. 먼저 모퉁이를 돈다. 돌아보지 않는다
n = "S8_BEND"; a, b = RNG[n]; ahead, side = 1.30, .10
ld, hd = mk_leader(n)
up, hand, me, mh = limb("leader_arm8", COAT, .12), limb("leader_hand8", SKIN, .085), limb("my_sleeve8", SLEEVE, .11), limb("my_hand8", SKIN, .075)
for f in range(a-1, b+2):
    c0, *_ = cam_state(n, f); t = (f-a)/24; ox, oy = ORG[n]; bx = Vector((c0.x, c0.y, 0)); st = ((f+FOFF[n])/24)*V/.80*math.pi
    tw = .09*math.sin(st+.4); rz, hz, hx = math.pi+tw, -.6*tw, 0.0
    lx, ly, lh = path8(V*t+1.42); rv = Vector((math.cos(lh), -math.sin(lh), 0))
    pos = Vector((ox+lx, oy+ly, .045*abs(math.sin(st)))) + rv*(.36+.025*math.sin(st)); rz = math.pi+tw-lh
    ld.location = pos; ld.rotation_euler = (0, .025*math.sin(st), rz); k(ld,"location",f); k(ld,"rotation_euler",f)
    hd.rotation_euler = (hx, 0, hz); k(hd,"rotation_euler",f)
    ch = math.atan2(lx-(c0.x-ox), ly-(c0.y-oy)); FW = Vector((math.sin(ch), math.cos(ch), 0)); RT = Vector((math.cos(ch), -math.sin(ch), 0))
    H = bx + FW*(.74+.02*math.sin(st*.5)) + RT*.20 + Vector((0,0,1.15+.018*math.sin(2*st)))
    R = Vector((math.cos(rz+math.pi), math.sin(rz+math.pi), 0)); sh = pos + R*.22 + Vector((0,0,1.34))
    dr = (sh-H).normalized(); place(hand, H-dr*.06, H+dr*.10, f); place(up, H+dr*.08, sh, f)
    m0 = bx + RT*.20+FW*.12+Vector((0,0,1.02)); dm = (H-m0).normalized(); place(me, m0, H-dm*.10, f); place(mh, H-dm*.11, H+dm*.02, f)
only(ld, a, b)
for o in (up, hand, me, mh): only(o, a, b)

# 9컷: 앞서 걷다 손을 놓고, 문 오른쪽에 서며 오른쪽 어깨 너머로 몸째 돌아 주인공을 마주한다.
# (머리와 어깨는 함께 돈다) 오른손으로 커튼 가장자리를 잡아 오른쪽으로 크게 걷고, 왼손은 가슴에, 살짝 허리 숙임 + 고개 까딱 + 고개로 어둠 쪽을 가리킴.
n = "S9_CURTAIN"; a, b = RNG[n]; ox, oy = ORG[n]
ld, hd = mk_leader(n)
up, hand, me, mh = limb("leader_arm9", COAT, .12), limb("leader_hand9", SKIN, .085), limb("my_sleeve9", SLEEVE, .11), limb("my_hand9", SKIN, .075)
up2, hand2 = limb("leader_armL9", COAT, .12), limb("leader_handL9", SKIN, .085)
STAND = Vector((ox+.32, oy+C9-.25, 0))        # 문 오른쪽 앞에 선다
G0, G1 = Vector((ox-DOOR+.04, oy+C9-.07, 1.30)), Vector((ox-.02, oy+C9-.12, 1.58))   # 커튼 왼쪽 가장자리를 잡아 → 오른쪽으로 걷으며 들어 올림
EDGE = {}                                     # 프레임별 커튼 왼쪽 가장자리 x
for f in range(a-1, b+2):
    c0, *_ = cam_state(n, f); t = (f-a)/24; bx = Vector((c0.x, c0.y, 0)); st = d9(t)/.80*math.pi; r = v9(t)/V
    walk = Vector((bx.x+.16+.045*math.sin(st)*r, bx.y+1.15+.07*math.sin(st*.5+1)*r, .045*abs(math.sin(st))*r))
    gs = sm(.45,1.05,t); pos = lerp(walk, STAND, gs)
    tw = .09*math.sin(st+.4)*(1-gs)
    face = yaw_to(c0.x-pos.x, c0.y-pos.y)
    gt = sm(.55,1.05,t); rz = (math.pi+tw)*(1-gt) + face*gt                    # 오른쪽 어깨 쪽으로 돌아 마주본다(머리와 어깨가 함께)
    hz = -.28*(sm(1.35,1.6,t) - sm(1.78,2.05,t))                             # 고개로 어둠 쪽을 가리킨다
    hx = .10*(sm(1.55,1.80,t) - sm(1.85,2.10,t)) + .03*sm(1.85,2.1,t)         # 고개 까딱
    bow = .09*sm(1.40,1.80,t) - .05*sm(1.90,2.20,t)                           # 허리 살짝 숙임(5°) 후 2°로
    ld.location = pos; ld.rotation_euler = (bow, .025*math.sin(st)*(1-gs), rz); k(ld,"location",f); k(ld,"rotation_euler",f)
    hd.rotation_euler = (hx, 0, hz); k(hd,"rotation_euler",f)
    FWD = Vector((math.sin(rz), -math.cos(rz), 0)); RGT = Vector((-math.cos(rz), -math.sin(rz), 0))
    shR = pos + RGT*.22 + FWD*.03*bow/.09 + Vector((0,0,1.34)); shL = pos - RGT*.22 + Vector((0,0,1.34))
    # 오른손: 맞잡은 손 → 놓음 → 커튼 가장자리 → 걷어 올림
    Hhold = bx + Vector((.12+.015*math.sin(st)*r, .74+.02*math.sin(st*.5)*r, 1.17+.018*math.sin(2*st)*r))
    Hfree = Hhold + Vector((.06, .30, .06))
    H = lerp(Hhold, Hfree, sm(.42,.60,t)); H = lerp(H, G0, sm(.60,.95,t)); H = lerp(H, G1, sm(.95,1.40,t))
    H += Vector((0, 0, .006*math.sin(2*math.pi*.5*t)))*sm(1.4,1.6,t)
    dr = (shR-H).normalized(); place(hand, H-dr*.06, H+dr*.10, f); place(up, H+dr*.08, shR, f)
    EDGE[f] = -DOOR if t < .95 else max(-DOOR, H.x-ox-.02)
    # 왼손: 늘어뜨림 → 가슴에
    Lhang = pos - RGT*.26 + Vector((0,0,.82)); Lchest = pos + FWD*.15 + Vector((0,0,1.25))
    HL = lerp(Lhang, Lchest, sm(1.25,1.60,t))
    dl = (shL-HL).normalized(); place(hand2, HL-dl*.05, HL+dl*.09, f); place(up2, HL+dl*.08, shL, f)
    # 내 손: 잡혀 있다가 놓이면 아래로 빠진다
    m0 = bx + Vector((.20,.12,1.02)); Mh = lerp(H if t < .42 else Hhold, bx + Vector((.20,.40,.80)), sm(.42,.75,t))
    if t < .42: Mh = H
    dm = (Mh-m0).normalized(); place(me, m0, Mh-dm*.10, f); place(mh, Mh-dm*.11, Mh+dm*.02, f)
only(ld, a, b)
for o in (up, hand, me, mh, up2, hand2): only(o, a, b)
# 커튼: 세로 주름 상자 10개. 왼쪽 가장자리가 안내자 손을 따라 오른쪽으로 모인다(문 오른쪽 끝은 고정)
NF = 10
folds = [box(f"curtain{i}", (1,1,2.10), (0,0,0), CURT, SET) for i in range(NF)]
for f in range(a-1, b+2):
    L0 = EDGE[f]; wdt = (DOOR-L0)/NF; squeeze = 1 + 1.6*(1 - (DOOR-L0)/(2*DOOR))
    for i, o in enumerate(folds):
        dep = (.035 if i % 2 else .075)*squeeze
        o.location = (ox+L0+wdt*(i+.5), oy+C9-.02-dep/2, 1.05); o.scale = (wdt*1.02, dep, 1); k(o,"location",f); k(o,"scale",f)
for o in folds: only(o, a, b)

# ---------- 블러 인물 ----------
BLUR = (.36,.16,.46)
def ghost(name, n, h, yaw=math.pi): return person("BLUR_"+name, *ORG[n], h, BLUR, yaw, head=BLUR, face=False)
n = "S8_BEND"; a, b = RNG[n]                 # 프리비즈7과 같음: 꺾은 뒤의 통로에도 앞서 걷는 블러 인물들
for i,(x,yy,h) in enumerate(((.80,4.50,1.80),(1.20,4.02,1.86),(1.65,4.35,1.78),(3.6,4.5,1.84),(4.1,4.0,1.80),(4.4,4.3,1.90),(4.9,4.65,1.86),(5.2,4.05,1.9))):
    g = ghost(f"bend{i}", n, h, math.pi/2); ox, oy = ORG[n]
    for f in range(a-1,b+2):
        t = (f-a)/24; st = t*5.2+i*1.7
        g.location = (ox+x+1.3+1.2*t+(.25*t if i < 3 else 0), oy+yy+.025*math.sin(st), .02*abs(math.sin(st))); g.rotation_euler.z = math.pi/2+.12*math.sin(st); k(g,"location",f); k(g,"rotation_euler",f)
    only(g,a,b)
n = "S9_CURTAIN"; a, b = RNG[n]               # 컷 시작에 왼쪽 가장자리를 흐리게 스쳐 나가는 한 명(통로가 휑하지 않게)
g = ghost("pass_S9", n, 1.76, 0.0)
for f in range(a-1,b+2):
    t = (f-a)/24; c0, yaw, *_ = cam_state(n, f); q = sm(0, .6, t); d = 1.5-1.15*q; ang = math.radians(yaw - (20 + 32*q))
    g.location = (c0.x+d*math.sin(ang), c0.y+d*math.cos(ang), 0); k(g,"location",f)
only(g, a, a+round(.65*24))
g = ghost("pass2_S9", n, 1.82, 0.0)            # 오른쪽 가장자리로 스쳐 나가는 한 명(안내자가 비켜서기 전에 빠진다)
for f in range(a-1,b+2):
    t = (f-a)/24; c0, yaw, *_ = cam_state(n, f); q = sm(.05, .55, t); d = 1.6-1.2*q; ang = math.radians(yaw + (18 + 30*q))
    g.location = (c0.x+d*math.sin(ang), c0.y+d*math.cos(ang), 0); k(g,"location",f)
only(g, a, a+round(.6*24))

# ---------- 초점 ----------
S.display.shading.use_dof = True
for n,(a,b) in RNG.items():
    cd = bpy.data.cameras[n]; cd.dof.use_dof = True; cd.dof.aperture_fstop = .3 if n == "S8_BEND" else .9
    for f in range(a-1,b+2):
        if n == "S8_BEND": cd.dof.focus_distance = 1.0
        else:
            c0 = cam_state(n, f)[0]; ldp = bpy.data.objects["LEADER_S9"]; S.frame_set(f)
            cd.dof.focus_distance = max(.5, (ldp.matrix_world.translation + Vector((0,0,1.4)) - c0).length)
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
S.render.filepath = "//previz8.mp4"
for sc in bpy.data.screens:
    for ar in sc.areas:
        if ar.type == "VIEW_3D":
            sp = ar.spaces.active; sp.region_3d.view_perspective = "CAMERA"; sp.shading.type = "SOLID"; look(sp.shading); sp.overlay.show_relationship_lines = False
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "previz8.blend"))
