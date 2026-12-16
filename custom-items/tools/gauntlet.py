"""강철 건틀릿(주먹 무기) 아이템 모델 생성: python3 custom-items/tools/gauntlet.py

결과 (custom-items/gauntlet/):
  resourcepack/                 리소스팩 폴더 (assets/gauntlet/...)
  건틀릿_리소스팩.zip           위 폴더를 압축한 것
  steel_gauntlet.json / .png    Blockbench 로 열어 볼 수 있는 모델과 텍스처

모양: 주먹을 감싸는 강철 장갑. 손등 쪽 금테 판과 붉은 보석, 주먹 끝의 너클 판과 금 돌기 네 개,
가죽 손바닥, 손목을 덮는 넓은 강철 손목 보호대(금 테두리, 리벳).

손에 '쥐는' 물건이 아니라 손에 '끼는' 모양이라서, 3인칭에서 플레이어 손을 감싸도록 위치를 맞췄다.
바닐라는 손에 든 아이템을 이렇게 놓는다 (ItemInHandLayer):
  팔 끝(손) 앞면 가운데가 아이템 원점, 아이템 +Y = 몸 앞쪽, +Z = 팔을 따라 어깨 쪽, +X = 팔 바깥쪽.
모델 좌표(0~16, 가운데 8)로 바꾸면 손(4x4x4)은 x 6~10, y 4~8, z 8~12 에 있고 팔은 +Z 로 이어진다.
그래서 모델을 이 자리에 맞춰 만들고 3인칭 변환은 그대로(회전 0, 크기 1) 둔다.
주먹 끝(너클)은 -Z, 손등(보석)은 +Y 쪽이다.
"""

import json
import math
import os
import shutil
import zipfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "gauntlet")
NS, NAME = "gauntlet", "steel_gauntlet"

T = 64          # 텍스처 크기
D = 2           # 모델 1칸(1/16 블록)당 텍스처 칸 수

PAL = {
    "steel":    (150, 158, 172),
    "steel_hi": (196, 204, 216),
    "steel_d":  (104, 110, 126),
    "steel_dd": (66, 70, 84),
    "gold":     (228, 184, 92),
    "gold_hi":  (250, 222, 140),
    "gold_d":   (170, 124, 56),
    "ruby":     (196, 36, 58),
    "ruby_hi":  (255, 128, 136),
    "ruby_d":   (118, 18, 38),
    "leather":  (104, 70, 48),
    "leather_d": (66, 44, 32),
}


# ---------------------------------------------------------------- 칠하기 규칙
# fn(face, X, Y, Z, box): 텍스처 칸 가운데가 모델의 어느 점(X, Y, Z)에 있는지로 색을 정한다.
# box = (x0, y0, z0, x1, y1, z1)

def near(v, a, eps=0.3):
    return abs(v - a) < eps


def edge_dist(face, X, Y, Z, b):
    """면 위의 점이 그 면 가장자리에서 얼마나 떨어져 있는지 (모델 칸 단위)."""
    x0, y0, z0, x1, y1, z1 = b
    ds = []
    if face not in ("east", "west"):
        ds += [X - x0, x1 - X]
    if face not in ("up", "down"):
        ds += [Y - y0, y1 - Y]
    if face not in ("north", "south"):
        ds += [Z - z0, z1 - Z]
    return min(ds)


def solid(c):
    return lambda *a: c


def glove(face, X, Y, Z, b):
    """주먹 장갑: 팔 방향(Z)으로 겹친 강철 판. 손바닥(아래, -Y)은 가죽."""
    x0, y0, z0, x1, y1, z1 = b
    if face == "down":
        return "leather_d" if near(Z, 9.75, 0.26) else "leather"
    if face in ("north", "south"):
        return "steel"
    side = X if face in ("up", "down") else Y           # 팔 방향과 나란한 모서리만 어둡게
    lo, hi = (x0, x1) if face in ("up", "down") else (y0, y1)
    if min(side - lo, hi - side) < 0.3:
        return "steel_d"
    if near(Z, 9.25, 0.26):                             # 판이 겹치는 줄
        return "steel_dd"
    if near(Z, 9.75, 0.26):
        return "steel_hi"
    return "steel"


