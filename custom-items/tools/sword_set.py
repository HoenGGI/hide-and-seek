"""검 세트 생성: python3 custom-items/tools/sword_set.py

등급마다 종류가 다른 검 네 자루. 벚꽃 검(cherry_sword.py) 고급판과 같은 방식(텍스처 밀도 6, 3차원 위치로 칠하기)으로 만든다.\n모양은 sword_models.py 에 있다.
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


# ---------------------------------------------------------------- 모양 (고급판은 sword_models.py)
import sword_models as sm  # noqa: E402

SHAPES = sm.SHAPES


# ---------------------------------------------------------------- 등급별 네 자루
# 등급 이름 색 (전설은 벚꽃 검: gold)
TIERS = {"일반": "white", "고급": "green", "희귀": "aqua", "영웅": "light_purple"}

# count: give 명령어로 주는 개수 (쌍검은 양손에 하나씩 들도록 두 자루)
SWORDS = [
    {
        "id": "wooden_katana", "name": "목도", "tier": "일반", "base": "wooden_sword", "shape": "bokken", "damage": 6,
        "desc": "두툼한 한 덩어리 나무 칼. 살짝 휜 날, 둥근 끝, 작은 쓰바, 손잡이에 삼끈 두 줄",
        "pal": {"mune": (120, 84, 50), "ji": (176, 132, 82), "ji_hi": (198, 156, 102), "hamon": (160, 116, 70),
                "edge": (214, 176, 122), "lacquer": (84, 58, 36), "lacq_hi": (112, 80, 50), "heart": (50, 34, 22),
                "ito": (196, 170, 120), "ito_d": (160, 134, 90)},
    },
    {
        "id": "iron_longsword", "name": "철 롱소드", "tier": "고급", "base": "iron_sword", "shape": "longsword", "damage": 8,
        "skills": ["때리기: 20% 확률로 내려베기 (피해 +5, 상대를 1초 묶음)"],
        "desc": "곧은 양날에 가운데 홈, 길게 뻗은 십자 가드, 가죽 손잡이, 붉은 보석을 박은 팔각 폼멜",
        "pal": {"steel": (196, 200, 208), "steel_hi": (226, 230, 236), "edge": (246, 248, 250), "fuller": (140, 146, 156),
                "metal": (150, 154, 162), "metal_hi": (190, 194, 200), "metal_d": (96, 100, 108),
                "leather": (110, 70, 44), "leather_d": (78, 48, 30), "gem": (170, 40, 44)},
    },
    {
        "id": "diamond_rapier", "name": "다이아 레이피어", "tier": "희귀", "base": "diamond_sword", "shape": "rapier", "damage": 9,
        "skills": ["때리기: 연속 찌르기 (2초 안에 이어 찌르면 최대 3단계, 단계마다 피해 +2, 공격 속도 증가)",
                   "우클릭: 수정 찌르기 (앞으로 돌진하며 찌르기, 피해 12, 쿨타임 7초)"],
        "desc": "가늘고 긴 다이아몬드 날, S자 금 가드와 손등을 감싸는 고리, 청록 철사 손잡이, 보석 폼멜",
        "pal": {"dia": (110, 220, 226), "dia_hi": (200, 250, 252), "dia_d": (54, 150, 160),
                "gold": (236, 196, 84), "gold_hi": (255, 232, 140), "gold_d": (184, 136, 48),
                "wire": (40, 140, 148), "wire_d": (24, 96, 104)},
    },
    {
        "id": "tyrant_twinblade", "name": "폭군 쌍검", "tier": "영웅", "base": "netherite_sword", "shape": "twin", "damage": 11,
        "count": 2,
        "skills": ["때리기: 출혈 (최대 5중첩, 3초 동안 1초마다 중첩당 피해 1)",
                   "우클릭: X자 베기 (앞쪽 피해 12, 출혈 2중첩, 쿨타임 8초)",
                   "웅크리고 우클릭: 폭군의 포효 (주변 7칸 구속 II, 나약함 4초, 쿨타임 15초)",
                   "  이어서 회전베기 (주변 5칸 피해 12, 출혈 2중첩, 밀어냄)",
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
        # 공격력 (바닐라 검보다 높게). 공격 속도는 바닐라 검과 같은 1.6
        "minecraft:attribute_modifiers": [
            {"type": "minecraft:attack_damage", "amount": float(k["damage"] - 1), "operation": "add_value",
             "slot": "mainhand", "id": "minecraft:base_attack_damage"},
            {"type": "minecraft:attack_speed", "amount": -2.4, "operation": "add_value",
             "slot": "mainhand", "id": "minecraft:base_attack_speed"}],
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
    cs.D = sm.HQ_D                                        # 고급판: 모델 한 칸에 텍스처 6칸 (벚꽃 검과 같다)
    for t in (256, 512, 1024):                            # 부품이 다 들어가는 가장 작은 텍스처
        cs.T = t
        try:
            img, elements = cs.build()
            break
        except SystemExit:
            continue
    names, level = sm.GLOW.get(k["shape"], ((), 0))
    for e in elements:
        if names and e["name"].startswith(names):
            e["light_emission"] = level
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
    base_parts, base_pal, base_t, base_d = cs.PARTS, dict(cs.PAL), cs.T, cs.D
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
    cs.PARTS, cs.PAL, cs.T, cs.D = base_parts, base_pal, base_t, base_d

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
