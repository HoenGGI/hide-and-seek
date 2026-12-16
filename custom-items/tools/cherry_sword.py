"""벚꽃 검(동양 도) 아이템 모델 생성: python3 custom-items/tools/cherry_sword.py

결과 (custom-items/cherry-blossom-sword/):
  resourcepack/                          리소스팩 폴더 (assets/sakura/...)
  벚꽃검_리소스팩.zip                    위 폴더를 압축한 것
  cherry_blossom_sword.json / .png       Blockbench 로 열어 볼 수 있는 모델과 텍스처

카타나 모양: 한쪽에만 날이 선 가늘고 살짝 휜 칼날(분홍 물결 하몬), 칼날 밑동의 금빛 하바키,
벚꽃 문양을 새긴 둥근 검은 쓰바(코등이), 흰 상어가죽 위에 분홍 끈을 마름모로 감은 긴 손잡이,
손잡이 양옆의 벚꽃 장식(메누키), 끝을 감싼 카시라.

바닐라 검 그림과 같은 자리(왼쪽 아래 손잡이 -> 오른쪽 위 칼끝)에 놓인 입체 모델이라
바닐라 `item/handheld` 의 손에 쥐는 자세를 그대로 쓴다.
모델은 세로로 세워 만든 뒤 모든 부품을 (8, 8, 8) 을 축으로 Z 방향 -45도 돌린다.
세운 상태에서 날은 +X 쪽, 등(무네)은 -X 쪽. 칼끝으로 갈수록 등 쪽으로 조금씩 휜다.
"""

import json
import math
import os
import shutil
import zipfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "cherry-blossom-sword")
NS, NAME = "sakura", "cherry_blossom_sword"

T = 64          # 텍스처 크기 (정사각형)
D = 2           # 모델 1칸(1/16 블록)당 텍스처 칸 수

PAL = {
    # 칼날
    "mune":     (150, 140, 160),   # 칼등: 어두운 강철
    "ji":       (214, 208, 224),   # 칼 몸: 연보랏빛 강철
    "ji_hi":    (232, 228, 240),
    "hamon":    (246, 160, 194),   # 물결 무늬(하몬): 벚꽃 분홍
    "edge":     (255, 240, 246),   # 날: 거의 흰 분홍
    # 금속 장식
    "gold":     (234, 190, 112),
    "gold_d":   (184, 132, 72),
    # 쓰바, 카시라: 검은 옻칠
    "lacquer":  (46, 30, 38),
    "lacq_hi":  (78, 54, 64),
    # 벚꽃
    "petal":    (247, 168, 198),
    "petal_hi": (255, 214, 230),
    "heart":    (196, 64, 108),
    # 손잡이
    "ito":      (232, 132, 168),   # 분홍 끈
    "ito_d":    (196, 96, 134),
    "same":     (246, 242, 232),   # 흰 상어가죽
}


# ---------------------------------------------------------------- 칠하기 규칙
# fn(x, y, w, h): 면 안의 텍스처 칸 좌표. 위가 y=0 (칼끝 쪽).
# 앞(south) 면은 x=0 이 -X(칼등), 뒤(north) 면은 x=0 이 +X(날).

def solid(c):
    return lambda *a: c


def blade_face(back_first, seg):
    """칼날 앞뒤 (가로 4칸): 칼등 / 칼 몸 / 분홍 물결 하몬 / 흰 날."""
    def fn(x, y, w, h):
        c = x if back_first else w - 1 - x                # c 0 = 칼등 쪽
        gy = y + seg * 7                                  # 마디끼리 물결이 이어지게
        if c == 0:
            return "mune"
        if c == w - 1:
            return "edge"
        if c == w - 2:                                    # 하몬: 분홍과 흰색이 물결치듯 번갈아
            return "hamon" if gy % 4 in (0, 1) else "edge"
        return "ji_hi" if gy % 6 == 0 else "ji"
    return fn


