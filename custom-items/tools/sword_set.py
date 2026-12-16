"""검 세트 생성: python3 custom-items/tools/sword_set.py

등급마다 종류가 다른 검 네 자루. 벚꽃 검(cherry_sword.py)과 같은 복셀 스타일과 텍스처 배치를 쓴다.
  일반 목도 / 고급 철 롱소드 / 희귀 다이아 레이피어 / 영웅 폭군 쌍검 (전설은 벚꽃 검)
폭군 쌍검은 양손에 하나씩 드는 짧은 칼이라 두 자루를 준다 (왼손 칸에 하나).
티라노사우루스가 떨구는 재료 아이템 티렉스 이빨의 모델도 만든다. (조합법은 없다)

결과 (custom-items/swords/):
  resourcepack/                리소스팩 폴더 (assets/swords/...)
  검세트_리소스팩.zip          위 폴더를 압축한 것
  <이름>.json / .png           Blockbench 로 열어 볼 수 있는 모델과 텍스처
  give_commands.txt            지급 명령어
"""

import json
import math
import os
import shutil
import sys
import zipfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cherry_sword as cs  # noqa: E402  (텍스처 배치, 인벤토리 크기 계산을 그대로 쓴다)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "swords")
NS = "swords"

# 모델은 세로로 세워 만든 뒤 (8, 8, 8) 을 축으로 -45도 돌린다 (cherry_sword 와 같은 좌표).
# 손잡이는 모두 y -1 ~ 3.5 근처, 가운데 x 8.25 에 둬서 손에 쥐는 자리는 같다.
# 칠하기: fn(x, y, w, h) 는 면 안의 텍스처 칸 좌표 (위가 y=0 = 칼끝 쪽, 칸 하나 = 모델 1/2 칸).
solid = cs.solid


def edge_dist(x, y, w, h):
    return min(x, y, w - 1 - x, h - 1 - y)


def rim(inner, outer):
    """테두리 한 칸은 outer, 안쪽은 inner."""
    return lambda x, y, w, h: outer if edge_dist(x, y, w, h) == 0 else inner


def rows(*keys):
    """가로줄 무늬 (감은 끈, 가죽)."""
    return lambda x, y, w, h: keys[y % len(keys)]


def speckle(a, b):
    """대부분 a, 군데군데 b (날에 튄 핏자국)."""
    return lambda x, y, w, h: b if (x * 2 + y) % 4 == 0 else a


def checker(a, b):
    return lambda x, y, w, h: a if (x + y) % 2 == 0 else b


def spiral(a, b):
    """비스듬히 감은 가죽 끈."""
    return lambda x, y, w, h: a if (x + y) % 3 else b


# ---------------------------------------------------------------- 1. 목도
def bokken_face(back_first, y1):
    """목도 날 앞뒤: c=0 이 등, c=w-1 이 날 쪽. 나무 결이 마디를 넘어 이어진다."""
    def fn(x, y, w, h):
        c = x if back_first else w - 1 - x
        g = round(y1 * cs.D) - y
        if c == 0:
            return "mune"
        if c == w - 1:
            return "edge"
        if (g * 3 + c * 5) % 13 == 0:
            return "hamon"
        return "ji_hi" if (g + c * 2) % 7 == 0 else "ji"
    return fn


def round_guard(x, y, w, h):
    if edge_dist(x, y, w, h) == 0:
        return "lacq_hi"
    return "heart" if math.hypot(x - (w - 1) / 2, y - (h - 1) / 2) < 1.2 else "lacquer"


def wood(x, y, w, h):
    return "ji_hi" if (x * 5 + y * 2) % 9 == 0 else ("hamon" if (x + y * 3) % 11 == 0 else "ji")


