"""복도POV 8초 8컷 프리비즈. 다시 실행하면 pov_previz.blend를 덮어쓴다.
blender -b --factory-startup --python make_pov_previz.py"""
import bpy, math, os, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)
bpy.ops.wm.read_factory_settings()
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
S = bpy.context.scene; S.name = "PovPreviz"
S.render.fps = 24; S.frame_start, S.frame_end = 1, 192
S.render.resolution_x, S.render.resolution_y = 1920, 1080
V = 2.3            # 걷는 속도 m/s
EYE = 1.50         # 160cm 여자의 눈높이
W = .95            # 통로 반폭
def cam_y(f): return (f - 1) / 24 * V
# 이름, 시작, 끝, 렌즈, yaw(오른쪽 +), pitch, 초점거리 함수
SHOTS = [("S1_RUSH",1,24),("S2_MAN",25,50),("S3_SHOULDER",51,64),("S4_LEFT_PAIR",65,92),
         ("S5_GLASS",93,110),("S6_RIGHT_PAIR",111,136),("S7_SQUEEZE",137,156),("S8_BEND",157,192)]
RNG = {n: (a, b) for n, a, b in SHOTS}

def coll(n):
    c = bpy.data.collections.new(n); S.collection.children.link(c); return c
SET, CHAR, CROWD, CAM = coll("01_SET"), coll("02_PEOPLE"), coll("03_CROWD"), coll("04_CAMERAS")
MATS = {}
def mat(name, col, rough=.8, emit=0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.diffuse_color = (*col, 1)
    if m.node_tree is None: m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m; return m
def mesh(name, v, f, m, c, parent=None, smooth=True):
    d = bpy.data.meshes.new(name); d.from_pydata(v, [], f); d.update(); d.materials.append(m)
    if smooth: d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
    o = bpy.data.objects.new(name, d); c.objects.link(o); o.parent = parent; return o
def empty(name, c, loc=(0,0,0), parent=None):
    o = bpy.data.objects.new(name, None); c.objects.link(o); o.location = loc; o.parent = parent
    o.empty_display_size = .1; return o
def box(name, size, loc, m, c=SET, parent=None):
    x, y, z = (s/2 for s in size)
    v = [(a*x,b*y,d*z) for a in (-1,1) for b in (-1,1) for d in (-1,1)]
    o = mesh(name, v, [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], m, c, parent, False)
    o.location = loc; return o
def ell(name, r, loc, m, c, parent=None, n=20, k=12):
    v = [(0,0,-r[2])]; f = []
    for i in range(1, k):
        t = math.pi*i/k - math.pi/2
        v += [(r[0]*math.cos(t)*math.cos(2*math.pi*j/n), r[1]*math.cos(t)*math.sin(2*math.pi*j/n), r[2]*math.sin(t)) for j in range(n)]
    v.append((0,0,r[2])); top = len(v)-1
    f += [(0, 1+(j+1)%n, 1+j) for j in range(n)]
    for i in range(k-2):
        a = 1+i*n; f += [(a+j, a+(j+1)%n, a+n+(j+1)%n, a+n+j) for j in range(n)]
    a = 1+(k-2)*n; f += [(a+j, a+(j+1)%n, top) for j in range(n)]
    o = mesh(name, v, f, m, c, parent); o.location = loc; return o
def loft(name, rings, m, c, parent=None, n=24):
    v, f = [], []
    for z, cx, cy, rx, ry in rings:
        v += [(cx+rx*math.cos(2*math.pi*j/n), cy+ry*math.sin(2*math.pi*j/n), z) for j in range(n)]
    for i in range(len(rings)-1):
        f += [(i*n+j, i*n+(j+1)%n, (i+1)*n+(j+1)%n, (i+1)*n+j) for j in range(n)]
    f += [tuple(range(n))[::-1], tuple(range(len(v)-n, len(v)))]
    return mesh(name, v, f, m, c, parent)
def tube(name, pts, rad, m, c, parent=None, n=14):
    v, f = [], []; pts = [Vector(p) for p in pts]
    for i, p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)] - pts[max(i-1,0)]).normalized()
        q = d.to_track_quat("Z", "Y")
        v += [tuple(p + q @ Vector((rad[i]*math.cos(2*math.pi*j/n), rad[i]*math.sin(2*math.pi*j/n), 0))) for j in range(n)]
    for i in range(len(pts)-1):
        f += [(i*n+j, i*n+(j+1)%n, (i+1)*n+(j+1)%n, (i+1)*n+j) for j in range(n)]
    f += [tuple(range(n))[::-1], tuple(range(len(v)-n, len(v)))]
    return mesh(name, v, f, m, c, parent)

