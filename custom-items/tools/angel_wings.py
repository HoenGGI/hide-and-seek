"""천사의 날개: 천국 느낌 겉날개 리소스팩을 만든다.

python3 custom-items/tools/angel_wings.py  ->  custom-items/angel-wings/

바닐라 겉날개 모델(ElytraModel)을 그대로 쓰고 텍스처만 바꾼다.
날개 상자는 addBox(-10, 0, 0, 10, 20, 2), 텍스처 위치 (22, 0), 64x32 기준.
여기서는 4배(256x128) 고해상도로 그린다.

  등면(남쪽)   (36, 2) 10x20  왼쪽 열 = 바깥쪽(어깨), 위 = 어깨선  -> 날개 윗면 (흰 깃)
  앞면(북쪽)   (24, 2) 10x20  오른쪽 열 = 바깥쪽                    -> 날개 아랫면 (그늘진 깃)
  바깥 옆면    (34, 2)  2x20  34 = 앞, 35 = 뒤                       -> 금테가 닿는 높이만 금색 (날개 뼈 두께)
  윗면         (24, 0) 10x2   24 = 안쪽, 33 = 바깥, 0행 = 뒤         -> 손목 부분만 금색
  안쪽 옆면·아랫면은 비워 둔다 (몸 쪽이 두꺼운 판처럼 보이지 않게, 깃 끝은 두 겹으로 갈라져 보이게).
상자가 두께 4로 부풀려져 있어서, 윗면과 아랫면을 둘 다 칠하면 두께가 있는 날개가 된다.
오른쪽 날개는 같은 텍스처를 좌우 반전해서 쓴다.
"""
import json
import math
import os
import zipfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "angel-wings")
RP = os.path.join(OUT, "resourcepack")
NS = "heaven"
ID = "angel_wings"

S = 4                      # 64x32 -> 256x128
TW, TH = 64 * S, 32 * S
SUB = 3                    # 색 안티에일리어싱용 부분 샘플 (알파는 가운데 샘플로 정한다)

# ---------------------------------------------------------------- 색
WHITE = (255, 255, 255)
W1 = (246, 248, 255)
W2 = (230, 236, 250)
SH = (198, 209, 236)
SH2 = (160, 176, 214)
DEEP = (128, 146, 192)
UND = (214, 222, 242)      # 아랫면 바탕 (그늘)
UND2 = (184, 196, 228)
PALE = (255, 241, 200)
G_D = (184, 132, 38)
G = (238, 190, 70)
G_L = (255, 226, 138)
G_HI = (255, 246, 205)


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- 날개 모양 (모델 단위, x: 0=바깥 ~ 10=안쪽, y: 0=어깨 ~ 20=아래)
SL = 0.38                  # 깃털이 안쪽 아래로 기우는 정도
S0 = -3.0                  # 가장 바깥 칼깃의 바깥 가장자리
FW = 1.65                  # 칼깃 폭
R = 1.9                    # 날개 손목(바깥 위 모서리) 둥글기
TIP = [19.85, 19.95, 19.75, 19.3, 18.7, 18.1, 17.6, 17.1, 16.7, 16.4]


def y_top(x):
    y = 0.35 + 0.24 * x
    if x < R:
        y += R - math.sqrt(max(0.0, R * R - (R - x) ** 2))
    return y


def x_out(y):
    t = SL * y + S0
    k = 0.6
    return k * math.log1p(math.exp(t / k))


def lane(x, y):
    s = x - SL * y
    f = (s - S0) / FW
    k = math.floor(f)
    return k, f - k


def y_end(k, a):
    if k < 0:
        return -1.0
    tip = TIP[min(k, len(TIP) - 1)]
    return tip - 1.5 * abs(2 * a - 1) ** 1.5


def d_lc(x):
    """작은 덮깃 줄의 아래 경계 (위 가장자리부터의 깊이)."""
    p = 1.3
    f = (x / p + 0.3) % 1.0
    return 3.3 + 0.6 * (1 - (2 * f - 1) ** 2)


def d_gc(x, y):
    """큰 덮깃 줄의 아래 경계. 칼깃과 반 칸 엇갈린 줄마다 둥근 끝."""
    s = x - SL * y
    a2 = ((s - S0) / FW + 0.5) % 1.0
    return 7.4 + 1.0 * (1 - (2 * a2 - 1) ** 2)