def shape_bokken():
    """목도: 두툼한 한 덩어리 나무 칼. 살짝 휜 날, 둥근 끝, 작은 쓰바, 손잡이에 삼끈 두 줄."""
    z0, z1 = 7.45, 8.55
    parts = [
        ("kashira", (7.5, -2, 7.55), (9.0, -1.5, 8.45), {"*": solid("mune")}),
        ("tsuka", (7.35, -1.5, 7.45), (9.15, 4, 8.55), {"*": wood}),
        ("band1", (7.25, 0, 7.35), (9.25, 0.5, 8.65), {"*": checker("ito", "ito_d")}),
        ("band2", (7.25, 2.5, 7.35), (9.25, 3, 8.65), {"*": checker("ito", "ito_d")}),
        ("tsuba1", (6.75, 4, 6.75), (9.75, 4.5, 9.25), {"*": solid("lacquer"), "up": round_guard, "down": round_guard}),
        ("tsuba2", (7.0, 4, 6.5), (9.5, 4.5, 9.5), {"*": solid("lacquer"), "up": round_guard, "down": round_guard}),
    ]
    for i, (y0, y1, x0, x1) in enumerate(((4.5, 8.5, 7.25, 9.25), (8.5, 12.5, 7.25, 9.25),
                                          (12.5, 16, 7.0, 9.0), (16, 19.5, 6.75, 8.75))):
        parts.append((f"blade{i}", (x0, y0, z0), (x1, y1, z1),
                      {"*": cs.blade_top, "south": bokken_face(True, y1), "north": bokken_face(False, y1),
                       "east": solid("edge"), "west": solid("mune")}))
    tipf = {"*": solid("edge"), "south": cs.tip_face(True), "north": cs.tip_face(False), "west": solid("mune")}
    return parts + [("tip1", (6.9, 19.5, 7.55), (8.6, 20.25, 8.45), tipf),
                    ("tip2", (7.15, 20.25, 7.7), (8.35, 20.75, 8.3), tipf)]


# ---------------------------------------------------------------- 2. 철 롱소드
def long_blade_face(fuller_top):
    """풀러(가운데 홈)는 칼날 아래쪽 2/3 에만 있다."""
    def fn(x, y, w, h):
        if x == 0 or x == w - 1:
            return "edge"
        if x == w // 2 and y >= fuller_top:
            return "fuller"
        return "steel_hi" if x > w // 2 else "steel"
    return fn


def shape_longsword():
    """곧은 양날, 가운데 홈, 길게 뻗은 십자 가드, 가죽 손잡이, 팔각 폼멜."""
    z0, z1 = 7.6, 8.4
    def bl(fuller_top):
        face = long_blade_face(fuller_top)
        return {"*": solid("steel"), "south": face, "north": face, "east": solid("edge"), "west": solid("edge"),
                "up": solid("steel_hi"), "down": solid("steel")}
    return [
        ("pommel1", (7.5, -2.25, 7.25), (9.0, -0.75, 8.75), {"*": rim("metal", "metal_d"), "up": solid("metal_d")}),
        ("pommel2", (7.25, -2.0, 7.4), (9.25, -1.0, 8.6), {"*": solid("metal"), "south": solid("gem"), "north": solid("gem")}),
        ("grip", (7.6, -0.75, 7.6), (8.9, 3.5, 8.4), {"*": spiral("leather", "leather_d")}),
        ("guard_c", (7.25, 3.5, 7.3), (9.25, 4.75, 8.7), {"*": rim("metal", "metal_d")}),
        ("guard", (4.75, 3.75, 7.55), (11.75, 4.5, 8.45), {"*": solid("metal"), "up": solid("metal_hi"), "down": solid("metal_d")}),
        ("guard_l", (4.25, 3.5, 7.4), (4.75, 4.75, 8.6), {"*": solid("metal_d")}),
        ("guard_r", (11.75, 3.5, 7.4), (12.25, 4.75, 8.6), {"*": solid("metal_d")}),
        ("blade0", (7.0, 4.75, z0), (9.5, 12, z1), bl(0)),
        ("blade1", (7.0, 12, z0), (9.5, 18.5, z1), bl(6)),
        ("blade2", (7.25, 18.5, z0), (9.25, 20.75, z1), bl(99)),
        ("tip1", (7.5, 20.75, 7.65), (9.0, 22, 8.35), {"*": solid("edge"), "south": solid("steel_hi"), "north": solid("steel_hi")}),
        ("tip2", (7.85, 22, 7.75), (8.65, 23, 8.25), {"*": solid("edge")}),
    ]