# ---------- 세트 ----------
PLASTER = mat("plaster", (.62,.50,.35)); WOOD = mat("wood", (.14,.07,.035), .45)
BRASS = mat("brass", (.5,.33,.12), .35); LAMP = mat("lamp", (1,.62,.26), .5, 9)
NICHE = mat("niche", (.34,.26,.17)); PIC = mat("picture", (.06,.05,.045)); CEIL = mat("ceiling", (.3,.23,.16))
def lamp(x, y, z, side_axis="x", s=1, power=7.5, with_light=True):
    """벽등: s = 벽에서 안쪽으로 향하는 방향"""
    off = Vector((s*.1, 0, 0)) if side_axis == "x" else Vector((0, s*.1, 0))
    p = Vector((x, y, z)) + off
    box("sconce_arm", (.1 if side_axis=="x" else .03, .03 if side_axis=="x" else .1, .03), Vector((x,y,z-.1))+off*.5, BRASS)
    loft("sconce_shade", [(p.z-.08,p.x,p.y,.02,.02),(p.z,p.x,p.y,.034,.034),(p.z+.05,p.x,p.y,.045,.045)], LAMP, SET)
    if with_light:
        L = bpy.data.lights.new("sconce", "POINT"); L.energy = power; L.color = (1,.67,.36); L.shadow_soft_size = .12
        o = bpy.data.objects.new("sconce_light", L); SET.objects.link(o); o.location = p + off*1.2 + Vector((0,0,.12))
Y0, Y1 = -3, 30; YM, YL = (Y0+Y1)/2, Y1-Y0
box("floor", (2*W+.4, YL, .1), (0, YM, -.05), WOOD)
box("ceiling", (2*W+.4, YL, .1), (0, YM, 2.35), CEIL)
for i in range(14):   # 낮은 아치 보: 천장과 먼 쪽을 가린다
    box("beam", (2*W, .22, .5), (0, -1.2+i*2.4, 2.17), PLASTER)
for s in (-1, 1):
    box("wall", (.2, YL, 2.8), (s*(W+.1), YM, 1.4), PLASTER)
    box("rail", (.03, YL, .05), (s*(W-.015), YM, .95), PLASTER)
    for i in range(20):
        y = -2 + i*1.6 + (.8 if s > 0 else 0)
        lamp(s*W, y, 1.73, "x", -s, with_light=True)
        if i % 2: box("frame", (.03,.34,.44), (s*(W-.015), y+.8, 1.62), BRASS); box("pic", (.034,.27,.37), (s*(W-.016), y+.8, 1.62), PIC)
        else:
            box("niche", (.012,.5,1.5), (s*(W-.005), y+.8, 1.0), NICHE)
            n = ell("niche_top", (.006,.25,.25), (s*(W-.005), y+.8, 1.75), NICHE, SET)
# S8: 더 좁고 어두운 꺾인 통로 (x=50 부근)
X8, w8 = 50, .62; OUT = .45+.9+w8
DARK = mat("plaster_dark", (.30,.22,.14))
box("b_floor", (14, 14, .1), (X8+3, 0, -.05), WOOD); box("b_ceil", (14, 14, .1), (X8+3, 0, 2.5), CEIL)
box("b_left", (.2, 8, 2.6), (X8-w8-.1, OUT-4, 1.3), DARK)
box("b_outer", (9, .2, 2.6), (X8-w8+4.5, OUT+.1, 1.3), DARK)
box("b_inner", (8, 6, 2.6), (X8+w8+4, OUT-2*w8-3, 1.3), DARK)
for x in (.6, 2.0, 3.4, 4.8): lamp(X8+x, OUT, 1.75, "y", -1, 4)
for x in (1.5, 2.9, 4.2): lamp(X8+x, OUT-2*w8, 1.75, "y", 1, 4)
lamp(X8-w8, .4, 1.75, "x", 1, 4)

