"""티라노사우루스 모델(trex.bbmodel) 생성 스크립트 - 바닐라 마인크래프트 몹 스타일.

실행: python3 tools/generate_trex.py   (Pillow 필요)
결과: ../trex.bbmodel (Blockbench "Generic Model" 형식, ModelEngine 4 용), ../trex.png

- 좌표 단위는 픽셀(16px = 1블록). 티라노는 북쪽(-Z)을 바라본다.
- 바닐라 몹처럼 큐브 크기는 정수, 모델 1픽셀 = 텍스처 1픽셀, 박스 UV 배치.
- 뼈 회전값은 three.js(Blockbench 화면) 기준 각도로 적고, 애니메이션으로
  저장할 때 Blockbench 규칙(X, Y 회전과 X 위치 부호 반전)에 맞춰 변환한다.
"""

import base64
import io
import json
import math
import os
import random
import uuid

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "trex.bbmodel")
TEX_PNG = os.path.join(HERE, "..", "trex.png")

TEX_W, TEX_H = 256, 128
rnd = random.Random(23)


def uid():
    return str(uuid.uuid4())


# ---------------------------------------------------------------- 팔레트
PAL = {
    "scale":   [(96, 108, 62), (91, 103, 59), (101, 113, 66), (86, 97, 55)],
    "scale_d": [(72, 81, 46)],
    "stripe":  [(62, 70, 40), (58, 66, 37)],
    "belly":   [(184, 170, 118), (178, 164, 113), (189, 176, 124)],
    "belly_d": [(160, 146, 98)],
    "tooth":   [(238, 234, 214)],
    "mouth":   [(150, 60, 58), (140, 53, 51)],
    "eye":     [(232, 196, 62)],
    "pupil":   [(22, 18, 14)],
    "claw":    [(54, 48, 42)],
}
WEIGHTS = [10, 3, 2, 1]


def col(name):
    p = PAL[name]
    return rnd.choices(p, weights=WEIGHTS[:len(p)])[0]


# ---------------------------------------------------------------- 텍스처 배치
img = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
PX = img.load()
_shelf = {"x": 0, "y": 0, "h": 0}


def alloc(w, h):
    if _shelf["x"] + w > TEX_W:
        _shelf["x"], _shelf["y"], _shelf["h"] = 0, _shelf["y"] + _shelf["h"], 0
    x, y = _shelf["x"], _shelf["y"]
    assert y + h <= TEX_H, "텍스처가 모자람"
    _shelf["x"] += w
    _shelf["h"] = max(_shelf["h"], h)
    return x, y


def box_faces(w, h, d):
    u, v = alloc(2 * d + 2 * w, d + h)
    return {
        "up":    (u + d, v, w, d),
        "down":  (u + d + w, v, w, d),
        "east":  (u, v + d, d, h),
        "north": (u + d, v + d, w, h),
        "west":  (u + d + w, v + d, d, h),
        "south": (u + 2 * d + w, v + d, w, h),
    }


def paint(rect, fn):
    u, v, w, h = rect
    for y in range(h):
        for x in range(w):
            c = fn(x, y, w, h)
            if isinstance(c, str):
                c = col(c)
            PX[u + x, v + y] = tuple(c) + (255,)


# 면 칠하기 규칙 ---------------------------------------------------
def scales(x, y, w, h):
    return "scale_d" if rnd.random() < 0.03 else "scale"


