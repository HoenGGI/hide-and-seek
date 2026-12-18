"""공허의 군주 모델 생성: python3 mythicmobs-tools/voidsovereign.py
결과: mythicmobs-voidsovereign/voidsovereign.bbmodel, voidsovereign.png
엔드 가장 깊은 곳에서 깨어나는 최종 보스. 키 약 4.4블록 (왕관 포함), 땅에서 조금 떠 있다.

- 겉옷 자락: 다리 대신 세 겹으로 좁아지며 늘어진 검보라 자락 (세로 주름 줄, 보라 줄, 해진 끝).
  허리 앞에 엔드 돌 문장(세로·가로 줄과 V 줄)을 수놓은 앞판이 드리우고, 양 허리에 각진 허리 갑옷.
- 몸통: 흑요석 갑옷 위에 도드라진 엔드 돌 가슴판 (보라 V자 줄 세 겹, 가운데 결정), 배에 겹친 띠 갑옷 세 장,
  등판과 보라 등줄기, 목을 감싼 높은 목가리개, 결정 버클이 달린 보라 허리띠.
- 어깨: 아래로 갈수록 넓어지는 판 세 장을 겹친 큰 어깨 갑옷, 결정 가시 세 개 (두 마디), 앞에 작은 결정.
- 팔: 위팔 판, 뾰족한 팔꿈치 덮개, 넓은 소매 끝이 달린 건틀릿, 손바닥과 두 마디로 굽은 결정 발톱 세 개.
- 머리: 투구 (윗판, 이마 턱, 뺨 가리개, 뒷목 가리개, 보라 볏). 얼굴 자리는 텅 빈 공허와 가운데 가는 보라 줄 (눈 없음, 빛나지 않음).
  이마 양옆에서 세 마디로 뒤로 휘어 오르는 엔드 돌 뿔 (마디마다 어두운 띠).
- 왕관: 머리 위에 떠서 도는 흑요석·보라 고리와 그 위의 결정 조각 여섯 개 (높낮이가 다르다).
- 등 뒤 고리: 흑요석 판 스물여섯 장이 이루는 큰 고리 (한 군데 부서진 틈) + 결정 마디 넷, 안쪽에 반대로 도는 십자 결정 판 넷.
- 몸 둘레를 도는 결정 조각 셋.
- 망토: 세 마디. 바깥은 검보라와 보라 가장자리 줄, 안감은 보라. 끝은 해져 있다.
- 공허의 큰 낫: 띠를 감은 3.7블록 자루를 세워 쥐고, 꼭대기에서 약 2블록 길이의 두 겹 초승달 날이 앞으로 뻗어 아래로 휜다\n  (날카로운 안쪽 날은 밝게, 바깥 등은 어둡게 보라 줄), 결정 박힌 목, 뒤쪽 가시, 결정 추.
무늬는 점 대신 줄과 판 모양만 쓴다.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-voidsovereign")

M = Model("voidsovereign", (512, 512), {
    "obs_hi":   (88, 70, 114),
    "obs":      (58, 45, 78),
    "obs_d":    (40, 30, 56),
    "obs_dd":   (25, 18, 36),
    "pur_hi":   (204, 160, 232),
    "pur":      (160, 108, 200),
    "pur_d":    (116, 70, 156),
    "pur_dd":   (82, 46, 114),
    "end_hi":   (238, 234, 184),
    "end":      (212, 206, 154),
    "end_d":    (172, 164, 116),
    "end_dd":   (132, 124, 84),
    "robe_hi":  (58, 38, 78),
    "robe":     (40, 25, 56),
    "robe_d":   (27, 16, 38),
    "void":     (9, 5, 14),
    "void_m":   (20, 12, 30),
    "cry_hi":   (230, 204, 250),
    "cry":      (184, 136, 228),
    "cry_d":    (134, 86, 182),
    "blade_hi": (244, 240, 252),
    "blade":    (204, 194, 226),
    "blade_d":  (152, 140, 184),
    "shaft":    (46, 32, 44),
    "shaft_d":  (30, 20, 28),
}, seed=917)

CLEAR = (0, 0, 0, 0)


# ---------------------------------------------------------------- 칠하기 도구
def solid(c):
    return lambda *a: c


def bevel(hi, mid, lo):
    """판 가장자리: 위·왼쪽 밝게, 아래·오른쪽 어둡게 (각진 금속판 느낌)."""
    def fn(x, y, w, h):
        if h > 2 and y == h - 1:
            return lo
        if w > 2 and x == w - 1:
            return lo
        if h > 2 and y == 0:
            return hi
        if w > 2 and x == 0:
            return hi
        return mid
    return fn


def box(hi, mid, lo, top=None, bot=None):
    return {"*": bevel(hi, mid, lo), "up": solid(top or hi), "down": solid(bot or lo)}


def trimmed(hi, mid, lo, trim, rows):
    """bevel 판에 가로 보라 줄 (rows: 위에서 몇 번째 줄, 음수면 아래에서)."""
    def fn(x, y, w, h):
        for r in rows:
            if y == (r if r >= 0 else h + r):
                return trim
        return bevel(hi, mid, lo)(x, y, w, h)
    return fn


def plane_front(cx0, cy1, shape):
    """앞뒤로 선 판: 텍스처 칸 -> 모델 좌표 (x, y). shape(x, y, front)."""
    def north(x, y, w, h):
        return shape(cx0 + (w - 1 - x) + 0.5, cy1 - y - 0.5, True)

    def south(x, y, w, h):
        return shape(cx0 + x + 0.5, cy1 - y - 0.5, False)
    return {"*": solid(CLEAR), "north": north, "south": south}


def plane_side(cz0, cy1, shape):
    """옆으로 선 판: 텍스처 칸 -> 모델 좌표 (z, y). shape(z, y, west)."""
    def west(x, y, w, h):
        return shape(cz0 + x + 0.5, cy1 - y - 0.5, True)

    def east(x, y, w, h):
        return shape(cz0 + (w - 1 - x) + 0.5, cy1 - y - 0.5, False)
    return {"*": solid(CLEAR), "west": west, "east": east}


OBS = box("obs_hi", "obs", "obs_d", "obs_hi", "obs_dd")
OBS_D = box("obs", "obs_d", "obs_dd", "obs", "obs_dd")
PUR = box("pur_hi", "pur", "pur_d", "pur_hi", "pur_dd")
END = box("end_hi", "end", "end_d", "end_hi", "end_dd")
CRY = {"*": lambda x, y, w, h: "cry_hi" if x == 0 else ("cry_d" if x == w - 1 else "cry"),
       "up": solid("cry_hi"), "down": solid("cry_d")}
CRY_TIP = {"*": lambda x, y, w, h: "cry_hi" if x == 0 else "cry", "up": solid("cry_hi"), "down": solid("cry")}


def tatter(base, x, k=3.0, amp=2.5, seed=5):
    """해진 아래 끝: 칸마다 길이가 다른 톱니."""
    i = math.floor(x / k)
    return base + amp * ((i * seed) % 3) / 2 + abs(((x / k) % 1) - 0.5) * 1.8


def snap(v):
    return round(v * 2) / 2


# ---------------------------------------------------------------- 뼈대
M.bone("root", (0, 0, 0))
M.bone("body", (0, 30, 0), parent="root")


# ---------------------------------------------------------------- 겉옷 자락 (다리 대신, 세 겹)
def robe_folds(x, y, w, h):
    if y == 0:
        return "robe_hi"
    if y == h - 1:
        return "robe_d"
    if x % 5 == 2:
        return "pur_dd"                                   # 보라 세로 줄
    return "robe_d" if x % 5 == 4 else "robe"            # 주름 그림자 줄


ROBE = {"*": robe_folds, "up": solid("robe_hi"), "down": solid("robe_d")}
M.cube("body", "skirt1", (-9, 22, -6), (18, 8, 12), ROBE)
M.bone("skirt", (0, 22, 0), parent="body")
M.cube("skirt", "skirt2", (-8, 15, -5.5), (16, 7, 11), ROBE)
M.bone("skirt2", (0, 15, 0), parent="skirt")
M.cube("skirt2", "skirt3", (-7, 9, -5), (14, 6, 10), ROBE)


def robe_tail(shift):
    def fn(u, y, outer):
        edge = tatter(3.0, u + shift)
        if y < edge:
            return CLEAR
        if not outer:
            return "robe_d"
        if y < edge + 1:
            return "pur_dd"                               # 해진 끝 보라 테
        return "pur_dd" if int(u + shift) % 5 == 2 else "robe"
    return fn


M.bone("tail", (0, 9, 0), parent="skirt2")
M.cube("tail", "tail_n", (-7, 1, -5), (14, 8, 0), plane_front(-7, 9, lambda x, y, f: robe_tail(20)(x, y, f)))
M.cube("tail", "tail_s", (-7, 1, 5), (14, 8, 0), plane_front(-7, 9, lambda x, y, f: robe_tail(23)(x, y, not f)))
M.cube("tail", "tail_w", (-7, 1, -5), (0, 8, 10), plane_side(-5, 9, lambda z, y, w: robe_tail(26)(z, y, w)))
M.cube("tail", "tail_e", (7, 1, -5), (0, 8, 10), plane_side(-5, 9, lambda z, y, w: robe_tail(29)(z, y, not w)))


# 허리 앞판: 엔드 돌 문장 (세로·가로 줄과 V 줄) + 보라 테, 끝은 뾰족하게 해짐
def tabard(x, y, front):
    if abs(x) > 4.5:
        return CLEAR
    bottom = 6 + abs(x) * 1.2 + (1.5 if int(x + 10) % 3 == 0 else 0)
    if y < bottom:
        return CLEAR
    if not front:
        return "robe_d"
    if abs(x) > 3.5 or y < bottom + 1:
        return "pur"                                      # 보라 테
    if abs(x) < 0.5 and 9 < y < 25:
        return "end"                                      # 문장: 세로 줄
    if abs(y - 21) < 0.5 and abs(x) < 2.6:
        return "end"                                      # 가로 줄
    if abs(y - 15.5) < 0.5 and abs(x) < 1.6:
        return "end_d"
    if abs(y - (11 + abs(x) * 1.0)) < 0.75 and abs(x) < 2.6:
        return "end_d"                                    # 아래 V
    return "robe_hi" if y > 26 else "robe"


M.bone("tabard", (0, 28, -6.6), parent="body")
M.cube("tabard", "tabard", (-4.5, 6, -6.6), (9, 22, 0), plane_front(-4.5, 28, tabard))

# 허리 갑옷 (양 허리에 바깥으로 벌어진 판)
for s, sd in (("l", -1), ("r", 1)):
    M.bone(f"tasset_{s}", (9.5 * sd, 29, 0), (0, 0, 10 * sd), parent="body")
    M.cube(f"tasset_{s}", f"tasset_{s}", (min(9.5 * sd, 9.5 * sd + 3 * sd) if sd > 0 else 9.5 * sd - 3, 20, -4.5), (3, 9, 9),
           {"*": trimmed("obs_hi", "obs", "obs_d", "pur", [-2]), "up": solid("obs_hi"), "down": solid("pur_d")})


# ---------------------------------------------------------------- 몸통 갑옷
M.cube("body", "torso", (-9, 30, -5), (18, 20, 10),
       {**OBS, "south": lambda x, y, w, h: "obs_d" if y == h - 1 else "obs"})


def chest(x, y, w, h):
    """도드라진 엔드 돌 가슴판: 보라 V자 줄 세 겹."""
    c = (w - 1) / 2
    ax = abs(x - c)
    if x in (0, w - 1) or y in (0, h - 1):
        return "end_dd" if y == h - 1 or x == w - 1 else "end_hi"
    for k in range(3):
        if abs(y - (1.5 + k * 3 + ax * 0.6)) < 0.55:
            return "pur" if k != 1 else "pur_d"
    return "end"


M.cube("body", "chest", (-7, 38, -6.5), (14, 11, 1.5),
       {"*": solid("end_d"), "north": chest, "up": solid("end_hi"), "down": solid("end_dd")})
M.cube("body", "chest_gem", (-1, 43.5, -7), (2, 3, 0.5), {"*": solid("cry"), "north": lambda x, y, w, h: "cry_hi" if x == 0 else "cry"})
for i in range(3):                                        # 배의 겹친 띠 갑옷 (아래로 갈수록 조금 넓게)
    w = 13 + i
    M.cube("body", f"lame{i}", (-w / 2, 35.5 - i * 2.4, -5.75 - i * 0.25), (w, 2.5, 1),
           {"*": solid("obs_d"), "north": trimmed("obs_hi", "obs", "obs_d", "pur_d", [-1]), "up": solid("obs_hi")})
M.cube("body", "backplate", (-7, 33, 5), (14, 15, 1), {"*": solid("obs_d"), "south": bevel("obs_hi", "obs", "obs_d")})
M.cube("body", "spine", (-0.75, 32, 6), (1.5, 17, 1), PUR)
M.cube("body", "gorget", (-6.5, 48.5, -5.75), (13, 4, 11.5), {"*": trimmed("obs_hi", "obs", "obs_d", "pur_d", [1]),
                                                             "up": solid("obs_d"), "down": solid("obs_dd")})


def belt(x, y, w, h):
    if y == 1:
        return "pur_hi"
    return "pur_dd" if y == h - 1 else "pur"


M.cube("body", "belt", (-9.5, 28.5, -5.5), (19, 3, 11), {"*": belt, "up": solid("pur_hi"), "down": solid("pur_dd")})
M.cube("body", "buckle", (-2.5, 27.5, -6.5), (5, 5, 1), {"*": solid("end_d"), "north": bevel("end_hi", "end", "end_dd")})
M.cube("body", "buckle_gem", (-1, 29, -7), (2, 2, 0.5), {"*": solid("cry"), "north": lambda x, y, w, h: "cry_hi" if y == 0 else "cry"})


# ---------------------------------------------------------------- 망토 (세 마디, 안감은 보라)
def cape_fn(top, bottom_tatter=False):
    def fn(x, y, front):
        half = 10 + (50 - y) * 0.07
        if abs(x) > half:
            return CLEAR
        if bottom_tatter:
            edge = tatter(3.0, x + 20, 3.0, 3.5, 7)
            if y < edge:
                return CLEAR
            if y < edge + 1:
                return "pur_dd" if front else "pur_d"
        if front:                                         # 안감 (몸 쪽)
            return "pur_d" if abs(x) < half - 1 else "pur_dd"
        if abs(x) > half - 1:
            return "pur"                                  # 가장자리 보라 줄
        if abs(abs(x) - 5.5) < 0.5 or abs(x) < 0.5:
            return "pur_dd"                               # 세로 줄 세 가닥
        return "robe_hi" if y > top - 2 else "robe"
    return fn


M.bone("cape", (0, 50, 6.5), parent="body")
M.cube("cape", "cape1", (-10, 38, 6.5), (20, 12, 0), plane_front(-10, 50, cape_fn(50)))
M.bone("cape2", (0, 38, 6.5), parent="cape")
M.cube("cape2", "cape2", (-11, 22, 6.5), (22, 16, 0), plane_front(-11, 38, cape_fn(38)))
M.bone("cape3", (0, 22, 6.5), parent="cape2")
M.cube("cape3", "cape3", (-12, 1, 6.5), (24, 21, 0), plane_front(-12, 22, cape_fn(22, True)))
M.cube("cape", "cape_clasp_l", (-8.5, 48, 5), (3, 3, 2), PUR)
M.cube("cape", "cape_clasp_r", (5.5, 48, 5), (3, 3, 2), PUR)

# ---------------------------------------------------------------- 어깨 갑옷 + 팔
for s, sd in (("l", -1), ("r", 1)):
    ax = 12.5 * sd
    M.bone(f"pauldron_{s}", (ax, 47, 0), parent="body")
    for i, (w, h, d, y0) in enumerate(((11, 4, 13, 47), (12, 3, 14, 44.5), (13, 2.5, 14.5, 42.25))):
        x0 = ax - w / 2 + sd * i * 0.5                    # 아래 판일수록 바깥으로
        M.cube(f"pauldron_{s}", f"pauldron_{s}{i}", (x0, y0, -d / 2), (w, h, d),
               {"*": trimmed("obs_hi", "obs", "obs_d", "pur", [-1]),
                "up": (lambda x, y, ww, hh: "pur_d" if x in (2, ww - 3) else "obs_hi") if i == 0 else solid("obs_hi"),
                "down": solid("obs_dd")})
    M.cube(f"pauldron_{s}", f"pauldron_{s}_gem", (ax - 1, 45, -7.5), (2, 2, 0.5),
           {"*": solid("cry"), "north": lambda x, y, w, h: "cry_hi" if x == 0 else "cry"})
    # 결정 가시 세 개 (두 마디, 바깥으로 기움)
    for k, (zz, hh, lean) in enumerate(((-4, 6, 16), (-0.5, 8, 22), (3, 5, 14))):
        px = ax + 2.5 * sd
        M.bone(f"spike_{s}{k}", (px, 51, zz + 1), (8 * (k - 1), 0, -lean * sd), parent=f"pauldron_{s}")
        M.cube(f"spike_{s}{k}", f"spike_{s}{k}a", (px - 1, 51, zz), (2, hh, 2), CRY)
        M.bone(f"spike_{s}{k}b", (px, 51 + hh, zz + 1), (0, 0, -10 * sd), parent=f"spike_{s}{k}")
        M.cube(f"spike_{s}{k}b", f"spike_{s}{k}b", (px - 0.5, 51 + hh, zz + 0.5), (1, 3, 1), CRY_TIP)

    M.bone(f"arm_{s}", (ax, 46, 0), parent="body")
    M.cube(f"arm_{s}", f"upper_{s}", (ax - 3, 37, -3), (6, 9, 6),
           {"*": trimmed("obs", "obs_d", "obs_dd", "pur_dd", [2]), "up": solid("obs"), "down": solid("obs_dd")})
    M.cube(f"arm_{s}", f"rerebrace_{s}", (ax + 3 * sd if sd > 0 else ax - 4, 37.5, -3.25), (1, 7, 6.5),
           {"*": bevel("obs_hi", "obs", "obs_d"), "up": solid("obs_hi")})
    M.bone(f"arm_{s}2", (ax, 37.5, 0), parent=f"arm_{s}")
    M.cube(f"arm_{s}2", f"elbow_{s}", (ax - 2, 35.5, 2.75), (4, 4, 1.5), OBS)
    M.cube(f"arm_{s}2", f"elbow_{s}_spike", (ax - 0.5, 36.5, 4.25), (1, 2, 2.5), CRY)

    def gauntlet(x, y, w, h):
        if y in (3, 6):
            return "pur"                                   # 팔뚝을 감는 보라 줄 두 개
        return bevel("obs_hi", "obs", "obs_d")(x, y, w, h)
    M.cube(f"arm_{s}2", f"gauntlet_{s}", (ax - 3.5, 27, -3.5), (7, 9, 7),
           {"*": gauntlet, "up": solid("obs_hi"), "down": solid("obs_dd")})
    M.cube(f"arm_{s}2", f"cuff_{s}", (ax - 4, 33, -4), (8, 3, 8), {"*": trimmed("obs_hi", "obs", "obs_d", "pur_d", [-1]),
                                                                     "up": solid("obs_hi"), "down": solid("obs_dd")})
    M.bone(f"hand_{s}", (ax, 27, 0), parent=f"arm_{s}2")
    M.cube(f"hand_{s}", f"palm_{s}", (ax - 3, 23.5, -3), (6, 3.5, 6), OBS_D)
    for k, (cx, cz) in enumerate(((-2.25, -2.75), (0.75, -2.75), (-0.75, 1.5))):
        M.bone(f"claw_{s}{k}", (ax + cx + 0.6, 23.5, cz + 0.6), (-12 if cz < 0 else 12, 0, 0), parent=f"hand_{s}")
        M.cube(f"claw_{s}{k}", f"claw_{s}{k}a", (ax + cx, 20.5, cz), (1.25, 3, 1.25), {"*": solid("obs_d"), "down": solid("obs_dd")})
        M.bone(f"claw_{s}{k}b", (ax + cx + 0.6, 20.5, cz + 0.6), (-25 if cz < 0 else 25, 0, 0), parent=f"claw_{s}{k}")
        M.cube(f"claw_{s}{k}b", f"claw_{s}{k}b", (ax + cx + 0.125, 17.5, cz + 0.125), (1, 3, 1), CRY_TIP)

# ---------------------------------------------------------------- 공허의 큰 낫 (오른손, 자루를 세워 쥠)
# 가만히 있을 때 자루는 위아래로 서고, 꼭대기에서 날이 앞(-Z)으로 뻗어 아래로 휜다.
# 날카로운 날은 휜 안쪽(아래, 군주 쪽), 바깥 등은 어둡고 보라 줄이 따라 흐른다.
HX, HY = 12.5, 25.25
TOP = HY + 38                                             # 자루 꼭대기
M.bone("glaive", (HX, HY, 0), parent="hand_r")


def shaft(x, y, w, h):
    return "shaft_d" if (x + y) % 4 == 0 else "shaft"          # 비스듬히 감은 줄


M.cube("glaive", "shaft", (HX - 1, HY - 22, -1), (2, 60, 2), {"*": shaft, "up": solid("shaft"), "down": solid("shaft_d")})
for k, y in enumerate((HY - 16, HY - 3, HY + 3, HY + 18, HY + 30)):
    M.cube("glaive", f"band{k}", (HX - 1.25, y, -1.25), (2.5, 1, 2.5), PUR)
M.cube("glaive", "collar", (HX - 1.75, TOP - 4, -1.75), (3.5, 4, 3.5), {"*": trimmed("obs_hi", "obs", "obs_d", "pur", [1, -2]),
                                                                      "up": solid("obs_hi"), "down": solid("obs_dd")})
M.cube("glaive", "collar_gem", (HX - 0.75, TOP - 3, -2.25), (1.5, 2, 0.5), {"*": solid("cry"), "north": solid("cry_hi")})
M.cube("glaive", "cap", (HX - 1.25, TOP, -1.25), (2.5, 1.5, 2.5), OBS)
M.cube("glaive", "cap_cry", (HX - 0.5, TOP + 1.5, -0.5), (1, 3, 1), CRY_TIP)
M.cube("glaive", "pommel", (HX - 1.5, HY - 25.5, -1.5), (3, 3.5, 3), CRY)
for k, (dx, dz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    M.cube("glaive", f"prong{k}", (HX + dx * 1.5 - 0.5, HY - 23, dz * 1.5 - 0.5), (1, 2, 1), {"*": solid("pur_d")})

BO_Z, BO_Y, BI_Z, BI_Y, BR = -12.0, TOP - 22.0, -16.0, TOP - 29.0, 24.0


def scythe(z, y, west):
    """큰 초승달 낫 날: 뿌리(자루 꼭대기)에서 앞으로 35칸 뻗으며 아래로 휘고 끝으로 갈수록 가늘어진다."""
    if z > 1.5:
        return CLEAR
    d_out = BR - math.hypot(z - BO_Z, y - BO_Y)           # 바깥 등까지 거리
    d_in = math.hypot(z - BI_Z, y - BI_Y) - BR            # 안쪽 날까지 거리
    if d_out < 0 or d_in < 0 or y < TOP - 16:
        return CLEAR
    if d_in < 1.1:
        return "blade_hi"                                 # 날카로운 안쪽 날
    if d_out < 0.9:
        return "obs_hi"                                   # 어두운 등
    if d_in < 2.1:
        return "blade" if west else "blade_d"
    if d_out < 2.4 and d_in > 1.6:
        return "pur"                                      # 등을 따라 흐르는 보라 줄
    return "blade_d" if (d_in > 3.5 and not west) else "blade"


for k, xo in enumerate((-0.35, 0.35)):
    M.cube("glaive", f"blade{k}", (HX + xo, TOP - 16, -37), (0, 20, 39), plane_side(-37, TOP + 4, scythe))


def back_spike(z, y, west):
    """뒤쪽 가시: 꼭대기에서 뒤(+Z)로 짧게 뻗어 위로 휜다."""
    t = (z - 1.0) / 8.0
    if not (0 <= t <= 1):
        return CLEAR
    mid = TOP - 2 + 3.0 * t * t
    if abs(y - mid) > 1.6 * (1 - t) + 0.3:
        return CLEAR
    return "blade_hi" if y > mid + 0.4 else ("blade" if west else "blade_d")


M.cube("glaive", "spike", (HX, TOP - 5, 1), (0, 8, 8), plane_side(1, TOP + 3, back_spike))

# ---------------------------------------------------------------- 머리: 공허 얼굴 투구 + 뿔
M.bone("hi_head", (0, 51, 0), parent="body")


def helm_front(x, y, w, h):
    """얼굴 자리는 텅 빈 공허. 가운데 가는 보라 줄 하나 (눈 없음)."""
    c = (w - 1) / 2
    if 2 <= x <= w - 3 and 2 <= y <= h - 2:
        if abs(x - c) < 0.6 and y < h - 3:
            return "pur_dd"
        return "void" if y > 3 else "void_m"
    return bevel("obs_hi", "obs", "obs_d")(x, y, w, h)


M.cube("hi_head", "helm", (-5, 52, -5), (10, 10, 10), {**OBS, "north": helm_front,
                                                       "south": trimmed("obs_hi", "obs", "obs_d", "pur_d", [3])})
M.cube("hi_head", "helm_top", (-4, 62, -4.5), (8, 1.5, 8.5), OBS)
M.cube("hi_head", "brow", (-5.5, 58.5, -5.75), (11, 1.5, 1.5), {"*": trimmed("obs_hi", "obs_hi", "obs_d", "pur", [-1]), "up": solid("obs_hi")})
for s, sd in (("l", -1), ("r", 1)):
    M.cube("hi_head", f"cheek_{s}", (3 * sd - (2 if sd < 0 else 0) if sd > 0 else -5.5, 51.5, -6), (2.5, 6.5, 1.25),
           {"*": solid("obs_d"), "north": bevel("obs_hi", "obs", "obs_d")})
M.cube("hi_head", "neckguard", (-5.5, 50, 4), (11, 5, 2), {"*": trimmed("obs_hi", "obs", "obs_d", "pur_d", [1, 3]), "up": solid("obs")})
M.cube("hi_head", "crest", (-0.75, 62.5, -5), (1.5, 2.5, 10.5), PUR)
M.cube("hi_head", "crest_back", (-0.5, 60, 5), (1, 4, 2), PUR)
for s, sd in (("l", -1), ("r", 1)):
    M.bone(f"horn_{s}", (4.5 * sd, 59.5, -1.5), (-30, 0, -22 * sd), parent="hi_head")
    M.cube(f"horn_{s}", f"horn_{s}1", (4.5 * sd - 1.25, 59.5, -2.75), (2.5, 4, 2.5),
           {"*": lambda x, y, w, h: "end_dd" if y == h - 1 else "end", "up": solid("end_hi")})
    M.bone(f"horn_{s}2", (4.5 * sd, 63.5, -1.5), (-28, 0, 6 * sd), parent=f"horn_{s}")
    M.cube(f"horn_{s}2", f"horn_{s}2", (4.5 * sd - 1, 63.5, -2.5), (2, 4, 2),
           {"*": lambda x, y, w, h: "end_dd" if y == h - 1 else "end_d", "up": solid("end")})
    M.bone(f"horn_{s}3", (4.5 * sd, 67.5, -1.5), (-30, 0, 8 * sd), parent=f"horn_{s}2")
    M.cube(f"horn_{s}3", f"horn_{s}3", (4.5 * sd - 0.6, 67.5, -2.1), (1.2, 3.5, 1.2), {"*": solid("end_hi"), "up": solid("end_hi")})

# 왕관: 머리 위에 떠서 도는 고리 + 결정 조각 여섯 개
M.bone("crown", (0, 68, 0), parent="hi_head")
for k in range(12):
    a = 2 * math.pi * k / 12
    cx, cz = 6 * math.cos(a), 6 * math.sin(a)
    M.cube("crown", f"circlet{k}", (snap(cx) - 1, 67.5, snap(cz) - 1), (2, 1, 2),
           {"*": solid("pur" if k % 2 else "obs_hi"), "up": solid("pur_hi" if k % 2 else "obs_hi")})
for k in range(6):
    a = 2 * math.pi * k / 6
    cx, cz = 6 * math.cos(a), 6 * math.sin(a)
    h = (6.5, 4, 5, 4, 6.5, 4)[k] if k else 8
    M.cube("crown", f"crown{k}", (snap(cx) - 1, 68.5, snap(cz) - 1), (2, h, 2), CRY)
    M.cube("crown", f"crown{k}t", (snap(cx) - 0.5, 68.5 + h, snap(cz) - 0.5), (1, 2, 1), CRY_TIP)

# ---------------------------------------------------------------- 등 뒤의 부서진 고리
RY, RZ, RR = 50, 11, 26
M.bone("ring", (0, RY, RZ), parent="body")
N = 28
for k in range(N):
    if k in (9, 10):
        continue                                          # 부서진 틈
    a = 2 * math.pi * k / N
    cx, cy = RR * math.cos(a), RY + RR * math.sin(a)
    node = k % 7 == 0
    w = 7 if node else 5.5
    if node:
        faces = {"*": solid("cry_d"), "north": bevel("cry_hi", "cry", "cry_d"), "south": bevel("cry_hi", "cry", "cry_d")}
    else:
        faces = {"*": solid("obs_dd"), "north": trimmed("obs_hi", "obs", "obs_d", "pur_d", [1]),
                 "south": trimmed("obs_hi", "obs", "obs_d", "pur_d", [1])}
    M.cube("ring", f"ring{k}", (snap(cx - w / 2), snap(cy - w / 2), RZ - (0.5 if node else 0)), (w, w, 2.5 if node else 1.5), faces)
# 안쪽 십자 결정 판 (반대로 돈다)
M.bone("ring2", (0, RY, RZ + 1), parent="body")
for k in range(4):                                        # 십자로 놓인 긴 결정 판 넷
    a = math.pi / 2 * k
    cx, cy = 16 * math.cos(a), RY + 16 * math.sin(a)
    w, h = (2, 7) if k % 2 == 0 else (7, 2)
    M.cube("ring2", f"ring2_{k}", (snap(cx - w / 2), snap(cy - h / 2), RZ + 1), (w, h, 1.5), CRY)

# 몸 둘레를 도는 결정 조각 셋
M.bone("orbit", (0, 36, 0), parent="body")
for k, (a, yy, hh) in enumerate(((20, 30, 6), (140, 40, 5), (260, 34, 7))):
    cx, cz = 17 * math.cos(math.radians(a)), 17 * math.sin(math.radians(a))
    M.cube("orbit", f"orb{k}", (snap(cx) - 1, yy, snap(cz) - 1), (2, hh, 2), CRY)
    M.cube("orbit", f"orb{k}t", (snap(cx) - 0.5, yy + hh, snap(cz) - 0.5), (1, 1.5, 1), CRY_TIP)
    M.cube("orbit", f"orb{k}b", (snap(cx) - 0.5, yy - 1.5, snap(cz) - 0.5), (1, 1.5, 1), CRY_TIP)

M.hitbox("b_body", "body", (-12, 4, -12), (24, 64, 24))


# ---------------------------------------------------------------- 애니메이션
def drift(L, amp, steps=12, k=1):
    """망토(세 마디가 차례로 늦게)와 자락, 앞판이 공허의 바람에 흩날린다."""
    return {
        ("cape", "rotation"): wave(L, lambda p: rx(-5 - amp * 0.6 * S(p, 0, k)), steps),
        ("cape2", "rotation"): wave(L, lambda p: rx(-4 - amp * 0.9 * S(p, 0.12, k)), steps),
        ("cape3", "rotation"): wave(L, lambda p: rx(-3 - amp * 1.2 * S(p, 0.24, k)), steps),
        ("skirt", "rotation"): wave(L, lambda p: rx(amp * 0.15 * S(p, 0.1, k)), steps),
        ("skirt2", "rotation"): wave(L, lambda p: rx(amp * 0.2 * S(p, 0.2, k)), steps),
        ("tail", "rotation"): wave(L, lambda p: rx(amp * 0.3 * S(p, 0.3, k)), steps),
        ("tabard", "rotation"): wave(L, lambda p: rx(amp * 0.35 * S(p, 0.15, k)), steps),
    }


def spins(L, crown=1, ring=-1, steps=12):
    """왕관은 가로로, 고리 둘은 등 뒤에서 서로 반대로, 결정 조각은 몸 둘레를 돈다 (L 동안 바퀴 수)."""
    return {
        ("crown", "rotation"): [(L * i / steps, ry(360 * crown * i / steps)) for i in range(steps + 1)],
        ("ring", "rotation"): [(L * i / steps, rz(360 * ring * i / steps)) for i in range(steps + 1)],
        ("ring2", "rotation"): [(L * i / steps, rz(-720 * ring * i / steps)) for i in range(steps + 1)],
        ("orbit", "rotation"): [(L * i / steps, ry(-360 * crown * i / steps)) for i in range(steps + 1)],
    }


def claws(T, vals):
    """세 손가락을 같이 굽히기: vals = 각 시점의 굽힘 각도 (+ 면 주먹 쥐기)."""
    out = {}
    for s in ("l", "r"):
        for k in range(3):
            sgn = -1 if k < 2 else 1
            out[(f"claw_{s}{k}b", "rotation")] = keys(T, [rx(sgn * v) for v in vals])
    return out


GUARD_ARM = (28, 0, 6)                 # 낫을 앞으로 기울여 날이 앞을 향하게 든 자세
GUARD_GLV = rx(-50)

# idle: 둥실 떠서 숨 쉬듯, 어깨가 오르내리고 왕관·고리·결정이 천천히 돈다
L = 6.0
M.anim("idle", L, "loop", {
    **drift(L, 6, 16, 2),
    **spins(L, 1, -0.5, 16),
    ("root", "position"): wave(L, lambda p: py(1.6 * S(p, 0.25, 2)), 16),
    ("body", "rotation"): wave(L, lambda p: (2 * S(p, 0, 2), 2 * S(p, 0.1, 1), 0), 16),
    ("hi_head", "rotation"): wave(L, lambda p: (-2 + 2.5 * S(p, 0.2, 2), 4 * S(p, 0.3, 1), 0), 16),
    ("pauldron_l", "rotation"): wave(L, lambda p: rz(-1.5 * S(p, 0.05, 2)), 16),
    ("pauldron_r", "rotation"): wave(L, lambda p: rz(1.5 * S(p, 0.05, 2)), 16),
    ("arm_r", "rotation"): wave(L, lambda p: (GUARD_ARM[0] + 2 * S(p, 0, 2), 0, GUARD_ARM[2]), 16),
    ("arm_r2", "rotation"): wave(L, lambda p: rx(10), 4),
    ("glaive", "rotation"): wave(L, lambda p: (GUARD_GLV[0] + 2 * S(p, 0.1, 2), 0, 0), 16),
    ("arm_l", "rotation"): wave(L, lambda p: (-4 + 3 * S(p, 0.1, 2), 0, -8), 16),
    ("arm_l2", "rotation"): wave(L, lambda p: rx(16 + 2 * S(p, 0.2, 2)), 16),
    ("hand_l", "rotation"): wave(L, lambda p: (0, 0, -6 + 3 * S(p, 0.3, 2)), 16),
}, "catmullrom")

# walk: 몸을 앞으로 기울이고 미끄러지듯 다가온다
L = 2.0
M.anim("walk", L, "loop", {
    **drift(L, 14, 8, 1),
    **spins(L, 1, -0.5, 8),
    ("root", "position"): wave(L, lambda p: py(1 + 1.2 * S(p, 0.25, 2)), 8),
    ("body", "rotation"): wave(L, lambda p: (-10, 5 * S(p), 2 * S(p, 0.25)), 8),
    ("hi_head", "rotation"): wave(L, lambda p: (6, -4 * S(p), 0), 8),
    ("skirt", "rotation"): wave(L, lambda p: rx(14 + 3 * S(p)), 8),
    ("skirt2", "rotation"): wave(L, lambda p: rx(8 + 4 * S(p, 0.15)), 8),
    ("tail", "rotation"): wave(L, lambda p: rx(10 + 6 * S(p, 0.3)), 8),
    ("tabard", "rotation"): wave(L, lambda p: rx(25 + 6 * S(p, 0.2)), 8),
    ("arm_r", "rotation"): wave(L, lambda p: (GUARD_ARM[0] + 6 * S(p), 0, GUARD_ARM[2]), 8),
    ("arm_r2", "rotation"): wave(L, lambda p: rx(10), 4),
    ("glaive", "rotation"): wave(L, lambda p: GUARD_GLV, 4),
    ("arm_l", "rotation"): wave(L, lambda p: (-12 * S(p), 0, -10), 8),
    ("arm_l2", "rotation"): wave(L, lambda p: rx(18 + 6 * S(p, 0.2)), 8),
}, "catmullrom")

# attack: 낫을 머리 위로 치켜들었다가(0.3초) 0.4초에 앞으로 크게 베어 내리고, 몸이 따라 돈다
T = [0, 0.3, 0.4, 0.55, 0.8, 1.0]
M.anim("attack", 1.0, "once", {
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (150, 0, 25), (55, 0, -15), (40, 0, -20), (35, 0, -5), GUARD_ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(10), rx(20), rx(0), rx(0), rx(5), rx(10)]),
    ("glaive", "rotation"): keys(T, [GUARD_GLV, rx(-160), rx(-125), rx(-120), rx(-90), GUARD_GLV]),
    ("body", "rotation"): keys(T, [Z, (-4, -40, 0), (6, 35, 0), (6, 40, 0), (3, 15, 0), Z]),
    ("hi_head", "rotation"): keys(T, [Z, (0, 25, 0), (0, -20, 0), (0, -22, 0), (0, -8, 0), Z]),
    ("arm_l", "rotation"): keys(T, [Z, (25, 0, -30), (-10, 0, -25), (-12, 0, -25), (-5, 0, -15), Z]),
    ("root", "position"): keys(T, [Z, (0, 1, 2), (0, 0, -3), (0, 0, -3), (0, 0, -1), Z]),
    ("cape", "rotation"): keys(T, [rx(-5), rx(-8), rx(-25), rx(-30), rx(-15), rx(-5)]),
    ("cape2", "rotation"): keys(T, [rx(-4), rx(-4), rx(-20), rx(-30), rx(-20), rx(-4)]),
    ("cape3", "rotation"): keys(T, [rx(-3), rx(-2), rx(-12), rx(-28), rx(-22), rx(-3)]),
    **claws(T, [0, 10, 25, 25, 10, 0]),
}, "catmullrom")

# slam: 두 손으로 낫을 머리 위로 치켜들었다가(0.7초) 0.9초에 땅을 내리찍는다
T = [0, 0.7, 0.85, 0.9, 1.2, 1.6]
M.anim("slam", 1.6, "once", {
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (178, 0, -12), (100, 0, -5), (40, 0, 0), (45, 0, 0), GUARD_ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(10), rx(0), rx(0), rx(0), rx(0), rx(10)]),
    ("glaive", "rotation"): keys(T, [GUARD_GLV, rx(-160), rx(-150), rx(-145), rx(-145), GUARD_GLV]),
    ("arm_l", "rotation"): keys(T, [Z, (172, 0, 12), (100, 0, 10), (45, 0, 10), (50, 0, 10), Z]),
    ("body", "rotation"): keys(T, [Z, rx(16), rx(-10), rx(-30), rx(-26), Z]),
    ("root", "position"): keys(T, [Z, py(6), py(2), py(-4), py(-3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(22), rx(0), rx(-18), rx(-12), Z]),
    ("cape", "rotation"): keys(T, [rx(-5), rx(-2), rx(-25), rx(-45), rx(-35), rx(-5)]),
    ("cape2", "rotation"): keys(T, [rx(-4), rx(0), rx(-15), rx(-40), rx(-35), rx(-4)]),
    ("cape3", "rotation"): keys(T, [rx(-3), rx(2), rx(-8), rx(-30), rx(-35), rx(-3)]),
    ("skirt", "rotation"): keys(T, [Z, rx(-6), rx(5), rx(18), rx(14), Z]),
    ("tabard", "rotation"): keys(T, [Z, rx(-10), rx(10), rx(35), rx(25), Z]),
    **spins(1.6, 1, -1.5, 8),
}, "catmullrom")

# rift: 왼손을 하늘로 들어 손가락을 벌렸다가(0.6초) 0.8초에 움켜쥐어 하늘을 찢는다 (2초)
T = [0, 0.6, 0.8, 1.5, 2.0]
M.anim("rift", 2.0, "once", {
    ("arm_l", "rotation"): keys(T, [Z, (170, 0, 15), (178, 0, 20), (175, 0, 18), Z]),
    ("arm_l2", "rotation"): keys(T, [rx(16), rx(0), rx(-10), rx(0), rx(16)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(25), rx(32), rx(25), Z]),
    ("body", "rotation"): keys(T, [Z, rx(10), rx(14), rx(10), Z]),
    ("root", "position"): keys(T, [Z, py(6), py(9), py(7), Z]),
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (10, 0, 20), (8, 0, 25), (10, 0, 20), GUARD_ARM]),
    ("glaive", "rotation"): keys(T, [GUARD_GLV, rx(-15), rx(-15), rx(-15), GUARD_GLV]),
    **{k: v for k, v in claws(T, [0, -25, 45, 40, 0]).items() if k[0].startswith("claw_l")},
    **spins(2.0, 3, -2, 12),
    **drift(2.0, 18, 8, 2),
}, "catmullrom")

# vortex: 두 손을 앞으로 뻗어 손가락을 활짝 펴고 공허의 소용돌이를 연다 (2.5초)
T = [0, 0.5, 1.0, 2.0, 2.5]
M.anim("vortex", 2.5, "once", {
    ("arm_l", "rotation"): keys(T, [Z, (85, 0, 25), (90, 0, 30), (90, 0, 30), Z]),
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (85, 0, -25), (90, 0, -30), (90, 0, -30), GUARD_ARM]),
    ("arm_l2", "rotation"): keys(T, [rx(16), rx(10), rx(5), rx(5), rx(16)]),
    ("glaive", "rotation"): keys(T, [GUARD_GLV, (-90, 0, 25), (-95, 0, 30), (-95, 0, 30), GUARD_GLV]),
    ("body", "rotation"): keys(T, [Z, rx(-12), rx(-15), rx(-15), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-10), rx(-12), rx(-12), Z]),
    ("root", "position"): keys(T, [Z, py(10), py(12), py(12), Z]),
    **claws(T, [0, -30, -35, -35, 0]),
    **spins(2.5, 4, -4, 16),
    **drift(2.5, 22, 10, 3),
}, "catmullrom")

# blink: 한 바퀴 돌며 공허로 가라앉았다가 (0.4초에 사라짐) 다른 곳에서 솟는다
T = [0, 0.4, 0.45, 0.8]
M.anim("blink", 0.8, "once", {
    ("root", "rotation"): keys(T, [Z, ry(-180), ry(-180), ry(-360)]),
    ("root", "position"): keys(T, [Z, py(-44), py(-44), Z]),
    ("cape", "rotation"): keys(T, [rx(-5), rx(-40), rx(-40), rx(-5)]),
    ("cape2", "rotation"): keys(T, [rx(-4), rx(-45), rx(-45), rx(-4)]),
    ("cape3", "rotation"): keys(T, [rx(-3), rx(-50), rx(-50), rx(-3)]),
}, "catmullrom")

# awaken: 두 팔을 벌리고 고개를 젖혀 포효하듯, 고리가 크게 열리며 빠르게 돈다 (3초)
T = [0, 0.8, 1.6, 2.4, 3.0]
M.anim("awaken", 3.0, "once", {
    ("arm_l", "rotation"): keys(T, [Z, (20, 0, -80), (30, 0, -95), (25, 0, -85), Z]),
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (20, 0, 80), (30, 0, 95), (25, 0, 85), GUARD_ARM]),
    ("glaive", "rotation"): keys(T, [GUARD_GLV, (-20, 0, -80), (-30, 0, -95), (-25, 0, -85), GUARD_GLV]),
    ("hi_head", "rotation"): keys(T, [Z, rx(30), rx(38), rx(30), Z]),
    ("body", "rotation"): keys(T, [Z, rx(14), rx(18), rx(14), Z]),
    ("root", "position"): keys(T, [Z, py(10), py(14), py(12), Z]),
    ("ring", "position"): keys(T, [Z, (0, 2, 6), (0, 3, 9), (0, 2, 6), Z]),
    ("ring2", "position"): keys(T, [Z, (0, 2, 4), (0, 3, 6), (0, 2, 4), Z]),
    ("crown", "position"): keys(T, [Z, py(3), py(6), py(3), Z]),
    ("orbit", "position"): keys(T, [Z, py(4), py(6), py(4), Z]),
    ("pauldron_l", "rotation"): keys(T, [Z, rz(-8), rz(-10), rz(-8), Z]),
    ("pauldron_r", "rotation"): keys(T, [Z, rz(8), rz(10), rz(8), Z]),
    **claws(T, [0, -30, -35, -30, 0]),
    **spins(3.0, 4, -5, 16),
    **drift(3.0, 24, 12, 3),
}, "catmullrom")

# hurt: 움찔
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rx(10), rx(-3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(12), rx(-4), Z]),
    ("cape", "rotation"): keys(T, [rx(-5), rx(-15), rx(-4), rx(-5)]),
    ("cape3", "rotation"): keys(T, [rx(-3), rx(-6), rx(-14), rx(-3)]),
})

# appear: 공허 아래에서 천천히 솟아올라 두 팔을 벌리고 낫을 든다 (3초)
T = [0, 1.2, 2.0, 2.6, 3.0]
M.anim("appear", 3.0, "once", {
    ("root", "position"): keys(T, [py(-74), py(-24), py(4), py(2), Z]),
    ("body", "rotation"): keys(T, [rx(30), rx(20), rx(-6), Z, Z]),
    ("arm_l", "rotation"): keys(T, [Z, (10, 0, -20), (20, 0, -70), (15, 0, -50), Z]),
    ("arm_r", "rotation"): keys(T, [Z, (10, 0, 20), (20, 0, 70), (15, 0, 50), GUARD_ARM]),
    ("glaive", "rotation"): keys(T, [Z, rx(-10), (-20, 0, -70), (-15, 0, -50), GUARD_GLV]),
    ("hi_head", "rotation"): keys(T, [rx(40), rx(25), rx(-15), rx(-5), Z]),
    ("cape", "rotation"): keys(T, [rx(20), rx(10), rx(-20), rx(-10), rx(-5)]),
    ("cape3", "rotation"): keys(T, [rx(30), rx(15), rx(-25), rx(-10), rx(-3)]),
    **claws(T, [30, 20, -30, -15, 0]),
    **spins(3.0, 2, -2, 12),
}, "catmullrom")

# death: 고리가 멈춰 기울어 떨어지고, 앞으로 꺾이며 공허 속으로 가라앉는다 (마지막 자세 유지)
T = [0, 0.6, 1.4, 2.2, 3.5]
M.anim("death", 3.5, "hold", {
    ("root", "position"): keys(T, [Z, py(-2), py(-8), py(-10), py(-72)]),
    ("body", "rotation"): keys(T, [Z, rx(10), rx(30), rx(35), rx(35)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(40), rx(45), rx(45)]),
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (40, 0, 10), (20, 0, 20), (15, 0, 20), (15, 0, 20)]),
    ("glaive", "rotation"): keys(T, [GUARD_GLV, rx(-70), rx(-95), rx(-100), rx(-100)]),
    ("arm_l", "rotation"): keys(T, [Z, (20, 0, -10), (10, 0, -20), (10, 0, -20), (10, 0, -20)]),
    ("ring", "rotation"): keys(T, [Z, rz(-30), rz(-40), rz(-40), rz(-40)]),
    ("ring", "position"): keys(T, [Z, py(-4), py(-12), py(-16), py(-16)]),
    ("ring2", "position"): keys(T, [Z, py(-2), py(-10), py(-14), py(-14)]),
    ("crown", "position"): keys(T, [Z, py(2), py(-6), py(-10), py(-10)]),
    ("orbit", "position"): keys(T, [Z, py(-4), py(-14), py(-20), py(-20)]),
    ("skirt", "rotation"): keys(T, [Z, rx(10), rx(25), rx(30), rx(30)]),
    ("cape3", "rotation"): keys(T, [rx(-3), rx(-10), rx(-25), rx(-30), rx(-30)]),
    **claws(T, [0, 20, 40, 45, 45]),
})

M.save(OUT, visible_box=(3, 4.5, 1))