PERP = 1.0 / math.sqrt(1 + SL * SL)   # 기운 줄 사이의 수직 거리 환산


def inside(x, y):
    if x < 0 or x > 10 or y < 0 or y > 20:
        return False
    if y < y_top(x) or x < x_out(y):
        return False
    d = y - y_top(x)
    if d < d_gc(x, y):
        return True
    k, a = lane(x, y)
    return y <= y_end(k, a)


# 앞쪽 가장자리(어깨선 + 바깥선)까지의 거리. 금테에 쓴다.
_LEAD = [(x / 40.0, y_top(x / 40.0)) for x in range(0, 401)]
_LEAD += [(x_out(y / 40.0), y / 40.0) for y in range(int(y_top(0) * 40), 801)]


def dist_lead(x, y):
    best = 9.0
    for px, py in _LEAD:
        if abs(px - x) < 2.5 and abs(py - y) < 2.5:
            best = min(best, math.hypot(x - px, y - py))
    return best


def gold_rim(c, dl, lead_w):
    """앞쪽 금테: 바깥 진한 금 -> 가운데 밝은 줄 -> 안쪽 금 (둥근 금속 테처럼 보이게)."""
    if dl >= lead_w:
        return c
    t = dl / max(0.05, lead_w)
    if t < 0.3:
        g = mix(G_D, G, t / 0.3)
    elif t < 0.55:
        g = mix(G, G_HI, 1 - abs(t - 0.45) / 0.15)
    else:
        g = mix(G_L, G, (t - 0.55) / 0.45)
    if lead_w < 0.55:
        g = mix(g, G_L, 1 - lead_w / 0.55)       # 가늘어질 땐 진한 금을 뺀다
    return mix(c, g, 1 - smooth(lead_w - 0.08, lead_w, dl))


def light(c, x, y, k=1.0):
    """큰 조명: 바깥 위가 밝고, 몸 쪽 위(안쪽 어깨)와 아래 안쪽이 살짝 어둡다."""
    ao = 0.10 * smooth(6.0, 10.0, x) * (1 - smooth(2.0, 9.0, y))      # 몸에 붙은 쪽
    low = 0.06 * smooth(10.0, 20.0, y) * smooth(3.0, 10.0, x)
    f = 1 - k * (ao + low)
    return tuple(v * f for v in c)


def back_color(x, y):
    """등면(날개 윗면) 색."""
    d = y - y_top(x)
    dl = dist_lead(x, y)
    lead_w = 0.6 * (1 - smooth(8.0, 15.0, y))       # 금테는 아래로 갈수록 가늘어져 사라진다

    lc = d_lc(x)
    gc = d_gc(x, y)
    if d < lc:
        # 작은 덮깃: 볼록한 깃털 줄. 위는 밝고 둥근 아래 끝으로 갈수록 그늘
        c = mix(WHITE, W2, smooth(0.3, 1.0, d / lc) * 0.8)
        c = mix(c, G_L, 0.3 * (1 - smooth(0.4, 1.6, dl)))
        c = mix(c, G_L, 0.75 * (1 - smooth(0.0, 0.14, abs(dl - 1.2))))   # 금테 안쪽 가는 금선
    elif d < gc:
        # 큰 덮깃: 칼깃과 반 칸 엇갈린 줄, 하나하나 둥글게
        s_ = x - SL * y
        a2 = ((s_ - S0) / FW + 0.5) % 1.0
        c = mix(WHITE, W2, 0.55 * a2)                                       # 깃 하나 안의 둥근 음영
        c = mix(c, WHITE, 0.7 * (1 - smooth(0.0, 0.2, abs(a2 - 0.6))))      # 깃 등줄기 윤기
        c = mix(c, W2, 0.6 * smooth(0.4, 1.0, (d - lc) / (gc - lc)))       # 끝으로 갈수록 그늘
        c = mix(c, SH2, 0.75 * (1 - smooth(0.0, 0.7, d - lc)))             # 위 덮깃이 드리운 그림자
        c = mix(c, SH, 0.6 * (1 - smooth(0.0, 0.45, a2 * FW * PERP)))      # 바깥 깃이 덮은 쪽 그늘
        e = min(a2, 1 - a2) * FW * PERP
        c = mix(c, SH2, 1 - smooth(0.13, 0.27, e))                         # 깃 사이 선
    else:
        k, a = lane(x, y)
        ye = y_end(k, a)
        y0 = y_top(x) + gc
        t = (y - y0) / max(0.5, ye - y0)
        # 깃 하나를 둥근 막대처럼: 바깥 가장자리는 옆 깃에 덮여 그늘, 가운데 넘어 밝은 등줄기, 안쪽으로 다시 어둡게
        c = mix(WHITE, W2, smooth(0.6, 1.0, a) * 0.9)
        c = mix(c, WHITE, 0.8 * (1 - smooth(0.0, 0.18, abs(a - 0.55))) * (1 - smooth(0.65, 0.95, t)))
        c = mix(c, SH, 0.75 * (1 - smooth(0.0, 0.42, a)))                  # 바깥 깃이 덮은 쪽 그늘
        c = mix(c, SH2, 0.8 * (1 - smooth(0.0, 0.8, d - gc)))              # 큰 덮깃이 드리운 그림자
        e = min(a, 1 - a) * FW * PERP
        c = mix(c, DEEP, 1 - smooth(0.12, 0.26, e))                        # 깃 사이 선
        # 깃 끝: 은은한 금빛, 끝 테두리는 금선
        c = mix(c, PALE, 0.8 * (1 - smooth(0.0, 2.4, ye - y)))
        c = mix(c, G, 1 - smooth(0.12, 0.26, ye - y))
    c = light(c, x, y)
    return gold_rim(c, dl, lead_w)