def side(belly_rows=3, stripe_rows=3):
    """옆면: 위쪽엔 등 줄무늬, 아래쪽은 밝은 배."""
    def fn(x, y, w, h):
        if y < stripe_rows and (x // 2) % 3 == 0:
            return "stripe"
        if y >= h - belly_rows:
            return "belly_d" if y == h - belly_rows else "belly"
        return scales(x, y, w, h)
    return fn


def back(x, y, w, h):
    """윗면: 가로 줄무늬."""
    return "stripe" if (y // 2) % 3 == 0 else scales(x, y, w, h)


def belly(x, y, w, h):
    return "belly_d" if rnd.random() < 0.05 else "belly"


def leg(x, y, w, h):
    return "scale_d" if y % 4 == 3 and rnd.random() < 0.6 else scales(x, y, w, h)


def foot_front(x, y, w, h):
    # 발가락 발톱 세 개
    if y >= h - 2 and x in (0, w // 2, w - 1):
        return "claw"
    return leg(x, y, w, h)


def arm_lower(x, y, w, h):
    return "claw" if y >= h - 1 else scales(x, y, w, h)


def skull_side(front_left):
    """머리 뒤쪽 옆면: 노란 눈 + 눈썹."""
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if y == 3 and xx == 1:
            return "eye"
        if y == 3 and xx == 2:
            return "pupil"
        if y == 2 and xx <= 3:
            return "stripe"
        if y < 2 and (x // 2) % 3 == 0:
            return "stripe"
        return scales(x, y, w, h)
    return fn


def snout_side(x, y, w, h):
    if y == h - 1:
        return "tooth" if x % 2 == 0 else "mouth"   # 윗니
    if y == h - 2 and rnd.random() < 0.4:
        return "scale_d"
    return scales(x, y, w, h)


def snout_front(x, y, w, h):
    if y == 1 and x in (2, w - 3):
        return "pupil"                              # 콧구멍
    if y == h - 1:
        return "tooth" if x % 2 == 1 else "mouth"
    return scales(x, y, w, h)


def mouth_roof(x, y, w, h):
    if x in (0, w - 1) or y in (0,):
        return "tooth" if (x + y) % 2 == 0 else "mouth"
    return "mouth"


def jaw_side(x, y, w, h):
    if y == 0:
        return "tooth" if x % 2 == 1 else "mouth"   # 아랫니
    if y == h - 1:
        return "belly"
    return scales(x, y, w, h)


def jaw_front(x, y, w, h):
    if y == 0:
        return "tooth" if x % 2 == 0 else "mouth"
    return "belly" if y == h - 1 else scales(x, y, w, h)


def hitbox_px(x, y, w, h):
    return (200, 40, 40)


# ---------------------------------------------------------------- 모델
elements = []
bones = {}


def bone(name, pivot, rot=(0, 0, 0), parent=None):
    g = {
        "name": name, "origin": list(pivot), "rotation": list(rot), "color": 0,
        "uuid": uid(), "export": True, "mirror_uv": False, "isOpen": True,
        "locked": False, "visibility": True, "autouv": 0, "children": [],
    }
    bones[name] = g
    if parent:
        bones[parent]["children"].append(g)


def cube(bone_name, name, frm, size, painters, tiny_uv=False):
    w, h, d = size
    to = [frm[0] + w, frm[1] + h, frm[2] + d]
    if tiny_uv:
        spot = alloc(2, 2) + (2, 2)
        rects = {f: spot for f in ("up", "down", "east", "north", "west", "south")}
    else:
        rects = box_faces(*(math.ceil(s) for s in size))
    faces = {}
    for f, r in rects.items():
        paint(r, painters.get(f, painters["*"]))
        u, v, rw, rh = r
        faces[f] = {"uv": [u, v, u + rw, v + rh], "texture": 0}
    b = bones[bone_name]
    el = {
        "name": name, "box_uv": False, "rescale": False, "locked": False,
        "render_order": "default", "allow_mirror_modeling": True,
        "from": list(frm), "to": to, "autouv": 0, "color": 0,
        "origin": list(b["origin"]), "faces": faces, "type": "cube", "uuid": uid(),
    }
    elements.append(el)
    b["children"].append(el["uuid"])


def rot_x(v, deg):
    """three.js 기준 X축 회전 (y, z 만)."""
    a = math.radians(deg)
    y, z = v
    return (y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a))


# 루트: 쓰러지는 애니메이션의 회전축이 왼쪽 바닥 모서리에 오도록
bone("root", (-11, 0, 0))

# 몸통 14 x 16 x 22
bone("body", (0, 30, 2), parent="root")
cube("body", "body", (-7, 22, -10), (14, 16, 22),
     {"*": side(4), "up": back, "down": belly})

# 목: 앞으로 비스듬히 올라감
bone("neck", (0, 34, -8), (20, 0, 0), parent="body")
cube("neck", "neck", (-5, 29, -16), (10, 11, 9), {"*": side(3), "up": back, "down": belly})

# 머리 (h_ : ModelEngine 에서 바라보는 방향을 따라 돈다). 목 기울기를 상쇄해 수평
bone("h_head", (0, 37, -15), (-20, 0, 0), parent="neck")
cube("h_head", "skull", (-7, 34, -22), (14, 10, 7),
     {"*": scales, "west": skull_side(True), "east": skull_side(False), "up": back})
cube("h_head", "snout", (-5, 35, -32), (10, 7, 10),
     {"*": snout_side, "north": snout_front, "up": back, "down": mouth_roof})
cube("h_head", "brow_l", (-6, 44, -22), (2, 1, 4), {"*": lambda *a: "stripe"})
cube("h_head", "brow_r", (4, 44, -22), (2, 1, 4), {"*": lambda *a: "stripe"})

# 아래턱: 물기, 포효 때 벌어진다
bone("jaw", (0, 34, -19), parent="h_head")
cube("jaw", "jaw", (-5, 31, -31), (10, 4, 13),
     {"*": jaw_side, "north": jaw_front, "up": mouth_roof, "down": belly})

# 짧은 앞발 (두 마디)
for side_name, x0 in (("l", -8), ("r", 6)):
    cx = x0 + 1
    bone(f"arm_{side_name}", (cx, 30, -7), (25, 0, 0), parent="body")
    cube(f"arm_{side_name}", f"arm_{side_name}", (x0, 25, -8), (2, 5, 2), {"*": scales})
    bone(f"arm_{side_name}_lower", (cx, 25.5, -7), (55, 0, 0), parent=f"arm_{side_name}")
    cube(f"arm_{side_name}_lower", f"arm_{side_name}_lower", (x0, 21, -8), (2, 5, 2),
         {"*": arm_lower})

# 꼬리 (세 마디, 갈수록 가늘게)
bone("tail1", (0, 33, 11), (6, 0, 0), parent="body")
cube("tail1", "tail1", (-5, 28, 11), (10, 10, 14), {"*": side(3), "up": back, "down": belly})
bone("tail2", (0, 33, 24), (-4, 0, 0), parent="tail1")
cube("tail2", "tail2", (-3.5, 29.5, 24), (7, 7, 14), {"*": side(2), "up": back, "down": belly})
bone("tail3", (0, 33, 37), (-6, 0, 0), parent="tail2")
cube("tail3", "tail3", (-2, 31, 37), (4, 4, 15), {"*": side(1, 1), "up": back, "down": belly})

# 다리: 허벅지 -> 정강이 -> 발. 발이 땅에 평평하게 닿도록 위치를 계산한다
THIGH, SHIN = 20, -45           # 허벅지는 앞으로, 정강이는 뒤로 꺾임
HIP = (26, 5)                   # (y, z)
KNEE = (17, 5)
ANKLE = (1, 5)
k = rot_x((KNEE[0] - HIP[0], KNEE[1] - HIP[1]), THIGH)
a = rot_x((ANKLE[0] - KNEE[0], ANKLE[1] - KNEE[1]), THIGH + SHIN)
ankle_world = (HIP[0] + k[0] + a[0], HIP[1] + k[1] + a[1])
shift = (ankle_world[0] - ANKLE[0], ankle_world[1] - ANKLE[1])   # 발 뼈의 실제 위치 - 원래 위치

for name, cx in (("l", -7.5), ("r", 7.5)):
    bone(f"thigh_{name}", (cx, HIP[0], HIP[1]), (THIGH, 0, 0), parent="root")
    cube(f"thigh_{name}", f"thigh_{name}", (cx - 3.5, 14, 0), (7, 15, 10),
         {"*": side(0, 2), "up": back, "down": leg})
    bone(f"shin_{name}", (cx, KNEE[0], KNEE[1]), (SHIN, 0, 0), parent=f"thigh_{name}")
    cube(f"shin_{name}", f"shin_{name}", (cx - 2, 0, 2.5), (4, 18, 5), {"*": leg})
    bone(f"foot_{name}", (cx, ANKLE[0], ANKLE[1]), (-(THIGH + SHIN), 0, 0), parent=f"shin_{name}")
    # 실제(월드) 위치: 바닥 y 0 부터 발목 높이까지, 발목에서 앞으로 9칸, 뒤로 2칸
    fy = 0 - shift[0]
    fz = ankle_world[1] - 9 - shift[1]
    cube(f"foot_{name}", f"foot_{name}", (cx - 3.5, fy, fz), (7, 3, 11),
         {"*": leg, "north": foot_front, "down": lambda *a: "scale_d"})

# 히트박스: ModelEngine 이 읽고 화면에는 그리지 않음 (2.5 x 2.9 블록)
bone("hitbox", (0, 0, 0))
cube("hitbox", "hitbox", (-20, 0, -20), (40, 46, 40), {"*": hitbox_px}, tiny_uv=True)


# ---------------------------------------------------------------- 애니메이션
def kf(channel, t, xyz, interp):
    x, y, z = xyz
    if channel == "rotation":
        x, y = -x, -y
    elif channel == "position":
        x = -x
    fmt = lambda v: str(round(v + 0.0, 3))
    return {
        "channel": channel,
        "data_points": [{"x": fmt(x), "y": fmt(y), "z": fmt(z)}],
        "uuid": uid(), "time": round(t, 4), "color": -1, "interpolation": interp,
    }


def animation(name, length, loop, tracks, interp):
    animators = {}
    for (bname, channel), frames in tracks.items():
        b = bones[bname]
        an = animators.setdefault(b["uuid"], {"name": bname, "type": "bone", "keyframes": []})
        an["keyframes"] += [kf(channel, t, v, interp) for t, v in frames]
    return {
        "uuid": uid(), "name": name, "loop": loop, "override": False,
        "length": length, "snapping": 20, "selected": False,
        "anim_time_update": "", "blend_weight": "", "start_delay": "",
        "loop_delay": "", "animators": animators,
    }


def wave(length, fn, steps=8):
    return [(length * i / steps, fn(i / steps)) for i in range(steps + 1)]


def S(p, shift=0.0, k=1):
    return math.sin(2 * math.pi * (p * k - shift))


def keys(times, values):
    return list(zip(times, values))


def rx(v):
    return (v, 0, 0)


Z = (0, 0, 0)

# idle: 숨쉬기, 고개 까딱, 턱 살짝, 꼬리 흔들기
L = 3.0
idle = {
    ("body", "position"): wave(L, lambda p: (0, 0.3 * S(p), 0)),
    ("neck", "rotation"): wave(L, lambda p: rx(2 * S(p))),
    ("h_head", "rotation"): wave(L, lambda p: (-2 * S(p, 0.1), 3 * S(p, 0.3), 0)),
    ("jaw", "rotation"): wave(L, lambda p: rx(-3 * (0.5 + 0.5 * S(p, 0.25)))),
    ("tail1", "rotation"): wave(L, lambda p: (0, 4 * S(p), 0)),
    ("tail2", "rotation"): wave(L, lambda p: (0, 5 * S(p, 0.15), 0)),
    ("tail3", "rotation"): wave(L, lambda p: (0, 7 * S(p, 0.3), 0)),
    ("arm_l", "rotation"): wave(L, lambda p: rx(5 * S(p, 0, 2))),
    ("arm_r", "rotation"): wave(L, lambda p: rx(5 * S(p, 0.1, 2))),
}


# walk: 두 발 걸음. 발은 땅과 평행하게 유지
def leg_tracks(side_name, phase):
    thigh = lambda p: 25 * S(p, phase)
    shin = lambda p: -18 * (0.5 + 0.5 * S(p, phase + 0.25))
    return {
        (f"thigh_{side_name}", "rotation"): wave(L, lambda p: rx(thigh(p))),
        (f"shin_{side_name}", "rotation"): wave(L, lambda p: rx(shin(p))),
        (f"foot_{side_name}", "rotation"): wave(L, lambda p: rx(-(thigh(p) + shin(p)))),
    }


L = 1.4
walk = {
    **leg_tracks("l", 0.0),
    **leg_tracks("r", 0.5),
    ("body", "position"): wave(L, lambda p: (0, 0.8 * S(p, 0.25, 2), 0)),
    ("body", "rotation"): wave(L, lambda p: (0, 3 * S(p), 3 * S(p))),
    ("neck", "rotation"): wave(L, lambda p: rx(3 * S(p, 0.1, 2))),
    ("h_head", "rotation"): wave(L, lambda p: (0, -3 * S(p), 0)),
    ("tail1", "rotation"): wave(L, lambda p: (0, -4 * S(p), 0)),
    ("tail2", "rotation"): wave(L, lambda p: (0, -6 * S(p, 0.1), 0)),
    ("tail3", "rotation"): wave(L, lambda p: (0, -8 * S(p, 0.2), 0)),
    ("arm_l", "rotation"): wave(L, lambda p: rx(8 * S(p, 0.1, 2))),
    ("arm_r", "rotation"): wave(L, lambda p: rx(8 * S(p, 0.1, 2))),
}

# attack (물기): 고개를 젖히며 입을 벌렸다가 0.5초에 덥석
T = [0, 0.3, 0.5, 0.65, 1.0]
attack = {
    ("neck", "rotation"): keys(T, [Z, rx(12), rx(-18), rx(-15), Z]),
    ("h_head", "rotation"): keys(T, [Z, rx(10), rx(-8), rx(-6), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-38), Z, Z, Z]),
    ("body", "rotation"): keys(T, [Z, rx(3), rx(-6), rx(-5), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-4), rx(6), rx(5), Z]),
}

# roar (포효): 몸을 세우고 입을 크게 벌린 채 고개를 흔든다
T = [0, 0.4, 0.6, 1.6, 1.9, 2.2]
roar = {
    ("body", "rotation"): keys(T, [Z, rx(6), rx(8), rx(8), rx(3), Z]),
    ("neck", "rotation"): keys(T, [Z, rx(22), rx(26), rx(26), rx(8), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-40), rx(-45), rx(-45), rx(-10), Z]),
    ("arm_l", "rotation"): keys(T, [Z, rx(35), rx(40), rx(40), rx(10), Z]),
    ("arm_r", "rotation"): keys(T, [Z, rx(35), rx(40), rx(40), rx(10), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-8), rx(-10), rx(-10), rx(-3), Z]),
    ("tail2", "rotation"): keys(T, [Z, rx(-5), rx(-6), rx(-6), rx(-2), Z]),
    ("h_head", "rotation"): keys(
        [0, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.9, 2.2],
        [Z, rx(18), rx(22), (22, 0, 7), (22, 0, -7), (22, 0, 7), (22, 0, -7), rx(22), rx(5), Z]),
}