# ---------------------------------------------------------------- 3. 다이아 레이피어
def rapier_face(x, y, w, h):
    return "dia_hi" if x == 0 else ("dia" if y % 6 else "dia_hi")


def shape_rapier():
    """가늘고 긴 찌르기 날, S자 가로 가드, 손등을 감싸는 고리(너클 보우), 날 밑동의 고리 가드, 보석 폼멜."""
    blade = {"*": rapier_face, "east": solid("dia_d"), "west": solid("dia_hi"), "up": solid("dia_hi"), "down": solid("dia_d")}
    gold = {"*": solid("gold"), "up": solid("gold_hi"), "down": solid("gold_d")}
    return [
        ("pommel_gem", (7.75, -2.75, 7.6), (8.75, -1.75, 8.4), {"*": solid("dia"), "up": solid("dia_hi")}),
        ("pommel", (7.5, -2.0, 7.5), (9.0, -1.25, 8.5), gold),
        ("grip", (7.75, -1.25, 7.65), (8.75, 3.0, 8.35), {"*": rows("wire", "wire_d")}),
        ("cross_c", (7.25, 2.75, 7.4), (9.25, 3.5, 8.6), gold),
        ("cross", (5.75, 3.0, 7.75), (10.75, 3.4, 8.25), gold),
        ("curl_l", (5.75, 3.4, 7.75), (6.15, 4.4, 8.25), gold),           # 왼쪽 끝은 위로 말리고
        ("curl_l2", (6.15, 4.0, 7.75), (6.55, 4.4, 8.25), gold),
        ("bow", (10.35, -1.25, 7.8), (10.75, 3.0, 8.2), gold),            # 오른쪽 끝은 아래로 내려와 손등을 감싼다
        ("bow_b", (8.75, -1.75, 7.8), (10.75, -1.25, 8.2), gold),
        ("ring_f", (6.75, 3.5, 6.25), (9.75, 3.85, 6.6), gold),           # 날 밑동의 고리 가드 (위에서 보면 네모 고리)
        ("ring_b", (6.75, 3.5, 9.4), (9.75, 3.85, 9.75), gold),
        ("ring_l", (6.75, 3.5, 6.6), (7.1, 3.85, 9.4), gold),
        ("ring_r", (9.4, 3.5, 6.6), (9.75, 3.85, 9.4), gold),
        ("ricasso", (7.8, 3.5, 7.7), (8.7, 5.5, 8.3), {"*": solid("gold_d"), "south": solid("gold"), "north": solid("gold")}),
        ("blade0", (7.85, 5.5, 7.75), (8.65, 15, 8.25), blade),
        ("blade1", (7.85, 15, 7.75), (8.65, 23, 8.25), blade),
        ("tip1", (7.95, 23, 7.8), (8.55, 25.5, 8.2), blade),
        ("tip2", (8.1, 25.5, 7.85), (8.4, 27, 8.15), {"*": solid("dia_hi")}),
    ]


# ---------------------------------------------------------------- 4. 폭군 쌍검
def claw_face(back_first, y1):
    """휜 뼈 칼날 앞뒤: c=0 이 등(-X), c=w-1 이 날(+X, 안쪽으로 휜 쪽). 날 쪽으로 핏자국이 번진다."""
    def fn(x, y, w, h):
        c = x if back_first else w - 1 - x
        g = round(y1 * cs.D) - y
        if c == 0:
            return "bone_d"
        if c == w - 1:
            return "blood" if g % 3 else "edge"
        if c == w - 2 and g % 4 in (0, 1):
            return "blood_l"
        if c == 1 and g % 5 == 2:
            return "socket"
        return "bone_hi" if (c * 3 + g) % 9 == 0 else "bone"
    return fn