# ---------- 인물 ----------
SKIN = {"l": mat("skin_l", (.72,.47,.34), .55), "m": mat("skin_m", (.42,.23,.14), .55), "d": mat("skin_d", (.10,.052,.035), .5)}
EYEW, EYEB, LIP = mat("eye_white", (.8,.78,.74), .3), mat("eye", (.015,.01,.008), .2), mat("lip", (.45,.16,.13), .5)
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def person(name, x, y, h, top, hair, skin="l", style="short", yaw=0, bottom=None, coat=True, arms="down", c=CHAR, face=True, broad=1):
    r = empty(name, c, (x, y, 0)); r.scale = (h/1.71,)*3; r.rotation_euler.z = yaw
    b = empty(name+"_body", c, parent=r); bottom = bottom or top; sk = SKIN[skin]; w = broad
    lo = [(.45,0,0,.23*w,.16),(.75,0,0,.21*w,.15)] if coat else [(.82,0,0,.17*w,.125),(.92,0,0,.175*w,.125)]
    loft(name+"_torso", lo+[(1.0,0,0,.17*w,.125),(1.12,0,0,.165*w,.12),(1.28,0,0,.195*w,.135),(1.38,0,0,.195*w,.12),(1.43,0,0,.165*w,.10),(1.465,0,.005,.1,.075),(1.485,0,.005,.07,.065)], top, c, b)
    for s in (-1, 1):
        tube(f"{name}_leg{s}", [(s*.09,0,.9),(s*.09,-.01,.5),(s*.09,0,.06)], [.095,.07,.05], bottom, c, b)
        if arms == "glass" and s == -1 or arms == "both": pts = [(s*.185*w,0,1.39),(s*.25*w,.02,1.14),(s*.15,-.22,1.2)]
        else: pts = [(s*.185*w,0,1.39),(s*.245*w,.02,1.12),(s*.235*w,-.06,.88)]
        tube(f"{name}_arm{s}", pts, [.07,.056,.042], top, c, b)
        ell(f"{name}_sh{s}", (.075,.075,.07), pts[0], top, c, b); ell(f"{name}_el{s}", (.057,)*3, pts[1], top, c, b)
        ell(f"{name}_hand{s}", (.04,.05,.05), pts[2], sk, c, b)
        if s == -1 and arms in ("glass","both"): glass(name+"_glass", (pts[2][0], pts[2][1]-.03, pts[2][2]+.06), c, b)
    tube(name+"_neck", [(0,.01,1.44),(0,0,1.56)], [.056,.052], sk, c, b)
    hd = empty(name+"_head", c, (0,0,1.475), b)
    ell(name+"_skull", (.076,.094,.095), (0,.005,.145), sk, c, hd); ell(name+"_jaw", (.06,.07,.085), (0,-.025,.085), sk, c, hd)
    if face:
        ell(name+"_nose", (.013,.02,.026), (0,-.094,.112), sk, c, hd, 10, 8)
        ell(name+"_lips", (.024,.01,.009), (0,-.091,.066), LIP, c, hd, 10, 8)
        for s in (-1,1):
            ell(f"{name}_ew{s}", (.015,.009,.008), (s*.031,-.081,.132), EYEW, c, hd, 10, 8)
            ell(f"{name}_ep{s}", (.0075,.006,.0078), (s*.031,-.087,.132), EYEB, c, hd, 10, 8)
            ell(f"{name}_br{s}", (.019,.007,.004), (s*.031,-.083,.156), hair, c, hd, 10, 6)
    ell(name+"_hair", (.087,.098,.092), (0,.024,.172), hair, c, hd)
    if style in ("wavy","long"):
        n = .02 if style == "wavy" else -.26
        for s in (-1,1):
            tube(f"{name}_lock{s}", [(s*.055,.0,.205),(s*.078,.005,.15),(s*.084,.025,.05),(s*.08,.05,n)], [.012,.028,.034,.016], hair, c, hd)
        loft(name+"_back", [(n,0,.075,.075,.035),(.0,0,.07,.085,.045),(.1,0,.055,.088,.06),(.2,0,.04,.075,.06)], hair, c, hd)
    return {"root": r, "body": b, "head": hd, "c": c, "name": name}
