"""코끼리 모델(elephant.bbmodel) 생성 스크립트 - 바닐라 마인크래프트 몹 스타일.

실행: python3 tools/generate_elephant.py   (Pillow 필요)
결과: ../elephant.bbmodel (Blockbench "Generic Model" 형식, ModelEngine 4 용)

- 좌표 단위는 픽셀(16px = 1블록). 코끼리는 북쪽(-Z)을 바라본다.
- 바닐라 몹처럼 큐브 크기는 정수, 텍스처는 모델 1픽셀 = 텍스처 1픽셀,
  UV는 박스 UV 배치(옆면 네 장을 가로로, 윗면/아랫면을 그 위에)로 펼친다.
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
OUT = os.path.join(HERE, "..", "elephant.bbmodel")
TEX_PNG = os.path.join(HERE, "..", "elephant.png")

TEX_W, TEX_H = 128, 128
rnd = random.Random(11)


def uid():
    return str(uuid.uuid4())


# ---------------------------------------------------------------- 팔레트
# 바닐라 몹처럼 재질마다 몇 가지 색만 섞어 쓴다
PAL = {
    "skin":   [(124, 119, 115), (119, 114, 110), (129, 124, 120), (114, 109, 105)],
    "skin_d": [(98, 93, 90), (92, 87, 84)],          # 주름, 그늘
    "skin_l": [(140, 135, 130), (146, 141, 136)],    # 등, 정수리
    "pink":   [(176, 132, 130), (168, 124, 122), (183, 140, 137)],
    "pink_d": [(150, 106, 105)],
    "ivory":  [(232, 224, 198), (222, 213, 186)],
    "ivory_l": [(244, 238, 216)],
    "nail":   [(214, 204, 178)],
    "dark":   [(58, 53, 50), (66, 60, 56)],
    "eye":    [(24, 20, 20)],
    "white":  [(236, 236, 236)],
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
    """텍스처에서 w x h 빈칸을 왼쪽 위부터 차례로 잡는다."""
    if _shelf["x"] + w > TEX_W:
        _shelf["x"], _shelf["y"], _shelf["h"] = 0, _shelf["y"] + _shelf["h"], 0
    x, y = _shelf["x"], _shelf["y"]
    assert y + h <= TEX_H, "텍스처가 모자람"
    _shelf["x"] += w
    _shelf["h"] = max(_shelf["h"], h)
    return x, y


def box_faces(w, h, d):
    """박스 UV 배치: 결과는 면 -> (u, v, 폭, 높이)."""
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
    """fn(x, y, w, h) -> 색이름 또는 RGB. x, y 는 면 안 좌표(왼쪽 위 0,0)."""
    u, v, w, h = rect
    for y in range(h):
        for x in range(w):
            c = fn(x, y, w, h)
            if isinstance(c, str):
                c = col(c)
            PX[u + x, v + y] = tuple(c) + (255,)


# 면 칠하기 규칙 ---------------------------------------------------
def skin(x, y, w, h):
    if y == h - 1 and h > 3:
        return "skin_d"                      # 아래쪽 그늘 한 줄
    return "skin_d" if rnd.random() < 0.025 else "skin"


def skin_top(x, y, w, h):
    return "skin_l" if rnd.random() < 0.3 else "skin"


def wrinkled(x, y, w, h):
    if y % 4 == 3:
        return "skin_d" if rnd.random() < 0.7 else "skin"
    return skin(x, y, w, h)


def leg_front(x, y, w, h):
    # 발톱 두 개 (아래 두 줄)
    if y >= h - 2 and (x in (0, 1) or x in (w - 2, w - 1)) and w >= 6:
        return "nail"
    if y == h - 3:
        return "skin_d"
    return wrinkled(x, y, w, h)


def leg_side(x, y, w, h):
    if y >= h - 2 and x in (0, w - 1):
        return "nail"
    if y == h - 3:
        return "skin_d"
    return wrinkled(x, y, w, h)


def sole(x, y, w, h):
    return "dark"


def body_side(x, y, w, h):
    if y == 0:
        return "skin_l"
    if y >= h - 2:
        return "skin_d"
    # 앞다리, 뒷다리 위의 접힌 주름
    if x in (w // 4, w - w // 4 - 1) and y > h // 2:
        return "skin_d"
    return skin(x, y, w, h)


def head_side_left(x, y, w, h):
    # 서쪽 면: 그림 왼쪽이 앞(-Z)
    if (x, y) == (2, 5):
        return "eye"
    if (x, y) == (3, 5):
        return "white"
    if y == 4 and x in (2, 3):
        return "skin_d"                      # 눈썹 주름
    if y == 0:
        return "skin_l"
    return skin(x, y, w, h)


def head_side_right(x, y, w, h):
    # 동쪽 면: 그림 오른쪽이 앞(-Z)
    return head_side_left(w - 1 - x, y, w, h)


def head_front(x, y, w, h):
    if y == 0:
        return "skin_l"
    if y in (3, 4) and x in (3, 4, w - 5, w - 4):
        return "skin_d"                      # 이마 주름
    if y >= h - 3 and x in (2, w - 3):
        return "pink_d"                      # 상아가 나오는 자리
    return skin(x, y, w, h)


def trunk(x, y, w, h):
    return "skin_d" if y % 2 == 1 else ("skin" if rnd.random() < 0.85 else "skin_l")


def trunk_tip_bottom(x, y, w, h):
    return "pink_d" if 0 < x < w - 1 and 0 < y < h - 1 else "dark"


def ear_outer(x, y, w, h):
    if x == 0 or y == 0 or x == w - 1 or y == h - 1:
        return "skin_d"
    return "skin_d" if (x + y) % 5 == 0 and rnd.random() < 0.6 else "skin"


def ear_inner(x, y, w, h):
    if x == 0 or y == 0 or x == w - 1 or y == h - 1:
        return "skin"
    return "pink_d" if (x * 2 + y) % 7 == 0 else "pink"


def ivory(x, y, w, h):
    return "ivory"


def tail(x, y, w, h):
    return "dark" if y >= h - 3 else "skin"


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
    """painters: 면 -> 칠하기 함수. "*" 는 나머지 면 전부.
    tiny_uv: 모든 면이 텍스처의 작은 칸 하나를 같이 쓴다 (히트박스용)."""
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


# 루트: 쓰러지는 애니메이션의 회전축이 왼쪽 바닥 모서리에 오도록
bone("root", (-10, 0, 0))

# 몸통 20 x 18 x 30
bone("body", (0, 24, 0), parent="root")
cube("body", "body", (-10, 15, -15), (20, 18, 30),
     {"*": body_side, "up": skin_top, "down": lambda *a: "skin_d"})

# 머리 14 x 13 x 10 (h_ : ModelEngine 에서 바라보는 방향을 따라 돈다)
bone("h_head", (0, 29, -14), parent="body")
cube("h_head", "head", (-7, 22, -24), (14, 13, 10),
     {"*": skin, "north": head_front, "west": head_side_left,
      "east": head_side_right, "up": skin_top})

# 귀: 두께 1 판, 바깥은 회색, 안쪽(머리 쪽)은 분홍
bone("ear_l", (-7, 35, -20), (0, -45, 0), parent="h_head")
cube("ear_l", "ear_l", (-8, 21, -20), (1, 14, 10), {"*": ear_outer, "east": ear_inner})
bone("ear_r", (7, 35, -20), (0, 45, 0), parent="h_head")
cube("ear_r", "ear_r", (7, 21, -20), (1, 14, 10), {"*": ear_outer, "west": ear_inner})

# 상아: 앞아래로 뻗다가 끝이 위로
for side, x0 in (("l", -5), ("r", 3)):
    bone(f"tusk_{side}", (x0 + 1, 24, -23), (-22, 0, 0), parent="h_head")
    cube(f"tusk_{side}", f"tusk_{side}", (x0, 23, -30), (2, 2, 7), {"*": ivory})
    bone(f"tusk_{side}_tip", (x0 + 1, 24, -30), (40, 0, 0), parent=f"tusk_{side}")
    cube(f"tusk_{side}_tip", f"tusk_{side}_tip", (x0 + 0.5, 23.5, -33), (1, 1, 3),
         {"*": lambda *a: "ivory_l"})

# 코: 세 마디, 끝이 살짝 앞으로 말림
bone("trunk1", (0, 24, -23), parent="h_head")
cube("trunk1", "trunk1", (-2, 16, -25), (4, 8, 4), {"*": trunk})
bone("trunk2", (0, 16, -23), (8, 0, 0), parent="trunk1")
cube("trunk2", "trunk2", (-2, 10, -25), (4, 6, 4), {"*": trunk})
bone("trunk3", (0, 10, -23), (14, 0, 0), parent="trunk2")
cube("trunk3", "trunk3", (-1.5, 3, -24.5), (3, 7, 3), {"*": trunk, "down": trunk_tip_bottom})

# 꼬리
bone("tail", (0, 31, 15), (-20, 0, 0), parent="body")
cube("tail", "tail", (-0.5, 22, 15), (1, 9, 1), {"*": tail})

# 다리 6 x 16 x 6 (왼쪽 = -X)
for name, x, z in (("leg_fl", -6, -9), ("leg_fr", 6, -9), ("leg_bl", -6, 9), ("leg_br", 6, 9)):
    bone(name, (x, 15, z), parent="root")
    cube(name, name, (x - 3, 0, z - 3), (6, 16, 6),
         {"*": leg_side, "north": leg_front, "down": sole, "up": skin})

# 히트박스: ModelEngine 이 읽고 화면에는 그리지 않음 (2 x 2.4 블록)
bone("hitbox", (0, 0, 0))
cube("hitbox", "hitbox", (-16, 0, -16), (32, 38, 32), {"*": hitbox_px}, tiny_uv=True)


# ---------------------------------------------------------------- 애니메이션
def kf(channel, t, xyz, interp):
    x, y, z = xyz
    if channel == "rotation":     # Blockbench 애니메이션은 X, Y 회전 부호가 반대
        x, y = -x, -y
    elif channel == "position":   # 위치는 X 부호가 반대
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
        a = animators.setdefault(b["uuid"], {"name": bname, "type": "bone", "keyframes": []})
        a["keyframes"] += [kf(channel, t, v, interp) for t, v in frames]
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


# idle: 숨쉬기, 귀 펄럭, 코 흔들기, 꼬리 흔들기
L = 3.0
idle = {
    ("body", "position"): wave(L, lambda p: (0, 0.3 * S(p), 0)),
    ("h_head", "rotation"): wave(L, lambda p: (2 * S(p, 0.1), 0, 0)),
    ("ear_l", "rotation"): wave(L, lambda p: (0, -8 * S(p, 0, 2), 0)),
    ("ear_r", "rotation"): wave(L, lambda p: (0, 8 * S(p, 0.1, 2), 0)),
    ("trunk1", "rotation"): wave(L, lambda p: (3 * S(p), 0, 4 * S(p, 0.25))),
    ("trunk2", "rotation"): wave(L, lambda p: (5 * S(p, 0.2), 0, 5 * S(p, 0.45))),
    ("trunk3", "rotation"): wave(L, lambda p: (8 * S(p, 0.4), 0, 6 * S(p, 0.65))),
    ("tail", "rotation"): wave(L, lambda p: (0, 0, 12 * S(p, 0, 2))),
}

# walk: 대각선 다리끼리 같이 움직이는 걸음
L = 1.6
walk = {
    ("leg_fl", "rotation"): wave(L, lambda p: (22 * S(p), 0, 0)),
    ("leg_br", "rotation"): wave(L, lambda p: (22 * S(p), 0, 0)),
    ("leg_fr", "rotation"): wave(L, lambda p: (-22 * S(p), 0, 0)),
    ("leg_bl", "rotation"): wave(L, lambda p: (-22 * S(p), 0, 0)),
    ("body", "position"): wave(L, lambda p: (0, 0.5 * S(p, 0.25, 2), 0)),
    ("body", "rotation"): wave(L, lambda p: (0, 0, 2 * S(p))),
    ("h_head", "rotation"): wave(L, lambda p: (3 * S(p, 0.1, 2), 0, 0)),
    ("ear_l", "rotation"): wave(L, lambda p: (0, -10 * S(p), 0)),
    ("ear_r", "rotation"): wave(L, lambda p: (0, 10 * S(p, 0.5), 0)),
    ("trunk1", "rotation"): wave(L, lambda p: (6 * S(p), 0, 3 * S(p, 0.25))),
    ("trunk2", "rotation"): wave(L, lambda p: (9 * S(p, 0.15), 0, 4 * S(p, 0.4))),
    ("trunk3", "rotation"): wave(L, lambda p: (12 * S(p, 0.3), 0, 5 * S(p, 0.55))),
    ("tail", "rotation"): wave(L, lambda p: (0, 0, 15 * S(p))),
}

# attack: 앞발과 코를 치켜들고 울부짖은 뒤 내려찍기 (0.75초에 쿵)
T = [0, 0.35, 0.55, 0.75, 1.25]
Z = (0, 0, 0)
attack = {
    ("body", "rotation"): keys(T, [Z, (16, 0, 0), (17, 0, 0), (-3, 0, 0), Z]),
    ("body", "position"): keys(T, [Z, (0, 3, 0), (0, 3.5, 0), (0, -1, 0), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, (45, 0, 0), (50, 0, 0), (-5, 0, 0), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, (40, 0, 0), (46, 0, 0), (-5, 0, 0), Z]),
    ("leg_fl", "position"): keys(T, [Z, (0, 6, 0), (0, 7, 0), Z, Z]),
    ("leg_fr", "position"): keys(T, [Z, (0, 6, 0), (0, 7, 0), Z, Z]),
    ("h_head", "rotation"): keys(T, [Z, (15, 0, 0), (18, 0, 0), (-18, 0, 0), Z]),
    ("trunk1", "rotation"): keys(T, [Z, (35, 0, 0), (40, 0, 0), (-8, 0, 0), Z]),
    ("trunk2", "rotation"): keys(T, [Z, (45, 0, 0), (50, 0, 0), (-6, 0, 0), Z]),
    ("trunk3", "rotation"): keys(T, [Z, (50, 0, 0), (55, 0, 0), (-6, 0, 0), Z]),
    ("ear_l", "rotation"): keys(T, [Z, (0, -30, 0), (0, -32, 0), (0, -20, 0), Z]),
    ("ear_r", "rotation"): keys(T, [Z, (0, 30, 0), (0, 32, 0), (0, 20, 0), Z]),
    ("tail", "rotation"): keys(T, [Z, (-25, 0, 0), (-25, 0, 0), Z, Z]),
}

# death: 휘청이다가 옆으로 쓰러진다 (마지막 자세 유지)
T = [0, 0.3, 1.1, 1.3, 1.5, 2.0]
death = {
    ("root", "rotation"): keys(T, [Z, (0, 0, -5), (0, 0, 90), (0, 0, 84), (0, 0, 88), (0, 0, 88)]),
    ("h_head", "rotation"): keys(T, [Z, (10, 0, 0), (-5, 0, 0), (-12, 0, 0), (-14, 0, 0), (-14, 0, 0)]),
    ("trunk1", "rotation"): keys(T, [Z, (20, 0, 0), Z, (-10, 0, 0), (-10, 0, 0), (-10, 0, 0)]),
    ("trunk2", "rotation"): keys(T, [Z, (25, 0, 0), Z, (-8, 0, 0), (-8, 0, 0), (-8, 0, 0)]),
    ("trunk3", "rotation"): keys(T, [Z, (25, 0, 0), Z, (-14, 0, 0), (-14, 0, 0), (-14, 0, 0)]),
    ("leg_fl", "rotation"): keys(T, [Z, (8, 0, 0), (-10, 0, 0), (-14, 0, 0), (-14, 0, 0), (-14, 0, 0)]),
    ("leg_bl", "rotation"): keys(T, [Z, (-6, 0, 0), (10, 0, 0), (14, 0, 0), (14, 0, 0), (14, 0, 0)]),
    ("ear_l", "rotation"): keys(T, [Z, (0, -15, 0), (0, 25, 0), (0, 30, 0), (0, 30, 0), (0, 30, 0)]),
    ("tail", "rotation"): keys(T, [Z, (-20, 0, 0), (10, 0, 0), (15, 0, 0), (15, 0, 0), (15, 0, 0)]),
}

animations = [
    animation("idle", 3.0, "loop", idle, "catmullrom"),
    animation("walk", 1.6, "loop", walk, "catmullrom"),
    animation("attack", 1.25, "once", attack, "linear"),
    animation("death", 2.0, "hold", death, "linear"),
]


# ---------------------------------------------------------------- 저장
buf = io.BytesIO()
img.save(buf, "PNG")
img.save(TEX_PNG)
tex_src = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

model = {
    "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
    "name": "elephant",
    "model_identifier": "elephant",
    "visible_box": [2, 2.5, 1.2],
    "variable_placeholders": "",
    "variable_placeholder_buttons": [],
    "timeline_setups": [],
    "unhandled_root_fields": {},
    "resolution": {"width": TEX_W, "height": TEX_H},
    "elements": elements,
    "outliner": [bones["root"], bones["hitbox"]],
    "textures": [{
        "path": "", "name": "elephant.png", "folder": "", "namespace": "", "id": "0",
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
      f"{len(animations)} animations, texture used up to y={_shelf['y'] + _shelf['h']}")
