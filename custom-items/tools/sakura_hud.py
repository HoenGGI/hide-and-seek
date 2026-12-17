"""매화도 쿨타임 표시(핫바 오른쪽 스킬 칸 세 개) 그림과 글꼴 만들기.
sakura_fx.py 가 리소스팩을 압축하기 전에 build(RP) 를 불러 쓴다. 따로 실행하면 미리보기만 만든다:
  python3 custom-items/tools/sakura_hud.py   ->  cherry-blossom-sword/hud_icons.png

방식 (플러그인 없이 바닐라 리소스팩만 쓴다)
  스크립트가 액션바(핫바 위 글자 자리)에 글꼴 sakura:hud 의 글자를 보낸다.
  이 글꼴의 글자는 사실 아이콘 그림이고, ascent 를 크게 낮춰서 핫바와 같은 높이에 그려진다.
  맨 앞에 오른쪽으로 미는 빈칸, 맨 뒤에 그만큼 되돌리는 빈칸을 넣어 전체 폭을 0 으로 만들면
  (액션바는 가운데 정렬이라) 아이콘이 '화면 가운데 + SHIFT' 자리, 즉 핫바 바로 오른쪽에서 시작한다.

  스킬마다 그림이 31장: 0 = 준비됨, 1~30 = 남은 초 (숫자와 어두운 부채꼴이 그려져 있다)
    암향 섬보      U+E100 ~ U+E11E
    설중매 회오리  U+E140 ~ U+E15E
    매화난무       U+E180 ~ U+E19E
  빈칸: U+E000 = +SHIFT, U+E001 = +GAP, U+E002 = -(전체 폭)
"""

import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "cherry-blossom-sword")
NS = "sakura"

PX = 64                 # 그림 한 장 크기 (픽셀)
SS = 4                  # 그릴 때 4배로 크게 그린 뒤 줄인다 (선을 매끈하게)
HEIGHT = 20             # 화면에서 아이콘 높이 (GUI 픽셀). 핫바 높이는 22
ASCENT = -44            # 액션바 글자 줄(화면 아래에서 72) -> 핫바 칸(화면 아래에서 21) 높이로 내린다
SHIFT = 98              # 화면 가운데에서 첫 아이콘까지 (핫바 오른쪽 끝 = 91)
GAP = 2                 # 아이콘 사이
MAX_SEC = 30
ADV = HEIGHT + 1        # 그림이 좌우 끝까지 차 있으므로 글자 폭 = 높이 + 1

SKILLS = [               # (키, 첫 글자, 기본 쿨타임, 키 안내)
    ("dash", 0xE100, 6, "R"),
    ("storm", 0xE140, 12, "⇧R"),
    ("wave", 0xE180, 10, "F"),
]
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PINK = (255, 150, 196)
PINK_HI = (255, 222, 236)
PLUM = (196, 64, 118)
WHITE = (255, 250, 252)


def plate(d, s, ready):
    """둥근 네모 판 + 테두리. 판이 좌우 끝까지 닿아야 글자 폭이 일정하다."""
    r = 12 * s
    d.rounded_rectangle([0, 0, PX * s - 1, PX * s - 1], r, fill=(34, 16, 30, 225))
    edge = PINK if ready else (120, 70, 100)
    d.rounded_rectangle([2 * s, 2 * s, PX * s - 1 - 2 * s, PX * s - 1 - 2 * s], r - 2 * s, outline=edge + (255,), width=3 * s)


def blossom(d, cx, cy, r, col, heart):
    """매화 한 송이: 둥근 꽃잎 다섯 장 (판 모양) + 가운데"""
    for k in range(5):
        a = math.radians(-90 + 72 * k)
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
        d.ellipse([px - r * 0.5, py - r * 0.5, px + r * 0.5, py + r * 0.5], fill=col)
    d.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3], fill=heart)


