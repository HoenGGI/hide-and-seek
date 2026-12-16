"""눈표범 모델 생성: python3 mythicmobs-tools/snowleopard.py
결과: mythicmobs-snowleopard/snowleopard.bbmodel, snowleopard.png
연회색 털에 짙은 고리 무늬(로제트), 몸만큼 길고 굵은 꼬리, 큰 앞발.
다리를 몸통에 붙여서 엎드리거나 낮게 기어가는 자세를 만들 수 있다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-snowleopard")

M = Model("snowleopard", (128, 128), {
    "fur_hi":  (226, 224, 216),
    "fur":     (204, 202, 194),
    "fur_mid": (186, 184, 176),
    "warm":    (214, 204, 182),
    "spot":    (70, 68, 66),
    "spot_in": (168, 160, 146),
    "belly":   (240, 238, 232),
    "nose":    (176, 120, 120),
    "eye":     (150, 178, 130),
    "whisker": (184, 180, 172),
    "pupil":   (20, 22, 22),
    "mouth":   (150, 70, 74),
    "tooth":   (240, 238, 230),
    "dark":    (52, 50, 48),
}, seed=83)

RING = {(1, 0), (2, 0), (0, 1), (3, 1), (0, 2), (3, 2), (1, 3), (2, 3)}
INNER = {(1, 1), (2, 1), (1, 2), (2, 2)}


# ---------------------------------------------------------------- 칠하기 규칙
def rosette(ox=0, oy=0, belly_rows=0):
    """고리 무늬: 5칸마다 어두운 고리, 고리 안은 따뜻한 회갈색. 줄마다 엇갈리게."""
    def fn(x, y, w, h):
        if belly_rows and y >= h - belly_rows:
            return "belly"
        row = (y + oy) // 5
        cx = (x + ox + (row % 2) * 2) % 5
        cy = (y + oy) % 5
        if (cx, cy) in RING:
            return "spot"
        if (cx, cy) in INNER:
            return "spot_in"
        return "fur_hi" if y == 0 else "fur"
    return fn


def spots(x, y, w, h):
    """다리, 머리: 작은 점 무늬."""
    if (x * 3 + y * 2) % 7 == 0:
        return "spot"
    return "fur"


def belly(x, y, w, h):
    return "belly"


def paw(x, y, w, h):
    if y == h - 1 and x % 2 == 1:
        return "fur_mid"                                   # 발가락 사이
    return "fur_hi"


def head_front(x, y, w, h):
    """얼굴 (6x6). 아래 3줄 가운데는 주둥이가 가린다.
    눈은 양쪽에 2칸씩: 바깥은 회녹색 홍채, 안쪽은 까만 동공. 가운데 콧등은 밝게 비워서
    두 눈이 이어져 보이지 않게 한다."""
    m = min(x, w - 1 - x)                                  # 0 = 바깥 가장자리, 2 = 가운데
    if y == 0:
        return "spot_in" if x in (1, 3) else "fur"         # 이마의 작은 점 (흐리게, 엇갈리게)
    if y == 1:
        return "fur_hi" if m == 2 else "fur"
    if y == 2:
        return ("eye", "pupil", "fur_hi")[m]               # 눈
    if y == 3 and m == 0:
        return "fur_hi"
    if y == 4 and m == 0:
        return "spot"                                      # 뺨의 점
    return "belly"


def muzzle_front(x, y, w, h):
    """주둥이 (4x3): 위쪽 가운데 분홍 코, 그 아래 입 선, 양옆 수염 자리."""
    m = min(x, w - 1 - x)
    if y == 0:
        return "nose" if m == 1 else "fur_hi"
    if y == 1:
        return "whisker" if m == 0 else "belly"            # 수염 자리
    return "belly"


def muzzle_top(x, y, w, h):
    return "fur_hi"


def ear_front(outer_x):
    """귀 앞면 (2x2): 바깥 위 모서리만 짙게, 안쪽 아래는 따뜻한 색 귓속."""
    def fn(x, y, w, h):
        if y == 0 and x == outer_x:
            return "dark"
        if y == 1 and x != outer_x:
            return "warm"
        return "fur"
    return fn


def ear_back(x, y, w, h):
    return "fur_hi" if y == 1 else "dark"                  # 귀 뒤는 까맣고 아래만 밝게


def ear(x, y, w, h):
    return "fur"


def jaw(x, y, w, h):
    return "belly"


def jaw_front(x, y, w, h):
    return "tooth" if x in (0, w - 1) else "belly"


def tail_fn(i):
    def fn(x, y, w, h):
        if i == 2 and y >= h - 2:
            return "spot"                                  # 꼬리 끝은 짙게
        return rosette(i * 3, i * 2)(x, y, w, h)
    return fn


def solid(c):
    return lambda *a: c


FUR = {"*": rosette(belly_rows=2), "up": rosette(1, 1), "down": belly}

# ---------------------------------------------------------------- 모델
M.bone("root", (-3.5, 0, 0))                        # 쓰러질 때 회전축 (왼쪽 바닥 모서리)

M.bone("body", (0, 12, 0), parent="root")
M.cube("body", "body", (-3.5, 9, -9), (7, 7, 17), FUR)

M.bone("hi_head", (0, 14, -9), parent="body")
M.cube("hi_head", "head", (-3, 12, -15), (6, 6, 6), {"*": spots, "north": head_front, "down": belly})
M.cube("hi_head", "muzzle", (-2, 12, -17), (4, 3, 2), {"*": solid("belly"), "north": muzzle_front,
                                                       "up": muzzle_top})
# 귀: 앞면 텍스처의 x=0 은 몸의 오른쪽(+X). 왼쪽 귀의 바깥은 x=1, 오른쪽 귀의 바깥은 x=0
M.cube("hi_head", "ear_l", (-3, 18, -12), (2, 2, 1), {"*": ear, "north": ear_front(1), "south": ear_back,
                                                     "up": solid("fur_mid")})
M.cube("hi_head", "ear_r", (1, 18, -12), (2, 2, 1), {"*": ear, "north": ear_front(0), "south": ear_back,
                                                    "up": solid("fur_mid")})
M.bone("jaw", (0, 12, -13), parent="hi_head")
M.cube("jaw", "jaw", (-1.5, 11, -17), (3, 1, 4), {"*": jaw, "north": jaw_front, "up": solid("mouth")})

# 다리: 몸통에 붙인다. 아래에 큰 발 (왼쪽 = -X)
for name, cx, cz in (("leg_fl", -2, -6), ("leg_fr", 2, -6), ("leg_bl", -2, 5), ("leg_br", 2, 5)):
    M.bone(name, (cx, 11, cz), parent="body")
    M.cube(name, name, (cx - 1.5, 2, cz - 1.5), (3, 10, 3), {"*": spots, "down": belly})
    M.cube(name, name + "_paw", (cx - 2, 0, cz - 2.5), (4, 2, 4),
           {"*": paw, "up": solid("fur"), "down": solid("fur_mid")})

# 꼬리: 몸만큼 길고 굵다. 아래로 늘어졌다가 끝이 위로 말린다
M.bone("tail1", (0, 14.5, 8), rx(35), parent="body")
M.cube("tail1", "tail1", (-1.5, 13, 8), (3, 3, 8), {"*": tail_fn(0)})
M.bone("tail2", (0, 14.5, 16), rx(-15), parent="tail1")
M.cube("tail2", "tail2", (-1.5, 13, 16), (3, 3, 8), {"*": tail_fn(1)})
M.bone("tail3", (0, 14.5, 24), rx(-30), parent="tail2")
M.cube("tail3", "tail3", (-1.5, 13, 24), (3, 3, 7), {"*": tail_fn(2)})

# 히트박스: 몸통(다리 포함) + 머리
M.hitbox("b_body", "body", (-7, 0, -8), (14, 16, 14))
M.hitbox("b_head", "hi_head", (-4, 10, -18), (8, 10, 8))


# ---------------------------------------------------------------- 애니메이션
LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")
TAIL = ("tail1", "tail2", "tail3")


def gait(L, amp, bob, extra, bound=False, base=None):
    base = base or {}
    if bound:
        ph = {"leg_fl": 0, "leg_fr": 0.08, "leg_bl": 0.5, "leg_br": 0.58}
    else:
        ph = {"leg_fl": 0, "leg_fr": 0.5, "leg_bl": 0.5, "leg_br": 0}
    tr = {(n, "rotation"): wave(L, lambda p, s=s, b=base.get(n, 0): rx(b + amp * S(p, s)), 12)
          for n, s in ph.items()}
    tr[("body", "position")] = wave(L, lambda p: py(base.get("y", 0) + bob * S(p, 0.25, 1 if bound else 2)), 12)
    tr.update(extra)
    return tr


def tail_sway(L, amp, k=1):
    return {(t, "rotation"): wave(L, lambda p, i=i: ry(amp * (1 + 0.4 * i) * S(p, 0.15 * i, k)))
            for i, t in enumerate(TAIL)}


# idle: 숨쉬기, 꼬리 끝을 천천히 까딱, 가끔 귀를 쫑긋
L = 3.6
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.2 * S(p))),
    **tail_sway(L, 8),
    ("hi_head", "rotation"): keys([0, 1.2, 1.5, 2.4, 2.7, 3.6], [Z, Z, (0, 20, 0), (0, 20, 0), Z, Z]),
}, "catmullrom")

# walk: 고양이 걸음
L = 1.1
M.anim("walk", L, "loop", gait(L, 25, 0.3, {
    **tail_sway(L, 10),
    ("hi_head", "rotation"): wave(L, lambda p: rx(2 * S(p, 0.1, 2)), 12),
    ("body", "rotation"): wave(L, lambda p: ry(2 * S(p)), 12),
}), "catmullrom")

# run: 등을 접었다 폈다 하며 껑충껑충 (꼬리로 균형)
L = 0.5
M.anim("run", L, "loop", gait(L, 45, 1.2, {
    ("body", "rotation"): wave(L, lambda p: rx(6 * S(p, 0.25)), 12),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-6 * S(p, 0.25)), 12),
    ("tail1", "rotation"): wave(L, lambda p: rx(-25 + 8 * S(p, 0.4)), 12),
    ("tail2", "rotation"): wave(L, lambda p: rx(10 * S(p, 0.55)), 12),
    ("tail3", "rotation"): wave(L, lambda p: rx(12 * S(p, 0.7)), 12),
}, bound=True), "catmullrom")

# stalk: 몸을 낮추고 살금살금 (덮치기 전). 다리를 앞뒤로 벌려 몸을 낮춘다
CROUCH = {"leg_fl": 35, "leg_fr": 35, "leg_bl": -40, "leg_br": -40, "y": -2.5}
L = 1.6
M.anim("stalk", L, "loop", {
    **gait(L, 15, 0.2, {}, base=CROUCH),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-8), 2),
    ("tail1", "rotation"): wave(L, lambda p: rx(-20), 2),
    ("tail3", "rotation"): wave(L, lambda p: ry(15 * S(p, 0, 2)), 12),
}, "catmullrom")

# attack: 앞발을 들어 0.35초에 후려치며 물기
T = [0, 0.2, 0.35, 0.5, 0.8]
M.anim("attack", 0.8, "once", {
    ("leg_fl", "rotation"): keys(T, [Z, (70, 0, -15), (20, 0, 20), (10, 0, 10), Z]),
    ("body", "rotation"): keys(T, [Z, rx(8), rx(-4), rx(-2), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-10), rx(-5), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-40), Z, Z, Z]),
})

# pounce: 웅크렸다 높이 뛰어 앞발을 뻗고 0.65초에 덮치기
T = [0, 0.3, 0.45, 0.65, 0.85, 1.2]
M.anim("pounce", 1.2, "once", {
    ("body", "position"): keys(T, [Z, py(-2.5), py(6), py(2), py(-1), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-8), rx(18), rx(-10), rx(-4), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(35), rx(80), rx(40), rx(10), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(35), rx(80), rx(40), rx(10), Z]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-40), rx(-60), rx(-30), Z, Z]),
    ("leg_br", "rotation"): keys(T, [Z, rx(-40), rx(-60), rx(-30), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-10), rx(-15), rx(-5), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, Z, rx(-40), rx(-40), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-20), rx(-40), rx(-10), Z, Z]),
})

# snarl: 귀를 젖히고 이빨을 드러내며 으르렁
T = [0, 0.3, 0.5, 0.7, 0.9, 1.4]
M.anim("snarl", 1.4, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(-12), (-12, 6, 0), (-12, -6, 0), rx(-12), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-35), rx(-30), rx(-35), rx(-30), Z]),
    ("body", "position"): keys(T, [Z, py(-2), py(-2), py(-2), py(-2), Z]),
    **{(n, "rotation"): keys(T, [Z, rx(a), rx(a), rx(a), rx(a), Z])
       for n, a in (("leg_fl", 30), ("leg_fr", 30), ("leg_bl", -35), ("leg_br", -35))},
    ("tail3", "rotation"): keys(T, [Z, ry(25), ry(-25), ry(25), ry(-25), Z]),
})

# rest: 엎드려 꼬리를 몸에 감고 쉬기
T = [0, 0.6, 2.4, 3.0]
REST = {"leg_fl": rx(80), "leg_fr": rx(80), "leg_bl": rx(-80), "leg_br": rx(-80),
        "tail1": (-35, 40, 0), "tail2": ry(45), "tail3": ry(40)}
M.anim("rest", 3.0, "once", {
    **{(n, "rotation"): keys(T, [Z, v, v, Z]) for n, v in REST.items()},
    ("body", "position"): keys(T, [Z, py(-8), py(-8), Z]),
    ("hi_head", "rotation"): keys([0, 0.6, 1.2, 1.5, 1.8, 2.4, 3.0],
                                  [Z, rx(-5), rx(-5), (-5, 15, 0), (-5, 15, 0), rx(-5), Z]),
})

# hurt: 움찔하며 입을 벌림
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-8), rz(3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(12), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-35), Z, Z]),
})

# appear: 앞다리를 쭉 뻗어 기지개를 켜고 꼬리를 세우기
T = [0, 0.5, 0.9, 1.2, 1.6]
M.anim("appear", 1.6, "once", {
    ("body", "rotation"): keys(T, [Z, rx(-12), rx(-12), Z, Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(45), rx(45), Z, Z]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(45), rx(45), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(20), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-35), rx(-35), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-40), rx(-40), rx(-10), Z]),
})

# death: 옆으로 쓰러짐 (마지막 자세 유지)
T = [0, 0.3, 0.9, 1.1, 1.3, 1.6]
M.anim("death", 1.6, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(-5), rz(90), rz(84), rz(88), rz(88)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-5), rx(-12), rx(-14), rx(-14)]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(8), rx(-10), rx(-20), rx(-20), rx(-20)]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-6), rx(10), rx(15), rx(15), rx(15)]),
    ("tail1", "rotation"): keys(T, [Z, ry(10), ry(-10), ry(-5), ry(-5), ry(-5)]),
})

M.save(OUT, visible_box=(1, 1.5, 1))
