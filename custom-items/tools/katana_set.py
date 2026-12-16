"""동양도 세트 생성: python3 custom-items/tools/katana_set.py

벚꽃 검(cherry_sword.py)과 같은 복셀 카타나 스타일로, 칼마다 칼날·쓰바·자루 끝 모양이 다르다.
등급: 일반 목도 / 고급 철도 / 희귀 다이아도 / 영웅 폭군도 (전설은 벚꽃 검).
폭군도 재료인 티렉스 이빨(티라노사우루스가 떨굼) 아이템 모델과 네 자루의 조합법 데이터팩도 만든다.

결과 (custom-items/katanas/):
  resourcepack/                리소스팩 폴더 (assets/katana/...)
  동양도_리소스팩.zip          위 폴더를 압축한 것
  datapack/                    조합법 데이터팩 (data/katana/recipe/...)
  동양도_데이터팩.zip          위 폴더를 압축한 것
  <이름>.json / .png           Blockbench 로 열어 볼 수 있는 모델과 텍스처
"""

import json
import math
import os
import shutil
import sys
import zipfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cherry_sword as cs  # noqa: E402  (모양, 텍스처 배치, 인벤토리 크기 계산을 그대로 쓴다)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "katanas")
NS = "katana"


# ---------------------------------------------------------------- 칠하기 규칙
# fn(x, y, w, h): 면 안의 텍스처 칸 좌표 (위가 y=0, 칼끝 쪽). 칸 크기는 모델 1/2 칸 (cs.D = 2).
solid = cs.solid


def blade_paint(style, y1, back_first):
    """칼날 앞뒤 면. c=0 이 칼등, c=w-1 이 날. g 는 칼 전체에서 이어지는 줄 번호 (마디가 달라도 무늬가 이어지게)."""
    def fn(x, y, w, h):
        c = x if back_first else w - 1 - x
        g = round(y1 * cs.D) - y
        if c == 0:
            return "mune"
        if style == "wood":                               # 나무 결
            if c == w - 1:
                return "edge"
            if (g * 3 + c * 5) % 13 == 0:
                return "hamon"
            return "ji_hi" if (g + c * 2) % 7 == 0 else "ji"
        if c == w - 1:
            return "edge"
        if style == "straight":                           # 곧은 물결 (스구하)
            return "hamon" if c == w - 2 else ("ji_hi" if g % 8 == 0 else "ji")
        if style == "wave":                               # 물결치는 하몬
            if c == w - 2:
                return "hamon" if g % 4 in (0, 1) else "edge"
            return "ji_hi" if g % 6 == 0 else "ji"
        if style == "tyrant":                             # 넓은 날에 번진 핏빛 물결
            if c == w - 2:
                return "hamon" if g % 3 else "edge"
            if c == w - 3:
                return "hamon" if g % 6 in (0, 1) else "ji"
            return "ji_hi" if g % 5 == 0 else "ji"
        raise ValueError(style)
    return fn


def blade(segs, style, z0, z1):
    """segs: (y0, y1, 칼등 x, 날 x) 마디 목록."""
    return [(f"blade{i}", (x0, y0, z0), (x1, y1, z1),
             {"*": cs.blade_top, "south": blade_paint(style, y1, True), "north": blade_paint(style, y1, False),
              "east": solid("edge"), "west": solid("mune")})
            for i, (y0, y1, x0, x1) in enumerate(segs)]


def tip(name, frm, to):
    return (name, frm, to, {"*": solid("edge"), "south": cs.tip_face(True), "north": cs.tip_face(False),
                            "west": solid("mune")})


def edge_dist(x, y, w, h):
    return min(x, y, w - 1 - x, h - 1 - y)


def guard_side(x, y, w, h):
    return "gold_d" if y == 0 else "lacquer"


def round_guard(x, y, w, h):
    """작은 둥근 쓰바 (목도)."""
    if edge_dist(x, y, w, h) == 0:
        return "lacq_hi"
    cx, cy = (w - 1) / 2, (h - 1) / 2
    return "heart" if math.hypot(x - cx, y - cy) < 1.2 else "lacquer"


