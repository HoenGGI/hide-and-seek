"""회색곰 모델 생성: python3 mythicmobs-tools/grizzly.py
결과: mythicmobs-grizzly/grizzly.bbmodel, grizzly.png
갈색 털 끝이 은빛으로 센(grizzled) 큰 곰. 어깨 혹, 밝은 주둥이, 둥근 귀, 하얀 앞발톱.
앞다리는 몸통에 붙어 있어서 뒷다리로 일어설 수 있다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-grizzly")

M = Model("grizzly", (128, 128), {
    "tip":      (170, 138, 100),
    "fur_hi":   (132, 96, 62),
    "fur":      (110, 78, 48),
    "fur_mid":  (96, 66, 40),
    "fur_lo":   (78, 53, 32),
    "fur_deep": (60, 40, 24),
    "muzzle":   (172, 138, 98),
    "muzzle_d": (142, 110, 76),
    "nose":     (28, 22, 20),
    "eye":      (20, 16, 14),
    "claw":     (216, 208, 188),
    "mouth":    (150, 70, 70),
    "tooth":    (236, 232, 220),
}, seed=41)


# ---------------------------------------------------------------- 칠하기 규칙
def fur(x, y, w, h):
    if y == 0 and h > 2:
        return "fur_hi"
    if y == h - 1 and h > 2:
        return "fur_lo"
    return "fur_mid" if (x + y // 3) % 4 == 0 else "fur"


def grizzled(x, y, w, h):
    """등과 어깨: 털 끝이 은빛으로 센 무늬."""
    if (x * 3 + y * 5) % 7 == 0:
        return "tip"
    return "fur_hi" if (x + y) % 3 == 0 else "fur"


def under(x, y, w, h):
    return "fur_lo"


def leg(x, y, w, h):
    if y >= h - 2:
        return "fur_deep"
    return "fur_lo" if (x + y // 3) % 4 == 0 else "fur_mid"   # 다리는 더 짙게


def paw_front(x, y, w, h):
    if y == h - 1:
        return "claw" if x % 2 == 0 else "fur_deep"           # 하얀 발톱
    return leg(x, y, w, h)


def head_front(x, y, w, h):
    if y == 3 and x in (2, w - 3):
        return "eye"                                           # 작은 눈
    if y <= 1 and (x <= 1 or x >= w - 2):
        return "fur_hi"
    return fur(x, y, w, h)


def snout_front(x, y, w, h):
    if y == h - 1:
        return "muzzle_d"
    return "muzzle"


def ear(x, y, w, h):
    return "fur_deep" if (x in (1,) and y >= 1) else "fur_mid"


def jaw_front(x, y, w, h):
    return "tooth" if (y == 0 and x in (0, w - 1)) else "muzzle_d"


def mouth(x, y, w, h):
    return "mouth"


FUR = {"*": fur, "up": grizzled, "down": under}

# ---------------------------------------------------------------- 모델
M.bone("root", (-7, 0, 0))                          # 쓰러질 때 회전축 (왼쪽 바닥 모서리)

M.bone("body", (0, 12, 8), parent="root")           # 엉덩이 축: 일어설 때 여기서 돈다
M.cube("body", "body", (-7, 10, -10), (14, 13, 21), FUR)
M.cube("body", "hump", (-6, 23, -9), (12, 3, 9), {"*": grizzled, "down": under})   # 어깨 혹

M.bone("hi_head", (0, 20, -10), parent="body")
M.cube("hi_head", "head", (-5, 14, -17), (10, 9, 7), {**FUR, "north": head_front})
M.cube("hi_head", "snout", (-3, 15, -21), (6, 4, 4),
       {"*": lambda *a: "muzzle", "north": snout_front, "down": lambda *a: "muzzle_d"})
M.cube("hi_head", "nose", (-1.5, 17, -22), (3, 2, 1), {"*": lambda *a: "nose"})
M.cube("hi_head", "ear_l", (-5, 23, -14), (3, 3, 2), {"*": ear})
M.cube("hi_head", "ear_r", (2, 23, -14), (3, 3, 2), {"*": ear})
M.bone("jaw", (0, 14, -16), parent="hi_head")
M.cube("jaw", "jaw", (-2.5, 13, -21), (5, 2, 5),
       {"*": lambda *a: "muzzle_d", "north": jaw_front, "up": mouth})

M.bone("tail", (0, 21, 11), parent="body")
M.cube("tail", "tail", (-1, 19, 11), (2, 3, 2), {"*": fur})

# 앞다리는 몸통에 붙인다 (일어서면 같이 들린다). 뒷다리는 땅에 고정.
for name, cx, cz, parent in (("leg_fl", -4, -5, "body"), ("leg_fr", 4, -5, "body"),
                             ("leg_bl", -4, 7, "root"), ("leg_br", 4, 7, "root")):
    M.bone(name, (cx, 13, cz), parent=parent)
    front = name.startswith("leg_f")
    M.cube(name, name, (cx - 2.5, 0, cz - 2.5), (5, 13, 5),
           {"*": leg, "north": paw_front if front else leg, "up": fur,
            "down": lambda *a: "fur_deep"})

# 히트박스: 몸통(다리 포함) + 머리
M.hitbox("b_body", "body", (-10, 0, -10), (20, 26, 20))
M.hitbox("b_head", "hi_head", (-6, 11, -23), (12, 13, 12))


# ---------------------------------------------------------------- 애니메이션
LEGS = ("leg_fl", "leg_fr", "leg_bl", "leg_br")


def gait(L, amp, bob, extra, gallop=False):
    if gallop:
        ph = {"leg_fl": 0, "leg_fr": 0.1, "leg_bl": 0.5, "leg_br": 0.6}
    else:
        ph = {"leg_fl": 0, "leg_fr": 0.5, "leg_bl": 0.5, "leg_br": 0}
    tr = {(n, "rotation"): wave(L, lambda p, s=s: rx(amp * S(p, s))) for n, s in ph.items()}
    tr[("body", "position")] = wave(L, lambda p: py(bob * S(p, 0.25, 1 if gallop else 2)))
    tr.update(extra)
    return tr


# idle: 숨쉬기, 고개를 천천히 흔들며 냄새 맡기
L = 3.6
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.3 * S(p))),
    ("hi_head", "rotation"): wave(L, lambda p: (2 * S(p, 0, 2), 8 * S(p), 0)),
    ("jaw", "rotation"): keys([0, 2.4, 2.6, 2.8, 3.6], [Z, Z, rx(-8), Z, Z]),
}, "catmullrom")

# walk: 어깨를 흔들며 어슬렁어슬렁, 고개를 좌우로
L = 1.3
M.anim("walk", L, "loop", gait(L, 22, 0.4, {
    ("body", "rotation"): wave(L, lambda p: (0, 2 * S(p), 3 * S(p))),
    ("hi_head", "rotation"): wave(L, lambda p: (-4 + 3 * S(p, 0.1, 2), -5 * S(p), 0)),
}), "catmullrom")

# run: 몸을 접었다 폈다 하며 뛰기
L = 0.6
M.anim("run", L, "loop", gait(L, 38, 1.2, {
    ("body", "rotation"): wave(L, lambda p: rx(5 * S(p, 0.25))),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-6 - 5 * S(p, 0.25))),
}, gallop=True), "catmullrom")

# attack: 앞발을 들어 0.45초에 옆으로 후려치기
T = [0, 0.25, 0.45, 0.6, 0.9]
M.anim("attack", 0.9, "once", {
    ("leg_fl", "rotation"): keys(T, [Z, (75, 0, -20), (25, 0, 30), (15, 0, 15), Z]),
    ("leg_fl", "position"): keys(T, [Z, py(3), py(1), Z, Z]),
    ("body", "rotation"): keys(T, [Z, (6, 0, 6), (0, -8, -5), (0, -5, -3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, (5, 10, 0), (-5, -15, 0), (-3, -10, 0), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-30), rx(-20), Z, Z]),
})

# maul: 뒷다리로 일어섰다가 1.1초에 두 앞발로 내려찍기
T = [0, 0.5, 0.8, 1.0, 1.1, 1.3, 1.8]
STAND = rx(55)
M.anim("maul", 1.8, "once", {
    ("body", "rotation"): keys(T, [Z, STAND, rx(60), rx(10), rx(-6), rx(-4), Z]),
    ("body", "position"): keys(T, [Z, py(1), py(1), Z, py(-1), py(-0.5), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-40), rx(-45), rx(-5), rx(5), rx(3), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-35), rx(-40), rx(-30), Z, Z, Z]),
    ("leg_fl", "rotation"): keys(T, [Z, (-20, 0, -15), (-10, 0, -20), rx(30), rx(10), rx(5), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, (-20, 0, 15), (-10, 0, 20), rx(30), rx(10), rx(5), Z]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-8), rx(-8), Z, Z, Z, Z]),
    ("leg_br", "rotation"): keys(T, [Z, rx(-8), rx(-8), Z, Z, Z, Z]),
})

# roar: 뒷다리로 우뚝 일어서서 포효
T = [0, 0.5, 0.7, 1.0, 1.3, 1.6, 1.9, 2.4]
UP = rx(70)
M.anim("roar", 2.4, "once", {
    ("body", "rotation"): keys(T, [Z, UP, UP, UP, UP, UP, rx(20), Z]),
    ("body", "position"): keys(T, [Z, py(1), py(1), py(1), py(1), py(1), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-55), rx(-45), (-45, 15, 0), (-45, -15, 0),
                                      rx(-50), rx(-15), Z]),
    ("jaw", "rotation"): keys(T, [Z, Z, rx(-45), rx(-45), rx(-45), rx(-20), Z, Z]),
    ("leg_fl", "rotation"): keys(T, [Z, (-55, 0, -20), (-55, 0, -25), (-50, 0, -20),
                                     (-55, 0, -25), (-50, 0, -20), rx(-10), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, (-55, 0, 20), (-55, 0, 25), (-50, 0, 20),
                                     (-55, 0, 25), (-50, 0, 20), rx(-10), Z]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-10), rx(-10), rx(-10), rx(-10), rx(-10), Z, Z]),
    ("leg_br", "rotation"): keys(T, [Z, rx(-10), rx(-10), rx(-10), rx(-10), rx(-10), Z, Z]),
})

# sniff: 고개를 땅에 대고 킁킁
T = [0, 0.4, 0.6, 0.8, 1.0, 1.4, 1.6, 1.8, 2.5]
M.anim("sniff", 2.5, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(-35), rx(-30), rx(-35), rx(-30), (-30, 20, 0),
                                      (-35, 20, 0), (-30, 20, 0), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-4), rx(-4), rx(-4), rx(-4), rx(-4), rx(-4), rx(-4), Z]),
}, "catmullrom")

# hurt: 움찔하며 입을 벌림
T = [0, 0.1, 0.25, 0.5]
M.anim("hurt", 0.5, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-6), rz(2), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(12), rx(-3), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-30), Z, Z]),
})

# appear: 기지개를 켜고 몸을 털기
T = [0, 0.4, 0.7, 0.85, 1.0, 1.15, 1.3, 1.8]
M.anim("appear", 1.8, "once", {
    ("body", "rotation"): keys(T, [rx(-8), rx(-8), Z, rz(8), rz(-8), rz(6), Z, Z]),
    ("leg_fl", "rotation"): keys(T, [rx(40), rx(40), Z, Z, Z, Z, Z, Z]),
    ("leg_fr", "rotation"): keys(T, [rx(40), rx(40), Z, Z, Z, Z, Z, Z]),
    ("hi_head", "rotation"): keys(T, [rx(15), rx(20), Z, rz(-12), rz(12), rz(-8), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-35), Z, Z, Z, Z, Z, Z]),
})

# death: 옆으로 털썩 쓰러짐 (마지막 자세 유지)
T = [0, 0.3, 1.0, 1.2, 1.4, 1.8]
M.anim("death", 1.8, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(-5), rz(90), rz(84), rz(88), rz(88)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-5), rx(-12), rx(-14), rx(-14)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-20), rx(-15), rx(-15), rx(-15), rx(-15)]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(8), rx(-10), rx(-20), rx(-20), rx(-20)]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-6), rx(10), rx(15), rx(15), rx(15)]),
})

M.save(OUT, visible_box=(1.5, 2, 1))
