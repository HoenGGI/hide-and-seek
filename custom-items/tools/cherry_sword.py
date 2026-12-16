"""벚꽃 검 아이템 모델 생성: python3 custom-items/tools/cherry_sword.py

결과 (custom-items/cherry-blossom-sword/):
  resourcepack/                          리소스팩 폴더 (assets/sakura/...)
  벚꽃검_리소스팩.zip                    위 폴더를 압축한 것
  cherry_blossom_sword.json / .png       Blockbench 로 열어 볼 수 있는 모델과 텍스처

바닐라 검 그림과 같은 자리(왼쪽 아래 손잡이 -> 오른쪽 위 칼끝)에 놓인 입체 모델이라
바닐라 `item/handheld` 의 손에 쥐는 자세를 그대로 쓴다.
모델은 세로로 세워 만든 뒤 모든 부품을 (8, 8, 8) 을 축으로 Z 방향 -45도 돌린다.
"""

import json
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
    "edge":     (255, 240, 246),   # 칼날 가장자리: 거의 흰 분홍
    "core_d":   (232, 136, 172),   # 칼날 가운데 홈(짙은 분홍)
    "core":     (246, 172, 200),   # 칼날 가운데
    "core_hi":  (255, 206, 224),   # 칼끝 쪽 밝은 분홍
    "petal":    (247, 168, 198),   # 꽃잎
    "petal_hi": (255, 214, 230),   # 꽃잎 끝
    "petal_d":  (222, 112, 152),   # 꽃잎 끝의 갈라진 홈, 꽃잎 그늘
    "heart":    (196, 64, 108),    # 꽃 가운데
    "stamen":   (255, 226, 150),   # 꽃술
    "wood":     (92, 48, 44),      # 벚나무 손잡이
    "wood_d":   (64, 32, 32),
    "cord":     (232, 140, 172),   # 손잡이에 감은 분홍 끈
}


# ---------------------------------------------------------------- 칠하기 규칙
# fn(x, y, w, h): 면 안의 텍스처 칸 좌표. 앞(south)·뒤(north) 면은 위가 y=0, 칼끝 쪽이 위.

def solid(c):
    return lambda *a: c


def blade_face(tip_light=False):
    """칼날 앞뒤: 양쪽 끝은 흰 날, 가운데는 분홍. 칼끝으로 갈수록 밝아진다."""
    def fn(x, y, w, h):
        if x in (0, w - 1):
            return "edge"
        if tip_light:
            return "core_hi"
        t = y / max(1, h - 1)                        # 0 = 칼끝 쪽, 1 = 손잡이 쪽
        if x == 1 and t > 0.25:
            return "core_d"                          # 피 홈
        # 칼날 위에 흩날리는 꽃잎 무늬
        if (x, y) in ((2, 5), (1, 9), (2, 10), (2, 15)):
            return "petal_hi"
        return "core_hi" if t < 0.3 else "core"
    return fn