def knuckle(face, X, Y, Z, b):
    """너클 판: 손가락 네 개 마디로 나뉜 두꺼운 판."""
    if face == "north":
        if Y < 4.5:
            return "steel_d"
        if Y < 6.5 and any(near(X, x, 0.26) for x in (6.75, 8, 9.25)):   # 손가락 사이 홈 (돌기 아래만)
            return "steel_d"
        return "steel_hi" if Y > 7.75 else "steel"
    if edge_dist(face, X, Y, Z, b) < 0.3:
        return "steel_d"
    return "steel_hi" if face == "up" else "steel"


def stud(face, X, Y, Z, b):
    return "gold_hi" if face == "north" and Y > (b[1] + b[4]) / 2 else ("gold" if face in ("north", "up") else "gold_d")


def back_plate(face, X, Y, Z, b):
    """손등 판: 금 테두리 안쪽은 밝은 강철."""
    if face == "up":
        return "gold" if edge_dist(face, X, Y, Z, b) < 0.5 else "steel_hi"
    return "gold_d"


def gem(face, X, Y, Z, b):
    x0, y0, z0, x1, y1, z1 = b
    if face == "up":
        if X < x0 + 0.6 and Z < z0 + 0.6:
            return "ruby_hi"
        return "ruby_d" if X > x1 - 0.5 or Z > z1 - 0.5 else "ruby"
    return "ruby_d"


def cuff(face, X, Y, Z, b):
    """손목 보호대: 어두운 강철, 장갑 쪽에 금 띠, 각 면 가운데에 금 리벳."""
    if face in ("north", "south"):
        return "steel_d"
    if Z < 12.5:
        return "gold_d" if Z < 12.25 else "gold"
    if near(Z, 13.75, 0.3):
        mid = (b[0] + b[3]) / 2 if face in ("up", "down") else (b[1] + b[4]) / 2
        if near(X if face in ("up", "down") else Y, mid, 0.3):
            return "gold_hi"
    return "steel_d" if edge_dist(face, X, Y, Z, b) < 0.4 else "steel"


def rim(face, X, Y, Z, b):
    """손목 끝 금 테. 열린 쪽(south)은 안쪽 가죽이 보인다."""
    if face == "south":
        x0, y0, z0, x1, y1, z1 = b
        if X < x0 + 0.6 or X > x1 - 0.6 or Y < y0 + 0.6 or Y > y1 - 0.6:
            return "gold"
        return "leather_d" if 6 <= X <= 10 and 4 <= Y <= 8 else "leather"
    return "gold_hi" if face == "up" else "gold"


# ---------------------------------------------------------------- 부품
# (이름, from, to, 칠하기)
PARTS = [
    ("glove",    (5.5, 3.5, 7),      (10.5, 8.5, 12),     glove),
    ("knuckle",  (5.5, 4, 6.25),     (10.5, 8.75, 7),     knuckle),
    ("back",     (6, 8.5, 7.75),     (10, 9.25, 11.5),    back_plate),
    ("gem",      (7.25, 9.25, 9),    (8.75, 9.75, 10.5),  gem),
    ("cuff",     (5, 3, 12),         (11, 9, 15),         cuff),
    ("rim",      (4.75, 2.75, 15),   (11.25, 9.25, 15.75), rim),
]
for i, x in enumerate((5.6, 6.9, 8.1, 9.4)):     # 너클 위 금 돌기 네 개
    PARTS.append((f"stud{i}", (x, 6.5, 5.5), (x + 1, 7.75, 6.25), stud))


def face_dims(frm, to):
    dx, dy, dz = (to[i] - frm[i] for i in range(3))
    return {"north": (dx, dy), "south": (dx, dy), "east": (dz, dy), "west": (dz, dy),
            "up": (dx, dz), "down": (dx, dz)}