def under_color(x, y):
    """앞면(날개 아랫면) 색: 그늘진 흰 깃. 무늬는 단순하게."""
    d = y - y_top(x)
    dl = dist_lead(x, y)
    lead_w = 0.45 * (1 - smooth(8.0, 15.0, y))
    gc = d_gc(x, y)
    if d < gc:
        c = mix(UND, UND2, smooth(0.0, 1.0, d / gc) * 0.5)
        c = mix(c, UND2, 0.8 * (1 - smooth(0.0, 0.5, gc - d)))             # 덮깃 끝 선 (그림자처럼)
    else:
        k, a = lane(x, y)
        ye = y_end(k, a)
        c = mix(UND, UND2, smooth(0.5, 1.0, a) * 0.6)
        c = mix(c, UND2, 0.7 * (1 - smooth(0.0, 0.6, d - gc)))
        e = min(a, 1 - a) * FW * PERP
        c = mix(c, SH2, 1 - smooth(0.12, 0.26, e))
        c = mix(c, PALE, 0.55 * (1 - smooth(0.0, 2.0, ye - y)))
        c = mix(c, G, 1 - smooth(0.12, 0.26, ye - y))
    c = light(c, x, y, 1.4)
    return gold_rim(c, dl, lead_w)


# ---------------------------------------------------------------- 텍스처
def put(img, px, py, c):
    img.putpixel((px, py), (int(round(c[0])), int(round(c[1])), int(round(c[2])), 255))


def paint_face(img, u0, v0, color, flip):
    """10x20 면을 칠한다. flip 이면 텍스처 열이 오른쪽에서 바깥쪽(x=0)."""
    for py in range(20 * S):
        for px in range(10 * S):
            qx = (10 * S - 1 - px) if flip else px
            xc, yc = (qx + 0.5) / S, (py + 0.5) / S
            if not inside(xc, yc):
                continue
            acc = [0.0, 0.0, 0.0]
            for j in range(SUB):
                for i in range(SUB):
                    x = (qx + (i + 0.5) / SUB) / S
                    y = (py + (j + 0.5) / SUB) / S
                    c = color(x, y) if inside(x, y) else color(xc, yc)
                    acc = [acc[q] + c[q] for q in range(3)]
            put(img, u0 + px, v0 + py, [a / (SUB * SUB) for a in acc])


def paint_edges(img):
    # 바깥 옆면 (34..35, 2..21): 바깥 가장자리가 상자 옆에 닿는 높이만. 둥근 금 막대처럼 가운데가 밝다.
    for py in range(20 * S):
        y = (py + 0.5) / S
        if not (inside(0.06, y) and x_out(y) < 0.06):
            continue
        for px in range(2 * S):
            z = (px + 0.5) / (2 * S)                       # 0 = 앞(아랫면 쪽), 1 = 뒤(윗면 쪽)
            c = mix(G, G_HI, 1 - abs(z - 0.6) / 0.6)
            c = mix(G_D, c, smooth(0.0, 0.25, min(z, 1 - z)) * 0.6 + 0.4)
            put(img, 34 * S + px, 2 * S + py, c)
    # 윗면 (24..33, 0..1): 어깨선이 상자 위에 닿는 손목 부분만
    for px in range(10 * S):
        x = 10 - (px + 0.5) / S                            # 24 = 안쪽
        if y_top(x) > 0.55 or not inside(x, y_top(x) + 0.05):
            continue
        for py in range(2 * S):
            z = 1 - (py + 0.5) / (2 * S)                   # 0행 = 뒤
            c = mix(G, G_HI, 1 - abs(z - 0.6) / 0.6)
            put(img, 24 * S + px, py, c)