GOLD = mat("champagne", (.9,.55,.15), .15, .5); GLASS = mat("glass", (.75,.7,.62), .1)
def glass(name, loc, c, parent):
    g = empty(name, c, loc, parent)
    loft(name+"_bowl", [(.06,0,0,.008,.008),(.09,0,0,.024,.024),(.17,0,0,.029,.029)], GOLD, c, g, 14)
    loft(name+"_rim", [(.17,0,0,.029,.029),(.215,0,0,.027,.027)], GLASS, c, g, 14)
    loft(name+"_stem", [(-.02,0,0,.03,.03),(-.015,0,0,.004,.004),(.06,0,0,.005,.005)], GLASS, c, g, 12); return g
def family(o):
    out = [o]
    for ch in o.children: out += family(ch)
    return out
def only(o, a, b):
    """a~b 프레임에서만 보이게"""
    for ob in family(o):
        for f, hid in ((0, a > 1), (a, False), (b+1, True)):
            if a == 1 and f == 0: f, hid = 0, False
            ob.hide_render = ob.hide_viewport = hid
            ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)
def k(o, path, f): o.keyframe_insert(path, frame=f)

HB, HBK, HCH = mat("hair_brown",(.09,.045,.022),.5), mat("hair_black",(.012,.01,.009),.45), mat("hair_chestnut",(.2,.09,.04),.5)
NAVY, BLACK, HOUND = mat("navy_puffer",(.022,.03,.065),.5), mat("black_coat",(.02,.018,.018)), mat("houndstooth",(.30,.21,.14))
FUR, RED, GREY = mat("fur",(.5,.31,.12)), mat("red_turtle",(.5,.02,.02)), mat("grey_coat",(.085,.085,.09),.6)
BLUE, CREAM, JEAN = mat("blue_satin",(.3,.46,.68),.35), mat("cream",(.64,.53,.39)), mat("jean",(.06,.1,.18))
WHITE, SHADES = mat("white_frill",(.8,.76,.68)), mat("shades",(.008,.008,.008),.15)

def look_yaw(x, y, f):  # (x,y)에서 f프레임의 카메라를 보는 yaw
    return yaw_to(0 - x, cam_y(f) - y)
D0 = 4.25   # 인물 컷 시작 거리
# S2 긴 머리 남자: 오른쪽 벽, 샴페인
a, b = RNG["S2_MAN"]; my = cam_y(a)+D0
man = person("MAN_LONGHAIR", .56, my, 1.84, NAVY, HB, "l", "wavy", yaw=-.55, coat=False, arms="glass", bottom=BLACK, broad=1.15)
loft("man_collar", [(1.42,0,0,.11,.095),(1.47,0,0,.092,.085),(1.49,0,0,.088,.08)], NAVY, CHAR, man["body"])
only(man["root"], a, b)
# 앞을 보다가 → 눈 마주침 → 살짝 끄덕
for f, yw, px in ((a-1,-.35,0),(a+3,-.2,0),(a+8,.25,0),(a+13,.38,.07),(a+18,.40,.0),(b+1,.36,0)):
    man["head"].rotation_euler = (px, 0, yw); k(man["head"], "rotation_euler", f)
# S4 왼쪽 쌍: 짧은 머리(앞, 잘림·흐림) + 곱슬머리(메인)
a, b = RNG["S4_LEFT_PAIR"]; py = cam_y(a)+D0
curly = person("WOMAN_CURLY", -.44, py, 1.70, HOUND, HBK, "m", "long", yaw=-.75, coat=False, bottom=JEAN, arms="down")
loft("curly_fur", [(1.385,0,0,.185,.135),(1.43,0,0,.165,.125),(1.475,0,0,.10,.09)], FUR, CHAR, curly["body"])
loft("curly_frill", [(1.44,0,0,.07,.07),(1.49,0,0,.066,.064)], WHITE, CHAR, curly["body"])
shortw = person("WOMAN_SHORT", -.72, py-.42, 1.74, BLACK, HBK, "d", "short", yaw=yaw_to(.6,.42), arms="both")
loft("short_red", [(1.43,0,0,.085,.08),(1.5,0,0,.062,.06)], RED, CHAR, shortw["body"])
for p in (curly, shortw): only(p["root"], a, b)
for f, yw, px in ((a-1,.0,0),(a+5,.05,0),(a+10,.72,.0),(a+15,.95,.08),(a+20,1.0,0),(b+1,.75,0)):
    curly["head"].rotation_euler = (px, 0, yw); k(curly["head"], "rotation_euler", f)