def shape_twin():
    """폭군 쌍검 (한 자루): 송곳니처럼 앞으로 휘어 올라간 짧은 뼈 칼.
    칼날은 두꺼운 등 -> 몸 -> 얇은 날 세 단으로 깎여 있고(단면이 쐐기 모양), 등에는 톱니, 양면에는 뼈 마디가 돋아 있다.
    가드는 앞뒤로 튀어나온 등뼈 마디와 손을 감싸는 갈고리, 손잡이는 도톰하게 감은 가죽 끈, 자루 끝은 발톱."""
    bone = {"*": rim("bone", "bone_d"), "up": solid("bone_hi")}
    hi = {"*": solid("bone_hi"), "down": solid("bone")}
    tooth = {"*": solid("bone_hi"), "up": solid("tooth")}
    parts = [
        # 자루 끝: 뼈 마개 + 날 쪽 아래로 휜 발톱
        ("cap", (7.35, -1.75, 7.35), (9.15, -1.0, 8.65), bone),
        ("claw1", (8.5, -2.6, 7.55), (9.4, -1.75, 8.45), bone),
        ("claw2", (9.1, -3.2, 7.65), (9.8, -2.6, 8.35), hi),
        ("claw3", (9.5, -3.6, 7.75), (10.0, -3.2, 8.25), {"*": solid("tooth")}),
        # 손잡이: 가죽 위에 도톰하게 감은 끈 세 줄
        ("grip", (7.6, -1, 7.6), (8.9, 4, 8.4), {"*": spiral("hide", "hide_d")}),
        ("wrap0", (7.45, -0.5, 7.45), (9.05, 0.0, 8.55), {"*": rows("hide_d", "cord")}),
        ("wrap1", (7.45, 1.25, 7.45), (9.05, 1.75, 8.55), {"*": rows("hide_d", "cord")}),
        ("wrap2", (7.45, 3.0, 7.45), (9.05, 3.5, 8.55), {"*": rows("hide_d", "cord")}),
        # 가드: 등뼈 마디 + 앞뒤 돌기 + 날 쪽 갈고리(계단식) + 등 쪽 가시
        ("guard", (6.5, 4, 7.25), (10.25, 4.75, 8.75), {"*": rows("bone", "bone_d"), "up": rim("bone_hi", "bone_d"),
                                                      "down": solid("bone_d")}),
        ("knob_f", (7.5, 3.85, 6.8), (9.25, 4.9, 7.25), bone),
        ("knob_b", (7.5, 3.85, 8.75), (9.25, 4.9, 9.2), bone),
        ("knob_f2", (7.9, 4.05, 6.5), (8.85, 4.7, 6.8), hi),
        ("knob_b2", (7.9, 4.05, 9.2), (8.85, 4.7, 9.5), hi),
        ("hook1", (9.9, 2.6, 7.45), (10.7, 4.0, 8.55), bone),
        ("hook2", (9.6, 1.6, 7.6), (10.4, 2.6, 8.4), hi),
        ("hook3", (9.3, 1.1, 7.75), (9.9, 1.6, 8.25), {"*": solid("tooth")}),
        ("spur1", (6.0, 4.2, 7.55), (6.5, 5.3, 8.45), bone),
        ("spur2", (5.75, 5.0, 7.7), (6.2, 5.9, 8.3), {"*": solid("tooth")}),
    ]
    # 칼날 마디 (y0, y1, 등 x, 날 x): 칼끝으로 갈수록 날(+X) 쪽으로 휘고 가늘어진다
    segs = ((4.75, 7.5, 7.0, 9.75), (7.5, 10, 7.25, 10.0), (10, 12, 7.75, 10.25),
            (12, 13.5, 8.5, 10.5), (13.5, 14.75, 9.25, 10.75))
    for i, (y0, y1, x0, x1) in enumerate(segs):
        w = x1 - x0
        xa, xb = x0 + w * 0.4, x0 + w * 0.72
        # 등 (가장 두껍다)
        parts.append((f"spine{i}", (x0, y0, 7.3), (xa, y1, 8.7),
                      {"*": rows("bone", "bone", "bone_d"), "west": solid("bone_d"), "up": solid("bone_hi"),
                       "down": solid("bone_d")}))
        # 몸 (중간 두께)
        parts.append((f"body{i}", (xa, y0, 7.5), (xb, y1, 8.5),
                      {"*": claw_face(True, y1), "north": claw_face(False, y1), "up": solid("bone_hi"),
                       "down": solid("bone_d")}))
        # 날 (얇다, 핏자국)
        parts.append((f"edge{i}", (xb, y0, 7.75), (x1, y1, 8.25),
                      {"*": speckle("edge", "blood"), "south": speckle("blood_l", "blood"),
                       "north": speckle("blood_l", "blood")}))
    parts += [
        ("tip1", (10.0, 14.75, 7.55), (11.0, 15.75, 8.45), {"*": solid("bone_hi"), "east": speckle("edge", "blood")}),
        ("tip2", (10.5, 15.75, 7.7), (11.25, 16.5, 8.3), {"*": solid("bone_hi")}),
        ("tip3", (10.85, 16.5, 7.82), (11.35, 17.0, 8.18), {"*": solid("tooth")}),
    ]
    # 등(-X) 쪽 톱니 세 개: 뿌리는 두껍고 끝은 칼끝 쪽으로 기운다 (세 단)
    for i, (y, x0) in enumerate(((8.0, 7.25), (10.5, 7.75), (12.25, 8.5))):
        parts += [(f"tooth{i}a", (x0 - 0.5, y, 7.55), (x0, y + 0.9, 8.45), bone),
                  (f"tooth{i}b", (x0 - 0.85, y + 0.35, 7.7), (x0 - 0.5, y + 0.9, 8.3), hi),
                  (f"tooth{i}c", (x0 - 1.1, y + 0.6, 7.82), (x0 - 0.85, y + 0.9, 8.18), tooth)]
    # 양면의 뼈 마디 (등 쪽 두꺼운 부분에서 앞뒤로 돋는다)
    for i, (y, x0) in enumerate(((6.0, 7.1), (8.75, 7.4), (11.25, 7.95))):
        parts += [(f"node{i}f", (x0, y, 7.1), (x0 + 0.8, y + 0.8, 7.3), hi),
                  (f"node{i}b", (x0, y, 8.7), (x0 + 0.8, y + 0.8, 8.9), hi)]
    return parts