def blade_top(x, y, w, h):
    # 윗면·아랫면: x=0 이 -X(칼등)
    return ("mune", "ji", "hamon", "edge")[min(3, x * 4 // w)]


def tip_face(back_first):
    def fn(x, y, w, h):
        c = x if back_first else w - 1 - x
        return ("mune", "ji_hi", "edge")[min(2, c)]
    return fn


def tsuba_face(x, y, w, h):
    """쓰바 윗면·아랫면 (10x10): 검은 옻칠 원판에 금 테두리, 벚꽃 다섯 장 문양."""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    dx, dy = x - cx, y - cy
    r = (dx * dx + dy * dy) ** 0.5
    if r > 4.6:
        return "gold_d"
    if r > 4.0:
        return "gold"
    if r < 0.8:
        return "heart"
    # 다섯 장 꽃잎: 가운데에서 바깥으로 1.2~3.4 칸 거리, 72도 간격의 방향 가까이
    a = math.degrees(math.atan2(dy, dx)) % 72
    if 1.0 < r < 3.5 and (a < 24 or a > 48):
        return "petal_hi" if r > 2.6 else "petal"
    return "lacquer"


def tsuba_side(x, y, w, h):
    return "gold_d" if y == 0 else "lacquer"              # 가장자리: 검은 옻칠, 위에 얇은 금 테


def tsuka(x, y, w, h):
    """손잡이 (가로 3칸): 흰 상어가죽 위에 분홍 끈을 마름모(히시가타)로 감았다."""
    r = y % 4
    if r == 0:
        return "ito" if x % 2 == 0 else "ito_d"           # 끈이 엇갈리는 줄
    if r == 2:
        return "same"                                     # 마름모 가운데 (가장 넓은 줄)
    return "same" if x == 1 else ("ito_d" if r == 3 else "ito")


def kashira(x, y, w, h):
    return "gold" if y == h - 1 else "lacquer"


def menuki(x, y, w, h):
    return "heart" if (x + y) % 2 == 0 and y == h // 2 else "petal_hi"


# ---------------------------------------------------------------- 부품 (세로로 세운 상태)
# (이름, from, to, {면: 칠하기}). 손잡이 끝 y=-2, 칼끝 y=24. 앞뒤 두께는 z 로.
# DY: 모두를 이만큼 옮겨서 손잡이 가운데가 바닐라 검 손잡이 자리(가운데에서 대각선으로 약 7.5칸)에 오게 한다.
#     그래야 손에 쥐었을 때 손이 손잡이를 잡는다. 칼날은 바닐라 검보다 길게 뻗어 나간다.
# 인벤토리(gui)에서는 검이 칸 안에 들어오도록 크기와 위치를 main() 에서 계산해 줄인다.
DY = -0.75
GUI_HALF = 7.3          # 인벤토리 칸 가운데에서 검 끝까지 허용할 거리 (칸 절반 = 8)

# 칼날 마디: (시작 y, 끝 y, x 어긋남). 칼끝으로 갈수록 등(-X) 쪽으로 반 칸씩 휜다.
BLADE = [(6, 9, 0), (9, 12, 0), (12, 14.5, 0), (14.5, 17, -0.5), (17, 19.5, -0.5), (19.5, 21.5, -1), (21.5, 23, -1)]
BX = 7.25          # 칼날 왼쪽(등) x. 폭 2칸 -> 날은 9.25

PARTS = [
    # 카시라 (손잡이 끝 덮개)
    ("kashira",  (7.1, -2, 7.1),    (8.9, -1, 8.9),  {"*": kashira, "down": solid("lacquer"), "up": solid("lacquer")}),
    # 손잡이 (츠카)
    ("tsuka",    (7.25, -1, 7.25),  (8.75, 3.5, 8.75), {"*": tsuka, "up": solid("ito"), "down": solid("ito")}),
    # 메누키: 손잡이 양옆의 작은 벚꽃 장식
    ("menuki_f", (7.5, 1, 7),       (8.5, 2, 7.25),    {"*": menuki}),
    ("menuki_b", (7.5, 1, 8.75),    (8.5, 2, 9),       {"*": menuki}),
    # 후치 (손잡이 위쪽 금속 고리)
    ("fuchi",    (7.1, 3.5, 7.1),   (8.9, 4, 8.9),     {"*": solid("gold"), "up": solid("gold_d")}),
    # 쓰바: 둥근 원판 (두 판을 겹쳐 팔각형으로)
    ("tsuba1",   (6, 4, 5.5),       (10.5, 4.75, 10.5), {"*": tsuba_side, "up": tsuba_face, "down": tsuba_face}),
    ("tsuba2",   (5.5, 4, 6),       (11, 4.75, 10),    {"*": tsuba_side, "up": tsuba_face, "down": tsuba_face}),
    # 하바키 (칼날 밑동의 금빛 고리)
    ("habaki",   (7.1, 4.75, 7.45), (9.4, 5.75, 8.55),     {"*": solid("gold"), "up": solid("gold_d")}),
]
for i, (y0, y1, ox) in enumerate(BLADE):
    PARTS.append((f"blade{i}", (BX + ox, y0, 7.6), (BX + ox + 2, y1, 8.4),
                  {"*": blade_top, "south": blade_face(True, i), "north": blade_face(False, i),
                   "east": solid("edge"), "west": solid("mune")}))
# 키사키 (칼끝): 날 쪽이 비스듬히 깎여 등 쪽으로 모인다
TX = BX - 1
PARTS += [
    ("tip1", (TX, 23, 7.6),    (TX + 1.5, 23.5, 8.4),  {"*": solid("edge"), "south": tip_face(True), "north": tip_face(False),
                                                      "west": solid("mune")}),
    ("tip2", (TX, 23.5, 7.7),  (TX + 1, 24, 8.3),  {"*": solid("edge"), "south": tip_face(True), "north": tip_face(False),
                                                      "west": solid("mune")}),
]


# ---------------------------------------------------------------- 텍스처 배치
def face_dims(frm, to):
    dx, dy, dz = (to[i] - frm[i] for i in range(3))
    return {"north": (dx, dy), "south": (dx, dy), "east": (dz, dy), "west": (dz, dy),
            "up": (dx, dz), "down": (dx, dz)}


def build():
    img = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    px = img.load()
    cx = cy = row_h = 0
    elements = []
    for name, frm, to, paint in PARTS:
        faces = {}
        for face, (fw, fh) in face_dims(frm, to).items():
            w, h = max(1, round(fw * D)), max(1, round(fh * D))
            if cx + w > T:
                cx, cy, row_h = 0, cy + row_h, 0
            if cy + h > T:
                raise SystemExit("텍스처가 모자랍니다. T 를 키우세요")
            fn = paint.get(face, paint["*"])
            for y in range(h):
                for x in range(w):
                    px[cx + x, cy + y] = PAL[fn(x, y, w, h)] + (255,)
            s = 16 / T
            faces[face] = {"uv": [cx * s, cy * s, (cx + w) * s, (cy + h) * s], "texture": "#0"}
            cx += w
            row_h = max(row_h, h)
        elements.append({
            "name": name, "from": [frm[0], frm[1] + DY, frm[2]], "to": [to[0], to[1] + DY, to[2]],
            "rotation": {"angle": -45, "axis": "z", "origin": [8, 8, 8]},
            "faces": faces,
        })
    return img, elements


def gui_fit():
    """인벤토리 표시: 검 길이 방향의 가운데를 칸 가운데로 옮기고, 끝이 GUI_HALF 안에 들도록 줄인다.
    (gui 변환은 크기를 줄인 다음 옮긴다. 옮기는 값은 1/16 블록 단위)"""
    y0 = min(p[1][1] for p in PARTS) + DY
    y1 = max(p[2][1] for p in PARTS) + DY
    c = (y0 + y1) / 2 - 8                              # 검 가운데가 (8, 8) 에서 축 방향으로 벗어난 거리
    half = (y1 - y0) / 2 * math.sqrt(0.5)              # 45도로 누웠을 때 가로·세로 반 길이
    s = min(1.0, GUI_HALF / half)
    t = -round(c * math.sqrt(0.5) * s, 2)              # 축 방향 (1, 1)/sqrt2 로 c 만큼 -> 반대로 옮김
    return round(s, 3), [t, t, 0]


def main():
    img, elements = build()
    gui_scale, gui_move = gui_fit()
    model = {
        "parent": "minecraft:item/handheld",           # 바닐라 검과 같은 손 자세
        "textures": {"0": f"{NS}:item/{NAME}", "particle": f"{NS}:item/{NAME}"},
        "gui_light": "front",
        "display": {"gui": {"rotation": [0, 0, 0], "translation": gui_move,
                            "scale": [gui_scale] * 3}},
        "elements": elements,
    }
    rp = os.path.join(OUT, "resourcepack")
    if os.path.isdir(rp):
        shutil.rmtree(rp)
    files = {
        "pack.mcmeta": json.dumps({"pack": {
            "description": "벚꽃 검 (sakura:cherry_blossom_sword)",
            "pack_format": 46,
            "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
            "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2),
        f"assets/{NS}/items/{NAME}.json": json.dumps(
            {"model": {"type": "minecraft:model", "model": f"{NS}:item/{NAME}"}}, indent=2),
        f"assets/{NS}/models/item/{NAME}.json": json.dumps(model, ensure_ascii=False, indent=1),
    }
    for path, text in files.items():
        full = os.path.join(rp, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    tex = os.path.join(rp, f"assets/{NS}/textures/item/{NAME}.png")
    os.makedirs(os.path.dirname(tex), exist_ok=True)
    img.save(tex)

    # Blockbench 로 열어 보기용: 텍스처 경로를 같은 폴더의 png 로
    bb = dict(model, textures={"0": NAME, "particle": NAME})
    with open(os.path.join(OUT, f"{NAME}.json"), "w", encoding="utf-8") as f:
        json.dump(bb, f, ensure_ascii=False, indent=1)
    img.save(os.path.join(OUT, f"{NAME}.png"))

    z = os.path.join(OUT, "벚꽃검_리소스팩.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(rp):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, rp))
    print(f"saved {len(elements)} elements, texture {T}x{T} -> {os.path.relpath(OUT)}")


if __name__ == "__main__":
    main()
