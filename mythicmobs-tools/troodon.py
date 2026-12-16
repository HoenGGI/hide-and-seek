"""트로오돈 모델 생성: python3 mythicmobs-tools/troodon.py
결과: mythicmobs-troodon/troodon.bbmodel, troodon.png
몸집이 작고 날렵한 두 발 사냥꾼. 큰 눈, 가는 주둥이, 깃털 달린 팔과 꼬리,
두 번째 발가락의 들린 낫 모양 발톱.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-troodon")

M = Model("troodon", (128, 128), {
    "hi":          (150, 128, 96),
    "top":         (128, 108, 80),
    "stripe":      (90, 74, 56),
    "shade":       (104, 88, 66),
    "belly":       (208, 194, 162),
    "belly_d":     (186, 172, 140),
    "feather":     (86, 72, 56),
    "feather_tip": (178, 158, 122),
    "eye":         (214, 166, 46),
    "pupil":       (16, 14, 12),
    "eye_rim":     (70, 58, 44),
    "claw":        (40, 36, 32),
    "tooth":       (236, 232, 220),
    "mouth":       (170, 92, 86),
    "leg":         (112, 98, 80),
    "leg_d":       (90, 78, 64),
}, seed=23)


# ---------------------------------------------------------------- 칠하기 규칙
# 바닐라 스타일: 잡티 없이, 등에 어두운 세로 줄무늬, 배는 밝게
def side(belly_rows=2):
    def fn(x, y, w, h):
        b = h - belly_rows
        if belly_rows and y >= b:
            return "belly_d" if y == h - 1 else "belly"
        if y == 0:
            return "hi"
        if belly_rows and y == b - 1:
            return "shade"
        return "stripe" if x % 4 == 1 else "top"
    return fn


def back(x, y, w, h):
    return "stripe" if y % 4 == 1 else "top"


def belly(x, y, w, h):
    return "belly"


def feather(x, y, w, h):
    if y == h - 1:
        return "feather_tip"                               # 깃털 끝은 밝게
    return "feather" if (x + y) % 3 else "stripe"


def leg(x, y, w, h):
    return "leg_d" if y % 3 == 2 else "leg"                # 다리 비늘


def foot_front(x, y, w, h):
    if y == h - 1:
        return "claw" if x % 2 == 0 else "leg_d"
    return leg(x, y, w, h)


def claw(x, y, w, h):
    return "claw"


def skull_side(front_left):
    base = side(1)

    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        # 큰 눈: 2x2 노란 눈 + 까만 눈동자, 둘레는 어둡게
        if y in (1, 2) and xx in (1, 2):
            return "pupil" if (y == 2 and xx == 1) else "eye"
        if (y == 0 and xx in (1, 2)) or (y in (1, 2) and xx == 3):
            return "eye_rim"
        return base(x, y, w, h)
    return fn


def snout_side(x, y, w, h):
    if y == h - 1:
        return "tooth" if x % 2 == 0 else "shade"          # 작은 톱니 이빨
    return side(0)(x, y, w, h)


def jaw_side(x, y, w, h):
    return "tooth" if x % 2 == 1 else "belly"


def mouth(x, y, w, h):
    return "mouth"


SKIN = {"*": side(), "up": back, "down": belly}
FEATHER = {"*": feather, "up": lambda *a: "feather", "down": lambda *a: "feather_tip"}

# ---------------------------------------------------------------- 모델
M.bone("root", (-3, 0, 0))                          # 쓰러질 때 회전축 (왼쪽 바닥 모서리)

M.bone("body", (0, 13, 0), parent="root")
M.cube("body", "body", (-3, 10, -5), (6, 6, 11), SKIN)

M.bone("neck", (0, 14, -4), rx(35), parent="body")  # 목을 비스듬히 세운다
M.cube("neck", "neck", (-1.5, 13, -10), (3, 3, 7), SKIN)

M.bone("hi_head", (0, 15, -10), rx(-35), parent="neck")   # 목 기울기를 상쇄해 머리는 수평
M.cube("hi_head", "skull", (-2.5, 13, -15), (5, 5, 5),
       {**SKIN, "west": skull_side(True), "east": skull_side(False), "*": side(1)})
M.cube("hi_head", "snout", (-1.5, 13, -21), (3, 3, 6),
       {"*": snout_side, "up": back, "down": mouth})
M.cube("hi_head", "crest", (-1, 18, -12), (2, 2, 3), FEATHER)            # 뒤통수 깃털
M.bone("jaw", (0, 13, -14), parent="hi_head")
M.cube("jaw", "jaw", (-1.5, 12, -21), (3, 1, 7), {"*": jaw_side, "up": mouth, "down": belly})

# 팔: 깃털 달린 작은 날개 같은 팔
for s, x0 in (("l", -4), ("r", 3)):
    M.bone(f"arm_{s}", (x0 + 0.5, 14, -3), rx(15), parent="body")
    M.cube(f"arm_{s}", f"arm_{s}", (x0, 9, -4), (1, 5, 3), FEATHER)

# 다리: 허벅지 -> 정강이 -> 발. 발 안쪽에 들린 낫 발톱
for s, cx, inner in (("l", -2, 0), ("r", 2, -1)):
    M.bone(f"thigh_{s}", (cx, 12, 1), parent="root")
    M.cube(f"thigh_{s}", f"thigh_{s}", (cx - 1.5, 7, -1), (3, 6, 4), {**SKIN, "*": side(0)})
    M.bone(f"shin_{s}", (cx, 8, 1), parent=f"thigh_{s}")
    M.cube(f"shin_{s}", f"shin_{s}", (cx - 1, 2, 0), (2, 6, 2), {"*": leg})
    M.bone(f"foot_{s}", (cx, 2, 1), parent=f"shin_{s}")
    M.cube(f"foot_{s}", f"foot_{s}", (cx - 1.5, 0, -3), (3, 2, 5),
           {"*": leg, "north": foot_front, "down": lambda *a: "leg_d"})
    M.cube(f"foot_{s}", f"sickle_{s}", (cx + inner, 2, -2), (1, 2, 1), {"*": claw})

# 꼬리: 세 마디, 끝에 납작한 깃털 부채
M.bone("tail1", (0, 13, 6), parent="body")
M.cube("tail1", "tail1", (-2, 11, 6), (4, 4, 8), SKIN)
M.bone("tail2", (0, 13, 14), parent="tail1")
M.cube("tail2", "tail2", (-1.5, 11.5, 14), (3, 3, 8), {**SKIN, "*": side(1)})
M.bone("tail3", (0, 13, 22), parent="tail2")
M.cube("tail3", "tail3", (-1, 12, 22), (2, 2, 7), {**SKIN, "*": side(0)})
M.cube("tail3", "tail_fan", (-2.5, 12.5, 25), (5, 1, 6), FEATHER)

# 히트박스: 몸통(다리 포함) + 머리
M.hitbox("b_body", "body", (-5, 0, -6), (10, 16, 12))
M.hitbox("b_head", "hi_head", (-3, 11, -21), (6, 8, 8))


# ---------------------------------------------------------------- 애니메이션
TAIL = ("tail1", "tail2", "tail3")
ARMS = ("arm_l", "arm_r")


def legs(L, amp, bend, phase_r=0.5):
    """두 발 걸음: 허벅지 흔들기 + 발을 들 때 무릎 굽히기 + 발은 땅과 평행."""
    tr = {}
    for s, ph in (("l", 0.0), ("r", phase_r)):
        th = (lambda ph: lambda p: amp * S(p, ph))(ph)
        sh = (lambda ph: lambda p: -bend * max(0.0, S(p, ph + 0.25)))(ph)
        tr[(f"thigh_{s}", "rotation")] = wave(L, lambda p, th=th: rx(th(p)), 12)
        tr[(f"shin_{s}", "rotation")] = wave(L, lambda p, sh=sh: rx(sh(p)), 12)
        tr[(f"foot_{s}", "rotation")] = wave(L, lambda p, th=th, sh=sh: rx(-(th(p) + sh(p))), 12)
    return tr


def crouch(thigh, shin):
    """몸을 낮추는 자세: 허벅지를 앞으로, 정강이를 뒤로 접고 발은 평평하게."""
    pose = {}
    for s in ("l", "r"):
        pose[f"thigh_{s}"] = rx(thigh)
        pose[f"shin_{s}"] = rx(-shin)
        pose[f"foot_{s}"] = rx(shin - thigh)
    return pose


def track(times, poses, names):
    return {(n, "rotation"): keys(times, [p.get(n, Z) for p in poses]) for n in names}


LEG_BONES = [f"{b}_{s}" for b in ("thigh", "shin", "foot") for s in ("l", "r")]

# idle: 새처럼 고개를 까딱까딱, 꼬리 흔들기
L = 3.0
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.2 * S(p))),
    ("neck", "rotation"): wave(L, lambda p: rx(3 * S(p))),
    ("hi_head", "rotation"): keys([0, 0.6, 0.7, 1.4, 1.5, 2.2, 2.3, 3.0],
                                  [Z, Z, (4, 20, 0), (4, 20, 0), (-2, -15, 0), (-2, -15, 0), Z, Z]),
    ("tail1", "rotation"): wave(L, lambda p: ry(5 * S(p))),
    ("tail2", "rotation"): wave(L, lambda p: ry(7 * S(p, 0.15))),
    ("tail3", "rotation"): wave(L, lambda p: ry(9 * S(p, 0.3))),
    ("arm_l", "rotation"): wave(L, lambda p: rx(15 + 5 * S(p, 0, 2))),
    ("arm_r", "rotation"): wave(L, lambda p: rx(15 + 5 * S(p, 0.1, 2))),
})

# walk: 종종걸음, 고개를 앞뒤로 까딱
L = 0.9
M.anim("walk", L, "loop", {
    **legs(L, 30, 35),
    ("body", "position"): wave(L, lambda p: py(0.5 * S(p, 0.25, 2))),
    ("body", "rotation"): wave(L, lambda p: (0, 3 * S(p), 2 * S(p))),
    ("neck", "rotation"): wave(L, lambda p: rx(5 * S(p, 0.1, 2))),
    ("tail1", "rotation"): wave(L, lambda p: ry(-5 * S(p))),
    ("tail2", "rotation"): wave(L, lambda p: ry(-7 * S(p, 0.1))),
    ("tail3", "rotation"): wave(L, lambda p: ry(-9 * S(p, 0.2))),
}, "catmullrom")

# run: 몸을 숙이고 목과 꼬리를 일자로 쭉 편 채 질주
L = 0.5
M.anim("run", L, "loop", {
    **legs(L, 45, 50),
    ("body", "position"): wave(L, lambda p: py(-1 + 1 * S(p, 0.25, 2))),
    ("body", "rotation"): wave(L, lambda p: (-10 + 2 * S(p, 0, 2), 2 * S(p), 0)),
    ("neck", "rotation"): wave(L, lambda p: rx(-25 + 3 * S(p, 0.1, 2))),
    ("hi_head", "rotation"): wave(L, lambda p: rx(10)),
    ("tail1", "rotation"): wave(L, lambda p: (8, -3 * S(p), 0)),
    ("tail2", "rotation"): wave(L, lambda p: (2, -4 * S(p, 0.1), 0)),
    ("tail3", "rotation"): wave(L, lambda p: (2, -5 * S(p, 0.2), 0)),
    ("arm_l", "rotation"): wave(L, lambda p: (40, 0, -15)),
    ("arm_r", "rotation"): wave(L, lambda p: (40, 0, 15)),
}, "catmullrom")

# attack: 목을 쭉 뻗어 0.3초에 콱 물기
T = [0, 0.15, 0.3, 0.4, 0.7]
M.anim("attack", 0.7, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(10), rx(-30), rx(-28), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(5), rx(5), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-40), Z, Z, Z]),
    ("body", "rotation"): keys(T, [Z, rx(4), rx(-8), rx(-6), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-6), rx(8), rx(6), Z]),
})

# pounce: 웅크렸다가 뛰어올라 낫 발톱을 앞으로 내밀고 덮치기 (0.6초에 착지 타격)
T = [0, 0.3, 0.45, 0.6, 0.8, 1.2]
LOW = crouch(40, 60)
KICK = {"thigh_l": rx(70), "thigh_r": rx(65), "shin_l": rx(-20), "shin_r": rx(-25),
        "foot_l": rx(40), "foot_r": rx(40)}
M.anim("pounce", 1.2, "once", {
    **track(T, [{}, LOW, KICK, KICK, LOW, {}], LEG_BONES),
    ("body", "position"): keys(T, [Z, py(-3), py(5), py(3), py(-2), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-12), rx(10), rx(-5), rx(-8), Z]),
    ("neck", "rotation"): keys(T, [Z, rx(-15), rx(-20), rx(-30), rx(-10), Z]),
    ("jaw", "rotation"): keys(T, [Z, Z, rx(-35), rx(-35), Z, Z]),
    ("arm_l", "rotation"): keys(T, [Z, rx(30), (60, 0, -40), (60, 0, -40), rx(20), Z]),
    ("arm_r", "rotation"): keys(T, [Z, rx(30), (60, 0, 40), (60, 0, 40), rx(20), Z]),
    **{(t, "rotation"): keys(T, [Z, rx(-8), rx(10), rx(5), Z, Z]) for t in TAIL},
})

# call: 고개를 쳐들고 날카롭게 울어 무리를 부르기
T = [0, 0.3, 0.5, 0.7, 0.9, 1.1, 1.6]
M.anim("call", 1.6, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(25), rx(30), rx(28), rx(30), rx(28), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(25), rx(22), rx(25), rx(22), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-30), rx(-40), rx(-20), rx(-40), rx(-20), Z]),
    ("arm_l", "rotation"): keys(T, [Z, (30, 0, -50), (30, 0, -55), (30, 0, -50), (30, 0, -55), (30, 0, -50), Z]),
    ("arm_r", "rotation"): keys(T, [Z, (30, 0, 50), (30, 0, 55), (30, 0, 50), (30, 0, 55), (30, 0, 50), Z]),
    ("body", "rotation"): keys(T, [Z, rx(8), rx(10), rx(10), rx(10), rx(8), Z]),
    ("tail3", "rotation"): keys(T, [Z, rx(15), rx(18), rx(15), rx(18), rx(15), Z]),
})

# listen: 고개를 이리저리 갸웃거리며 소리를 듣기 (주변에 상대가 없을 때)
T = [0, 0.3, 0.9, 1.2, 1.8, 2.1, 2.4]
M.anim("listen", 2.4, "once", {
    ("hi_head", "rotation"): keys(T, [Z, (0, 25, 20), (0, 25, 20), (0, -25, -20), (0, -25, -20), Z, Z]),
    ("neck", "rotation"): keys(T, [Z, rx(10), rx(10), rx(10), rx(10), Z, Z]),
    ("body", "position"): keys(T, [Z, py(-0.5), py(-0.5), py(-0.5), py(-0.5), Z, Z]),
})

# hurt: 움찔하며 깃털을 세움
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-8), rz(3), Z]),
    ("neck", "rotation"): keys(T, [Z, rx(15), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-25), Z, Z]),
    ("arm_l", "rotation"): keys(T, [Z, (20, 0, -40), Z, Z]),
    ("arm_r", "rotation"): keys(T, [Z, (20, 0, 40), Z, Z]),
})

# appear: 웅크리고 숨어 있다가 일어서서 몸을 털기
T = [0, 0.5, 0.8, 0.95, 1.1, 1.25, 1.6]
M.anim("appear", 1.6, "once", {
    **track(T, [LOW, LOW, {}, {}, {}, {}, {}], LEG_BONES),
    ("body", "position"): keys(T, [py(-3), py(-3), Z, Z, Z, Z, Z]),
    ("neck", "rotation"): keys(T, [rx(-30), rx(-30), rx(10), Z, Z, Z, Z]),
    ("body", "rotation"): keys(T, [Z, Z, Z, rz(10), rz(-10), rz(6), Z]),
    ("arm_l", "rotation"): keys(T, [Z, Z, Z, (20, 0, -40), Z, (20, 0, -30), Z]),
    ("arm_r", "rotation"): keys(T, [Z, Z, Z, (20, 0, 40), Z, (20, 0, 30), Z]),
})

# death: 비틀거리다 옆으로 쓰러짐 (마지막 자세 유지)
T = [0, 0.25, 0.8, 1.0, 1.6]
M.anim("death", 1.6, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(-8), rz(90), rz(85), rz(88)]),
    ("neck", "rotation"): keys(T, [Z, rx(15), rx(-10), rx(-15), rx(-15)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-20), rx(-15), rx(-15), rx(-15)]),
    ("thigh_l", "rotation"): keys(T, [Z, rx(10), rx(30), rx(25), rx(25)]),
    ("thigh_r", "rotation"): keys(T, [Z, rx(-10), rx(-15), rx(-20), rx(-20)]),
    ("tail1", "rotation"): keys(T, [Z, ry(10), ry(-10), ry(-5), ry(-5)]),
})

M.save(OUT, visible_box=(1, 1.5, 1))
