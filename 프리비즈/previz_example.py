"""프리비즈 예제: 골목 10초 3컷. 실행하면 장면(.blend)을 새로 만든다.
blender -b --factory-startup --python previz_example.py"""
import bpy, math, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings()
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
S = bpy.context.scene
S.name = "Previz"
S.render.fps = 24
S.frame_start, S.frame_end = 1, 240
S.render.resolution_x, S.render.resolution_y = 1920, 1080
S.render.resolution_percentage = 100

def coll(name):
    c = bpy.data.collections.new(name); S.collection.children.link(c); return c
SET, CHAR, CAM = coll("01_SET"), coll("02_CHARACTERS"), coll("03_CAMERAS")

def box(name, c, size, loc, color, parent=None):
    x, y, z = (s / 2 for s in size)
    v = [(a*x, b*y, d*z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    f = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    m = bpy.data.meshes.new(name); m.from_pydata(v, [], f); m.update()
    o = bpy.data.objects.new(name, m); c.objects.link(o)
    o.location, o.color, o.parent = loc, (*color, 1), parent
    return o

def empty(name, c, loc, parent=None, size=.1):
    o = bpy.data.objects.new(name, None); c.objects.link(o)
    o.location, o.parent, o.empty_display_size = loc, parent, size
    return o

# ---------- 세트 ----------
box("Ground", SET, (40, 60, .2), (0, 5, -.1), (.6, .6, .62))
box("Road", SET, (6, 60, .02), (0, 5, .005), (.45, .46, .48))
for side in (-1, 1):
    for i in range(6):
        h = 5 + (i * 37 + (side + 1) * 13) % 5
        box(f"Building_{'L' if side<0 else 'R'}{i}", SET, (4, 6.6, h),
            (side * 7.2, -10 + i * 7, h / 2), (.75 + .05 * (i % 3), .78, .8))
for i in range(4):
    y = -6 + i * 7
    box(f"Lamp_{i}", SET, (.12, .12, 4), (-3.6, y, 2), (.15, .15, .17))
    box(f"LampHead_{i}", SET, (.9, .2, .1), (-3.2, y, 4), (.95, .85, .5))
box("Crate_A", SET, (1, 1, 1), (-4.3, 3, .5), (.5, .36, .22))
box("Crate_B", SET, (.8, .8, .8), (-4.3, -1, .4), (.5, .36, .22))

# ---------- 마네킹 (키 약 1.75m, 정면 = -Y) ----------
def person(name, loc, color, dark):
    r = empty(name, CHAR, loc, size=.5)
    hips = empty(name+"_hips", CHAR, (0, 0, .92), r)
    box(name+"_pelvis", CHAR, (.32, .2, .18), (0, 0, 0), dark, hips)
    box(name+"_torso", CHAR, (.42, .24, .52), (0, 0, .36), color, hips)
    box(name+"_neck", CHAR, (.11, .11, .1), (0, 0, .65), color, hips)
    box(name+"_head", CHAR, (.19, .22, .25), (0, 0, .77), color, hips)
    box(name+"_nose", CHAR, (.05, .06, .06), (0, -.13, .76), dark, hips)
    j = {"root": r, "hips": hips}
    for s, k in ((-1, "R"), (1, "L")):
        t = j["leg"+k] = empty(f"{name}_leg{k}", CHAR, (s*.1, 0, -.04), hips)
        box(f"{name}_thigh{k}", CHAR, (.16, .17, .44), (0, 0, -.22), dark, t)
        n = j["knee"+k] = empty(f"{name}_knee{k}", CHAR, (0, 0, -.43), t)
        box(f"{name}_shin{k}", CHAR, (.13, .14, .42), (0, 0, -.2), dark, n)
        box(f"{name}_foot{k}", CHAR, (.12, .28, .08), (0, -.07, -.41), dark, n)
        a = j["arm"+k] = empty(f"{name}_arm{k}", CHAR, (s*.27, 0, .58), hips)
        box(f"{name}_upper{k}", CHAR, (.11, .12, .3), (0, 0, -.15), color, a)
        e = j["elbow"+k] = empty(f"{name}_elbow{k}", CHAR, (0, 0, -.3), a)
        e.rotation_euler.x = math.radians(-18)
        box(f"{name}_fore{k}", CHAR, (.09, .1, .32), (0, 0, -.17), color, e)
    return j
hero = person("HERO", (0, 12, 0), (.15, .4, .85), (.07, .18, .4))
rival = person("RIVAL", (0, -3, 0), (.8, .22, .15), (.35, .1, .08))
rival["root"].rotation_euler.z = math.pi

# ---------- 걷기: 180프레임 동안 12m, 이후 정지 ----------
STOP = 180
def key(o, path, f): o.keyframe_insert(path, frame=f)
def hero_y(f): return 12 * (1 - min(f - 1, STOP - 1) / (STOP - 1))
for f in range(1, 241, 3):
    amp = max(0, min(1, (STOP + 6 - f) / 12))
    ph = 2 * math.pi * (12 - hero_y(f)) / 1.6
    hero["root"].location.y = hero_y(f); key(hero["root"], "location", f)
    hero["hips"].location.z = .92 - .03 * amp * abs(math.sin(ph)); key(hero["hips"], "location", f)
    for k, p in (("L", ph), ("R", ph + math.pi)):
        for part, deg in (("leg", -27 * math.sin(p)),
                          ("knee", 8 + 42 * max(0, math.cos(p))),
                          ("arm", 22 * math.sin(p))):
            hero[part+k].rotation_euler.x = math.radians(deg * amp)
            key(hero[part+k], "rotation_euler", f)

# ---------- 카메라 3대 + 컷 전환 마커 ----------
def camera(name, lens, start, keys):
    d = bpy.data.cameras.new(name); d.lens = lens; d.display_size = .6
    d.passepartout_alpha = .9
    o = bpy.data.objects.new(name, d); CAM.objects.link(o)
    o.rotation_mode = "QUATERNION"; prev = None
    for f, loc, tgt in keys:
        o.location = loc
        q = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
        if prev and prev.dot(q) < 0: q.negate()
        o.rotation_quaternion = prev = q
        key(o, "location", f); key(o, "rotation_quaternion", f)
    S.timeline_markers.new(name, frame=start).camera = o
    return o
c1 = camera("S01_WIDE_24mm", 24, 1, [(1, (2.6, -9, 3.4), (0, 5, 1)), (96, (1.9, -6.5, 2.2), (0, 5, 1.2))])
camera("S02_TRACK_28mm", 28, 97, [(f, (3.9, hero_y(f) - 1.6, 1.4), (0, hero_y(f) - .3, 1.15)) for f in range(97, 169, 6)] +
       [(168, (3.9, hero_y(168) - 1.6, 1.4), (0, hero_y(168) - .3, 1.15))])
camera("S03_OTS_35mm", 35, 169, [(169, (1.0, -4.9, 1.8), (.1, 0, 1.4)), (240, (.75, -4.2, 1.65), (.1, 0, 1.45))])
S.camera = c1

# 추적·걷기 키는 선형, 나머지 카메라는 기본(부드럽게)
for act in bpy.data.actions:
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if act.name.startswith(("HERO", "S02")):
                        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# ---------- 프리비즈 룩 ----------
def look(sh):
    sh.light, sh.color_type = "STUDIO", "OBJECT"
    sh.show_shadows, sh.show_cavity = True, True
    sh.shadow_intensity = .45
    sh.background_type, sh.background_color = "VIEWPORT", (.55, .6, .66)
S.render.engine = "BLENDER_WORKBENCH"
look(S.display.shading)
S.display.light_direction = (.4, -.5, .75)
S.view_settings.view_transform = "Standard"
S.render.image_settings.media_type = "VIDEO"
S.render.image_settings.file_format = "FFMPEG"
S.render.ffmpeg.format, S.render.ffmpeg.codec = "MPEG4", "H264"
S.render.ffmpeg.constant_rate_factor = "HIGH"
S.render.filepath = "//previz_example.mp4"
for sc in bpy.data.screens:
    for ar in sc.areas:
        if ar.type == "VIEW_3D":
            sp = ar.spaces.active
            sp.region_3d.view_perspective = "CAMERA"
            sp.shading.type = "SOLID"; look(sp.shading)
            sp.overlay.show_relationship_lines = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "previz_example.blend"))
