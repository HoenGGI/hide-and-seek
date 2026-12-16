"""하늘사자 모델 생성: python3 mythicmobs-tools/skylion.py
결과: mythicmobs-skylion/skylion.bbmodel, skylion.png
천국 섬의 들판을 거니는 날개 달린 흰 사자. 어깨 높이 약 1.4블록, 길이 약 2.3블록 (꼬리 빼고).
- 몸: 흰 털, 깊은 가슴과 잘록한 허리, 굵은 앞다리와 큰 뒷다리 허벅지. 위는 밝고 배는 옅은 그림자.
- 갈기: 얼굴을 고리처럼 둘러싸는 금빛 갈기 (위, 양옆, 턱 아래, 뒤 네 겹)와 가슴까지 늘어진 갈기 술.
  결을 따라 세로 줄이 있고 아래 끝은 짙다. 얼굴 둘레에 바깥 끝이 해살처럼 뾰족한 갈기 판 두 겹
  (앞은 밝은 금빛, 뒤는 짙은 금빛, 뾰족한 끝이 엇갈림).
- 얼굴: 눈썹 능선, 가로로 가는 눈 (빛나지 않는 짙은 색), 콧등, 넓은 코, 뒤집힌 Y자 입, 송곳니가 보이는 아래턱.
- 날개: 어깨에서 솟은 깃털 날개. 쉴 때는 몸 옆을 따라 뒤로 접혀 있고 위로 둥글게 솟는다.
  덮깃(금빛 앞가장자리, 앞가장자리를 따라 휘는 줄, 물결 모양 아래 끝)과 칼깃(끝이 둥글게 갈라짐) 겹.
  세 마디라 펼칠 때와 날갯짓할 때 끝이 늦게 따라온다.
- 꼬리: 세 마디로 늘어졌다가 끝이 들리는 가는 꼬리, 끝에 금빛 술.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-skylion")

M = Model("skylion", (256, 256), {
    "fur_hi":    (252, 250, 244),
    "fur":       (240, 236, 226),
    "fur_m":     (222, 214, 198),
    "fur_d":     (196, 186, 166),
    "gold_hi":   (255, 232, 150),
    "gold":      (238, 192, 84),
    "gold_d":    (200, 148, 58),
    "gold_dd":   (158, 110, 40),
    "eye":       (44, 40, 56),
    "nose":      (124, 98, 104),
    "mouth":     (96, 60, 66),
    "tooth":     (246, 244, 236),
    "pad":       (176, 156, 150),
    "feather":   (253, 253, 255),
    "feather_m": (234, 238, 246),
    "feather_d": (204, 212, 228),
    "feather_dd": (172, 182, 206),
}, seed=613)

CLEAR = (0, 0, 0, 0)


def solid(c):
    return lambda *a: c


def plane_front(cx0, cy1, shape):
    """앞뒤로 선 판 (북쪽/남쪽 면): 텍스처 칸 -> 모델 좌표 (x, y). 북쪽 면은 x 0 = +X 쪽."""
    def north(x, y, w, h):
        return shape(cx0 + (w - 1 - x) + 0.5, cy1 - y - 0.5, True)

    def south(x, y, w, h):
        return shape(cx0 + x + 0.5, cy1 - y - 0.5, False)
    return {"*": solid(CLEAR), "north": north, "south": south}


# ---------------------------------------------------------------- 칠하기 규칙
def fur(x, y, w, h):
    """털: 위 두 줄 밝고 아래 두 줄 옅은 그림자."""
    if y < 2:
        return "fur_hi"
    if y >= h - 2:
        return "fur_m"
    return "fur"


def fur_up(x, y, w, h):
    return "fur_hi"


def belly(x, y, w, h):
    return "fur_m"


def mane(x, y, w, h):
    """갈기: 결을 따라 세로 줄, 위는 밝고 아래 끝은 짙다."""
    if y == 0:
        return "gold_hi"
    if y >= h - 1:
        return "gold_dd"
    if x % 3 == 0:
        return "gold_d"
    return "gold" if y < h - 3 else "gold_d"


def mane_up(x, y, w, h):
    return "gold_hi" if x % 3 else "gold"


MANE = {"*": mane, "up": mane_up, "down": solid("gold_dd")}
FUR = {"*": fur, "up": fur_up, "down": belly}


def face(x, y, w, h):
    """얼굴 (8x8). 아래 가운데는 주둥이가 가린다."""
    m = min(x, w - 1 - x)                                   # 0 = 바깥 가장자리, 3 = 가운데
    if y == 2:
        return "fur_m" if m in (1, 2) else "fur"            # 눈썹 능선
    if y == 3:
        if m in (1, 2):
            return "eye"                                    # 가로로 가는 눈 (빛나지 않음)
        return "fur_hi"
    if y == 4:
        return "fur_hi" if m < 3 else "fur"
    if m == 3 and y < 2:
        return "fur_hi"                                     # 콧등 위
    return "fur" if y < 2 else "fur_hi"


def muzzle_front(x, y, w, h):
    """주둥이 (5x4): 넓은 코, 인중, 입 선."""
    m = min(x, w - 1 - x)
    if y == 0:
        return "nose" if m >= 1 else "fur_hi"
    if y == 1:
        return "mouth" if m == 2 else "fur_hi"            # 인중
    if y == 2:
        return "mouth" if m == 1 else "fur_hi"            # 양옆으로 갈라지는 입 (뒤집힌 Y)
    return "fur_hi"


def muzzle_up(x, y, w, h):
    if y == 0 and 1 <= x <= w - 2:
        return "nose"                                       # 코 (윗면 y 0 = 앞)
    return "fur_hi" if 1 <= x <= w - 2 else "fur"


def jaw_front(x, y, w, h):
    if y == 0 and x in (0, w - 1):
        return "tooth"                                      # 송곳니
    return "fur_hi"


def paw_front(x, y, w, h):
    """발 앞: 발가락 사이 줄 두 개."""
    if y == h - 1 and x in (1, w - 2):
        return "fur_d"
    return "fur_hi" if y == 0 else "fur"


PAW = {"*": fur, "north": paw_front, "up": fur_up, "down": solid("pad")}

# ---------------------------------------------------------------- 몸
M.bone("root", (-5, 0, 0))                                  # 쓰러질 때 회전축 (왼쪽 바닥 모서리)
M.bone("body", (0, 16, 0), parent="root")
M.cube("body", "chest", (-5, 11, -11), (10, 11, 11), FUR)
M.cube("body", "hind", (-4.5, 11.5, 0), (9, 9.5, 11), FUR)
M.cube("body", "rump", (-4, 12, 11), (8, 8, 1.5), FUR)

# 머리 + 갈기 (갈기는 머리를 따라 움직인다)
M.bone("hi_head", (0, 20, -11), parent="body")
M.cube("hi_head", "head", (-4, 16, -19), (8, 8, 7), {**FUR, "north": face})
M.cube("hi_head", "muzzle", (-2.5, 16.5, -22), (5, 4, 3), {**FUR, "north": muzzle_front, "up": muzzle_up})
M.cube("hi_head", "brow", (-4, 21.5, -19.5), (8, 1, 0.5), {"*": solid("fur_m"), "up": solid("fur_hi")})
M.bone("jaw", (0, 16.5, -18), parent="hi_head")
M.cube("jaw", "jaw", (-2, 15, -21.5), (4, 1.5, 4), {"*": solid("fur"), "north": jaw_front, "up": solid("mouth"),
                                                    "down": solid("fur_m")})
# 갈기 고리: 뒤 / 위 / 양옆 / 턱 아래 / 가슴 술
M.cube("hi_head", "mane_back", (-7, 12, -14), (14, 15, 4), MANE)
M.cube("hi_head", "mane_top", (-6, 24, -16.5), (12, 3.5, 3), MANE)
M.cube("hi_head", "mane_l", (-7.5, 14, -16.5), (3.5, 10.5, 3), MANE)
M.cube("hi_head", "mane_r", (4, 14, -16.5), (3.5, 10.5, 3), MANE)
M.cube("hi_head", "mane_chin", (-5, 12, -17.5), (10, 4.5, 4), MANE)
M.cube("hi_head", "mane_tuft", (-4, 8, -14), (8, 4.5, 3), MANE)
M.cube("hi_head", "mane_crest", (-4, 27, -14), (8, 1.5, 6), MANE)


def mane_ring(z_phase, dark):
    """얼굴 둘레 갈기 판: 바깥 가장자리가 해살처럼 뾰족뾰족하고, 결이 바깥으로 뻗는다."""
    def shape(x, y, front):
        dx, dy = x, (y - 19) / 1.1
        r = math.hypot(dx, dy)
        th = math.atan2(dy, dx)
        k = (th * 8 / math.pi + z_phase) % 2
        r_out = 9.2 + 1.8 * abs(k - 1)                     # 뾰족한 바깥 끝
        if r > r_out:
            return CLEAR
        if r > r_out - 1.2:
            return "gold_dd" if dark else "gold_d"
        stripe = int((th * 16 / math.pi + z_phase * 2) % 2)  # 바깥으로 뻗는 결
        if dark:
            return "gold_d" if stripe else "gold_dd"
        return "gold" if stripe else "gold_hi"
    return shape


M.cube("hi_head", "mane_ring", (-11, 7, -16.6), (22, 24, 0), plane_front(-11, 31, mane_ring(0, False)))
M.cube("hi_head", "mane_ring2", (-11.5, 6.5, -12.2), (23, 25, 0), plane_front(-11.5, 31.5, mane_ring(1, True)))

for s, x0 in (("l", -4.5), ("r", 2.5)):
    M.cube("hi_head", f"ear_{s}", (x0, 27, -15.5), (2, 2, 1),
           {"*": solid("fur"), "north": lambda x, y, w, h: "fur_m" if y == 1 else "fur_hi", "up": solid("fur_hi")})

# 다리: 두 마디 (왼쪽 = -X)
for s, sd in (("l", -1), ("r", 1)):
    cx = 3 * sd
    # 앞다리: 굵은 위팔 / 아래팔 / 큰 발
    b = f"leg_f{s}"
    M.bone(b, (cx, 15, -6), parent="body")
    M.cube(b, f"{b}_up", (cx - 2, 7, -8.25), (4, 9, 4.5), FUR)
    M.bone(f"{b}2", (cx, 7.5, -6), parent=b)
    M.cube(f"{b}2", f"{b}_low", (cx - 1.75, 2, -7.75), (3.5, 6, 3.5), FUR)
    M.cube(f"{b}2", f"{b}_paw", (cx - 2.25, 0, -9), (4.5, 2, 5), PAW)
    # 뒷다리: 큰 허벅지 / 정강이 / 발
    b = f"leg_b{s}"
    M.bone(b, (cx, 17, 6), parent="body")
    M.cube(b, f"{b}_up", (cx - 2, 9, 3), (4, 10, 7), FUR)
    M.bone(f"{b}2", (cx, 9.5, 7), parent=b)
    M.cube(f"{b}2", f"{b}_low", (cx - 1.75, 2, 5.75), (3.5, 8, 3.5), FUR)
    M.cube(f"{b}2", f"{b}_paw", (cx - 2.25, 0, 4.75), (4.5, 2, 5), PAW)

# 꼬리: 아래로 늘어졌다가 끝이 들리고, 끝에 금빛 술
M.bone("tail1", (0, 19, 12), rx(40), parent="body")
M.cube("tail1", "tail1", (-0.75, 18.25, 12), (1.5, 1.5, 7), {"*": solid("fur"), "up": solid("fur_hi")})
M.bone("tail2", (0, 19, 19), rx(-15), parent="tail1")
M.cube("tail2", "tail2", (-0.75, 18.25, 19), (1.5, 1.5, 7), {"*": solid("fur"), "up": solid("fur_hi")})
M.bone("tail3", (0, 19, 26), rx(-35), parent="tail2")
M.cube("tail3", "tail3", (-0.6, 18.4, 26), (1.2, 1.2, 4), {"*": solid("fur"), "up": solid("fur_hi")})
M.cube("tail3", "tail_tuft", (-1.25, 17.75, 29.5), (2.5, 2.5, 3.5), MANE)

# ---------------------------------------------------------------- 날개
# 날개 좌표: u = 어깨에서 바깥쪽 거리 (0 ~ 26), y = 높이.
# 앞가장자리는 어깨(21)에서 솟아 u 10 에서 가장 높고(37) 끝으로 갈수록 내려온다.
# 칼깃 끝은 몸 쪽이 짧고(16) 바깥쪽으로 길어지다가(u 22 에서 12) 날개 끝에서 다시 올라와 닫힌다.
SX = 4.5                                                    # 어깨 x
WZ = -5.0                                                   # 날개 판 z
WU = 26.0
FW = 3                                                      # 깃 하나 폭


def w_top(u):
    if u <= 10:
        return 21 + 16 * math.sin(math.pi / 2 * u / 10)
    return 37 - 12 * ((u - 10) / 16) ** 1.3


def w_bot(u):
    if u <= 22:
        return 16 - 4 * (u / 22) ** 1.1
    return 12 + (u - 22) * 3.25


def w_slope(u):
    return (w_top(min(u + 0.25, WU)) - w_top(max(u - 0.25, 0))) / 0.5


def w_rr(u, y):
    """앞가장자리에서 수직 거리 (가파른 곳에서도 줄 두께가 같게)."""
    return (w_top(u) - y) / math.sqrt(1 + w_slope(u) ** 2)


def flight(x, y, front):
    """뒤 겹: 칼깃. 바깥 칼깃(u 17 부터)은 4칸 내려갈 때마다 1칸씩 바깥으로 벌어지고,
    깃 끝이 둥글게 갈라진다. 깃마다 그림자 줄과 밝은 줄, 바깥 칼깃은 끝이 짙다."""
    u = abs(x) - SX
    if u < 0 or u > WU:
        return CLEAR
    top = w_top(u)
    if y > top - 1 or y < w_bot(u):
        return CLEAR
    sl = u if u < 17 else 17 + (u - 17) - (37 - y) * 0.25
    i = math.floor(sl / FW)
    p = sl - i * FW
    edge = p < 1 or p > FW - 1
    bf = w_bot(u) + (1 if edge else 0)
    if y < bf:
        return CLEAR
    d = y - bf
    outer = u > 14
    if d < 1:
        return "feather_dd" if outer else "feather_d"
    if outer and d < 3:
        return "feather_d"
    if p < 1:
        return "feather_d" if front else "feather_m"
    if p > FW - 1:
        return "feather_m" if front else "feather"
    return "feather_m" if front else ("feather" if d > 5 else "feather_m")


def covert(x, y, front):
    """덮깃: 금빛 앞가장자리, 앞가장자리를 따라 휘는 줄 하나, 물결 모양 아래 끝."""
    u = abs(x) - SX
    if u < 0 or u > WU:
        return CLEAR
    rr = w_rr(u, y)
    q = u % 4
    scallop = 0.8 if (q < 1 or q > 3) else 0
    length = 9 - 3 * (u / WU) - scallop
    if rr < 0 or rr > length or y < w_bot(u) + 1:
        return CLEAR
    if rr < 1.1:
        return "gold"
    if rr < 2.1:
        return "gold_hi" if u < 5 else "feather"
    if 4.5 <= rr < 5.5:
        return "feather_d" if front else "feather_m"
    if rr > length - 1:
        return "feather_d" if front else "feather_m"
    return "feather_m" if front else "feather"


FOLD = 58                                                   # 접었을 때 뒤로 젖혀진 각도
SPLIT = (0, 9, 18, WU)
for s, sd in (("l", -1), ("r", 1)):
    for k in range(3):
        b = f"wing_{s}{k + 1}"
        u0, u1 = SPLIT[k], SPLIT[k + 1]
        us = [u0 + 0.5 * j for j in range(int((u1 - u0) * 2) + 1)]
        ylo = math.floor(min(w_bot(u) for u in us)) - 1
        yhi = math.ceil(max(w_top(u) for u in us)) + 1
        piv = (sd * (SX + u0), w_top(u0) - 1, WZ)
        if k == 0:
            M.bone(b, piv, (0, FOLD * -sd, 0), parent="body")
        else:
            M.bone(b, piv, parent=f"wing_{s}{k}")
        xa = SX + u0 if sd > 0 else -(SX + u1)
        w = u1 - u0
        M.cube(b, f"{b}_covert", (xa, ylo, WZ - 0.4), (w, yhi - ylo, 0), plane_front(xa, yhi, covert))
        M.cube(b, f"{b}_flight", (xa, ylo, WZ), (w, yhi - ylo, 0), plane_front(xa, yhi, flight))
        M.cube(b, f"{b}_covert2", (xa, ylo, WZ + 0.4), (w, yhi - ylo, 0), plane_front(xa, yhi, covert))
    # 날개 뿌리 (어깨에 붙는 곳)
    M.cube(f"wing_{s}1", f"wing_{s}root", ((SX - 1) if sd > 0 else -(SX + 2), 19, WZ - 1.5), (3, 4, 3),
           {"*": solid("feather_m"), "up": solid("gold"), "north": solid("feather")})

# 히트박스: 몸통(다리 포함) + 머리
M.hitbox("b_body", "body", (-6, 0, -12), (12, 23, 25))
M.hitbox("b_head", "hi_head", (-7, 9, -22), (14, 19, 10))


# ---------------------------------------------------------------- 애니메이션
WINGS = (("l", -1), ("r", 1))
LEGS = {"leg_fl": 0, "leg_fr": 0.5, "leg_bl": 0.5, "leg_br": 0}       # 네 박자 걸음
TAIL = ("tail1", "tail2", "tail3")


def wing(sd, open_=0.0, lift=0.0):
    """날개 첫 마디: open_ 0 = 접힘(쉬는 자세), 1 = 옆으로 활짝. lift = 위로 들어 올린 각도."""
    return (0, (FOLD - 12) * open_ * sd, lift * sd)


def wings(T, opens, lifts, bend2=None, bend3=None):
    """날개 키프레임: 시간마다 펼침 정도, 들어 올린 각도, 가운데/바깥 마디 굽힘."""
    tr = {}
    for s, sd in WINGS:
        tr[(f"wing_{s}1", "rotation")] = keys(T, [wing(sd, o, li) for o, li in zip(opens, lifts)])
        if bend2:
            tr[(f"wing_{s}2", "rotation")] = keys(T, [rz(b * sd) for b in bend2])
        if bend3:
            tr[(f"wing_{s}3", "rotation")] = keys(T, [rz(b * sd) for b in bend3])
    return tr


def flap(L, open_, amp, base=0, steps=12, lag=0.12, k=1):
    """펼친 날개로 날갯짓: 안쪽 -> 바깥쪽 순서로 늦게 따라온다."""
    tr = {}
    for s, sd in WINGS:
        tr[(f"wing_{s}1", "rotation")] = wave(L, lambda p, sd=sd: wing(sd, open_, base + amp * S(p, 0, k)), steps)
        tr[(f"wing_{s}2", "rotation")] = wave(L, lambda p, sd=sd: rz(amp * 0.5 * S(p, lag, k) * sd), steps)
        tr[(f"wing_{s}3", "rotation")] = wave(L, lambda p, sd=sd: rz(amp * 0.4 * S(p, 2 * lag, k) * sd), steps)
    return tr


def gait(L, amp, knee, bob, steps=12, phases=None):
    """두 마디 다리 걸음: 위 마디를 앞뒤로 흔들고, 발을 들 때 아래 마디를 굽힌다."""
    tr = {}
    for n, ph in (phases or LEGS).items():
        front = n.startswith("leg_f")
        tr[(n, "rotation")] = wave(L, lambda p, ph=ph: rx(amp * S(p, ph)), steps)
        sign = -1 if front else 1
        tr[(f"{n}2", "rotation")] = wave(L, lambda p, ph=ph, sign=sign: rx(sign * knee * max(0.0, S(p, ph + 0.25))), steps)
    tr[("body", "position")] = wave(L, lambda p: py(bob * S(p, 0.1, 2)), steps)
    return tr


def tail_sway(L, amp, k=1):
    return {(t, "rotation"): wave(L, lambda p, i=i: ry(amp * (1 + 0.5 * i) * S(p, 0.15 * i, k)), 12)
            for i, t in enumerate(TAIL)}


# idle: 숨쉬기, 꼬리 끝 까딱, 날개를 살짝 고쳐 접고, 고개를 돌려 둘러보기
L = 4.0
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.3 * S(p, 0, 2)), 12),
    **tail_sway(L, 10),
    **{(f"wing_{s}1", "rotation"): wave(L, lambda p, sd=sd: wing(sd, 0.05 + 0.05 * S(p, 0.3, 2), 3 * S(p, 0.3, 2)), 12)
       for s, sd in WINGS},
    ("hi_head", "rotation"): keys([0, 1.0, 1.4, 2.2, 2.6, 4.0], [Z, Z, (-4, 18, 0), (-4, 18, 0), Z, Z]),
}, "catmullrom")

# walk: 네 박자 걸음, 고개를 까딱이고 날개는 접은 채 조금 들썩
L = 1.4
M.anim("walk", L, "loop", {
    **gait(L, 22, 30, 0.4),
    **tail_sway(L, 12),
    ("hi_head", "rotation"): wave(L, lambda p: rx(3 * S(p, 0.1, 2)), 12),
    **{(f"wing_{s}1", "rotation"): wave(L, lambda p, sd=sd: wing(sd, 0.05, 4 * S(p, 0.2, 2)), 12) for s, sd in WINGS},
}, "catmullrom")

# run: 앞발 두 개 / 뒷발 두 개씩 모아 뛰는 질주. 날개를 반쯤 펴서 날갯짓
L = 0.7
M.anim("run", L, "loop", {
    **gait(L, 40, 45, 1.2, phases={"leg_fl": 0, "leg_fr": 0.08, "leg_bl": 0.5, "leg_br": 0.58}),
    ("body", "rotation"): wave(L, lambda p: rx(5 * S(p, 0.25)), 12),
    ("hi_head", "rotation"): wave(L, lambda p: rx(-5 * S(p, 0.25)), 12),
    ("tail1", "rotation"): wave(L, lambda p: rx(-30 + 8 * S(p, 0.4)), 12),
    ("tail2", "rotation"): wave(L, lambda p: rx(10 * S(p, 0.55)), 12),
    **flap(L, 0.45, 18, 10),
}, "catmullrom")

# attack: 앞발을 들어 0.35초에 후려치며 물기
T = [0, 0.2, 0.35, 0.5, 0.8]
M.anim("attack", 0.8, "once", {
    ("leg_fl", "rotation"): keys(T, [Z, (75, 0, -10), (20, 0, 15), (10, 0, 8), Z]),
    ("leg_fl2", "rotation"): keys(T, [Z, rx(-40), rx(10), Z, Z]),
    ("body", "rotation"): keys(T, [Z, rx(8), rx(-4), rx(-2), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-10), rx(-5), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-35), rx(-5), Z, Z]),
    **wings(T, [0, 0.25, 0.1, 0.05, 0], [0, 15, 0, 0, 0]),
})

# pounce: 웅크렸다가 날개를 펴고 뛰어올라 0.65초에 덮친다
T = [0, 0.3, 0.45, 0.65, 0.85, 1.3]
M.anim("pounce", 1.3, "once", {
    ("body", "position"): keys(T, [Z, py(-3), py(7), py(2), py(-1), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-6), rx(18), rx(-10), rx(-4), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(35), rx(80), rx(40), rx(10), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(35), rx(80), rx(40), rx(10), Z]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-40), rx(-60), rx(-30), Z, Z]),
    ("leg_br", "rotation"): keys(T, [Z, rx(-40), rx(-60), rx(-30), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-10), rx(-15), rx(-5), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, Z, rx(-35), rx(-35), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-15), rx(-40), rx(-10), Z, Z]),
    **wings(T, [0, 0.6, 1, 1, 0.5, 0], [0, 20, 35, -10, 0, 0], [0, 10, 15, -15, 0, 0], [0, 5, 10, -20, 0, 0]),
}, "catmullrom")

# roar: 앞몸을 들고 날개를 활짝 펴서 0.8초에 크게 포효
T = [0, 0.4, 0.8, 1.3, 1.6, 2.0]
M.anim("roar", 2.0, "once", {
    ("body", "rotation"): keys(T, [Z, rx(10), rx(14), rx(14), rx(8), Z]),
    ("body", "position"): keys(T, [Z, py(1), py(2), py(2), py(1), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(-10), rx(-14), rx(-14), rx(-8), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(-10), rx(-14), rx(-14), rx(-8), Z]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-10), rx(-14), rx(-14), rx(-8), Z]),
    ("leg_br", "rotation"): keys(T, [Z, rx(-10), rx(-14), rx(-14), rx(-8), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(25), (25, 8, 0), rx(10), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-15), rx(-45), rx(-45), rx(-10), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-30), rx(-45), rx(-45), rx(-20), Z]),
    **wings(T, [0, 0.8, 1, 1, 0.6, 0], [0, 15, 22, 22, 10, 0], [0, 8, 12, 12, 5, 0], [0, 4, 8, 8, 4, 0]),
}, "catmullrom")

# gust: 날개를 높이 들었다가 0.6초에 앞으로 힘껏 내리쳐 돌풍
T = [0, 0.4, 0.6, 0.8, 1.2]
M.anim("gust", 1.2, "once", {
    ("body", "rotation"): keys(T, [Z, rx(6), rx(-6), rx(-3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(8), rx(-6), rx(-3), Z]),
    **wings(T, [0, 0.9, 1.15, 1, 0], [0, 32, -20, -8, 0], [0, 10, -20, -8, 0], [0, 6, -20, -8, 0]),
}, "catmullrom")

# rest: 엎드려 날개를 몸에 붙이고 쉬기
T = [0, 0.6, 2.4, 3.0]
REST = {"leg_fl": rx(80), "leg_fr": rx(80), "leg_bl": rx(-80), "leg_br": rx(-80),
        "tail1": (-35, 35, 0), "tail2": ry(40), "tail3": ry(30)}
M.anim("rest", 3.0, "once", {
    **{(n, "rotation"): keys(T, [Z, v, v, Z]) for n, v in REST.items()},
    ("body", "position"): keys(T, [Z, py(-8), py(-8), Z]),
    ("hi_head", "rotation"): keys([0, 0.6, 1.2, 1.5, 1.8, 2.4, 3.0],
                                  [Z, rx(-5), rx(-5), (-5, 15, 0), (-5, 15, 0), rx(-5), Z]),
    **wings(T, [0, -0.05, -0.05, 0], [0, -5, -5, 0]),
}, "catmullrom")

# hurt: 움찔하며 날개를 들썩
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-6), rz(2), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-10), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-30), Z, Z]),
    **wings(T, [0, 0.3, 0.1, 0], [0, 20, 5, 0]),
})

# appear: 하늘에서 날개를 퍼덕이며 내려와 사뿐히 내려앉는다 (2.2초)
T = [0, 0.4, 0.8, 1.2, 1.7, 2.2]
APPEAR = {
    ("body", "position"): keys(T, [py(40), py(28), py(16), py(7), Z, Z]),
    ("body", "rotation"): keys(T, [rx(10), rx(8), rx(8), rx(5), rx(-4), Z]),
    **{(n, "rotation"): keys(T, [rx(a), rx(a), rx(a), rx(a * 0.5), Z, Z])
       for n, a in (("leg_fl", 25), ("leg_fr", 25), ("leg_bl", -25), ("leg_br", -25))},
    **wings(T, [1, 1, 1, 1, 0.5, 0], [40, -15, 40, -10, 10, 0], [10, -15, 10, -10, 0, 0], [5, -15, 5, -10, 0, 0]),
}
M.anim("appear", 2.2, "once", APPEAR, "catmullrom")

# death: 옆으로 쓰러지며 날개가 늘어진다 (마지막 자세 유지)
T = [0, 0.3, 0.9, 1.1, 1.4, 2.0]
M.anim("death", 2.0, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(-5), rz(90), rz(84), rz(88), rz(88)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-5), rx(-12), rx(-14), rx(-14)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-20), rx(-10), rx(-5), rx(-5), rx(-5)]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(8), rx(-10), rx(-20), rx(-20), rx(-20)]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-6), rx(10), rx(15), rx(15), rx(15)]),
    ("tail1", "rotation"): keys(T, [Z, ry(10), ry(-10), ry(-5), ry(-5), ry(-5)]),
    **wings(T, [0, 0.3, 0.45, 0.45, 0.45, 0.45], [0, 10, -25, -32, -30, -30], [0, 0, -10, -15, -15, -15]),
}, "catmullrom")

M.save(OUT, visible_box=(2, 2, 2))