def petal(direction):
    """꽃잎 앞뒤. direction 은 꽃 가운데에서 바깥을 향하는 쪽 (left/right/down/up).
    바깥 끝은 밝고 가운데에 갈라진 홈, 안쪽은 짙다."""
    def fn(x, y, w, h):
        # o: 가운데 쪽에서 0, 바깥 끝에서 span-1. side: 꽃잎 폭 방향 위치
        o, span, side, side_n = {
            "left":  (w - 1 - x, w, y, h),
            "right": (x, w, y, h),
            "down":  (y, h, x, w),
            "up":    (h - 1 - y, h, x, w),
        }[direction]
        if o == span - 1 and side_n > 2 and side in ((side_n - 1) // 2, side_n // 2):
            return "petal_d"                         # 꽃잎 끝 갈라진 홈
        if o >= span - 2:
            return "petal_hi"
        if o == 0:
            return "petal_d"
        return "petal"
    return fn


def flower_center(x, y, w, h):
    cx, cy = (w - 1) / 2, (h - 1) / 2
    r = max(abs(x - cx), abs(y - cy))
    if r < 1:
        return "heart"                               # 가운데 2x2
    if r < 2 and (abs(x - cx) < 1 or abs(y - cy) < 1):
        return "stamen"                              # 꽃술: 위아래 양옆으로 네 점씩
    return "petal" if r < 2 else "petal_d"


def grip(x, y, w, h):
    """손잡이: 짙은 벚나무에 분홍 끈을 X 자로 감았다."""
    if (x + y) % 4 in (0, 1):
        return "cord"                                # 비스듬히 감은 끈
    return "wood" if (x + y) % 4 == 2 else "wood_d"


def pommel_core(x, y, w, h):
    cx, cy = (w - 1) / 2, (h - 1) / 2
    if max(abs(x - cx), abs(y - cy)) < 1:
        return "heart"
    return "petal"


# ---------------------------------------------------------------- 부품 (세로로 세운 상태)
# (이름, from, to, {면: 칠하기}). 손잡이 끝 y=-3.5, 칼끝 y=18.5 -> 아래에서 0.5 올려서
# 검 한가운데가 (8, 8) 에 오게 한다 (인벤토리 칸 밖으로 안 삐져나가게). 앞뒤 두께는 z 로.
DY = 0.5
P = "petal"
PARTS = [
    # 칼끝 꽃 장식 (손잡이 끝)
    ("pommel",      (7, -3, 7),       (9, -1, 9),       {"*": pommel_core}),
    ("pommel_l",    (6, -2.5, 7.5),   (7, -1.5, 8.5),   {"*": solid("petal_hi")}),
    ("pommel_r",    (9, -2.5, 7.5),   (10, -1.5, 8.5),  {"*": solid("petal_hi")}),
    ("pommel_b",    (7.5, -3.5, 7.5), (8.5, -3, 8.5),   {"*": solid("petal_hi")}),
    # 손잡이
    ("grip",        (7.25, -1, 7.25), (8.75, 4.5, 8.75), {"*": grip, "up": solid("wood"), "down": solid("wood")}),
    # 코등이: 다섯 장 벚꽃 (가운데 + 왼쪽·오른쪽·아래 꽃잎 + 칼날 양옆 위 꽃잎)
    ("guard",       (6.5, 4.5, 7),    (9.5, 7.5, 9),    {"*": solid("petal"), "south": flower_center, "north": flower_center}),
    ("guard_l",     (4.5, 5, 7.25),   (6.5, 7, 8.75),   {"*": solid("petal_hi"), "south": petal("left"), "north": petal("right")}),
    ("guard_r",     (9.5, 5, 7.25),   (11.5, 7, 8.75),  {"*": solid("petal_hi"), "south": petal("right"), "north": petal("left")}),
    ("guard_b",     (7, 3, 7.25),     (9, 4.5, 8.75),   {"*": solid("petal_hi"), "south": petal("down"), "north": petal("down")}),
    ("guard_ul",    (5.5, 7, 7.5),    (7, 8.5, 8.5),    {"*": solid("petal_hi"), "south": petal("up"), "north": petal("up")}),
    ("guard_ur",    (9, 7, 7.5),      (10.5, 8.5, 8.5), {"*": solid("petal_hi"), "south": petal("up"), "north": petal("up")}),
    # 칼날
    ("blade",       (7, 7.5, 7.5),    (9, 16.5, 8.5),   {"*": solid("edge"), "south": blade_face(), "north": blade_face()}),
    ("tip1",        (7.25, 16.5, 7.5), (8.75, 17.5, 8.5), {"*": solid("edge"), "south": blade_face(True), "north": blade_face(True)}),
    ("tip2",        (7.5, 17.5, 7.75), (8.5, 18.5, 8.25), {"*": solid("edge")}),
    # 날 위에 내려앉은 작은 꽃 두 송이 (앞뒤로 살짝 튀어나옴)
    ("bloom1",      (7.5, 10, 7),     (8.5, 11, 9),     {"*": solid("petal_hi"), "south": solid("heart"), "north": solid("heart")}),
    ("bloom2",      (7.5, 13.5, 7.25), (8.5, 14.5, 8.75), {"*": solid("petal_hi"), "south": solid("petal"), "north": solid("petal")}),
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


def main():
    img, elements = build()
    model = {
        "parent": "minecraft:item/handheld",           # 바닐라 검과 같은 손 자세
        "textures": {"0": f"{NS}:item/{NAME}", "particle": f"{NS}:item/{NAME}"},
        "gui_light": "front",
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