# tailswipe (꼬리치기): 몸을 틀었다가 꼬리를 휘두른다 (0.6초에 맞음)
T = [0, 0.35, 0.6, 0.85, 1.2]
tailswipe = {
    ("body", "rotation"): keys(T, [Z, (0, -20, 0), (0, 35, 0), (0, 30, 0), Z]),
    ("tail1", "rotation"): keys(T, [Z, (0, -15, 0), (0, 30, 0), (0, 20, 0), Z]),
    ("tail2", "rotation"): keys(T, [Z, (0, -15, 0), (0, 30, 0), (0, 25, 0), Z]),
    ("tail3", "rotation"): keys(T, [Z, (0, -10, 0), (0, 35, 0), (0, 25, 0), Z]),
    ("neck", "rotation"): keys(T, [Z, (0, 10, 0), (0, -15, 0), (0, -10, 0), Z]),
    ("thigh_l", "rotation"): keys(T, [Z, rx(-8), rx(8), rx(6), Z]),
    ("thigh_r", "rotation"): keys(T, [Z, rx(8), rx(-8), rx(-6), Z]),
}

# death: 비틀거리다 옆으로 쓰러지고 입이 벌어진 채 멈춤
T = [0, 0.4, 1.2, 1.4, 1.6, 2.2]
death = {
    ("root", "rotation"): keys(T, [Z, (0, 0, -6), (0, 0, 90), (0, 0, 84), (0, 0, 88), (0, 0, 88)]),
    ("neck", "rotation"): keys(T, [Z, rx(15), rx(-10), rx(-15), rx(-15), rx(-15)]),
    ("h_head", "rotation"): keys(T, [Z, rx(10), rx(-5), rx(-10), rx(-10), rx(-10)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-30), rx(-20), rx(-25), rx(-25), rx(-25)]),
    ("tail1", "rotation"): keys(T, [Z, rx(-10), rx(5), rx(8), rx(8), rx(8)]),
    ("arm_l", "rotation"): keys(T, [Z, rx(40), rx(10), rx(10), rx(10), rx(10)]),
    ("arm_r", "rotation"): keys(T, [Z, rx(40), rx(10), rx(10), rx(10), rx(10)]),
    ("thigh_r", "rotation"): keys(T, [Z, rx(-10), rx(15), rx(20), rx(20), rx(20)]),
}

