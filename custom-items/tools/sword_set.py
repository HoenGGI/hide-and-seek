"""검 세트 생성: python3 custom-items/tools/sword_set.py

등급마다 종류가 다른 검 네 자루. 벚꽃 검(cherry_sword.py)과 같은 복셀 스타일과 텍스처 배치를 쓴다.
  일반 나무 몽둥이검 / 고급 철 롱소드 / 희귀 다이아 레이피어 / 영웅 폭군 대검 (전설은 벚꽃 검)
폭군 대검 재료인 티렉스 이빨(티라노사우루스가 떨굼) 아이템 모델과 네 자루의 조합법 데이터팩도 만든다.

결과 (custom-items/swords/):
  resourcepack/                리소스팩 폴더 (assets/swords/...)
  검세트_리소스팩.zip          위 폴더를 압축한 것
  datapack/                    조합법 데이터팩 (data/swords/recipe/...)
  검세트_데이터팩.zip          위 폴더를 압축한 것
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


def spiral(a, b):
    """비스듬히 감은 가죽 끈."""
    return lambda x, y, w, h: a if (x + y) % 3 else b


# ---------------------------------------------------------------- 1. 나무 몽둥이검
def club_face(x, y, w, h):
    """나무 결 + 가장자리는 어둡게."""
    if x == 0 or x == w - 1:
        return "wood_d"
    if (x * 5 + y * 2) % 9 == 0:
        return "wood_hi"
    return "grain" if (x + y * 3) % 11 == 0 else "wood"


def shape_club():
    """위로 갈수록 굵어지는 투박한 나무 날, 둥근 머리, 양옆과 앞뒤에 박힌 쇠못, 가죽 끈 손잡이."""
    z0, z1 = 7.25, 8.75
    wood = {"*": club_face, "up": solid("wood_hi"), "down": solid("wood_d")}
    parts = [
        ("pommel", (7.25, -2, 7.25), (9.25, -1, 8.75), {"*": rim("wood", "wood_d")}),
        ("grip", (7.5, -1, 7.5), (9.0, 4, 8.5), {"*": spiral("leather", "leather_d")}),
        ("collar", (7.0, 4, 7.0), (9.5, 4.75, 9.0), {"*": rows("leather_d", "leather")}),
        ("body0", (7.0, 4.75, z0), (9.5, 9, z1), wood),
        ("body1", (6.75, 9, z0 - 0.15), (9.75, 13, z1 + 0.15), wood),
        ("body2", (6.5, 13, z0 - 0.25), (10.0, 18, z1 + 0.25), wood),
        ("head1", (6.75, 18, z0 - 0.15), (9.75, 19, z1 + 0.15), wood),
        ("head2", (7.25, 19, z0), (9.25, 19.75, z1), wood),
    ]
    for i, (y, x0, x1, zz) in enumerate(((10.5, 6.75, 9.75, 0.15), (14.5, 6.5, 10.0, 0.25), (16.5, 6.5, 10.0, 0.25))):
        nail = {"*": solid("metal"), "up": solid("metal_hi")}
        parts += [(f"nail{i}l", (x0 - 0.5, y, 7.75), (x0, y + 0.5, 8.25), nail),
                  (f"nail{i}r", (x1, y, 7.75), (x1 + 0.5, y + 0.5, 8.25), nail)]
        zf, zb = z0 - zz, z1 + zz
        parts += [(f"stud{i}f", (8.0, y + 1, zf - 0.4), (8.5, y + 1.5, zf), nail),
                  (f"stud{i}b", (8.0, y + 1, zb), (8.5, y + 1.5, zb + 0.4), nail)]
    return parts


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


# ---------------------------------------------------------------- 4. 폭군 대검
def jaw_face(x, y, w, h):
    """턱뼈 칼날: 뼈 바탕에 이빨 구멍 줄과 날 쪽으로 번진 핏자국."""
    if x == 0:
        return "bone_d"
    if x == w - 1:
        return "blood" if y % 3 else "bone_hi"
    if x == w - 2 and y % 4 in (0, 1):
        return "blood_l"
    if x == 2 and y % 5 == 2:
        return "socket"
    return "bone_hi" if (x * 3 + y) % 9 == 0 else "bone"


def shape_greatsword():
    """티렉스 턱뼈로 만든 거대한 양손검. 날 쪽에 이빨이 줄지어 박혀 있고, 가드는 등뼈 마디와 가시."""
    z0, z1 = 7.4, 8.6
    jaw = {"*": jaw_face, "east": solid("blood_l"), "west": solid("bone_d"), "up": solid("bone_hi"), "down": solid("bone_d")}
    bone = {"*": rim("bone", "bone_d"), "up": solid("bone_hi")}
    tooth = {"*": solid("tooth"), "up": solid("tooth_hi"), "east": solid("tooth_hi")}
    parts = [
        ("knob_l", (6.75, -2.75, 7.4), (7.9, -1.5, 8.6), bone),
        ("knob_r", (8.6, -2.75, 7.4), (9.75, -1.5, 8.6), bone),
        ("knob_c", (7.5, -2.0, 7.5), (9.0, -1.25, 8.5), bone),
        ("grip", (7.5, -1.25, 7.5), (9.0, 3.5, 8.5), {"*": spiral("hide", "hide_d")}),
        ("vert", (5.5, 3.5, 7.0), (11.0, 5.0, 9.0), {"*": rows("bone", "bone", "bone_d"), "up": rim("bone_hi", "bone_d"),
                                                    "down": solid("bone_d")}),
        ("spike_l", (4.75, 4.0, 7.5), (5.5, 5.25, 8.5), bone),
        ("spike_l2", (4.4, 5.0, 7.7), (5.0, 6.25, 8.3), {"*": solid("bone_hi")}),
        ("spike_r", (11.0, 4.0, 7.5), (11.75, 5.25, 8.5), bone),
        ("spike_r2", (11.5, 5.0, 7.7), (12.1, 6.25, 8.3), {"*": solid("bone_hi")}),
        ("jaw0", (6.5, 5, z0), (10.0, 9, z1), jaw),
        ("jaw1", (6.25, 9, z0), (10.25, 14, z1), jaw),
        ("jaw2", (6.25, 14, z0), (10.25, 19, z1), jaw),
        ("jaw3", (6.5, 19, z0), (10.0, 22, z1), jaw),
        ("tip1", (6.75, 22, z0 + 0.1), (9.25, 23.5, z1 - 0.1), jaw),
        ("tip2", (7.0, 23.5, z0 + 0.2), (8.5, 24.5, z1 - 0.2), {"*": solid("bone_hi")}),
    ]
    # 날 쪽(+X) 이빨: 뿌리는 넓고 끝은 칼끝 쪽으로 기울어진 송곳니
    for i, (y, x1) in enumerate(((6.5, 10.0), (9.75, 10.25), (12.5, 10.25), (15.25, 10.25), (18, 10.25), (20.25, 10.0))):
        parts += [(f"tooth{i}a", (x1, y, 7.65), (x1 + 0.6, y + 1.25, 8.35), tooth),
                  (f"tooth{i}b", (x1 + 0.6, y + 0.5, 7.75), (x1 + 1.1, y + 1.25, 8.25), tooth)]
    return parts


SHAPES = {"club": shape_club, "longsword": shape_longsword, "rapier": shape_rapier, "greatsword": shape_greatsword}


# ---------------------------------------------------------------- 등급별 네 자루
# 등급 이름 색 (전설은 벚꽃 검: gold)
TIERS = {"일반": "white", "고급": "green", "희귀": "aqua", "영웅": "light_purple"}

# 조합법: 대각선으로 재료 두 개 + 손잡이 (바닐라 검은 세로 모양이라 겹치지 않는다)
#   . . M
#   . M .
#   H . .
SWORDS = [
    {
        "id": "wooden_club", "name": "나무 몽둥이검", "tier": "일반", "base": "wooden_sword", "shape": "club",
        "material": "#minecraft:planks", "handle": "minecraft:stick",
        "desc": "위로 갈수록 굵어지는 투박한 나무 날에 쇠못이 박혀 있고, 손잡이는 가죽 끈",
        "pal": {"wood": (164, 118, 70), "wood_hi": (192, 146, 92), "wood_d": (112, 78, 44), "grain": (138, 96, 56),
                "leather": (96, 62, 40), "leather_d": (66, 42, 28), "metal": (128, 128, 134), "metal_hi": (176, 176, 182)},
    },
    {
        "id": "iron_longsword", "name": "철 롱소드", "tier": "고급", "base": "iron_sword", "shape": "longsword",
        "material": "minecraft:iron_ingot", "handle": "minecraft:stick",
        "desc": "곧은 양날에 가운데 홈, 길게 뻗은 십자 가드, 가죽 손잡이, 붉은 보석을 박은 팔각 폼멜",
        "pal": {"steel": (196, 200, 208), "steel_hi": (226, 230, 236), "edge": (246, 248, 250), "fuller": (140, 146, 156),
                "metal": (150, 154, 162), "metal_hi": (190, 194, 200), "metal_d": (96, 100, 108),
                "leather": (110, 70, 44), "leather_d": (78, 48, 30), "gem": (170, 40, 44)},
    },
    {
        "id": "diamond_rapier", "name": "다이아 레이피어", "tier": "희귀", "base": "diamond_sword", "shape": "rapier",
        "material": "minecraft:diamond", "handle": "minecraft:stick",
        "desc": "가늘고 긴 다이아몬드 날, S자 금 가드와 손등을 감싸는 고리, 청록 철사 손잡이, 보석 폼멜",
        "pal": {"dia": (110, 220, 226), "dia_hi": (200, 250, 252), "dia_d": (54, 150, 160),
                "gold": (236, 196, 84), "gold_hi": (255, 232, 140), "gold_d": (184, 136, 48),
                "wire": (40, 140, 148), "wire_d": (24, 96, 104)},
    },
    {
        "id": "tyrant_greatsword", "name": "폭군 대검", "tier": "영웅", "base": "netherite_sword", "shape": "greatsword",
        "material": "minecraft:debug_stick", "handle": "minecraft:bone",     # debug_stick = 티렉스 이빨 (아래 FANG)
        "desc": "티렉스 턱뼈로 만든 거대한 양손검. 날 쪽에 송곳니가 줄지어 박혀 있고, 등뼈 마디 가드에 가시, 초록 가죽 손잡이",
        "pal": {"bone": (222, 208, 174), "bone_hi": (240, 232, 206), "bone_d": (168, 150, 112),
                "blood": (150, 46, 38), "blood_l": (190, 110, 88), "socket": (120, 96, 68),
                "tooth": (246, 242, 226), "tooth_hi": (255, 254, 246),
                "hide": (56, 78, 44), "hide_d": (34, 50, 28)},
    },
]

# 폭군 대검 재료. 서바이벌에서 구할 수 없는 debug_stick 을 바탕으로 써야 조합법이
# 평범한 아이템과 헷갈리지 않는다 (debug_stick 은 서바이벌에서 써도 아무 일이 없다).
FANG = {"id": "trex_fang", "name": "티렉스 이빨", "base": "debug_stick"}


def fang_components():
    """티렉스 이빨 아이템 컴포넌트 (명령어용 SNBT 문자열)."""
    return ("minecraft:item_model=\"swords:trex_fang\","
            "minecraft:custom_name={text:\"티렉스 이빨\",color:\"light_purple\",italic:false},"
            "minecraft:lore=[{text:\"티라노사우루스에게서 얻은 거대한 이빨\",color:\"gray\",italic:false},"
            "{text:\"폭군 대검의 재료\",color:\"gray\",italic:false}],"
            "minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64")


def sword_components(k):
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
    comps = ",".join(f"{kk}={snbt(vv)}" for kk, vv in sword_components(k).items())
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

    # 조합법 데이터팩
    dp = os.path.join(OUT, "datapack")
    if os.path.isdir(dp):
        shutil.rmtree(dp)
    write(os.path.join(dp, "pack.mcmeta"), json.dumps({"pack": {
        "description": "검 세트 조합법 (나무 몽둥이검, 철 롱소드, 다이아 레이피어, 폭군 대검)",
        "pack_format": 71, "supported_formats": {"min_inclusive": 71, "max_inclusive": 999},
        "min_format": 71, "max_format": 999}}, ensure_ascii=False, indent=2))
    for k in SWORDS:
        write(os.path.join(dp, f"data/{NS}/recipe/{k['id']}.json"), json.dumps({
            "type": "minecraft:crafting_shaped", "category": "equipment",
            "pattern": ["  M", " M ", "H  "],
            "key": {"M": k["material"], "H": k["handle"]},
            "result": {"id": f"minecraft:{k['base']}", "count": 1, "components": sword_components(k)},
        }, ensure_ascii=False, indent=2))
    with zipfile.ZipFile(os.path.join(OUT, "검세트_데이터팩.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(dp):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, dp))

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