SHAPES = {"bokken": shape_bokken, "longsword": shape_longsword, "rapier": shape_rapier, "twin": shape_twin}


# ---------------------------------------------------------------- 등급별 네 자루
# 등급 이름 색 (전설은 벚꽃 검: gold)
TIERS = {"일반": "white", "고급": "green", "희귀": "aqua", "영웅": "light_purple"}

# count: give 명령어로 주는 개수 (쌍검은 양손에 하나씩 들도록 두 자루)
SWORDS = [
    {
        "id": "wooden_katana", "name": "목도", "tier": "일반", "base": "wooden_sword", "shape": "bokken",
        "desc": "두툼한 한 덩어리 나무 칼. 살짝 휜 날, 둥근 끝, 작은 쓰바, 손잡이에 삼끈 두 줄",
        "pal": {"mune": (120, 84, 50), "ji": (176, 132, 82), "ji_hi": (198, 156, 102), "hamon": (160, 116, 70),
                "edge": (214, 176, 122), "lacquer": (84, 58, 36), "lacq_hi": (112, 80, 50), "heart": (50, 34, 22),
                "ito": (196, 170, 120), "ito_d": (160, 134, 90)},
    },
    {
        "id": "iron_longsword", "name": "철 롱소드", "tier": "고급", "base": "iron_sword", "shape": "longsword",
        "skills": ["때리기: 20% 확률로 내려베기 (피해 +3, 상대를 1초 묶음)"],
        "desc": "곧은 양날에 가운데 홈, 길게 뻗은 십자 가드, 가죽 손잡이, 붉은 보석을 박은 팔각 폼멜",
        "pal": {"steel": (196, 200, 208), "steel_hi": (226, 230, 236), "edge": (246, 248, 250), "fuller": (140, 146, 156),
                "metal": (150, 154, 162), "metal_hi": (190, 194, 200), "metal_d": (96, 100, 108),
                "leather": (110, 70, 44), "leather_d": (78, 48, 30), "gem": (170, 40, 44)},
    },
    {
        "id": "diamond_rapier", "name": "다이아 레이피어", "tier": "희귀", "base": "diamond_sword", "shape": "rapier",
        "skills": ["때리기: 연속 찌르기 (2초 안에 이어 찌르면 최대 3단계, 단계마다 피해 +1, 공격 속도 증가)",
                   "우클릭: 수정 찌르기 (앞으로 돌진하며 찌르기, 피해 6, 쿨타임 7초)"],
        "desc": "가늘고 긴 다이아몬드 날, S자 금 가드와 손등을 감싸는 고리, 청록 철사 손잡이, 보석 폼멜",
        "pal": {"dia": (110, 220, 226), "dia_hi": (200, 250, 252), "dia_d": (54, 150, 160),
                "gold": (236, 196, 84), "gold_hi": (255, 232, 140), "gold_d": (184, 136, 48),
                "wire": (40, 140, 148), "wire_d": (24, 96, 104)},
    },
    {
        "id": "tyrant_twinblade", "name": "폭군 쌍검", "tier": "영웅", "base": "netherite_sword", "shape": "twin",
        "count": 2,
        "skills": ["때리기: 출혈 (최대 5중첩, 3초 동안 1초마다 중첩당 피해 0.5)",
                   "우클릭: X자 베기 (앞쪽 피해 6, 출혈 2중첩, 쿨타임 8초)",
                   "웅크리고 우클릭: 폭군의 포효 (주변 7칸 구속 II, 나약함 4초, 쿨타임 15초)",
                   "  이어서 회전베기 (주변 5칸 피해 6, 출혈 2중첩, 밀어냄)",
                   "왼손에도 쌍검을 들면 X자 베기가 더 강해진다"],
        "desc": "티렉스 이빨로 만든 짧은 뼈 칼 두 자루. 세 단으로 깎인 휜 날, 등의 톱니, 뼈 마디, 등뼈 가드와 갈고리, 발톱 자루 끝",
        "pal": {"bone": (222, 208, 174), "bone_hi": (240, 232, 206), "bone_d": (168, 150, 112), "edge": (248, 244, 230),
                "blood": (150, 46, 38), "blood_l": (190, 110, 88), "socket": (120, 96, 68), "tooth": (255, 252, 240),
                "hide": (56, 78, 44), "hide_d": (34, 50, 28), "cord": (92, 70, 48)},
    },
]