for f, px in ((a-1,0),(a+9,.06),(a+18,-.02),(b+1,.05)):
    shortw["head"].rotation_euler.x = px; k(shortw["head"], "rotation_euler", f)
# S6 오른쪽 쌍: 서로만 본다 (카메라 안 봄)
a, b = RNG["S6_RIGHT_PAIR"]; qy = cam_y(a)+D0
shade = person("WOMAN_SHADES", .36, qy, 1.72, GREY, HCH, "l", "long", yaw=yaw_to(.34,-.1), arms="glass")
loft("shade_shirt", [(1.30,0,-.075,.06,.075),(1.43,0,-.04,.065,.07),(1.47,0,0,.07,.066)], BLUE, CHAR, shade["body"])
for s in (-1,1): ell(f"shade_lens{s}", (.025,.008,.016), (s*.032,-.096,.128), SHADES, CHAR, shade["head"], 12, 8)
tall = person("MAN_TALL", .74, qy-.14, 1.88, CREAM, HBK, "d", "short", yaw=yaw_to(-.34,.1), coat=False, bottom=GREY, arms="glass", broad=1.08)
for p in (shade, tall): only(p["root"], a, b)
for f, t, w2 in ((a-1,0,0),(a+7,.09,-.04),(a+13,-.03,.06),(a+19,.08,.0),(b+1,.0,-.05)):
    tall["head"].rotation_euler.x = t; k(tall["head"], "rotation_euler", f)
    shade["head"].rotation_euler.x = w2; k(shade["head"], "rotation_euler", f)

# 얼굴이 읽히도록 인물 앞에 은은한 빛
for nm, x, y in (("fill_man", .1, my-1.3), ("fill_left", .05, py-1.3), ("fill_right", .2, qy-1.2)):
    L = bpy.data.lights.new(nm, "POINT"); L.energy = 9; L.color = (1,.72,.45); L.shadow_soft_size = .3
    o = bpy.data.objects.new(nm, L); SET.objects.link(o); o.location = (x, y, 1.95)
# ---------- 블러 군중 ----------
CC = [mat(f"crowd{i}", col) for i, col in enumerate([(.07,.05,.04),(.13,.10,.075),(.05,.055,.075),(.11,.045,.035),(.16,.14,.11),(.045,.05,.04)])]
HAIRS = [HB, HBK, HCH]; cnt = 0
def guest(shot, x, d, v, away=True, h=None, vx=0, col=None, arms="down", base=None, axis="y", yaw=None):
    """d = 컷 시작 때 카메라 앞 거리, v = 전진 속도(+면 같은 방향)"""
    global cnt; cnt += 1
    a, b = RNG[shot]; h = h or random.uniform(1.66, 1.86)
    if yaw is None: yaw = math.pi if away else 0
    p = person(f"g{cnt:02d}_{shot[:2]}", 0, 0, h, CC[col if col is not None else cnt % 6], HAIRS[cnt % 3],
               random.choice("llmd"), random.choice(["short","wavy","long"]), yaw=yaw, c=CROWD, face=not away, arms=arms, coat=cnt % 3 != 0)
    ph = random.uniform(0, 6.28)
    for f in range(a-1, b+3):
        t = (f-a)/24; pos = base or (0, cam_y(a))
        if axis == "y": p["root"].location = (pos[0]+x+vx*t, pos[1]+d+v*t, .022*abs(math.sin(ph+t*9)))
        else: p["root"].location = (pos[0]+d+v*t, pos[1]+x+vx*t, .022*abs(math.sin(ph+t*9)))
        p["root"].rotation_euler.z = yaw + .06*math.sin(ph+t*9)
        k(p["root"], "location", f); k(p["root"], "rotation_euler", f)
    only(p["root"], a, b); return p
