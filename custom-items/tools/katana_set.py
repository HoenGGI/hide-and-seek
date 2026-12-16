"""동양도 세트 생성: python3 custom-items/tools/katana_set.py

벚꽃 검(cherry_sword.py)과 똑같은 카타나 모양에 재료별 색과 쓰바(코등이) 무늬만 바꾼다.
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


# ---------------------------------------------------------------- 쓰바 무늬
# cherry_sword 의 tsuba_face 와 같은 10x10 원판. 바깥 금속 테 (gold_d, gold) 안쪽 바탕은 lacquer.
def tsuba(motif):
    def fn(x, y, w, h):
        cx, cy = (w - 1) / 2, (h - 1) / 2
        dx, dy = x - cx, y - cy
        r = math.hypot(dx, dy)
        if r > 4.6:
            return "gold_d"
        if r > 4.0:
            return "gold"
        a = math.degrees(math.atan2(dy, dx))
        if motif == "plain":                                  # 민무늬: 가운데 구멍 둘레만 밝게
            return "lacq_hi" if 0.8 < r < 1.6 else ("heart" if r <= 0.8 else "lacquer")
        if motif == "mokko":                                  # 네 잎(모코) 모양 구멍 네 개
            if r < 0.8:
                return "heart"
            if 2.0 < r < 3.3 and min(abs((a % 90) - 45), 90 - abs((a % 90) - 45)) > 30:
                return "petal"
            return "lacquer"
        if motif == "sun":                                    # 가운데 해 + 햇살
            if r < 1.4:
                return "petal_hi" if r < 0.8 else "petal"
            if 1.8 < r < 3.6 and (a % 45) < 12:
                return "petal"
            return "lacquer"
        if motif == "diamond":                                # 마름모 문장
            m = abs(dx) + abs(dy)
            if m < 1.0:
                return "heart"
            if 2.2 < m < 3.2:
                return "petal_hi" if dy < 0 else "petal"
            return "lacquer"
        if motif == "flame":                                  # 바깥에서 안으로 너울대는 불꽃
            if r < 0.8:
                return "heart"
            wave = 2.6 + 0.8 * math.sin(math.radians(a) * 5)
            if r > wave:
                return "petal" if r < wave + 0.7 else "petal_hi"
            return "lacquer"
        if motif == "fang":                                   # 테두리에서 안쪽으로 난 이빨 여덟 개
            if r < 0.8:
                return "heart"
            if r < 1.6:
                return "lacq_hi"
            half = 26 * (r - 1.9) / 2.1                       # 바깥이 넓고 안쪽이 뾰족한 삼각형
            off = abs(((a + 22.5) % 45) - 22.5)
            if r > 1.9 and off < half:
                return "petal_hi" if off < half * 0.45 else "petal"
            return "lacquer"
        if motif == "crack":                                  # 돌 쓰바: 금 간 무늬
            if r < 0.8:
                return "heart"
            if (abs(dx - dy * 0.5) < 0.45 and dy < 0) or (abs(dy + dx * 0.3) < 0.45 and dx > 0.5):
                return "petal"
            return "lacq_hi" if (x * 7 + y * 3) % 5 == 0 else "lacquer"
        raise ValueError(motif)
    return fn


def tsuba_side(x, y, w, h):
    return "gold_d" if y == 0 else "lacquer"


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
        "id": "wooden_katana", "name": "목도", "tier": "일반", "base": "wooden_sword", "motif": "plain",
        "material": "#minecraft:planks", "handle": "minecraft:stick",
        "desc": "연습용 나무 칼. 날 대신 결이 살아 있는 밝은 나무, 손잡이에는 삼끈",
        "pal": {"mune": (120, 84, 50), "ji": (176, 132, 82), "ji_hi": (198, 156, 102), "hamon": (160, 116, 70),
                "edge": (214, 176, 122), "gold": (92, 64, 40), "gold_d": (70, 48, 30),
                "lacquer": (84, 58, 36), "lacq_hi": (112, 80, 50), "petal": (150, 110, 70), "petal_hi": (176, 136, 90),
                "heart": (50, 34, 22), "ito": (196, 170, 120), "ito_d": (160, 134, 90), "same": (226, 210, 170)},
    },
    {
        "id": "iron_katana", "name": "철도", "tier": "고급", "base": "iron_sword", "motif": "mokko",
        "material": "minecraft:iron_ingot", "handle": "minecraft:stick",
        "desc": "기본 강철 카타나. 흰 물결 무늬 날, 은빛 장식, 네 잎 구멍을 뚫은 검은 쇠 쓰바, 남색 끈",
        "pal": {"mune": (138, 142, 150), "ji": (200, 204, 212), "ji_hi": (224, 228, 234), "hamon": (238, 240, 244),
                "edge": (250, 250, 252), "gold": (196, 200, 206), "gold_d": (140, 144, 152),
                "lacquer": (46, 46, 52), "lacq_hi": (74, 74, 82), "petal": (150, 154, 162), "petal_hi": (196, 200, 206),
                "heart": (24, 24, 28), "ito": (52, 70, 128), "ito_d": (36, 50, 96), "same": (240, 238, 230)},
    },
    {
        "id": "diamond_katana", "name": "다이아도", "tier": "희귀", "base": "diamond_sword", "motif": "diamond",
        "material": "minecraft:diamond", "handle": "minecraft:stick",
        "desc": "푸른빛이 도는 맑은 날에 하늘색 물결, 남색 쓰바에 다이아몬드 문장, 청록 끈",
        "pal": {"mune": (60, 150, 160), "ji": (120, 220, 224), "ji_hi": (170, 238, 240), "hamon": (210, 250, 252),
                "edge": (240, 255, 255), "gold": (200, 206, 214), "gold_d": (140, 148, 160),
                "lacquer": (28, 40, 78), "lacq_hi": (48, 64, 110), "petal": (90, 210, 220), "petal_hi": (180, 244, 248),
                "heart": (14, 20, 44), "ito": (32, 128, 136), "ito_d": (22, 92, 100), "same": (236, 244, 244)},
    },
    {
        "id": "tyrant_katana", "name": "폭군도", "tier": "영웅", "base": "netherite_sword", "motif": "fang",
        "material": "minecraft:debug_stick", "handle": "minecraft:bone",     # debug_stick = 티렉스 이빨 (아래 FANG)
        "desc": "티렉스 이빨을 갈아 만든 상아빛 날에 핏빛 물결, 짙은 초록 쓰바에 이빨 여덟 개, 비늘 무늬 끈",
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
    """cherry_sword 의 모양에 이 칼의 색과 쓰바 무늬를 넣어 텍스처와 모델을 만든다."""
    cs.PAL = dict(k["pal"])
    face = tsuba(k["motif"])
    parts = []
    for name, frm, to, paint in cs.BASE_PARTS:
        if name.startswith("tsuba"):
            paint = {"*": tsuba_side, "up": face, "down": face}
        parts.append((name, frm, to, paint))
    cs.PARTS = parts
    img, elements = cs.build()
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
    cs.BASE_PARTS = list(cs.PARTS)          # 벚꽃 검 원래 부품 목록 (매번 여기서 새로 만든다)
    base_pal = dict(cs.PAL)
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
    cs.PARTS, cs.PAL = cs.BASE_PARTS, base_pal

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