# 폭군 쌍검 재료 (티라노사우루스가 떨굼). 서바이벌에서 구할 수 없는 debug_stick 을 바탕으로 써서
# 다른 아이템과 헷갈리지 않는다 (debug_stick 은 서바이벌에서 써도 아무 일이 없다).
FANG = {"id": "trex_fang", "name": "티렉스 이빨", "base": "debug_stick"}


def fang_components():
    """티렉스 이빨 아이템 컴포넌트 (명령어용 SNBT 문자열)."""
    return ("minecraft:item_model=\"swords:trex_fang\","
            "minecraft:custom_name={text:\"티렉스 이빨\",color:\"light_purple\",italic:false},"
            "minecraft:lore=[{text:\"티라노사우루스에게서 얻은 거대한 이빨\",color:\"gray\",italic:false},"
            "{text:\"폭군 쌍검의 재료\",color:\"gray\",italic:false}],"
            "minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64")


def sword_components(k):
    """give 명령어에 쓰는 컴포넌트. 스킬(swords.sk)은 이름과 설명 첫 줄("<등급> 등급")로 검을 알아본다."""
    color = TIERS[k["tier"]]
    return {
        "minecraft:item_model": f"{NS}:{k['id']}",
        "minecraft:custom_name": {"text": k["name"], "color": color, "italic": False},
        "minecraft:lore": [{"text": f"{k['tier']} 등급", "color": color, "italic": False}]
        + ([{"text": "", "italic": False}] + [{"text": t, "color": "gray", "italic": False} for t in k["skills"]]
           if k.get("skills") else []),
    }


