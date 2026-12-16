"""기본 동양 도 여섯 자루 생성: python3 custom-items/tools/katana_set.py

벚꽃 검(cherry_sword.py)과 똑같은 카타나 모양에 재료별 색과 쓰바(코등이) 무늬만 바꾼다.
바닐라 검 등급에 맞춰 목도 / 석도 / 철도 / 금도 / 다이아몬드도 / 네더라이트도.

결과 (custom-items/katanas/):
  resourcepack/                리소스팩 폴더 (assets/katana/...)
  동양도_리소스팩.zip          위 폴더를 압축한 것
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


# ---------------------------------------------------------------- 여섯 자루
# 키는 cherry_sword.PAL 과 같다:
#   칼날 mune(등) ji(몸) ji_hi hamon(물결 무늬) edge(날) / 금속 장식 gold gold_d
#   쓰바·카시라 바탕 lacquer lacq_hi / 쓰바 무늬·메누키 petal petal_hi heart / 손잡이 ito(끈) ito_d same(가죽)
KATANAS = [
    {
        "id": "wooden_katana", "name": "목도", "base": "wooden_sword", "motif": "plain",
        "desc": "연습용 나무 칼. 날 대신 결이 살아 있는 밝은 나무, 손잡이에는 삼끈",
        "pal": {"mune": (120, 84, 50), "ji": (176, 132, 82), "ji_hi": (198, 156, 102), "hamon": (160, 116, 70),
                "edge": (214, 176, 122), "gold": (92, 64, 40), "gold_d": (70, 48, 30),
                "lacquer": (84, 58, 36), "lacq_hi": (112, 80, 50), "petal": (150, 110, 70), "petal_hi": (176, 136, 90),
                "heart": (50, 34, 22), "ito": (196, 170, 120), "ito_d": (160, 134, 90), "same": (226, 210, 170)},
    },
    {
        "id": "stone_katana", "name": "석도", "base": "stone_sword", "motif": "crack",
        "desc": "돌을 갈아 만든 투박한 칼. 회색 날에 밝은 회색 물결, 금 간 돌 쓰바",
        "pal": {"mune": (96, 96, 100), "ji": (140, 140, 144), "ji_hi": (160, 160, 164), "hamon": (186, 186, 190),
                "edge": (210, 210, 214), "gold": (120, 120, 124), "gold_d": (84, 84, 88),
                "lacquer": (104, 104, 108), "lacq_hi": (128, 128, 132), "petal": (62, 62, 66), "petal_hi": (150, 150, 154),
                "heart": (44, 44, 48), "ito": (90, 84, 76), "ito_d": (66, 60, 54), "same": (196, 190, 178)},
    },
    {
        "id": "iron_katana", "name": "철도", "base": "iron_sword", "motif": "mokko",
        "desc": "기본 강철 카타나. 흰 물결 무늬 날, 은빛 장식, 네 잎 구멍을 뚫은 검은 쇠 쓰바, 남색 끈",
        "pal": {"mune": (138, 142, 150), "ji": (200, 204, 212), "ji_hi": (224, 228, 234), "hamon": (238, 240, 244),
                "edge": (250, 250, 252), "gold": (196, 200, 206), "gold_d": (140, 144, 152),
                "lacquer": (46, 46, 52), "lacq_hi": (74, 74, 82), "petal": (150, 154, 162), "petal_hi": (196, 200, 206),
                "heart": (24, 24, 28), "ito": (52, 70, 128), "ito_d": (36, 50, 96), "same": (240, 238, 230)},
    },
    {
        "id": "golden_katana", "name": "금도", "base": "golden_sword", "motif": "sun",
        "desc": "번쩍이는 금 칼날에 옅은 금빛 물결, 붉은 옻칠 쓰바에 금 해 무늬, 붉은 끈",
        "pal": {"mune": (196, 146, 40), "ji": (240, 200, 76), "ji_hi": (252, 228, 120), "hamon": (255, 240, 170),
                "edge": (255, 250, 214), "gold": (240, 196, 80), "gold_d": (188, 136, 44),
                "lacquer": (150, 34, 34), "lacq_hi": (186, 60, 54), "petal": (240, 196, 80), "petal_hi": (255, 232, 140),
                "heart": (90, 20, 20), "ito": (192, 40, 44), "ito_d": (142, 26, 32), "same": (250, 240, 214)},
    },
    {
        "id": "diamond_katana", "name": "다이아몬드도", "base": "diamond_sword", "motif": "diamond",
        "desc": "푸른빛이 도는 맑은 날에 하늘색 물결, 남색 쓰바에 다이아몬드 문장, 청록 끈",
        "pal": {"mune": (60, 150, 160), "ji": (120, 220, 224), "ji_hi": (170, 238, 240), "hamon": (210, 250, 252),
                "edge": (240, 255, 255), "gold": (200, 206, 214), "gold_d": (140, 148, 160),
                "lacquer": (28, 40, 78), "lacq_hi": (48, 64, 110), "petal": (90, 210, 220), "petal_hi": (180, 244, 248),
                "heart": (14, 20, 44), "ito": (32, 128, 136), "ito_d": (22, 92, 100), "same": (236, 244, 244)},
    },
    {
        "id": "netherite_katana", "name": "네더라이트도", "base": "netherite_sword", "motif": "flame",
        "desc": "검게 그을린 네더라이트 날에 잿빛 물결, 검은 쓰바에 불꽃 무늬, 검붉은 끈",
        "pal": {"mune": (40, 36, 40), "ji": (76, 70, 74), "ji_hi": (98, 90, 94), "hamon": (128, 116, 118),
                "edge": (160, 150, 150), "gold": (176, 128, 64), "gold_d": (120, 84, 40),
                "lacquer": (30, 26, 30), "lacq_hi": (52, 46, 50), "petal": (220, 92, 40), "petal_hi": (255, 170, 70),
                "heart": (12, 10, 12), "ito": (100, 26, 30), "ito_d": (62, 16, 20), "same": (58, 52, 56)},
    },
]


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
        "description": "기본 동양 도 여섯 자루 (katana:*)",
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
    with zipfile.ZipFile(os.path.join(OUT, "동양도_리소스팩.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(rp):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, rp))
    print("saved:", ", ".join(k["id"] for k in KATANAS), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
