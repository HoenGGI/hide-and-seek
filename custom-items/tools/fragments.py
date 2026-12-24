"""차원의 조각 4종 (대지, 업화, 천상, 공허) 과 넷을 합친 은하의 조각: python3 custom-items/tools/fragments.py

네 조각은 둥근 인장 하나를 넷으로 쪼갠 모양이다. 2 x 2 로 놓으면 원이 맞춰진다.
    천상 | 대지
    업화 | 공허
그림은 조각마다 32 x 32, 모델은 바탕판 / 테두리 / 문양 세 두께로 도드라진 3D 판.
은하의 조각은 네 조각이 합쳐진 온전한 인장(64 x 64). 태양 대신전의 은하 제단에서만 합쳐진다
(structure-sun-temple/galaxy_altar.py).

결과: custom-items/fragments/ (README.md 는 손으로 쓴 앞부분 + /give 줄, 리소스팩, preview.png, give_commands.txt)
구조물 상자(dimension-heaven, structure-nether-temple, structure-ruins)가 여기 loot_entry() 를 불러 쓴다.
"""

import json
import math
import os
import shutil
import sys
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "fragments"))
NS = "fragment"
FIXED_TIME = (2026, 1, 1, 0, 0, 0)
P = 32                                # 조각 하나의 그림 크기
C = P - 0.5                           # 인장 한가운데 (왼쪽 위 조각 좌표로)

# id, 이름, 이름 색, 자리(열, 행), 색(테두리, 바탕, 문양, 보석), 설명, 얻는 곳, 등급 줄
ITEMS = [
    {"id": "heaven", "name": "천상의 조각", "color": "yellow", "pos": (0, 0), "emblem": "wing",
     "rim": (226, 182, 78), "field": (112, 148, 206), "mark": (255, 252, 240), "gem": (120, 196, 250),
     "realm": "천국", "desc": "구름 위 천문대에 떨어진 별의 한 귀퉁이", "place": "별의 천문대 (천국)"},
    {"id": "earth", "name": "대지의 조각", "color": "green", "pos": (1, 0), "emblem": "leaf",
     "rim": (146, 128, 92), "field": (72, 92, 62), "mark": (150, 206, 84), "gem": (70, 200, 110),
     "realm": "오버월드", "desc": "거목의 뿌리가 천 년 동안 끌어안은 돌", "place": "거목 성소 (오버월드)"},
    {"id": "nether", "name": "업화의 조각", "color": "red", "pos": (0, 1), "emblem": "flame",
     "rim": (92, 84, 98), "field": (64, 26, 30), "mark": (250, 140, 44), "gem": (255, 84, 40),
     "realm": "네더", "desc": "꺼지지 않는 용광로에서 식지 않은 쇳조각", "place": "업화의 용광로 (네더)"},
    {"id": "end", "name": "공허의 조각", "color": "light_purple", "pos": (1, 1), "emblem": "eye",
     "rim": (176, 128, 190), "field": (38, 26, 58), "mark": (214, 140, 252), "gem": (170, 70, 240),
     "realm": "엔드", "desc": "부서진 고리가 놓지 못한 마지막 어둠", "place": "공허의 고리 (엔드)"},
]
GALAXY = {"id": "galaxy", "name": "은하의 조각", "color": "aqua", "realm": "네 세계",
          "desc": "흩어진 네 세계가 다시 한 하늘 아래 돈다", "place": "태양 대신전의 은하 제단 (오버월드)"}


# ---------------------------------------------------------------- 그림
def mix(a, b, t):
    return tuple(max(0, min(255, round(a[i] + (b[i] - a[i]) * t))) for i in range(3))


def shade(c, s):
    """s: -1(가장 어둡게) ~ 1(가장 밝게)"""
    return mix(c, (14, 8, 22), -s) if s < 0 else mix(c, (255, 255, 246), s)


def inside(poly, x, y):
    r, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            r = not r
        j = i
    return r