animations = [
    animation("idle", 3.0, "loop", idle, "catmullrom"),
    animation("walk", 1.4, "loop", walk, "catmullrom"),
    animation("attack", 1.0, "once", attack, "linear"),
    animation("roar", 2.2, "once", roar, "linear"),
    animation("tailswipe", 1.2, "once", tailswipe, "linear"),
    animation("death", 2.2, "hold", death, "linear"),
]


# ---------------------------------------------------------------- 저장
buf = io.BytesIO()
img.save(buf, "PNG")
img.save(TEX_PNG)
tex_src = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

model = {
    "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
    "name": "trex",
    "model_identifier": "trex",
    "visible_box": [2.5, 3, 1.4],
    "variable_placeholders": "",
    "variable_placeholder_buttons": [],
    "timeline_setups": [],
    "unhandled_root_fields": {},
    "resolution": {"width": TEX_W, "height": TEX_H},
    "elements": elements,
    "outliner": [bones["root"], bones["hitbox"]],
    "textures": [{
        "path": "", "name": "trex.png", "folder": "", "namespace": "", "id": "0",
        "width": TEX_W, "height": TEX_H, "uv_width": TEX_W, "uv_height": TEX_H,
        "particle": False, "render_mode": "default", "render_sides": "auto",
        "frame_time": 1, "frame_order_type": "loop", "frame_order": "",
        "frame_interpolate": False, "visible": True, "internal": True,
        "saved": False, "uuid": uid(), "relative_path": "", "source": tex_src,
    }],
    "animations": animations,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(model, f, ensure_ascii=False, indent=1)

print(f"saved {os.path.normpath(OUT)}: {len(elements)} cubes, {len(bones)} bones, "
      f"{len(animations)} animations, texture used up to y={_shelf['y'] + _shelf['h']}, "
      f"ankle world={tuple(round(v, 2) for v in ankle_world)}")