for n, a, b in SHOTS[:-1]:   # 통로가 꺾인 것처럼 막는 벽 (컷마다 9m 앞)
    e = empty("END_"+n, CROWD, (0, cam_y(a)+9, 0))
    box("endwall", (2*W, .1, 2.3), (0,0,1.15), DARK, CROWD, e); only(e, a, b)
# 앞을 막는 뒷모습들: 복도 끝이 절대 안 보이게
for n, _, _ in SHOTS[:-1]:
    for x, d in ((-.62,6.2),(-.2,5.5),(.22,6.0),(.62,5.6),(-.42,7.3),(.02,7.1),(.44,7.5)):
        if n == "S2_MAN" and x > .4 and d < 7: d += 1.4
        if n == "S4_LEFT_PAIR" and x < -.4 and d < 7: d += 1.4
        if n == "S6_RIGHT_PAIR" and x > .4 and d < 7: d += 1.4
        guest(n, x + random.uniform(-.06,.06), d, 1.5)
guest("S1_RUSH", .33, 2.1, .5, col=1); guest("S1_RUSH", -.34, 2.9, .5, col=3); guest("S1_RUSH", .36, 4.0, .6, col=4); guest("S1_RUSH", -.40, 4.6, .9, col=2)
guest("S3_SHOULDER", .62, 1.25, 1.3, vx=-2.0, h=1.70, col=4, yaw=math.pi/2+math.pi); guest("S3_SHOULDER", .5, 3.2, .7, col=1); guest("S3_SHOULDER", -.45, 3.9, .9, col=3)
guest("S5_GLASS", -.36, 2.4, .6, col=3); guest("S5_GLASS", .40, 3.0, -.4, away=True, col=1); guest("S5_GLASS", -.4, 4.4, .6, col=4)
guest("S7_SQUEEZE", .31, 2.5, .4, col=4); guest("S7_SQUEEZE", -.31, 2.7, .45, col=1); guest("S7_SQUEEZE", .42, 4.3, .8, col=2); guest("S7_SQUEEZE", -.42, 4.5, .8, col=3)
# S5 스쳐 가는 샴페인 잔 (손 + 잔)
a, b = RNG["S5_GLASS"]; g = empty("PASSING_GLASS", CROWD); glass("pg", (0,0,0), CROWD, g)
ell("pg_hand", (.045,.055,.045), (.02,0,.02), SKIN["l"], CROWD, g); tube("pg_arm", [(.03,0,0),(.16,.04,-.12),(.32,.06,-.24)], [.04,.052,.07], CC[1], CROWD, g)
for f in (a-1, b+2): g.location = (.17, cam_y(a)+2.15 - .25*(f-a)/24, 1.40); k(g, "location", f)
only(g, a, b)
# S8 꺾인 통로의 실루엣
pos = (X8, OUT-w8)
for x, d, v in ((.3,1.9,.3),(-.3,2.5,.5),(.05,3.4,.7),(-.35,3.9,.8),(.35,4.1,.8),(0,4.8,.9),(-.25,5.3,.9),(.28,5.4,.9)):
    guest("S8_BEND", x, d, v, base=pos, axis="x", yaw=-math.pi/2 + math.pi, col=[0,2,5][cnt % 3])
# 꺾이는 동안 바깥벽을 따라 먼저 스쳐 가는 사람들
for x, d, v in ((.36,-.42,1.5),(.34,.12,1.6),(.36,.75,1.4)):
    guest("S8_BEND", x, d, v, base=pos, axis="x", yaw=math.pi/2, col=cnt % 6)
lamp(X8-.15, OUT, 1.72, "y", -1, 4); lamp(X8+1.25, OUT, 1.6, "y", -1, 3, False)