def seg(x, y, a, b):
    """점과 선분 사이 거리"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)


def lens(x, y, a, b, w):
    """a -> b 로 뻗은 잎 모양이면 0(가장자리)~1(가운데 줄), 아니면 None"""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    t = ((x - a[0]) * ux + (y - a[1]) * uy) / L
    d = (x - a[0]) * -uy + (y - a[1]) * ux
    if not 0 <= t <= 1:
        return None
    h = w * math.sin(math.pi * t ** 0.8)
    return (1 - abs(d) / h, d) if h > 0.2 and abs(d) <= h else None


def emblem(kind, x, y):
    """문양 (가운데가 0,0, 대략 -7~7). None 이면 문양 밖, 아니면 (밝기, 보석색인지)"""
    if kind == "leaf":
        r = lens(x, y, (-6.5, 6.5), (6.8, -6.8), 4.6)
        if r is None:
            return (-0.35, False) if seg(x, y, (-8, 8), (-5, 5)) < 0.8 else None
        if seg(x, y, (-6, 6), (5.5, -5.5)) < 0.62:
            return (-0.5, False)
        for k in (-2.6, 0.4, 3.2):                        # 옆 잎맥: 가운데 줄에서 양쪽 앞으로
            if seg(x, y, (k, -k), (k + 0.4, -k - 4)) < 0.5 or seg(x, y, (k, -k), (k + 4, -k - 0.4)) < 0.5:
                return (-0.28, False)
        return (0.3 if r[1] < 0 else -0.05, False)
    if kind == "flame":
        out = [(0, -8), (2.6, -4), (3.2, -1.6), (4.6, -4), (6.2, 0.4), (5.6, 4), (3, 6.8), (-3, 6.8), (-5.8, 4),
               (-6, 0), (-4.2, -3.2), (-3.2, -1), (-1.8, -4.4)]
        if not inside(out, x, y):
            return None
        mid = [(0.2, -3.6), (2.2, 0.4), (3.6, -0.4), (3.6, 3.6), (1.8, 5.6), (-1.8, 5.6), (-3.6, 3.4), (-3.2, 1), (-1.4, 1)]
        core = [(0.2, 1), (1.6, 3.4), (0.8, 5), (-0.8, 5), (-1.6, 3.6)]
        if inside(core, x, y):
            return (0.75, False)
        if inside(mid, x, y):
            return (0.32, False)
        return (0.0, True) if x < 0.5 else (-0.22, True)
    if kind == "wing":
        # 위로 펼친 날개: 어깨에서 부채처럼 뻗은 깃 넷
        for i, (tip, w) in enumerate((((6.8, -7), 1.9), ((7.6, -2.2), 1.8), ((6.6, 2), 1.7), ((4, 5.2), 1.5))):
            r = lens(x, y, (-6.4 + i * 0.5, 2.6 + i * 0.7), tip, w)
            if r:
                return (0.35 if r[1] < -0.4 else (-0.16 if r[1] > 0.6 else 0.1), False)
        if seg(x, y, (-7, 5.4), (-5.6, 1.6)) < 1.5:
            return (0.0, False)
        return None
    if kind == "eye":
        h = 5.0 * (1 - (x / 7.8) ** 2)
        if abs(x) > 7.8 or abs(y) > h:
            return None
        if h - abs(y) < 1.25:
            return (0.35 if y < 0 else -0.1, False)
        if abs(x) < 0.95 and abs(y) < 3.2 - abs(x) * 0.6:
            return (-0.9, True)
        if math.hypot(x, y) < 3.4:
            return (0.35 if x + y < 0 else 0.05, True)
        return (-0.72, False)


# 갈라진 자리: 세로 틈 / 가로 틈이 조각 쪽으로 파고든 깊이 (한가운데에서 바깥으로 간 거리 -> 칸)
def notch(d, k):
    prof = ((3, 0), (6, 1), (9, 0), (11, 1), (14, 2), (16, 1), (20, 0), (23, 1), (26, 0), (32, 1))
    i = int((d + (0, 5)[k]) % 32)
    return next(v for lim, v in prof if i < lim)


def art(it):
    """{(x, y): (색, 높이 1~3)} 조각 하나"""
    col, row = it["pos"]
    sx, sy = (1 if col == 0 else -1), (1 if row == 0 else -1)
    out, level = {}, {}
    for py in range(P):
        for px in range(P):
            gx, gy = px + col * P, py + row * P           # 인장 전체 좌표
            dx, dy = gx - C, gy - C
            d = math.hypot(dx, dy)
            if d > 31.4 or abs(dx) < 0.5 + notch(abs(dy), 0) or abs(dy) < 0.5 + notch(abs(dx), 1):
                continue
            light = -(dx + dy) / (d * 1.414 + 0.01)       # 왼쪽 위에서 오는 빛
            if d > 25.2:                                  # 바깥 테두리: 두 줄 테와 마디 판
                ang = math.degrees(math.atan2(abs(dy), abs(dx)))
                plate = min(abs(ang - a) for a in (22.5, 45, 67.5)) < 3.4
                if d > 30.3 or d < 26.2:
                    s = -0.55
                elif plate:
                    s = 0.42 + 0.2 * light
                elif d > 28.7:
                    s = 0.12 + 0.22 * light
                elif d > 27.7:
                    s = -0.32
                else:
                    s = 0.0 + 0.2 * light
                out[(px, py)], level[(px, py)] = shade(it["rim"], s), 3 if plate and 26.2 <= d <= 30.3 else 2
                continue
            m = abs(dx) + abs(dy)
            if m < 11.5:                                  # 한가운데 마름모 보석의 한 쪽
                if m > 9.4:
                    out[(px, py)], level[(px, py)] = shade(it["rim"], -0.1 + 0.3 * light), 2
                else:
                    f = 0.45 if abs(dy) > abs(dx) else 0.0
                    f += 0.22 * light + (0.25 if m < 3.5 else 0)
                    out[(px, py)], level[(px, py)] = shade(it["gem"], f - (0.45 if m > 8.4 else 0)), 3
                continue
            ex, ey = px - (P - 0.5 - 13.4 if col == 0 else 12.9), py - (P - 0.5 - 13.4 if row == 0 else 12.9)
            e = emblem(it["emblem"], ex, ey)
            if e:
                out[(px, py)] = shade(it["gem"] if e[1] else it["mark"], e[0])
                level[(px, py)] = 3
                continue
            s = -0.05 + 0.1 * light
            if d > 23.8:
                s = -0.45                                 # 테두리 안쪽 그늘
            elif 22.0 < d < 23.0:
                s = 0.2                                   # 얇은 안쪽 고리선
            elif m < 13.2:
                s = -0.4
            out[(px, py)], level[(px, py)] = shade(it["field"], s), 1
    # 부서진 가장자리: 갈라진 면은 어둡게, 그 안쪽 한 줄은 밝게
    for (px, py), c in list(out.items()):
        cutx, cuty = (px + sx, py) not in out, (px, py + sy) not in out
        d = math.hypot(px + col * P - C, py + row * P - C)
        if (cutx or cuty) and d < 30:
            out[(px, py)] = shade(c, -0.5)
            level[(px, py)] = min(level[(px, py)], 2)
    return out, level


def ramp(stops, t):
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            return mix(ca, cb, max(0, (t - a) / (b - a)))
    return stops[-1][1]


def galaxy_art():
    """온전한 인장: 테두리는 네 조각의 색이 이어지고, 안쪽에는 두 갈래 나선 은하가 돈다"""
    out, level = {}, {}
    corner = {(-1, -1): ITEMS[0], (1, -1): ITEMS[1], (-1, 1): ITEMS[2], (1, 1): ITEMS[3]}
    sky = [(0, (30, 24, 74)), (0.55, (24, 16, 58)), (1, (14, 10, 38))]
    arm = [(0, (255, 250, 226)), (0.22, (255, 214, 190)), (0.45, (240, 140, 222)), (0.72, (142, 118, 250)), (1, (70, 168, 246))]
    for py in range(2 * P):
        for px in range(2 * P):
            dx, dy = px - C, py - C
            d = math.hypot(dx, dy)
            if d > 31.4:
                continue
            light = -(dx + dy) / (d * 1.414 + 0.01)
            it = corner[(1 if dx > 0 else -1, 1 if dy > 0 else -1)]
            if d > 25.2:
                ang = math.degrees(math.atan2(abs(dy), abs(dx)))
                gem = abs(ang - 45) < 7 and 25.6 <= d
                plate = min(abs(ang - 22.5), abs(ang - 67.5), ang, 90 - ang) < 3.4
                rim = mix((206, 196, 226), it["rim"], 0.85)
                if gem:                                   # 귀퉁이마다 그 세계의 보석
                    s = -0.5 if abs(ang - 45) > 5.4 or d > 30.3 or d < 26.4 else 0.15 + 0.35 * light + (0.3 if d > 28.4 else 0)
                    out[(px, py)], level[(px, py)] = shade(it["gem"], s), 3
                    continue
                s = -0.55 if d > 30.3 or d < 26.2 else 0.5 + 0.2 * light if plate else \
                    0.18 + 0.22 * light if d > 28.7 else -0.3 if d > 27.7 else 0.05 + 0.2 * light
                out[(px, py)], level[(px, py)] = shade(rim, s), 3 if plate and 26.2 <= d <= 30.3 else 2
                continue
            t = d / 25.2
            c, h = ramp(sky, t), 1
            # 로그 나선 두 갈래: 바깥으로 갈수록 가늘고 푸르게
            turn = (math.degrees(math.atan2(dy, dx)) - 150 * math.log(max(d, 1.2))) % 180
            off = min(turn, 180 - turn) * math.pi / 180 * d * 0.5       # 갈래 가운데 줄까지 거리(칸)
            wide = 4.6 - 2.4 * t
            if d < 23.4 and off < wide:
                k = 1 - off / wide
                c, h = mix(c, ramp(arm, t), 0.45 + 0.55 * min(1, k * 1.5)), 3 if k > 0.35 else 2
            elif d < 23.4 and off < wide + 1.8:                          # 갈래 둘레의 옅은 빛
                c = mix(c, ramp(arm, min(1, t + 0.15)), 0.22)
            if d < 7.6:                                                  # 한가운데 빛 덩어리
                c, h = mix((255, 252, 236), (255, 196, 150), max(0, (d - 2.5) / 5.1)), 3
            if d > 23.8:
                c, h = shade(c, -0.45), 1
            out[(px, py)], level[(px, py)] = c, h
    return out, level


def image(it):
    from PIL import Image
    n = 2 * P if it is GALAXY else P
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    for p, c in (galaxy_art() if it is GALAXY else art(it))[0].items():
        im.putpixel(p, tuple(c) + (255,))
    return im


# ---------------------------------------------------------------- 3D 모델 (높이가 같은 칸을 네모로 묶는다)
HALF = {1: 0.75, 2: 1.15, 3: 1.5}     # 높이별 판 두께의 절반


def model(it):
    big = it is GALAXY
    _, level = galaxy_art() if big else art(it)
    n0 = 2 * P if big else P                              # 그림 크기, 한 칸은 16/n0
    k0 = 16 / n0
    half = {k: v / 2 for k, v in HALF.items()} if big else HALF      # 제단에서 두 배로 보이므로 두께는 같아진다
    left = dict(level)
    els = []
    r = lambda v: round(v, 3)
    for y in range(n0):
        for x in range(n0):
            if (x, y) not in left:
                continue
            h = left[(x, y)]
            w = 1
            while left.get((x + w, y)) == h:
                w += 1
            n = 1
            while all(left.get((x + i, y + n)) == h for i in range(w)):
                n += 1
            for i in range(w):
                for j in range(n):
                    del left[(x + i, y + j)]
            u0, v0, u1, v1 = x * k0, y * k0, (x + w) * k0, (y + n) * k0
            e = 0.02
            f = lambda *uv: {"uv": [r(a) for a in uv], "texture": "#0"}
            els.append({"from": [r(u0), r(16 - v1), r(8 - half[h])], "to": [r(u1), r(16 - v0), r(8 + half[h])], "faces": {
                "south": f(u0, v0, u1, v1), "north": f(u1, v0, u0, v1),
                "west": f(u0, v0, u0 + k0 - e, v1), "east": f(u1 - k0 + e, v0, u1, v1),
                "up": f(u0, v0, u1, v0 + k0 - e), "down": f(u0, v1 - k0 + e, u1, v1)}})
    return {"credit": "HoenGGI", "gui_light": "front", "texture_size": [n0, n0],
            "textures": {"0": f"{NS}:item/{it['id']}", "particle": f"{NS}:item/{it['id']}"},
            "elements": els,
            "display": {
                "gui": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
                "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
                "fixed": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
                "head": {"rotation": [0, 180, 0], "translation": [0, 13, 7], "scale": [1, 1, 1]},
                "thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 3, 1], "scale": [0.5, 0.5, 0.5]},
                "thirdperson_lefthand": {"rotation": [0, 0, 0], "translation": [0, 3, 1], "scale": [0.5, 0.5, 0.5]},
                "firstperson_righthand": {"rotation": [0, -70, 12], "translation": [-0.6, 4.2, 1.1], "scale": [0.45, 0.45, 0.45]},
                "firstperson_lefthand": {"rotation": [0, 110, -12], "translation": [-0.6, 4.2, 1.1], "scale": [0.45, 0.45, 0.45]}}}


# ---------------------------------------------------------------- 아이템
def components(it):
    g = lambda t, c="gray", i=False: {"text": t, "color": c, "italic": i}
    lore = [g("둥근 인장을 넷으로 쪼갠 조각 하나"),
            g("다른 세계의 조각과 맞물리는 자리가 있다")]
    if it is GALAXY:
        lore = [g("네 조각이 다시 하나가 된 둥근 인장"),
                g("태양 대신전의 은하 제단에 꽂을 수 있다")]
    return {
        "minecraft:item_model": f"{NS}:{it['id']}",
        "minecraft:custom_name": {"text": it["name"], "color": it["color"], "italic": False},
        "minecraft:lore": [
            g(f"차원의 조각 · {it['realm']}", it["color"]), g(""),
            *lore, g(""),
            g(it["desc"], "dark_gray", True)],
        "minecraft:enchantment_glint_override": False,
        "minecraft:max_stack_size": 64,
        "minecraft:rarity": "epic",
        "minecraft:custom_data": {"fragment": {"id": it["id"]}},
    }


def get(iid):
    return next(i for i in ITEMS + [GALAXY] if i["id"] == iid)


def loot_entry(iid, weight=1):
    """상자 보물 항목 (26.3 형식). /give 로 받은 것과 구성 요소가 같아서 겹쳐 쌓인다."""
    return {"type": "minecraft:item", "name": "minecraft:debug_stick", "weight": weight,
            "modifier": [{"type": "minecraft:set_components", "components": components(get(iid))}]}


def loot_pool(iid):
    """조각이 반드시 하나 나오는 묶음"""
    return {"rolls": 1, "entries": [loot_entry(iid)]}


def item_text(it):
    """명령어에 쓰는 아이템: minecraft:debug_stick[...]"""
    import mob_loot as ml
    return "minecraft:debug_stick[" + ",".join(f"{k}={ml.snbt(v)}" for k, v in components(it).items()) + "]"


def give_command(it):
    return "/give @s " + item_text(it)


# ---------------------------------------------------------------- 파일
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def preview(path):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 32)
    rgb = {"yellow": (255, 255, 85), "green": (85, 255, 85), "red": (255, 85, 85), "light_purple": (255, 85, 255)}
    img = Image.new("RGB", (1990, 640), (34, 32, 40))
    d = ImageDraw.Draw(img)
    for i, it in enumerate(ITEMS):
        c, r = i % 2, i // 2
        x, y = 40 + c * 400, 24 + r * 300
        d.rectangle((x, y, x + 219, y + 219), fill=(139, 139, 139), outline=(55, 55, 55), width=4)
        ic = image(it).resize((192, 192), Image.NEAREST)
        img.paste(ic, (x + 14, y + 14), ic)
        d.text((x, y + 230), it["name"], font=font, fill=rgb[it["color"]])
    for it in ITEMS:                                      # 가운데: 네 조각을 맞춘 모습
        c, r = it["pos"]
        ic = image(it).resize((256, 256), Image.NEAREST)
        img.paste(ic, (860 + c * 262, 40 + r * 262), ic)
    ic = image(GALAXY).resize((512, 512), Image.NEAREST)  # 오른쪽: 합쳐진 은하의 조각
    img.paste(ic, (1440, 43), ic)
    d.text((1580, 580), GALAXY["name"], font=font, fill=(85, 255, 255))
    img.save(path)


def main():
    rp = os.path.join(OUT, "resourcepack")
    if os.path.isdir(rp):
        shutil.rmtree(rp)
    write(os.path.join(rp, "pack.mcmeta"), json.dumps({"pack": {
        "description": "차원의 조각 (fragment:*)", "pack_format": 46,
        "supported_formats": {"min_inclusive": 46, "max_inclusive": 999}, "min_format": 46, "max_format": 999}},
        ensure_ascii=False, indent=2))
    for it in ITEMS + [GALAXY]:
        m = model(it)
        write(os.path.join(rp, f"assets/{NS}/items/{it['id']}.json"),
              json.dumps({"model": {"type": "minecraft:model", "model": f"{NS}:item/{it['id']}"}}, indent=2))
        write(os.path.join(rp, f"assets/{NS}/models/item/{it['id']}.json"), json.dumps(m, separators=(",", ":")))
        tex = os.path.join(rp, f"assets/{NS}/textures/item/{it['id']}.png")
        os.makedirs(os.path.dirname(tex), exist_ok=True)
        image(it).save(tex)
        print(it["name"], len(m["elements"]), "cubes")
    with zipfile.ZipFile(os.path.join(OUT, "차원의조각_리소스팩.zip"), "w") as z:
        for root, _, names in sorted(os.walk(rp)):
            for n in sorted(names):
                full = os.path.join(root, n)
                zi = zipfile.ZipInfo(os.path.relpath(full, rp).replace(os.sep, "/"), FIXED_TIME)
                zi.compress_type = zipfile.ZIP_DEFLATED
                with open(full, "rb") as f:
                    z.writestr(zi, f.read())
    preview(os.path.join(OUT, "preview.png"))
    write(os.path.join(OUT, "give_commands.txt"), "\n".join(give_command(it) for it in ITEMS + [GALAXY]))
    rows = "\n".join(f"| {it['name']} | {it['realm']} | {it['place']} | `{it['id']}` |" for it in ITEMS)
    gives = "\n\n".join(f"{it['name']}\n```\n{give_command(it)}\n```" for it in ITEMS + [GALAXY])
    write(os.path.join(OUT, "README.md"), f"""# 차원의 조각과 은하의 조각

