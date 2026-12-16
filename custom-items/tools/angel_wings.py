"""천사의 날개: 천국 느낌 겉날개 리소스팩을 만든다.

python3 custom-items/tools/angel_wings.py  ->  custom-items/angel-wings/

바닐라 겉날개 모델(ElytraModel)을 그대로 쓰고 텍스처만 바꾼다.
날개 상자는 addBox(-10, 0, 0, 10, 20, 2), 텍스처 위치 (22, 0), 64x32 기준.
여기서는 4배(256x128) 고해상도로 그린다.

  등면(남쪽)   (36, 2) 10x20  왼쪽 열 = 바깥쪽(어깨), 위 = 어깨선
  앞면         (24, 2) 10x20  비워 둠 (바닐라와 같음, 양면 렌더라 등면이 비쳐 보인다)
  옆면·윗면·아랫면은 모두 비워 둔다. 상자가 두께 4로 부풀려져 있어서
  옆면을 칠하면 두꺼운 판처럼 보이기 때문에, 날개를 깃털 한 장처럼 얇게 보이게 한다.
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
SH = (204, 214, 238)
SH2 = (186, 199, 230)
PALE = (255, 241, 200)
G_D = (184, 132, 38)
G = (238, 190, 70)
G_L = (255, 226, 138)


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


def back_color(x, y):
    """등면 색 (x, y 는 안쪽인 점)."""
    d = y - y_top(x)
    dl = dist_lead(x, y)
    lead_w = 0.55 * (1 - smooth(8.0, 15.0, y))      # 금테는 아래로 갈수록 가늘어져 사라진다

    lc = d_lc(x)
    gc = d_gc(x, y)
    if d < lc:
        # 작은 덮깃: 거의 순백, 금테 쪽으로 살짝 따뜻하게
        c = mix(WHITE, W1, d / 3.0)
        c = mix(c, G_L, 0.35 * (1 - smooth(0.4, 1.6, dl)))
        # 금테 안쪽의 가는 금선 하나
        c = mix(c, G_L, 0.75 * (1 - smooth(0.0, 0.14, abs(dl - 1.15))))
    elif d < gc:
        # 큰 덮깃: 칼깃과 반 칸 엇갈린 줄
        s = x - SL * y
        a2 = ((s - S0) / FW + 0.5) % 1.0
        c = mix(W1, W2, (d - lc) / (gc - lc))
        c = mix(c, SH, 0.55 * (1 - smooth(0.0, 0.45, d - lc)))       # 위 덮깃이 드리운 그림자
        e = min(a2, 1 - a2) * FW * PERP
        c = mix(c, SH, 0.45 * (1 - smooth(0.0, 0.5, a2 * FW * PERP)))  # 바깥 깃이 덮은 쪽 그늘
        c = mix(c, SH2, 1 - smooth(0.13, 0.27, e))                     # 깃 사이 선
    else:
        k, a = lane(x, y)
        ye = y_end(k, a)
        y0 = y_top(x) + gc
        t = (y - y0) / max(0.5, ye - y0)
        c = mix(WHITE, W2, 0.45 * a)
        c = mix(c, SH, 0.6 * (1 - smooth(0.0, 0.5, d - gc)))           # 큰 덮깃 그림자
        c = mix(c, SH, 0.5 * (1 - smooth(0.0, 0.32, a)))                # 바깥 깃이 덮은 쪽 그늘
        # 깃 바깥 절반에 은은한 윤기
        c = mix(c, WHITE, 0.6 * (1 - smooth(0.0, 0.25, abs(a - 0.62))) * (1 - smooth(0.6, 0.9, t)))
        # 깃 사이 선
        e = min(a, 1 - a) * FW * PERP
        c = mix(c, SH2, 1 - smooth(0.13, 0.27, e))
        # 깃 끝: 은은한 금빛, 끝 테두리는 금선
        c = mix(c, PALE, 0.85 * (1 - smooth(0.0, 2.4, ye - y)))
        c = mix(c, G, 1 - smooth(0.12, 0.26, ye - y))
    # 앞쪽 금테: 바깥은 진한 금, 안은 밝은 금
    if dl < lead_w:
        g = mix(G_D, G, max(smooth(0.0, 0.22, dl), 1 - lead_w / 0.55))   # 가늘어질 땐 진한 금을 뺀다
        g = mix(g, G_L, smooth(0.25, 0.45, dl))
        c = mix(c, g, 1 - smooth(lead_w - 0.08, lead_w, dl))
    return c


# ---------------------------------------------------------------- 텍스처
def put(img, px, py, c):
    img.putpixel((px, py), (int(round(c[0])), int(round(c[1])), int(round(c[2])), 255))


def paint_back(img):
    u0, v0 = 36 * S, 2 * S
    for py in range(20 * S):
        for px in range(10 * S):
            xc, yc = (px + 0.5) / S, (py + 0.5) / S
            if not inside(xc, yc):
                continue
            acc = [0.0, 0.0, 0.0]
            n = 0
            for j in range(SUB):
                for i in range(SUB):
                    x = (px + (i + 0.5) / SUB) / S
                    y = (py + (j + 0.5) / SUB) / S
                    if inside(x, y):
                        c = back_color(x, y)
                    else:
                        c = back_color(xc, yc)
                    acc = [acc[q] + c[q] for q in range(3)]
                    n += 1
            put(img, u0 + px, v0 + py, [a / n for a in acc])


def wing_texture():
    img = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    paint_back(img)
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