# ---------- 카메라 ----------
LENS = {"S1_RUSH":135,"S2_MAN":100,"S3_SHOULDER":135,"S4_LEFT_PAIR":100,"S5_GLASS":135,"S6_RIGHT_PAIR":100,"S7_SQUEEZE":135,"S8_BEND":85}
AIM = {"S1_RUSH":(0,0),"S2_MAN":(7.6,1.9),"S3_SHOULDER":(1.5,-.5),"S4_LEFT_PAIR":(-7.2,.5),"S5_GLASS":(1,-.5),"S6_RIGHT_PAIR":(8,1.6),"S7_SQUEEZE":(0,.5),"S8_BEND":(0,0)}
FOC = {"S1_RUSH":None,"S2_MAN":my,"S3_SHOULDER":None,"S4_LEFT_PAIR":py,"S5_GLASS":None,"S6_RIGHT_PAIR":qy,"S7_SQUEEZE":None,"S8_BEND":None}
def path8(s):  # 직진 1.0 → 반지름 .9 우회전 90° → 직진
    R = .9; arc = R*math.pi/2
    if s < .45: return X8, s, 0
    if s < .45+arc:
        t = (s-.45)/R; return X8+R*(1-math.cos(t)), .45+R*math.sin(t), t
    return X8+R+(s-.45-arc), .45+R, math.pi/2
for n, a, b in SHOTS:
    d = bpy.data.cameras.new(n); d.lens = LENS[n]; d.dof.use_dof = True; d.dof.aperture_fstop = 2.2 if FOC[n] else 2.8; d.clip_start = .02
    o = bpy.data.objects.new(n, d); CAM.objects.link(o)
    for f in range(a-1, b+3):
        t = (f-1)/24; st = t*V/.80*math.pi          # 한 걸음 .8m
        bob, sway = .017*abs(math.sin(st))-.009, .017*math.sin(st)
        amp = 135/LENS[n] if n != "S8_BEND" else 1.2
        dy = math.radians(.22*math.sin(st+.6)+.10*math.sin(t*5.1)); dp = math.radians(.30*math.sin(2*st+.4)+.08*math.sin(t*7.7)); ro = math.radians(.7*math.sin(st+.3))
        if n == "S8_BEND":
            x, y, th = path8((f-a)/24*V); x += sway*math.cos(th); y -= sway*math.sin(th)
            lead = path8((f-a)/24*V+.28)[2]         # 시선이 몸보다 살짝 먼저 돈다
            o.location = (x, y, EYE+bob); yaw = -lead + dy*amp; pitch = dp*amp
        else:
            o.location = (sway, cam_y(f), EYE+bob); yaw = -math.radians(AIM[n][0]) + dy*amp; pitch = math.radians(AIM[n][1]) + dp*amp
        o.rotation_euler = (math.pi/2+pitch, ro, yaw)
        k(o, "location", f); k(o, "rotation_euler", f)
        d.dof.focus_distance = max(.6, FOC[n]-cam_y(f)) if FOC[n] else (1.9 if n != "S8_BEND" else 1.7)
        d.dof.keyframe_insert("focus_distance", frame=f)
    S.timeline_markers.new(n, frame=a).camera = o
S.camera = bpy.data.objects["S1_RUSH"]
for act in bpy.data.actions:
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    ip = "CONSTANT" if "hide" in fc.data_path else ("BEZIER" if "_head" in act.name else "LINEAR")
                    for kp in fc.keyframe_points: kp.interpolation = ip

# ---------- 렌더 ----------
w = bpy.data.worlds.new("w"); S.world = w
if w.node_tree is None: w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (.9,.6,.35,1); bg.inputs[1].default_value = .03
engines = [e.identifier for e in type(S.render).bl_rna.properties["engine"].enum_items]
S.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines or True else engines[0]
S.eevee.taa_render_samples = 48
S.render.use_motion_blur = True; S.render.motion_blur_shutter = .6
try: S.eevee.bokeh_max_size = 160
except AttributeError: pass
S.view_settings.view_transform = "AgX"; S.view_settings.exposure = .65
S.render.image_settings.media_type = "VIDEO"; S.render.image_settings.file_format = "FFMPEG"
S.render.ffmpeg.format, S.render.ffmpeg.codec, S.render.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
S.render.filepath = "//pov_previz.mp4"
for sc in bpy.data.screens:
    for ar in sc.areas:
        if ar.type == "VIEW_3D":
            sp = ar.spaces.active; sp.region_3d.view_perspective = "CAMERA"
            sp.shading.type = "SOLID"; sp.shading.color_type = "MATERIAL"; sp.overlay.show_relationship_lines = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "pov_previz.blend"))