def square_guard(x, y, w, h):
    """네모난 코등이 (철도): 금속 테 두 겹 안에 모서리 쪽으로 구멍 네 개."""
    d = edge_dist(x, y, w, h)
    if d == 0:
        return "gold_d"
    if d == 1:
        return "gold"
    dx, dy = abs(x - (w - 1) / 2), abs(y - (h - 1) / 2)
    if dx < 1 and dy < 1:
        return "heart"
    if abs(dx - dy) < 1 and 1.8 < dx < 3.6:
        return "petal"
    return "lacquer"


def gem_guard(x, y, w, h):
    """네 잎 쓰바 가운데 (다이아도): 마름모 보석."""
    dx, dy = abs(x - (w - 1) / 2), abs(y - (h - 1) / 2)
    m = dx + dy
    if m < 1:
        return "heart"
    if m < 2.6:
        return "petal_hi" if y < h / 2 else "petal"
    return "gold" if edge_dist(x, y, w, h) == 0 else "lacquer"


def lobe_guard(x, y, w, h):
    return "gold_d" if edge_dist(x, y, w, h) == 0 else "lacquer"


def jaw_guard(x, y, w, h):
    """턱뼈 쓰바 (폭군도): 긴 가장자리를 따라 이빨이 늘어선다."""
    if edge_dist(x, y, w, h) == 0:
        return "gold_d"
    if (y == 1 or y == h - 2) and x % 2 == 1:
        return "petal_hi"
    return "lacquer"


def wood(x, y, w, h):
    return "ji_hi" if (x * 5 + y * 2) % 9 == 0 else ("hamon" if (x + y * 3) % 11 == 0 else "ji")


def rope(x, y, w, h):
    return "ito" if (x + y) % 2 == 0 else "ito_d"