def snbt(v):
    """give 명령어용으로 dict/list 를 SNBT 비슷한 문자열로 바꾼다 (키는 따옴표 없이)."""
    if isinstance(v, dict):
        return "{" + ",".join(f"{kk}:{snbt(vv)}" for kk, vv in v.items()) + "}"
    if isinstance(v, list):
        return "[" + ",".join(snbt(x) for x in v) + "]"
    if isinstance(v, bool):
        return "true" if v else "false"
    return json.dumps(v, ensure_ascii=False)


def give_command(k):
    comps = ",".join(f"{kk}={snbt(vv)}" for kk, vv in sword_components(k).items())
    count = k.get("count", 1)
    return f"/give @s minecraft:{k['base']}[{comps}]" + (f" {count}" if count > 1 else "")


# ---------------------------------------------------------------- 티렉스 이빨 그림 (16x16 평면 아이템)
def fang_image():
    from PIL import Image
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    ivory, ivory_hi, ivory_d = (236, 226, 198), (250, 246, 230), (196, 180, 144)
    root, root_d, line = (176, 140, 104), (140, 104, 74), (58, 40, 30)
    # 이빨 중심선: 아래 뿌리(5,13)에서 위 끝(11,2)으로 휘어 올라간다
    pts = []
    for i in range(200):
        t = i / 199
        x = 5.0 + 3.0 * t + 3.6 * t * t
        y = 13.0 - 11.0 * t
        w = 2.5 * (1 - t) ** 0.9 + 0.3
        pts.append((x, y, w, t))
    shape = {}
    for px in range(16):
        for py in range(16):
            best = None
            for x, y, w, t in pts:
                d = math.hypot(px + 0.5 - x, py + 0.5 - y)
                if d <= w and py <= 13 and (best is None or t < best[1]):   # 뿌리는 평평하게 자른다
                    best = ((px + 0.5 - x), t, d / w)
            if best:
                shape[(px, py)] = best
    for (px, py), (side, t, rel) in shape.items():
        if t < 0.1:
            c = root_d if side > 0 else root
        elif side < -0.4 and rel > 0.35:
            c = ivory_hi
        elif side > 0.6 and rel > 0.5:
            c = ivory_d
        else:
            c = ivory
        img.putpixel((px, py), c + (255,))
    # 테두리 선
    for (px, py) in list(shape):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (px + dx, py + dy)
            if 0 <= q[0] < 16 and 0 <= q[1] < 16 and q not in shape and img.getpixel(q)[3] == 0:
                img.putpixel(q, line + (255,))
    return img