![미리보기](preview.png)

둥근 인장 하나를 넷으로 쪼갠 조각 4종입니다. 세계마다 새로 생긴 유적의 **보물 상자에서 반드시 하나** 나옵니다.
2 x 2 로 놓으면 (천상·대지 / 업화·공허) 원이 맞춰집니다.

| 조각 | 세계 | 얻는 곳 | id |
|---|---|---|---|
{rows}

- 능력치는 없는 재료 아이템이고, 64개까지 겹쳐집니다.
- 구분 표시: `custom_data = {{fragment:{{id:"heaven"}}}}` (id 는 위 표). 은하의 조각은 `galaxy`. 제단이 이것으로 알아봅니다.
- 유적 설명: `structure-ruins/README.md`

## 은하의 조각

네 조각을 **태양 대신전 한가운데의 은하 제단**에 하나씩 꽂으면 하나로 합쳐집니다. 조합대에서는 만들 수 없습니다.
합쳐진 조각은 제단에 꽂힌 채로 돌고, 빈손으로 우클릭하면 빼서 가질 수 있습니다. 다시 꽂을 수도 있습니다.
제단 설명: `structure-sun-temple/README.md`

## 주는 방법 (오피)

`/무기 대지의조각`, `/무기 업화의조각`, `/무기 천상의조각`, `/무기 공허의조각` (한 번에 넷 다: `/무기 조각전부`), `/무기 은하의조각`

Skript 없이 (256자가 넘어서 명령 블록에):

{gives}

## 다시 만들기

`python3 custom-items/tools/fragments.py` -> 구조물 생성기 셋 -> `make_give.py` -> `downloads/make_downloads.py`
""")


if __name__ == "__main__":
    main()