def scales(x, y, w, h):
    """비늘 가죽 손잡이 (폭군도)."""
    if (x + (y // 2) % 2) % 2 == 0:
        return "ito"
    return "same" if (x * 3 + y) % 7 == 0 else "ito_d"


def strands(x, y, w, h):
    return "petal" if x % 2 == 0 else "petal_hi"


def bone(x, y, w, h):
    return "petal_hi" if y == 0 else "petal"


# ---------------------------------------------------------------- 모양 (세로로 세운 상태, cherry_sword 와 같은 좌표)
# 손잡이는 모두 y -1 ~ 3.5 근처에 둬서 손에 쥐는 자리는 같고, 칼날·쓰바·자루 끝 모양이 서로 다르다.

def shape_bokken():
    """목도: 두툼한 한 덩어리 나무 칼. 끝이 둥글고 쓰바가 작으며 손잡이에 삼끈 두 줄."""
    z0, z1 = 7.45, 8.55
    return [
        ("kashira", (7.5, -2, 7.55), (9.0, -1.5, 8.45), {"*": solid("mune")}),
        ("tsuka", (7.35, -1.5, 7.45), (9.15, 4, 8.55), {"*": wood}),
        ("band1", (7.25, 0, 7.35), (9.25, 0.5, 8.65), {"*": rope}),
        ("band2", (7.25, 2.5, 7.35), (9.25, 3, 8.65), {"*": rope}),
        ("tsuba1", (6.75, 4, 6.75), (9.75, 4.5, 9.25), {"*": solid("lacquer"), "up": round_guard, "down": round_guard}),
        ("tsuba2", (7.0, 4, 6.5), (9.5, 4.5, 9.5), {"*": solid("lacquer"), "up": round_guard, "down": round_guard}),
    ] + blade([(4.5, 8.5, 7.25, 9.25), (8.5, 12.5, 7.25, 9.25), (12.5, 16, 7.0, 9.0), (16, 19.5, 6.75, 8.75)],
              "wood", z0, z1) + [
        tip("tip1", (6.9, 19.5, 7.55), (8.6, 20.25, 8.45)),
        tip("tip2", (7.15, 20.25, 7.7), (8.35, 20.75, 8.3)),
    ]


def shape_ring():
    """철도: 곧은 칼날(직도), 네모난 코등이, 자루 끝에 쇠고리 (환도)."""
    return [
        ("ring_l", (7.0, -3.5, 7.75), (7.5, -1.5, 8.25), {"*": solid("gold")}),
        ("ring_r", (8.5, -3.5, 7.75), (9.0, -1.5, 8.25), {"*": solid("gold")}),
        ("ring_b", (7.0, -4.0, 7.75), (9.0, -3.5, 8.25), {"*": solid("gold_d")}),
        ("kashira", (7.1, -1.5, 7.1), (8.9, -1, 8.9), {"*": solid("gold"), "down": solid("gold_d")}),
        ("tsuka", (7.25, -1, 7.25), (8.75, 3.5, 8.75), {"*": cs.tsuka, "up": solid("ito"), "down": solid("ito")}),
        ("fuchi", (7.1, 3.5, 7.1), (8.9, 4, 8.9), {"*": solid("gold"), "up": solid("gold_d")}),
        ("tsuba", (6.25, 4, 6.0), (10.25, 4.75, 10.0), {"*": guard_side, "up": square_guard, "down": square_guard}),
        ("habaki", (7.1, 4.75, 7.45), (9.4, 5.75, 8.55), {"*": solid("gold"), "up": solid("gold_d")}),
    ] + blade([(5.75, 10, 7.25, 9.25), (10, 14.5, 7.25, 9.25), (14.5, 19, 7.25, 9.25), (19, 22.5, 7.25, 9.25)],
              "straight", 7.6, 8.4) + [
        tip("tip1", (7.25, 22.5, 7.6), (8.75, 23.25, 8.4)),
        tip("tip2", (7.25, 23.25, 7.7), (8.0, 24, 8.3)),
    ]


def shape_tachi():
    """다이아도: 길고 크게 휜 다치. 네 잎 쓰바 가운데 보석, 자루 끝에 술 장식."""
    segs, y, x = [], 5.75, 7.25
    for y1, off in ((9, 0), (12, 0), (14.5, -0.5), (17, -0.5), (19.5, -1), (22, -1), (24, -1.5), (26, -2)):
        segs.append((y, y1, x + off, x + off + 2))
        y = y1
    tx = x - 2
    return [
        ("tassel", (7.4, -4.9, 7.4), (8.6, -3.6, 8.6), {"*": strands, "down": solid("petal")}),   # 아래로 퍼진 술
        ("tassel_top", (7.65, -3.6, 7.65), (8.35, -3.0, 8.35), {"*": strands}),
        ("knot", (7.55, -3.0, 7.55), (8.45, -2.3, 8.45), {"*": solid("gold")}),
        ("kashira", (7.1, -2.3, 7.1), (8.9, -1.5, 8.9), {"*": cs.kashira, "down": solid("lacquer"), "up": solid("lacquer")}),
        ("tsuka", (7.25, -1.5, 7.25), (8.75, 3.5, 8.75), {"*": cs.tsuka, "up": solid("ito"), "down": solid("ito")}),
        ("menuki_f", (7.5, 1, 7), (8.5, 2, 7.25), {"*": cs.menuki}),
        ("menuki_b", (7.5, 1, 8.75), (8.5, 2, 9), {"*": cs.menuki}),
        ("fuchi", (7.1, 3.5, 7.1), (8.9, 4, 8.9), {"*": solid("gold"), "up": solid("gold_d")}),
        ("tsuba_c", (6.75, 4, 6.5), (9.75, 4.75, 9.5), {"*": guard_side, "up": gem_guard, "down": gem_guard}),
        ("lobe_n", (7.25, 4, 5.5), (9.25, 4.75, 6.5), {"*": guard_side, "up": lobe_guard, "down": lobe_guard}),
        ("lobe_s", (7.25, 4, 9.5), (9.25, 4.75, 10.5), {"*": guard_side, "up": lobe_guard, "down": lobe_guard}),
        ("lobe_w", (5.75, 4, 7.0), (6.75, 4.75, 9.0), {"*": guard_side, "up": lobe_guard, "down": lobe_guard}),
        ("lobe_e", (9.75, 4, 7.0), (10.75, 4.75, 9.0), {"*": guard_side, "up": lobe_guard, "down": lobe_guard}),
        ("habaki", (7.1, 4.75, 7.45), (9.4, 5.75, 8.55), {"*": solid("gold"), "up": solid("gold_d")}),
    ] + blade(segs, "wave", 7.65, 8.35) + [
        tip("tip1", (tx, 26, 7.65), (tx + 1.5, 26.5, 8.35)),
        tip("tip2", (tx, 26.5, 7.7), (tx + 1, 27, 8.3)),
    ]


def shape_tyrant():
    """폭군도: 끝으로 갈수록 넓어지는 두꺼운 칼날, 칼등에 이빨, 송곳니가 솟은 턱뼈 쓰바, 뼈마디 자루 끝."""
    teeth = []
    for i, y in enumerate((8, 11, 14, 17)):
        teeth += [(f"tooth{i}a", (6.5, y, 7.7), (7.0, y + 1.0, 8.3), {"*": bone}),
                  (f"tooth{i}b", (6.1, y + 0.5, 7.8), (6.5, y + 1.0, 8.2), {"*": bone})]
    return [
        ("bone_l", (6.75, -2.25, 7.4), (7.9, -1, 8.6), {"*": bone}),
        ("bone_r", (8.1, -2.25, 7.4), (9.25, -1, 8.6), {"*": bone}),
        ("tsuka", (7.25, -1, 7.25), (8.75, 3.5, 8.75), {"*": scales, "up": solid("ito"), "down": solid("ito")}),
        ("fuchi", (7.1, 3.5, 7.1), (8.9, 4, 8.9), {"*": solid("gold"), "up": solid("gold_d")}),
        ("tsuba", (5.75, 4, 7.0), (10.75, 4.75, 9.0), {"*": guard_side, "up": jaw_guard, "down": jaw_guard}),
        ("fang_l", (5.75, 4.75, 7.6), (6.35, 6.0, 8.4), {"*": bone}),
        ("fang_l2", (5.75, 6.0, 7.7), (6.1, 6.75, 8.3), {"*": bone}),
        ("fang_r", (10.15, 4.75, 7.6), (10.75, 6.0, 8.4), {"*": bone}),
        ("fang_r2", (10.4, 6.0, 7.7), (10.75, 6.75, 8.3), {"*": bone}),
        ("habaki", (6.85, 4.75, 7.35), (9.9, 5.75, 8.65), {"*": solid("gold"), "up": solid("gold_d")}),
    ] + blade([(5.75, 9.5, 7.0, 9.75), (9.5, 13, 7.0, 10.0), (13, 16.5, 7.0, 10.25), (16.5, 19.5, 7.0, 10.5)],
              "tyrant", 7.5, 8.5) + teeth + [
        tip("tip1", (7.0, 19.5, 7.55), (10.0, 20.5, 8.45)),
        tip("tip2", (7.0, 20.5, 7.6), (9.0, 21.5, 8.4)),
        tip("tip3", (6.75, 21.5, 7.7), (8.0, 22.5, 8.3)),
    ]


SHAPES = {"bokken": shape_bokken, "ring": shape_ring, "tachi": shape_tachi, "tyrant": shape_tyrant}


# ---------------------------------------------------------------- 등급별 네 자루
# 등급 이름 색 (전설은 벚꽃 검: gold)
TIERS = {"일반": "white", "고급": "green", "희귀": "aqua", "영웅": "light_purple"}

# 조합법: 대각선으로 재료 두 개 + 손잡이 (바닐라 검은 세로 모양이라 겹치지 않는다)
#   . . M
#   . M .
#   H . .
# 키는 cherry_sword.PAL 과 같다:
#   칼날 mune(등) ji(몸) ji_hi hamon(물결 무늬) edge(날) / 금속 장식 gold gold_d
#   쓰바·카시라 바탕 lacquer lacq_hi / 쓰바 무늬·메누키 petal petal_hi heart / 손잡이 ito(끈) ito_d same(가죽)
KATANAS = [
    {
        "id": "wooden_katana", "name": "목도", "tier": "일반", "base": "wooden_sword", "shape": "bokken",
        "material": "#minecraft:planks", "handle": "minecraft:stick",
        "desc": "두툼한 한 덩어리 나무 칼. 둥근 끝, 작은 가죽 쓰바, 손잡이에 삼끈 두 줄",
        "pal": {"mune": (120, 84, 50), "ji": (176, 132, 82), "ji_hi": (198, 156, 102), "hamon": (160, 116, 70),
                "edge": (214, 176, 122), "gold": (92, 64, 40), "gold_d": (70, 48, 30),
                "lacquer": (84, 58, 36), "lacq_hi": (112, 80, 50), "petal": (150, 110, 70), "petal_hi": (176, 136, 90),
                "heart": (50, 34, 22), "ito": (196, 170, 120), "ito_d": (160, 134, 90), "same": (226, 210, 170)},
    },
    {
        "id": "iron_katana", "name": "철도", "tier": "고급", "base": "iron_sword", "shape": "ring",
        "material": "minecraft:iron_ingot", "handle": "minecraft:stick",
        "desc": "곧은 강철 날(직도), 은 테를 두른 네모 코등이, 남색 끈 손잡이 끝에 쇠고리 (환도)",
        "pal": {"mune": (138, 142, 150), "ji": (200, 204, 212), "ji_hi": (224, 228, 234), "hamon": (238, 240, 244),
                "edge": (250, 250, 252), "gold": (196, 200, 206), "gold_d": (140, 144, 152),
                "lacquer": (46, 46, 52), "lacq_hi": (74, 74, 82), "petal": (150, 154, 162), "petal_hi": (196, 200, 206),
                "heart": (24, 24, 28), "ito": (52, 70, 128), "ito_d": (36, 50, 96), "same": (240, 238, 230)},
    },
    {
        "id": "diamond_katana", "name": "다이아도", "tier": "희귀", "base": "diamond_sword", "shape": "tachi",
        "material": "minecraft:diamond", "handle": "minecraft:stick",
        "desc": "길고 크게 휜 맑은 날(다치), 가운데 보석을 박은 네 잎 쓰바, 청록 끈, 자루 끝 술 장식",
        "pal": {"mune": (60, 150, 160), "ji": (120, 220, 224), "ji_hi": (170, 238, 240), "hamon": (210, 250, 252),
                "edge": (240, 255, 255), "gold": (200, 206, 214), "gold_d": (140, 148, 160),
                "lacquer": (28, 40, 78), "lacq_hi": (48, 64, 110), "petal": (90, 210, 220), "petal_hi": (180, 244, 248),
                "heart": (14, 20, 44), "ito": (32, 128, 136), "ito_d": (22, 92, 100), "same": (236, 244, 244)},
    },
    {
        "id": "tyrant_katana", "name": "폭군도", "tier": "영웅", "base": "netherite_sword", "shape": "tyrant",
        "material": "minecraft:debug_stick", "handle": "minecraft:bone",     # debug_stick = 티렉스 이빨 (아래 FANG)
        "desc": "끝으로 갈수록 넓어지는 상아빛 날에 핏빛 물결, 칼등의 이빨, 송곳니가 솟은 턱뼈 쓰바, 비늘 손잡이, 뼈마디 자루 끝",
        "pal": {"mune": (170, 152, 118), "ji": (222, 208, 176), "ji_hi": (236, 226, 200), "hamon": (186, 118, 92),
                "edge": (248, 242, 224), "gold": (128, 98, 64), "gold_d": (84, 62, 40),
                "lacquer": (52, 70, 40), "lacq_hi": (78, 98, 56), "petal": (214, 200, 166), "petal_hi": (246, 240, 222),
                "heart": (22, 20, 14), "ito": (44, 68, 38), "ito_d": (28, 44, 24), "same": (120, 112, 84)},
    },
]

# 폭군도 재료. 서바이벌에서 구할 수 없는 debug_stick 을 바탕으로 써야 조합법이
# 평범한 아이템과 헷갈리지 않는다 (debug_stick 은 서바이벌에서 써도 아무 일이 없다).
FANG = {"id": "trex_fang", "name": "티렉스 이빨", "base": "debug_stick"}


def fang_components():
    """티렉스 이빨 아이템 컴포넌트 (명령어용 SNBT 문자열)."""
    return ("minecraft:item_model=\"katana:trex_fang\","
            "minecraft:custom_name={text:\"티렉스 이빨\",color:\"light_purple\",italic:false},"
            "minecraft:lore=[{text:\"티라노사우루스에게서 얻은 거대한 이빨\",color:\"gray\",italic:false},"
            "{text:\"폭군도의 재료\",color:\"gray\",italic:false}],"
            "minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64")


def katana_components(k):
    """조합 결과·give 명령어에 같이 쓰는 컴포넌트 (JSON 형태 dict)."""
    color = TIERS[k["tier"]]
    return {
        "minecraft:item_model": f"{NS}:{k['id']}",
        "minecraft:custom_name": {"text": k["name"], "color": color, "italic": False},
        "minecraft:lore": [{"text": f"{k['tier']} 등급", "color": color, "italic": False}],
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
    comps = ",".join(f"{kk}={snbt(vv)}" for kk, vv in katana_components(k).items())
    return f"/give @s minecraft:{k['base']}[{comps}]"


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

def build_one(k):
    """이 칼의 모양과 색으로 텍스처와 모델을 만든다 (텍스처 배치·인벤토리 크기 계산은 cherry_sword 것을 쓴다)."""
    cs.PAL = dict(k["pal"])
    cs.PARTS = SHAPES[k["shape"]]()
    for t in (64, 128):                                   # 부품이 많으면 텍스처를 키운다
        cs.T = t
        try:
            img, elements = cs.build()
            break
        except SystemExit:
            continue
    gui_scale, gui_move = cs.gui_fit()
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
        "description": "기본 동양 도 (katana:*)",
        "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
        "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2))
    for k in KATANAS:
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

    # 조합법 데이터팩
    dp = os.path.join(OUT, "datapack")
    if os.path.isdir(dp):
        shutil.rmtree(dp)
    write(os.path.join(dp, "pack.mcmeta"), json.dumps({"pack": {
        "description": "동양도 조합법 (목도, 철도, 다이아도, 폭군도)",
        "pack_format": 71, "supported_formats": {"min_inclusive": 71, "max_inclusive": 999},
        "min_format": 71, "max_format": 999}}, ensure_ascii=False, indent=2))
    for k in KATANAS:
        write(os.path.join(dp, f"data/{NS}/recipe/{k['id']}.json"), json.dumps({
            "type": "minecraft:crafting_shaped", "category": "equipment",
            "pattern": ["  M", " M ", "H  "],
            "key": {"M": k["material"], "H": k["handle"]},
            "result": {"id": f"minecraft:{k['base']}", "count": 1, "components": katana_components(k)},
        }, ensure_ascii=False, indent=2))
    with zipfile.ZipFile(os.path.join(OUT, "동양도_데이터팩.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(dp):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, dp))

    # give 명령어 목록 (README 에 붙여 넣기용)
    with open(os.path.join(OUT, "give_commands.txt"), "w", encoding="utf-8") as f:
        for k in KATANAS:
            f.write(give_command(k) + "\n")
        f.write(f"/give @s minecraft:{FANG['base']}[{fang_components()}]\n")
    with zipfile.ZipFile(os.path.join(OUT, "동양도_리소스팩.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(rp):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, rp))
    print("saved:", ", ".join(k["id"] for k in KATANAS), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