def gui_fit(elements, half_max=7.3):
    """인벤토리 표시: 45도로 누운 모델의 실제 윤곽(휜 날, 넓은 가드 포함)이 칸 안에 들도록 줄이고 가운데로 옮긴다.
    (gui 변환은 (8, 8, 8) 을 가운데로 크기를 줄인 다음 옮긴다. 단위는 1/16 블록)"""
    xs, ys = [], []
    r = math.sqrt(0.5)
    for e in elements:
        for x in (e["from"][0], e["to"][0]):
            for y in (e["from"][1], e["to"][1]):
                dx, dy = x - 8, y - 8                      # z 축으로 -45도
                xs.append(8 + (dx + dy) * r)
                ys.append(8 + (dy - dx) * r)
    half = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
    s = min(1.0, half_max / half)
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    return round(s, 3), [round(-(mx - 8) * s, 2), round(-(my - 8) * s, 2), 0]


def build_one(k):
    """이 검의 모양과 색으로 텍스처와 모델을 만든다 (텍스처 배치·인벤토리 크기 계산은 cherry_sword 것을 쓴다)."""
    cs.PAL = dict(k["pal"])
    cs.PARTS = SHAPES[k["shape"]]()
    for t in (64, 128):                                   # 부품이 많으면 텍스처를 키운다
        cs.T = t
        try:
            img, elements = cs.build()
            break
        except SystemExit:
            continue
    gui_scale, gui_move = gui_fit(elements)
    model = {
        "parent": "minecraft:item/handheld",
        "textures": {"0": f"{NS}:item/{k['id']}", "particle": f"{NS}:item/{k['id']}"},
        "gui_light": "front",
        "display": {"gui": {"rotation": [0, 0, 0], "translation": gui_move, "scale": [gui_scale] * 3}},
        "elements": elements,
    }
    return img, model


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def main():
    base_parts, base_pal, base_t = cs.PARTS, dict(cs.PAL), cs.T
    rp = os.path.join(OUT, "resourcepack")
    if os.path.isdir(rp):
        shutil.rmtree(rp)
    write(os.path.join(rp, "pack.mcmeta"), json.dumps({"pack": {
        "description": "검 세트 (swords:*)",
        "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
        "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2))
    for k in SWORDS:
        img, model = build_one(k)
        kid = k["id"]
        write(os.path.join(rp, f"assets/{NS}/items/{kid}.json"),
              json.dumps({"model": {"type": "minecraft:model", "model": f"{NS}:item/{kid}"}}, indent=2))
        write(os.path.join(rp, f"assets/{NS}/models/item/{kid}.json"), json.dumps(model, ensure_ascii=False, indent=1))
        tex = os.path.join(rp, f"assets/{NS}/textures/item/{kid}.png")
        os.makedirs(os.path.dirname(tex), exist_ok=True)
        img.save(tex)
        # Blockbench 로 열어 보기용
        write(os.path.join(OUT, f"{kid}.json"),
              json.dumps(dict(model, textures={"0": kid, "particle": kid}), ensure_ascii=False, indent=1))
        img.save(os.path.join(OUT, f"{kid}.png"))
    cs.PARTS, cs.PAL, cs.T = base_parts, base_pal, base_t

    # 티렉스 이빨 (평면 아이템)
    fid = FANG["id"]
    write(os.path.join(rp, f"assets/{NS}/items/{fid}.json"),
          json.dumps({"model": {"type": "minecraft:model", "model": f"{NS}:item/{fid}"}}, indent=2))
    write(os.path.join(rp, f"assets/{NS}/models/item/{fid}.json"),
          json.dumps({"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{fid}"}}, indent=2))
    fimg = fang_image()
    fimg.save(os.path.join(rp, f"assets/{NS}/textures/item/{fid}.png"))
    fimg.save(os.path.join(OUT, f"{fid}.png"))

    # give 명령어 목록 (README 에 붙여 넣기용)
    with open(os.path.join(OUT, "give_commands.txt"), "w", encoding="utf-8") as f:
        for k in SWORDS:
            f.write(give_command(k) + "\n")
        f.write(f"/give @s minecraft:{FANG['base']}[{fang_components()}]\n")
    with zipfile.ZipFile(os.path.join(OUT, "검세트_리소스팩.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(rp):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, rp))
    print("saved:", ", ".join(k["id"] for k in SWORDS), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
