"""사슴(꽃사슴) 모델 생성: python3 mythicmobs-tools/deer.py
결과: mythicmobs-deer/deer.bbmodel, deer.png
적갈색 몸에 등을 따라 흰 점이 줄지어 있는 꽃사슴 수컷. 가지 친 뿔, 큰 귀,
흰 엉덩이와 짧은 꼬리, 가는 다리.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-deer")

M = Model("deer", (128, 64), {
    "coat_hi":   (178, 116, 68),
    "coat":      (158, 100, 58),
    "coat_mid":  (140, 87, 50),
    "coat_lo":   (118, 72, 42),
    "stripe":    (92, 58, 36),
    "spot":      (238, 228, 206),
    "belly":     (232, 222, 200),
    "muzzle":    (70, 52, 42),
    "nose":      (34, 28, 26),
    "eye":       (24, 18, 14),
    "eye_hi":    (210, 210, 210),
    "ear_in":    (210, 170, 150),
    "hoof":      (40, 34, 30),
    "antler_hi": (214, 196, 160),
    "antler":    (186, 164, 126),
    "antler_lo": (150, 128, 96),
}, seed=97)


# ---------------------------------------------------------------- 칠하기 규칙
def coat(x, y, w, h):
    if y == 0 and h > 2:
        return "coat_hi"
    if y == h - 1 and h > 2:
        return "coat_lo"
    return "coat"


def body_side(x, y, w, h):
    if y >= h - 2:
        return "belly"                                     # 흰 배
    if y in (1, 3) and x % 3 == (y // 2) % 3 and 1 <= x <= w - 2:
        return "spot"                                      # 등 쪽 흰 점 두 줄
    return coat(x, y, w, h)


def body_top(x, y, w, h):
    if x in (w // 2 - 1, w // 2):
        return "stripe"                                    # 등줄기 짙은 선
    if x in (1, w - 2) and y % 3 == 1:
        return "spot"
    return "coat_hi"


def rump(x, y, w, h):
    """엉덩이: 흰 반점을 짙은 테두리가 감싼다."""
    if 1 <= x <= w - 2 and 1 <= y <= h - 2:
        return "belly"
    return "stripe" if y < h - 1 else "coat_lo"


def belly(x, y, w, h):
    return "belly"


def leg(x, y, w, h):
    if y >= h - 2:
        return "hoof"
    return "coat_mid" if y < 4 else "coat"


def head_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        if y == 1 and xx in (1, 2):                       # 2x1 눈 + 하이라이트
            return "eye_hi" if xx == 2 else "eye"
        return coat(x, y, w, h)
    return fn


def muzzle_front(x, y, w, h):
    if y == 0:
        return "nose"
    return "muzzle" if y < h - 1 else "belly"


def ear(x, y, w, h):
    return "ear_in" if 0 < x < w - 1 else "coat"


def antler(x, y, w, h):
    return "antler_hi" if y == 0 else ("antler_lo" if y == h - 1 else "antler")


def solid(c):
    return lambda *a: c


COAT = {"*": coat, "up": lambda *a: "coat_hi", "down": belly}
ANTLER = {"*": antler}

# ---------------------------------------------------------------- 모델
M.bone("root", (-3.5, 0, 0))                        # 쓰러질 때 회전축 (왼쪽 바닥 모서리)

M.bone("body", (0, 18, 0), parent="root")
M.cube("body", "body", (-3.5, 15, -8), (7, 7, 16),
       {"*": body_side, "up": body_top, "down": belly, "south": rump, "north": coat})

M.bone("neck", (0, 20, -7), rx(50), parent="body")
M.cube("neck", "neck", (-2, 18, -14), (4, 5, 8), {"*": coat, "down": belly})

M.bone("hi_head", (0, 20.5, -14), rx(-50), parent="neck")   # 목 기울기를 상쇄해 머리는 수평
M.cube("hi_head", "head", (-2.5, 19, -18), (5, 5, 5),
       {**COAT, "west": head_side(True), "east": head_side(False)})
M.cube("hi_head", "muzzle", (-1.5, 19, -21), (3, 3, 3),
       {"*": solid("coat"), "north": muzzle_front, "down": solid("belly")})
M.cube("hi_head", "ear_l", (-5, 23, -15), (3, 2, 1), {"*": ear})
M.cube("hi_head", "ear_r", (2, 23, -15), (3, 2, 1), {"*": ear})

# 뿔: 위로 뻗은 줄기에 앞쪽 가지 두 개 + 끝 갈래 (바깥, 뒤로 기울임)
for s, side in (("l", -1), ("r", 1)):
    x0 = -2 if side < 0 else 1
    M.bone(f"antler_{s}", (x0 + 0.5, 24, -15.5), (20, 0, -20 * side), parent="hi_head")
    M.cube(f"antler_{s}", f"beam_{s}", (x0, 24, -16), (1, 9, 1), ANTLER)
    M.cube(f"antler_{s}", f"brow_{s}", (x0, 25, -19), (1, 1, 3), ANTLER)     # 이마 쪽 가지
    M.cube(f"antler_{s}", f"tine_{s}", (x0, 29, -18), (1, 1, 2), ANTLER)
    M.cube(f"antler_{s}", f"fork_{s}", (x0, 32, -17.5), (1, 3, 1), ANTLER)  # 끝 갈래

M.bone("tail", (0, 21, 8), rx(-15), parent="body")
M.cube("tail", "tail", (-1, 18, 8), (2, 3, 1), {"*": solid("belly"), "south": solid("stripe")})

# 다리: 가늘고 길다 (왼쪽 = -X)
for name, cx, cz in (("leg_fl", -2, -5.5), ("leg_fr", 2, -5.5), ("leg_bl", -2, 5.5), ("leg_br", 2, 5.5)):
    M.bone(name, (cx, 16, cz), parent="body")   # 몸통을 따라 뛰어오른다
    M.cube(name, name, (cx - 1, 0, cz - 1), (2, 16, 2), {"*": leg, "down": solid("hoof")})

# 히트박스: 몸통(다리 포함) + 머리(뿔 포함)
M.hitbox("b_body", "body", (-7, 0, -8), (14, 23, 14))
M.hitbox("b_head", "hi_head", (-4, 16, -23), (8, 12, 8))


# ---------------------------------------------------------------- 애니메이션
LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")


def gait(L, amp, bob, extra, bound=False):
    if bound:
        ph = {"leg_fl": 0, "leg_fr": 0.05, "leg_bl": 0.5, "leg_br": 0.55}
    else:
        ph = {"leg_fl": 0, "leg_fr": 0.5, "leg_bl": 0.5, "leg_br": 0}
    tr = {(n, "rotation"): wave(L, lambda p, s=s: rx(amp * S(p, s)), 12) for n, s in ph.items()}
    tr[("body", "position")] = wave(L, lambda p: py(bob * S(p, 0.25, 1 if bound else 2)), 12)
    tr.update(extra)
    return tr


# idle: 귀를 까딱, 꼬리를 살랑, 고개를 돌려 두리번
L = 3.4
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.2 * S(p))),
    ("hi_head", "rotation"): keys([0, 0.8, 1.0, 1.8, 2.0, 3.4], [Z, Z, (0, 25, 0), (0, 25, 0), Z, Z]),
    ("tail", "rotation"): keys([0, 2.4, 2.5, 2.6, 2.7, 3.4], [Z, Z, rz(20), rz(-20), Z, Z]),
}, "catmullrom")

# walk: 사뿐사뿐, 고개를 앞뒤로 까딱
L = 1.2
M.anim("walk", L, "loop", gait(L, 22, 0.3, {
    ("neck", "rotation"): wave(L, lambda p: rx(3 * S(p, 0.1, 2)), 12),
}), "catmullrom")

# run: 네 다리를 모았다 뻗으며 껑충껑충 뛰기
L = 0.55
M.anim("run", L, "loop", gait(L, 45, 2.0, {
    ("body", "rotation"): wave(L, lambda p: rx(8 * S(p, 0.25)), 12),
    ("neck", "rotation"): wave(L, lambda p: rx(-15 - 5 * S(p, 0.25)), 12),
    ("tail", "rotation"): wave(L, lambda p: rx(-40), 2),
}, bound=True), "catmullrom")

# graze: 고개를 숙여 풀 뜯기
T = [0, 0.6, 1.0, 1.4, 1.8, 2.2, 2.6, 3.2]
M.anim("graze", 3.2, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(-95), rx(-98), rx(-94), rx(-98), rx(-94), rx(-85), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(18), rx(12), rx(18), rx(12), rx(15), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(-8), rx(-8), rx(-8), rx(-8), rx(-8), rx(-8), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(-8), rx(-8), rx(-8), rx(-8), rx(-8), rx(-8), Z]),
}, "catmullrom")

# alert: 고개를 번쩍 들고 귀를 세운 채 앞발을 쿵 구르며 흰 꼬리를 치켜든다
T = [0, 0.2, 0.6, 0.75, 0.9, 1.4, 1.8]
M.anim("alert", 1.8, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(15), rx(15), rx(15), rx(15), rx(15), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-5), (-5, 20, 0), (-5, 20, 0), Z, Z, Z]),
    ("leg_fl", "rotation"): keys(T, [Z, Z, rx(30), rx(-5), Z, Z, Z]),
    ("leg_fl", "position"): keys(T, [Z, Z, py(3), Z, Z, Z, Z]),
    ("tail", "rotation"): keys(T, [Z, rx(-60), rx(-60), rx(-60), rx(-60), rx(-60), Z]),
})

# leap: 놀라서 높이 뛰어 도망 (몸을 쭉 뻗는다)
T = [0, 0.15, 0.35, 0.55, 0.8]
M.anim("leap", 0.8, "once", {
    ("body", "position"): keys(T, [Z, py(-1.5), py(6), py(3), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-5), rx(15), rx(-10), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(20), rx(60), rx(10), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(20), rx(60), rx(10), Z]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(20), rx(-55), rx(-20), Z]),
    ("leg_br", "rotation"): keys(T, [Z, rx(20), rx(-55), rx(-20), Z]),
    ("tail", "rotation"): keys(T, [Z, rx(-50), rx(-60), rx(-40), Z]),
})

# attack: 고개를 숙여 0.4초에 뿔로 들이받기 (수컷의 반격)
T = [0, 0.25, 0.4, 0.55, 0.9]
M.anim("attack", 0.9, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(-45), rx(-30), rx(-30), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-10), rx(10), rx(8), Z]),
    ("body", "position"): keys(T, [Z, (0, -1, 1), (0, 0, -2), (0, 0, -1), Z]),
})

# hurt: 움찔
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-6), rz(2), Z]),
    ("neck", "rotation"): keys(T, [Z, rx(15), rx(-4), Z]),
    ("tail", "rotation"): keys(T, [Z, rx(-60), rx(-30), Z]),
})

# appear: 몸을 털고 귀를 쫑긋
T = [0, 0.2, 0.35, 0.5, 0.65, 0.8, 1.0, 1.4]
M.anim("appear", 1.4, "once", {
    ("body", "rotation"): keys(T, [Z, Z, rz(6), rz(-6), rz(6), rz(-4), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, Z, rz(-12), rz(12), rz(-12), rz(8), Z, Z]),
    ("tail", "rotation"): keys(T, [Z, Z, rz(25), rz(-25), rz(25), rz(-15), Z, Z]),
})

# death: 다리가 풀리며 옆으로 쓰러짐 (마지막 자세 유지)
T = [0, 0.3, 0.9, 1.1, 1.3, 1.6]
M.anim("death", 1.6, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(-5), rz(90), rz(84), rz(88), rz(88)]),
    ("neck", "rotation"): keys(T, [Z, rx(10), rx(-30), rx(-40), rx(-40), rx(-40)]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(8), rx(-10), rx(-20), rx(-20), rx(-20)]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-6), rx(10), rx(15), rx(15), rx(15)]),
})

M.save(OUT, visible_box=(1, 2, 1))