def sym_dash(d, s, c1, c2):
    # 왼쪽 아래 -> 오른쪽 위로 뻗는 긴 베기 선 + 뒤따르는 바람 줄 두 개
    w = s
    d.line([(14 * w, 50 * w), (50 * w, 14 * w)], fill=c1, width=6 * w)
    d.polygon([(50 * w, 14 * w), (40 * w, 17 * w), (47 * w, 24 * w)], fill=c1)
    d.line([(10 * w, 38 * w), (32 * w, 16 * w)], fill=c2, width=3 * w)
    d.line([(26 * w, 54 * w), (48 * w, 32 * w)], fill=c2, width=3 * w)


def arrow_head(d, cx, cy, r, deg, size, col):
    """호의 끝(deg, PIL 각도: 3시에서 시계 방향)에 진행 방향(시계 방향)을 가리키는 삼각형"""
    t = math.radians(deg)
    px, py = cx + r * math.cos(t), cy + r * math.sin(t)
    tx, ty = -math.sin(t), math.cos(t)                   # 시계 방향 접선
    nx, ny = math.cos(t), math.sin(t)
    d.polygon([(px + tx * size * 1.3, py + ty * size * 1.3),
               (px + nx * size - tx * size * 0.3, py + ny * size - ty * size * 0.3),
               (px - nx * size - tx * size * 0.3, py - ny * size - ty * size * 0.3)], fill=col)


def sym_storm(d, s, c1, c2, heart):
    # 두 겹으로 도는 고리(호) + 가운데 매화
    w = s
    d.arc([10 * w, 10 * w, 54 * w, 54 * w], 200, 450, fill=c1, width=5 * w)
    arrow_head(d, 32 * w, 32 * w, 19.5 * w, 450, 5 * w, c1)
    d.arc([18 * w, 18 * w, 46 * w, 46 * w], 20, 270, fill=c2, width=3 * w)
    arrow_head(d, 32 * w, 32 * w, 12.5 * w, 270, 3.5 * w, c2)
    blossom(d, 32 * w, 32 * w, 8 * w, c2, heart)


def slash(d, p0, p1, half, col):
    """양 끝이 뾰족하고 가운데가 두꺼운 길쭉한 베기 자국 (살짝 휘게)"""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln, dx / ln
    pts_a, pts_b = [], []
    for i in range(21):
        t = i / 20
        bow = math.sin(math.pi * t) * ln * 0.08          # 살짝 휜다
        wdt = math.sin(math.pi * t) ** 0.8 * half
        cx, cy = x0 + dx * t + nx * bow, y0 + dy * t + ny * bow
        pts_a.append((cx + nx * wdt, cy + ny * wdt))
        pts_b.append((cx - nx * wdt, cy - ny * wdt))
    d.polygon(pts_a + pts_b[::-1], fill=col)


def sym_wave(d, s, c1, c2):
    # X 자로 엇갈린 휜 검기 두 줄 (가운데 흰 심)
    w = s
    for p0, p1 in (((12, 54), (54, 10)), ((52, 54), (10, 10))):
        a, b = (p0[0] * w, p0[1] * w), (p1[0] * w, p1[1] * w)
        slash(d, a, b, 5 * w, c1)
        slash(d, a, b, 1.6 * w, c2)