def wing_texture():
    img = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    paint_face(img, 36 * S, 2 * S, back_color, False)
    paint_face(img, 24 * S, 2 * S, under_color, True)
    paint_edges(img)
    return img


# ---------------------------------------------------------------- 아이템 아이콘 (16x16)
# o 테두리, g 금, l 밝은 금, W 흰색, w 연한 그늘, s 그늘, . 비움.  왼쪽 날개만 그리고 좌우 반전.
ICON_LEFT = [
    "........",
    "oo......",
    "olo.....",
    "oglo....",
    "oWglo...",
    "oWWgloo.",
    "oWWWWglg",
    "osWWWWWg",
    "owsWWWWo",
    ".owsWWWo",
    ".oWwsWWo",
    "..oWwsWo",
    "..oWWwso",
    "...oWWo.",
    "....oo..",
    "........",
]
ICON_COL = {
    "o": (122, 94, 52), "g": G, "l": G_L, "W": WHITE, "w": W2, "s": SH,
}
ICON_COL_BROKEN = {
    "o": (78, 74, 70), "g": (150, 138, 112), "l": (176, 168, 150), "W": (196, 196, 200),
    "w": (168, 170, 178), "s": (140, 144, 156),
}
# 부서진 날개: 금이 간 자리
CRACKS = {(4, 7), (4, 8), (5, 9), (11, 6), (11, 7)}


def icon(cols, broken=False):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(ICON_LEFT):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            c = cols[ch]
            img.putpixel((x, y), c + (255,))
            img.putpixel((15 - x, y), c + (255,))
    if broken:
        for x, y in CRACKS:
            if img.getpixel((x, y))[3]:
                img.putpixel((x, y), (60, 56, 52, 255))
    return img


# ---------------------------------------------------------------- 리소스팩
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def build():
    a = os.path.join(RP, "assets", NS)
    write(os.path.join(RP, "pack.mcmeta"), dump({"pack": {
        "description": "천사의 날개 (heaven:angel_wings)",
        "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
        "min_format": 46, "max_format": 999}}))
    # 장비 모양: 겉날개 층. 망토 그림으로 덮어쓰지 않게 use_player_texture 는 끈다.
    write(os.path.join(a, "equipment", ID + ".json"), dump(
        {"layers": {"wings": [{"texture": f"{NS}:{ID}"}]}}))
    # 아이템 모양: 바닐라 겉날개처럼 내구도가 다하면 부서진 그림
    write(os.path.join(a, "items", ID + ".json"), dump({"model": {
        "type": "minecraft:condition", "property": "minecraft:broken",
        "on_false": {"type": "minecraft:model", "model": f"{NS}:item/{ID}"},
        "on_true": {"type": "minecraft:model", "model": f"{NS}:item/{ID}_broken"}}}))
    for name in (ID, ID + "_broken"):
        write(os.path.join(a, "models", "item", name + ".json"), dump(
            {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{name}"}}))

    tex = wing_texture()
    p = os.path.join(a, "textures", "entity", "equipment", "wings", ID + ".png")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tex.save(p)
    tex.save(os.path.join(OUT, ID + ".png"))
    ip = os.path.join(a, "textures", "item")
    os.makedirs(ip, exist_ok=True)
    icon(ICON_COL).save(os.path.join(ip, ID + ".png"))
    icon(ICON_COL_BROKEN, True).save(os.path.join(ip, ID + "_broken.png"))
    icon(ICON_COL).resize((128, 128), Image.NEAREST).save(os.path.join(OUT, "icon.png"))

    dst = os.path.join(OUT, "천사날개_리소스팩.zip")
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(RP):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, RP))
    print("saved", os.path.relpath(OUT))


if __name__ == "__main__":
    build()
