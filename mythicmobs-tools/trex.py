"""티라노사우루스 모델 생성: python3 mythicmobs-tools/trex.py
결과: mythicmobs-trex/trex.bbmodel, trex.png
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-trex")

M = Model("trex", (256, 128), {
    "hi":      [(116, 131, 74), (112, 126, 71)],
    "scale":   [(99, 112, 63), (96, 109, 61)],
    "mid":     (88, 100, 55),
    "lo":      (74, 84, 46),
    "stripe":  (60, 68, 38),
    "belly_hi": (198, 184, 130),
    "belly":   [(186, 172, 120), (182, 168, 116)],
    "belly_lo": (164, 150, 102),
    "tooth":   (240, 236, 216),
    "mouth":   (156, 62, 58),
    "mouth_d": (118, 44, 42),
    "eye":     (238, 202, 66),
    "pupil":   (24, 18, 14),
    "claw":    (58, 50, 44),
    "hitbox":  (200, 40, 40),
}, seed=23)


# ---------------------------------------------------------------- 칠하기 규칙
def scales(x, y, w, h):
    if (x + (y // 3) * 2) % 5 == 0 and y % 3 == 1:
        return "mid"                                       # 규칙적인 비늘 점
    return "mid" if M.chance(0.03) else "scale"


def side(belly_rows=3, stripe_rows=3):
    """옆면: 맨 윗줄 밝게, 등 쪽 줄무늬, 아래는 배."""
    def fn(x, y, w, h):
        if y >= h - belly_rows:
            return "belly_lo" if y == h - belly_rows else "belly"
        if y < stripe_rows and (x // 2) % 3 == 0:
            return "stripe"
        if y == 0:
            return "hi"
        if y == h - belly_rows - 1 and belly_rows:
            return "lo"
        return scales(x, y, w, h)
    return fn


def back(x, y, w, h):
    return "stripe" if (y // 2) % 3 == 0 else ("hi" if M.chance(0.3) else "scale")


def belly(x, y, w, h):
    return "belly_lo" if y % 2 == 1 else "belly"           # 배 비늘 띠


def leg(x, y, w, h):
    if y == h - 1:
        return "lo"
    if y == 0:
        return "hi"
    return scales(x, y, w, h)


def foot_front(x, y, w, h):
    if y >= h - 2 and x in (0, w // 2, w - 1):
        return "claw"                                      # 발톱 세 개
    return leg(x, y, w, h)


def arm_lower(x, y, w, h):
    return "claw" if y >= h - 1 else scales(x, y, w, h)


def skull_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x              # xx 0 = 앞쪽
        if y == 4 and xx == 2:
            return "eye"
        if y == 4 and xx == 3:
            return "pupil"
        if y == 3 and 1 <= xx <= 4:
            return "stripe"                               # 눈썹
        if y < 2 and (x // 2) % 3 == 0:
            return "stripe"
        if y == h - 1:
            return "lo"
        return scales(x, y, w, h)
    return fn


def snout_side(x, y, w, h):
    if y == h - 1:
        return "tooth" if x % 2 == 0 else "mouth_d"       # 윗니
    if y == h - 2:
        return "lo"                                       # 입술
    if y == 0:
        return "hi"
    return scales(x, y, w, h)


def snout_front(x, y, w, h):
    if y == 1 and x in (2, w - 3):
        return "pupil"                                    # 콧구멍
    if y == h - 1:
        return "tooth" if x % 2 == 1 else "mouth_d"
    if y == h - 2:
        return "lo"
    return scales(x, y, w, h)


def mouth(x, y, w, h):
    if x in (0, w - 1) or y == 0:
        return "tooth" if (x + y) % 2 == 0 else "mouth"
    return "mouth_d" if x in (w // 2 - 1, w // 2) else "mouth"   # 혀 가운데 골


def jaw_side(x, y, w, h):
    if y == 0:
        return "tooth" if x % 2 == 1 else "mouth_d"       # 아랫니
    if y == h - 1:
        return "belly"
    return scales(x, y, w, h)


def jaw_front(x, y, w, h):
    if y == 0:
        return "tooth" if x % 2 == 0 else "mouth_d"
    return "belly" if y == h - 1 else scales(x, y, w, h)



def stripe(*_):
    return "stripe"


# ---------------------------------------------------------------- 모델
M.bone("root", (-11.5, 0, 0))                       # 쓰러질 때 회전축 (왼쪽 바닥 모서리)

M.bone("body", (0, 28, 1), parent="root")
M.cube("body", "body", (-7, 20, -9), (14, 15, 20), {"*": side(4), "up": back, "down": belly})

M.bone("neck", (0, 31, -7), rx(20), parent="body")
M.cube("neck", "neck", (-5, 26, -15), (10, 10, 9), {"*": side(3), "up": back, "down": belly})

# 머리 (hi_ : 자식 뼈까지 함께 바라보는 방향을 따라 돈다). 목 기울기를 상쇄해 수평
M.bone("hi_head", (0, 34, -14), rx(-20), parent="neck")
M.cube("hi_head", "skull", (-7, 31, -22), (14, 11, 8),
       {"*": side(0, 2), "west": skull_side(True), "east": skull_side(False), "up": back})
M.cube("hi_head", "snout", (-5.5, 32, -33), (11, 8, 11),
       {"*": snout_side, "north": snout_front, "up": back, "down": mouth})
M.cube("hi_head", "brow_l", (-6, 42, -22), (2, 1, 4), {"*": stripe})
M.cube("hi_head", "brow_r", (4, 42, -22), (2, 1, 4), {"*": stripe})

M.bone("jaw", (0, 32, -17), parent="hi_head")
M.cube("jaw", "jaw", (-5, 28, -32), (10, 4, 15),
       {"*": jaw_side, "north": jaw_front, "up": mouth, "down": belly})

# 짧은 앞발 두 마디
for s, x0 in (("l", -8), ("r", 6)):
    cx = x0 + 1
    M.bone(f"arm_{s}", (cx, 26, -6), rx(25), parent="body")
    M.cube(f"arm_{s}", f"arm_{s}", (x0, 22, -7), (2, 4, 2), {"*": scales})
    M.bone(f"arm_{s}_lower", (cx, 22.5, -6), rx(55), parent=f"arm_{s}")
    M.cube(f"arm_{s}_lower", f"arm_{s}_lower", (x0, 18, -7), (2, 5, 2), {"*": arm_lower})

# 꼬리 세 마디
M.bone("tail1", (0, 30, 10), rx(6), parent="body")
M.cube("tail1", "tail1", (-5, 25, 10), (10, 9, 13), {"*": side(3), "up": back, "down": belly})
M.bone("tail2", (0, 30, 22), rx(-4), parent="tail1")
M.cube("tail2", "tail2", (-3.5, 26.5, 22), (7, 6, 13), {"*": side(2), "up": back, "down": belly})
M.bone("tail3", (0, 30, 34), rx(-6), parent="tail2")
M.cube("tail3", "tail3", (-2, 28, 34), (4, 4, 14), {"*": side(1, 1), "up": back, "down": belly})

# 다리: 바닐라처럼 곧게. 허벅지 -> 정강이 -> 발 (애니메이션에서만 굽힌다)
for s, cx in (("l", -7.5), ("r", 7.5)):
    M.bone(f"thigh_{s}", (cx, 25, 3), parent="root")
    M.cube(f"thigh_{s}", f"thigh_{s}", (cx - 4, 13, -2), (8, 15, 10),
           {"*": side(0, 2), "up": back, "down": leg})
    M.bone(f"shin_{s}", (cx, 14, 3), parent=f"thigh_{s}")
    M.cube(f"shin_{s}", f"shin_{s}", (cx - 2.5, 2, 0.5), (5, 13, 5), {"*": leg})
    M.bone(f"foot_{s}", (cx, 3, 3), parent=f"shin_{s}")
    M.cube(f"foot_{s}", f"foot_{s}", (cx - 3.5, 0, -7), (7, 3, 12),
           {"*": leg, "north": foot_front, "down": lambda *a: "lo"})

# 히트박스: 몸통(다리 포함) + 머리 + 꼬리 앞쪽
M.hitbox("b_body", "body", (-11, 0, -10), (22, 36, 22))
M.hitbox("b_head", "hi_head", (-8, 27, -33), (16, 16, 18))
M.hitbox("b_tail", "tail1", (-6, 24, 12), (12, 10, 12))


# ---------------------------------------------------------------- 애니메이션
TAIL = ("tail1", "tail2", "tail3")
ARMS = ("arm_l", "arm_r")


def per(names, times, *value_lists):
    return {(n, "rotation"): keys(times, vals) for n, vals in zip(names, value_lists)}


def same(names, times, vals):
    return {(n, "rotation"): keys(times, vals) for n in names}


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


# idle: 숨쉬기, 고개 까딱, 턱 들썩, 꼬리 흔들기
L = 3.0
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.3 * S(p))),
    ("neck", "rotation"): wave(L, lambda p: rx(2 * S(p))),
    ("hi_head", "rotation"): wave(L, lambda p: (-2 * S(p, 0.1), 3 * S(p, 0.3), 0)),
    ("jaw", "rotation"): wave(L, lambda p: rx(-3 * (0.5 + 0.5 * S(p, 0.25)))),
    ("tail1", "rotation"): wave(L, lambda p: ry(4 * S(p))),
    ("tail2", "rotation"): wave(L, lambda p: ry(5 * S(p, 0.15))),
    ("tail3", "rotation"): wave(L, lambda p: ry(7 * S(p, 0.3))),
    ("arm_l", "rotation"): wave(L, lambda p: rx(5 * S(p, 0, 2))),
    ("arm_r", "rotation"): wave(L, lambda p: rx(5 * S(p, 0.1, 2))),
}, "catmullrom")

# walk
L = 1.4
M.anim("walk", L, "loop", {
    **legs(L, 28, 30),
    ("body", "position"): wave(L, lambda p: py(0.8 * S(p, 0.25, 2))),
    ("body", "rotation"): wave(L, lambda p: (0, 3 * S(p), 3 * S(p))),
    ("neck", "rotation"): wave(L, lambda p: rx(3 * S(p, 0.1, 2))),
    ("hi_head", "rotation"): wave(L, lambda p: ry(-3 * S(p))),
    ("tail1", "rotation"): wave(L, lambda p: ry(-4 * S(p))),
    ("tail2", "rotation"): wave(L, lambda p: ry(-6 * S(p, 0.1))),
    ("tail3", "rotation"): wave(L, lambda p: ry(-8 * S(p, 0.2))),
    ("arm_l", "rotation"): wave(L, lambda p: rx(8 * S(p, 0.1, 2))),
    ("arm_r", "rotation"): wave(L, lambda p: rx(8 * S(p, 0.1, 2))),
}, "catmullrom")

# run: 몸을 앞으로 숙이고 꼬리를 쭉 편 채 질주
L = 0.8
M.anim("run", L, "loop", {
    **legs(L, 42, 45),
    ("body", "position"): wave(L, lambda p: py(1.5 * S(p, 0.25, 2))),
    ("body", "rotation"): wave(L, lambda p: (-10 + 2 * S(p, 0, 2), 2 * S(p), 2 * S(p))),
    ("neck", "rotation"): wave(L, lambda p: rx(-8 + 3 * S(p, 0.1, 2))),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-4 + 2 * S(p, 0.2, 2))),
    ("jaw", "rotation"): wave(L, lambda p: rx(-8 - 4 * S(p, 0, 2))),
    ("tail1", "rotation"): wave(L, lambda p: (-6, -3 * S(p), 0)),
    ("tail2", "rotation"): wave(L, lambda p: (2, -4 * S(p, 0.1), 0)),
    ("tail3", "rotation"): wave(L, lambda p: (4, -6 * S(p, 0.2), 0)),
    ("arm_l", "rotation"): wave(L, lambda p: rx(-25)),
    ("arm_r", "rotation"): wave(L, lambda p: rx(-25)),
}, "catmullrom")

# attack (물기): 고개를 젖혀 입을 벌렸다가 0.5초에 덥석
T = [0, 0.3, 0.5, 0.65, 1.0]
M.anim("attack", 1.0, "once", {
    ("neck", "rotation"): keys(T, [Z, rx(12), rx(-18), rx(-15), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-8), rx(-6), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-38), Z, Z, Z]),
    ("body", "rotation"): keys(T, [Z, rx(3), rx(-6), rx(-5), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-4), rx(6), rx(5), Z]),
})

# roar (포효): 몸을 세우고 입을 크게 벌린 채 고개를 흔든다
T = [0, 0.4, 0.6, 1.6, 1.9, 2.2]
M.anim("roar", 2.2, "once", {
    ("body", "rotation"): keys(T, [Z, rx(6), rx(8), rx(8), rx(3), Z]),
    ("neck", "rotation"): keys(T, [Z, rx(22), rx(26), rx(26), rx(8), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-40), rx(-45), rx(-45), rx(-10), Z]),
    **same(ARMS, T, [Z, rx(35), rx(40), rx(40), rx(10), Z]),
    **per(("tail1", "tail2"), T, [Z, rx(-8), rx(-10), rx(-10), rx(-3), Z],
          [Z, rx(-5), rx(-6), rx(-6), rx(-2), Z]),
    ("hi_head", "rotation"): keys(
        [0, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.9, 2.2],
        [Z, rx(18), rx(22), (22, 0, 7), (22, 0, -7), (22, 0, 7), (22, 0, -7), rx(22), rx(5), Z]),
})

# tailswipe (꼬리치기): 몸을 틀었다가 꼬리를 휘두른다 (0.6초에 맞음)
T = [0, 0.35, 0.6, 0.85, 1.2]
M.anim("tailswipe", 1.2, "once", {
    ("body", "rotation"): keys(T, [Z, ry(-20), ry(35), ry(30), Z]),
    **per(TAIL, T, [Z, ry(-15), ry(30), ry(20), Z], [Z, ry(-15), ry(30), ry(25), Z],
          [Z, ry(-10), ry(35), ry(25), Z]),
    ("neck", "rotation"): keys(T, [Z, ry(10), ry(-15), ry(-10), Z]),
    ("thigh_l", "rotation"): keys(T, [Z, rx(-8), rx(8), rx(6), Z]),
    ("thigh_r", "rotation"): keys(T, [Z, rx(8), rx(-8), rx(-6), Z]),
})

# stomp (발 구르기): 오른발을 높이 들었다가 0.85초에 쾅
T = [0, 0.5, 0.75, 0.85, 1.1, 1.4]
M.anim("stomp", 1.4, "once", {
    ("thigh_r", "rotation"): keys(T, [Z, rx(55), rx(58), rx(-5), Z, Z]),
    ("shin_r", "rotation"): keys(T, [Z, rx(-45), rx(-48), Z, Z, Z]),
    ("foot_r", "rotation"): keys(T, [Z, rx(-10), rx(-10), rx(5), Z, Z]),
    ("body", "rotation"): keys(T, [Z, (6, 0, -6), (7, 0, -7), (-4, 0, 2), rx(-2), Z]),
    ("body", "position"): keys(T, [Z, py(1), py(1.5), py(-1.5), Z, Z]),
    ("neck", "rotation"): keys(T, [Z, rx(10), rx(12), rx(-15), rx(-8), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-15), rx(-20), rx(-30), rx(-10), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-6), rx(-6), rx(6), rx(3), Z]),
    **same(ARMS, T, [Z, rx(20), rx(25), rx(-10), Z, Z]),
})

# sniff (냄새 맡기): 고개를 땅까지 숙여 킁킁 (평화로울 때)
T = [0, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.2, 2.6]
M.anim("sniff", 2.6, "once", {
    ("neck", "rotation"): keys(T, [Z] + [rx(-28)] * 7 + [rx(-5), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-10), (-14, 8, 0), (-10, 8, 0), (-14, -8, 0),
                                     (-10, -8, 0), rx(-14), rx(-10), Z, Z]),
    ("body", "rotation"): keys(T, [Z] + [rx(-6)] * 7 + [rx(-1), Z]),
    ("tail1", "rotation"): keys(T, [Z] + [rx(-8)] * 7 + [rx(-2), Z]),
    ("jaw", "rotation"): keys(T, [Z, Z, rx(-3), Z, rx(-3), Z, rx(-3), Z, Z, Z]),
})

# hurt: 맞았을 때 움찔
T = [0, 0.1, 0.25, 0.5]
M.anim("hurt", 0.5, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-5), rz(2), Z]),
    ("neck", "rotation"): keys(T, [Z, rx(-10), rx(3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rz(10), rz(-4), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-20), rx(-5), Z]),
    ("tail1", "rotation"): keys(T, [Z, ry(10), ry(-4), Z]),
})

# appear (등장): 웅크린 채 고개를 숙이고 있다가 일어나며 포효
T = [0, 0.4, 0.8, 1.0, 1.5, 2.0]
M.anim("appear", 2.0, "once", {
    ("neck", "rotation"): keys(T, [rx(-30), rx(-30), rx(15), rx(25), rx(25), Z]),
    ("hi_head", "rotation"): keys([0, 0.4, 0.8, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 2.0],
                                 [rx(-15), rx(-15), rx(5), rx(15), (15, 0, 6), (15, 0, -6),
                                  (15, 0, 6), (15, 0, -6), rx(15), Z]),
    ("jaw", "rotation"): keys(T, [Z, Z, rx(-20), rx(-40), rx(-40), Z]),
    ("body", "rotation"): keys(T, [rx(-10), rx(-10), rx(4), rx(6), rx(6), Z]),
    ("tail1", "rotation"): keys(T, [rx(10), rx(10), rx(-5), rx(-8), rx(-8), Z]),
    **same(ARMS, T, [rx(30), rx(30), rx(20), rx(40), rx(40), Z]),
})

# death: 비틀거리다 옆으로 쓰러지고 입이 벌어진 채 멈춤
T = [0, 0.4, 1.2, 1.4, 1.6, 2.2]
M.anim("death", 2.2, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(-6), rz(90), rz(84), rz(88), rz(88)]),
    ("neck", "rotation"): keys(T, [Z, rx(15), rx(-10), rx(-15), rx(-15), rx(-15)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-5), rx(-10), rx(-10), rx(-10)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-30), rx(-20), rx(-25), rx(-25), rx(-25)]),
    ("tail1", "rotation"): keys(T, [Z, rx(-10), rx(5), rx(8), rx(8), rx(8)]),
    **same(ARMS, T, [Z, rx(40), rx(10), rx(10), rx(10), rx(10)]),
    ("thigh_r", "rotation"): keys(T, [Z, rx(-10), rx(15), rx(20), rx(20), rx(20)]),
})

M.save(OUT, visible_box=(2.5, 2.75, 1.4))