def texel_point(face, a, c, frm, to):
    """면의 텍스처 비율 위치 (a: 가로, c: 세로) -> 모델 좌표. 바닐라 기본 UV 방향을 따른다."""
    x0, y0, z0 = frm
    x1, y1, z1 = to
    lx, ly, lz = x1 - x0, y1 - y0, z1 - z0
    return {
        "north": (x1 - a * lx, y1 - c * ly, z0),
        "south": (x0 + a * lx, y1 - c * ly, z1),
        "east":  (x1, y1 - c * ly, z1 - a * lz),
        "west":  (x0, y1 - c * ly, z0 + a * lz),
        "up":    (x0 + a * lx, y1, z0 + c * lz),
        "down":  (x0 + a * lx, y0, z1 - c * lz),
    }[face]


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
            for y in range(h):
                for x in range(w):
                    P = texel_point(face, (x + 0.5) / w, (y + 0.5) / h, frm, to)
                    px[cx + x, cy + y] = PAL[paint(face, *P, (*frm, *to))] + (255,)
            s = 16 / T
            faces[face] = {"uv": [cx * s, cy * s, (cx + w) * s, (cy + h) * s], "texture": "#0"}
            cx += w
            row_h = max(row_h, h)
        elements.append({"name": name, "from": list(frm), "to": list(to), "faces": faces})
    return img, elements


# ---------------------------------------------------------------- 보이는 자리
GUI_ROT = [25, 140, -20]   # 인벤토리: 너클이 왼쪽 앞, 손등 보석이 보이게
GUI_HALF = 7.0


def rot_xyz(p, r):
    """바닐라 rotationXYZ 와 같은 순서 (Z 먼저, 그다음 Y, X)."""
    x, y, z = p
    ax, ay, az = (math.radians(v) for v in r)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    return x, y, z


def fit(rot, half):
    """돌린 모델을 화면 가운데에 놓고 half 안에 들어오는 크기와 위치."""
    pts = []
    for _, frm, to, _ in PARTS:
        for i in range(8):
            c = [(to if i >> k & 1 else frm)[k] - 8 for k in range(3)]
            pts.append(rot_xyz(c, rot))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    s = min(1.6, half / max(max(xs) - cx, max(ys) - cy))
    return round(s, 3), [round(-cx * s, 2), round(-cy * s, 2), 0]


def display():
    gs, gt = fit(GUI_ROT, GUI_HALF)
    fs, ft = fit([0, 180, 0], 6.5)
    return {
        # 3인칭: 그대로 두면 플레이어 손을 감싼다 (위 설명 참고)
        "thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
        # 1인칭: 화면 오른쪽 아래, 너클이 앞(조준점 쪽)을 향하게
        "firstperson_righthand": {"rotation": [15, 25, 5], "translation": [-2.5, 4, -1], "scale": [0.8, 0.8, 0.8]},
        "gui": {"rotation": GUI_ROT, "translation": gt, "scale": [gs] * 3},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.6, 0.6, 0.6]},
        "fixed": {"rotation": [0, 180, 0], "translation": ft, "scale": [fs] * 3},
        "head": {"rotation": [0, 0, 0], "translation": [0, 6, 0], "scale": [1, 1, 1]},
    }


def main():
    img, elements = build()
    model = {
        "textures": {"0": f"{NS}:item/{NAME}", "particle": f"{NS}:item/{NAME}"},
        "gui_light": "side",
        "display": display(),
        "elements": elements,
    }
    rp = os.path.join(OUT, "resourcepack")
    if os.path.isdir(rp):
        shutil.rmtree(rp)
    files = {
        "pack.mcmeta": json.dumps({"pack": {
            "description": "강철 건틀릿 (gauntlet:steel_gauntlet)",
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

    bb = dict(model, textures={"0": NAME, "particle": NAME})
    with open(os.path.join(OUT, f"{NAME}.json"), "w", encoding="utf-8") as f:
        json.dump(bb, f, ensure_ascii=False, indent=1)
    img.save(os.path.join(OUT, f"{NAME}.png"))

    z = os.path.join(OUT, "건틀릿_리소스팩.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(rp):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, rp))
    print(f"saved {len(elements)} elements, texture {T}x{T} -> {os.path.relpath(OUT)}")


if __name__ == "__main__":
    main()