def icon(key, sec, cd, hint):
    s = SS
    im = Image.new("RGBA", (PX * s, PX * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ready = sec == 0
    plate(d, s, ready)
    c1 = PINK + (255,)
    c2 = PINK_HI + (255,)
    heart = PLUM + (255,)
    if key == "dash":
        sym_dash(d, s, c1, c2)
    elif key == "storm":
        sym_storm(d, s, c1, c2, heart)
    else:
        sym_wave(d, s, c1, c2)
    if not ready:
        # 남은 시간만큼 어두운 부채꼴 (12시 방향에서 시계 방향으로 줄어든다)
        frac = min(1.0, sec / cd)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.pieslice([-20 * s, -20 * s, (PX + 20) * s, (PX + 20) * s], -90, -90 + 360 * frac, fill=(10, 0, 8, 185))
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([2 * s, 2 * s, PX * s - 1 - 2 * s, PX * s - 1 - 2 * s], 10 * s, fill=255)
        im.paste(sh, (0, 0), Image.composite(sh, Image.new("RGBA", im.size, (0, 0, 0, 0)), mask))
        # 큰 숫자
        f = ImageFont.truetype(FONT_B, (34 if sec < 10 else 28) * s)
        t = str(sec)
        bb = d.textbbox((0, 0), t, font=f, stroke_width=3 * s)
        x = (PX * s - (bb[2] - bb[0])) / 2 - bb[0]
        y = (PX * s - (bb[3] - bb[1])) / 2 - bb[1] - 2 * s
        d.text((x, y), t, font=f, fill=WHITE + (255,), stroke_width=3 * s, stroke_fill=(30, 10, 24, 255))
    # 키 안내 (오른쪽 아래 작은 글씨)
    f = ImageFont.truetype(FONT_B, 13 * s)
    bb = d.textbbox((0, 0), hint, font=f, stroke_width=2 * s)
    d.text((PX * s - 6 * s - bb[2], PX * s - 5 * s - bb[3]), hint, font=f,
           fill=((255, 230, 150) if ready else (170, 150, 120)) + (255,), stroke_width=2 * s, stroke_fill=(30, 10, 24, 255))
    out = im.resize((PX, PX), Image.LANCZOS)
    # 판이 좌우 끝 열까지 닿도록 (글자 폭 계산은 맨 오른쪽 불투명 열 기준)
    return out


def sheets():
    res = {}
    for key, base, cd, hint in SKILLS:
        sheet = Image.new("RGBA", (PX * (MAX_SEC + 1), PX), (0, 0, 0, 0))
        for n in range(MAX_SEC + 1):
            sheet.paste(icon(key, n, cd, hint), (PX * n, 0))
        res[key] = sheet
    return res


def font_json():
    providers = []
    for key, base, cd, hint in SKILLS:
        providers.append({"type": "bitmap", "file": f"{NS}:font/hud_{key}.png", "height": HEIGHT, "ascent": ASCENT,
                          "chars": ["".join(chr(base + n) for n in range(MAX_SEC + 1))]})
    total = SHIFT + ADV * len(SKILLS) + GAP * (len(SKILLS) - 1)
    providers.append({"type": "space", "advances": {"\ue000": SHIFT, "\ue001": GAP, "\ue002": -total}})
    return {"providers": providers}


def build(rp):
    tex = os.path.join(rp, f"assets/{NS}/textures/font")
    os.makedirs(tex, exist_ok=True)
    for key, img in sheets().items():
        img.save(os.path.join(tex, f"hud_{key}.png"))
    fdir = os.path.join(rp, f"assets/{NS}/font")
    os.makedirs(fdir, exist_ok=True)
    with open(os.path.join(fdir, "hud.json"), "w", encoding="utf-8") as f:
        json.dump(font_json(), f, ensure_ascii=True, indent=1)
        f.write("\n")


def preview(path):
    """준비 / 쿨타임 중 몇 장을 크게 늘어놓은 그림"""
    picks = [0, 1, 3, 6, 10, 12]
    sh = sheets()
    W = PX * 2
    img = Image.new("RGBA", (W * len(picks) + 8, W * 3 + 8), (70, 90, 60, 255))
    for r, (key, *_rest) in enumerate(SKILLS):
        for c, n in enumerate(picks):
            g = sh[key].crop((PX * n, 0, PX * (n + 1), PX)).resize((W - 8, W - 8), Image.LANCZOS)
            img.alpha_composite(g, (8 + c * W, 8 + r * W))
    img.save(path)


if __name__ == "__main__":
    preview(os.path.join(OUT, "hud_icons.png"))
    print(json.dumps(font_json())[:200])
