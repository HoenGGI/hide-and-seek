"""장갑 만들기: python3 custom-items/tools/gloves.py

평범한 검은 가죽 장갑 (한 쌍으로 만들어져 양손에 하나씩 낀다). 공격력이나 특수 능력은 없다.
왼손(보조 손)에 끼면 좌우를 뒤집은 모델을 써서 엄지가 몸 쪽에 온다.
주 손에 끼면 맨손으로 보기 때문에 무술(fist.sk) 기술은 그대로 나가고 수련치도 오른다.

만드는 것 (custom-items/gloves/)
  resourcepack/, 장갑_리소스팩.zip   3D 모델 (네임스페이스 gloves:)
  models/<id>.json, .png              Blockbench 로 열어 볼 수 있는 모델과 텍스처
  skript/gloves.sk                    /장갑 (재료 보기, 만들기, 오피 지급)
  README.md, give_commands.txt
  preview.png 는 렌더 스크립트가 따로 만든다

모델 자리: 바닐라는 손에 든 아이템의 원점을 손 앞면 가운데에 놓는다.
모델 좌표(0~16)로 손(4x4x4)은 x 6~10, y 4~8, z 8~12 이고 팔은 +Z 로 이어진다. 주먹 끝은 -Z, 손등은 +Y.
그래서 3인칭 변환은 그대로 두면 장갑이 플레이어 손을 감싼다.
"""

import json
import math
import os
import shutil
import sys
import zipfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mob_loot as ml   # noqa: E402  (snbt, 몹 재료 이름)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "custom-items", "gloves")
RP = os.path.join(OUT, "resourcepack")
NS = "gloves"
D = 2                                     # 모델 1칸당 텍스처 칸 수
FIXED_TIME = (2026, 1, 1, 0, 0, 0)

TIERS = {"일반": ("white", "&f"), "고급": ("green", "&a"), "희귀": ("aqua", "&b"),
         "영웅": ("light_purple", "&d"), "전설": ("gold", "&6")}
LOOT_NAME = {m[r][0]: m[r][1] for m in ml.MOBS for r in ("main", "core")}


# ---------------------------------------------------------------- 칠하기 도우미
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


def solid(k):
    return lambda *a: k


# ---------------------------------------------------------------- 가죽 장갑
# 색 이름: leather / leather_hi / leather_d / leather_dd / stitch / iron / iron_d
def l_hand(face, X, Y, Z, b):
    """손등과 손바닥을 덮는 가죽. 손등엔 손가락 쪽에서 손목 쪽으로 박음질 세 줄, 손바닥은 조금 어둡게."""
    x0, y0, z0, x1, y1, z1 = b
    if face == "down":
        return "leather_d"
    if face in ("north", "south"):
        return "leather"
    if face == "up":
        if any(near(X, x, 0.26) for x in (6.75, 8, 9.25)) and 8 < Z < 11:
            return "stitch"
        if min(X - x0, x1 - X) < 0.3:
            return "leather_d"
        return "leather_hi"
    if edge_dist(face, X, Y, Z, b) < 0.3:
        return "leather_d"
    return "leather"


def l_fingers(face, X, Y, Z, b):
    """주먹 쥔 손가락: 앞면에 손가락 사이 홈 세 줄과 마디 줄 하나."""
    if face == "north":
        if any(near(X, x, 0.26) for x in (6.8, 8, 9.2)):
            return "leather_dd"
        if near(Y, 6.25, 0.26):
            return "leather_d"
        return "leather_hi" if Y > 7.25 else "leather"
    if face == "up":
        return "leather_hi"
    return "leather_d" if face == "down" else "leather"


def l_thumb(face, X, Y, Z, b):
    return "leather_hi" if face == "up" else ("leather_d" if face in ("down", "west") else "leather")


def l_cuff(face, X, Y, Z, b):
    """손목: 끝에 어두운 단, 열린 쪽(south)은 안감."""
    x0, y0, z0, x1, y1, z1 = b
    if face == "south":
        if X < x0 + 0.6 or X > x1 - 0.6 or Y < y0 + 0.6 or Y > y1 - 0.6:
            return "leather_d"
        return "leather_dd"
    if face == "north":
        return "leather_d"
    if Z > z1 - 0.5:
        return "leather_d"
    return "leather_hi" if face == "up" else "leather"


def l_strap(face, X, Y, Z, b):
    """손목 띠: 어두운 가죽, 가장자리에 박음질 줄."""
    if face in ("north", "south"):
        return "leather_dd"
    if near(Z, b[2] + 0.12, 0.13) or near(Z, b[5] - 0.12, 0.13):
        return "leather_dd"
    return "leather_d"


def l_buckle(face, X, Y, Z, b):
    return "iron" if face == "up" else "iron_d"


# 손(x 6~10, y 4~8, z 8~12)에 딱 붙게 작게: 손보다 0.25칸만 크고, 손목은 짧게
LEATHER_PARTS = [
    ("hand",    (5.75, 3.75, 7.5),  (10.25, 8.25, 12),    l_hand),
    ("fingers", (5.8, 4.0, 7.0),    (10.2, 8.1, 7.5),     l_fingers),
    ("thumb",   (5.3, 4.3, 7.75),   (5.75, 6.0, 9.5),     l_thumb),
    ("cuff",    (5.5, 3.5, 12),     (10.5, 8.5, 14),      l_cuff),
    ("strap",   (5.4, 3.4, 12.4),   (10.6, 8.6, 13.1),    l_strap),
    ("buckle",  (7.5, 8.6, 12.35),  (8.5, 8.8, 13.15),    l_buckle),
]
# 검은 가죽. 박음질은 회색 줄, 버클은 은색
LEATHER_PAL = {
    "leather": (42, 42, 46), "leather_hi": (64, 64, 70), "leather_d": (28, 28, 32), "leather_dd": (16, 16, 18),
    "stitch": (108, 108, 116), "iron": (200, 202, 208), "iron_d": (132, 134, 142),
}

# ---------------------------------------------------------------- 백열 권갑
# 색 이름: plate / plate_hi / plate_d / seam / trim / trim_hi / trim_d / wrap / wrap_hi / wrap_d
def g_wrap(face, X, Y, Z, b):
    """손을 감싼 판: 옆면은 흰 판(아래 가장자리 어둡게, 손등 판과 같은 자리에 이음매 한 줄),
    손바닥(아래)은 검은 천에 팔 방향으로 감은 줄."""
    x0, y0, z0, x1, y1, z1 = b
    if face in ("north", "south"):
        return "wrap_d"
    if face == "down":
        return "wrap_d" if ((Z - z0) % 1.5) < 0.5 else "wrap"
    if face in ("east", "west"):
        if Y < y0 + 0.6:
            return "wrap"
        if Y < y0 + 0.9:
            return "plate_d"
        if near(Z, 9.6, 0.22):
            return "seam"
        return "plate_hi" if Y > y1 - 0.8 else "plate"
    return "plate_hi"


def g_knuckle(face, X, Y, Z, b):
    """너클 판: 앞면에 손가락 사이 세로 홈 세 줄, 위 가장자리는 밝게."""
    if face == "north":
        if any(near(X, x, 0.26) for x in (6.75, 8, 9.25)) and Y < 7.0:
            return "seam"
        if Y > 7.9:
            return "plate_hi"
        return "plate" if Y > 4.5 else "plate_d"
    if face == "down":
        return "plate_d"
    if edge_dist(face, X, Y, Z, b) < 0.3:
        return "plate_d"
    return "plate_hi" if face == "up" else "plate"


def g_bar(face, X, Y, Z, b):
    """너클 위를 가로지르는 금 띠 (한 줄)."""
    if face == "north":
        return "trim_hi" if Y > (b[1] + b[4]) / 2 else "trim"
    return "trim_hi" if face == "up" else "trim_d"


def g_back(face, X, Y, Z, b):
    """손등 판: 금 테두리, 손목 쪽으로 겹친 판 이음매 한 줄."""
    if face == "up":
        if edge_dist(face, X, Y, Z, b) < 0.35:
            return "trim"
        if near(Z, 9.6, 0.22):
            return "seam"
        return "plate_hi"
    return "trim_d" if face != "down" else "plate_d"


def g_crest(face, X, Y, Z, b):
    """손등 가운데 솟은 등줄 (손가락 쪽 끝이 밝다)."""
    if face == "north":
        return "trim_hi"
    if face == "up":
        return "trim_hi" if Z < b[2] + 0.8 else "trim"
    return "trim_d"


def g_thumb(face, X, Y, Z, b):
    if face == "up":
        return "plate_hi"
    return "plate_d" if face in ("down", "west", "south") else "plate"


def g_cuff(face, X, Y, Z, b):
    """손목 보호대: 장갑 쪽과 끝 쪽에 금 띠 두 줄, 사이는 흰 판."""
    x0, y0, z0, x1, y1, z1 = b
    if face in ("north", "south"):
        return "plate_d"
    if Z < z0 + 0.45:
        return "trim"
    if near(Z, z1 - 0.7, 0.2):
        return "trim_d"
    if face == "down":
        return "plate_d"
    lo, hi = ((x0, x1) if face in ("up", "down") else (y0, y1))
    v = X if face in ("up", "down") else Y
    if min(v - lo, hi - v) < 0.35:
        return "plate_d"
    return "plate_hi" if face == "up" else "plate"


def g_rim(face, X, Y, Z, b):
    """손목 끝 금테. 열린 쪽(south)은 검은 안감."""
    x0, y0, z0, x1, y1, z1 = b
    if face == "south":
        if X < x0 + 0.6 or X > x1 - 0.6 or Y < y0 + 0.6 or Y > y1 - 0.6:
            return "trim"
        return "wrap_d"
    return "trim_hi" if face == "up" else "trim"


GAUNTLET_PARTS = [
    ("wrap",    (5.6, 3.6, 7.25),   (10.4, 8.4, 12),      g_wrap),
    ("knuckle", (5.5, 4.0, 6.5),    (10.5, 8.6, 7.25),    g_knuckle),
    ("bar",     (5.7, 6.9, 6.0),    (10.3, 8.0, 6.5),     g_bar),
    ("back",    (5.9, 8.4, 7.25),   (10.1, 8.9, 11.5),    g_back),
    ("crest",   (7.6, 8.9, 7.75),   (8.4, 9.35, 11.0),    g_crest),
    ("thumb",   (5.1, 4.2, 7.75),   (5.6, 6.1, 9.75),     g_thumb),
    ("cuff",    (5.3, 3.3, 12),     (10.7, 8.7, 14.25),   g_cuff),
    ("rim",     (5.1, 3.1, 14.25),  (10.9, 8.9, 14.8),    g_rim),
]
# 흰 강철 판에 옅은 금 띠, 밑에 검은 천
GAUNTLET_PAL = {
    "plate": (222, 225, 232), "plate_hi": (250, 250, 253), "plate_d": (172, 178, 192), "seam": (116, 122, 140),
    "trim": (230, 194, 108), "trim_hi": (255, 234, 166), "trim_d": (172, 132, 62),
    "wrap": (52, 50, 58), "wrap_hi": (74, 72, 82), "wrap_d": (32, 30, 36),
}

# need: [("v", Skript 아이템 이름, 보이는 이름, 개수) | ("l", 전리품 아이디, 개수)]
# fx: 무술(fist.sk)이 읽는 값. gloves.sk 가 {-glove::fx::<장갑 이름>::<값>} 으로 정하고, fist.sk 는 손에 든 것의 이름으로 찾는다
#   skillmul  무술 기술 피해 배수     cdmul  무술 기술 쿨타임 배수     strike  강타(3번째 주먹) 피해 더 (Skript 하트 단위)
GLOVES = [
    dict(id="leather_glove", name="검은 가죽 장갑", tier="일반", pal=LEATHER_PAL, parts=LEATHER_PARTS, dmg=0,
         need=[("v", "leather", "가죽", 3), ("v", "string", "실", 1), ("v", "black dye", "검은색 염료", 1)],
         pair=2, alias=["가죽장갑", "검은장갑"],
         abil=[], fx={},
         desc="손에 꼭 맞는 검은 가죽 장갑. 양손에 하나씩 낀다"),
    dict(id="white_gauntlet", name="백열 권갑", tier="영웅", pal=GAUNTLET_PAL, parts=GAUNTLET_PARTS, dmg=4,
         need=[("v", "iron block", "철 블록", 2), ("v", "gold ingot", "금 주괴", 4), ("l", "mammoth_tusk", 2),
               ("l", "grizzly_claw", 2), ("l", "trex_heart", 1)],
         pair=2, alias=["권갑", "백열", "주먹무기"],
         abil=["무술 기술 피해 +25%", "무술 기술 쿨타임 -15%", "강타(3번째 주먹) 피해 +3"],
         fx={"skillmul": 1.25, "cdmul": 0.85, "strike": 1.5},
         desc="흰 강철 판에 금 띠를 두른 무술가의 권갑. 하얀 기를 실어 친다"),
]
ATTR_TEXT = {"knockback_resistance": "밀쳐내기 저항 +{p}%", "burning_time": "불에 타는 시간 {p}%",
             "movement_speed": "이동 속도 +{p}%"}
ATTR_OP = {"knockback_resistance": "add_value", "burning_time": "add_value", "movement_speed": "add_multiplied_base"}


def need_text(g):
    out = []
    for n in g["need"]:
        if n[0] == "v":
            out.append(f"{n[2]} {n[3]}")
        else:
            out.append(f"{LOOT_NAME[n[1]]} {n[2]}")
    return ", ".join(out)


# ---------------------------------------------------------------- 모델
def face_dims(frm, to):
    dx, dy, dz = (to[i] - frm[i] for i in range(3))
    return {"north": (dx, dy), "south": (dx, dy), "east": (dz, dy), "west": (dz, dy),
            "up": (dx, dz), "down": (dx, dz)}


def texel_point(face, a, c, frm, to):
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


def mirror_parts(parts):
    """왼손용: x 를 8 기준으로 뒤집는다. 칠하기는 뒤집기 전 자리의 색을 그대로 쓴다 (동쪽·서쪽 면도 바꿈)."""
    out = []
    for part in parts:
        name, frm, to, paint = part[:4]
        box = (*frm, *to)
        swap = {"east": "west", "west": "east"}

        def mp(face, X, Y, Z, b, paint=paint, box=box):
            return paint(swap.get(face, face), 16 - X, Y, Z, box)
        out.append((name, (16 - to[0], frm[1], frm[2]), (16 - frm[0], to[1], to[2]), mp))
    return out


def build(g, parts=None):
    parts = parts or g["parts"]
    for T in (64, 128):
        img = Image.new("RGBA", (T, T), (0, 0, 0, 0))
        px = img.load()
        cx = cy = row_h = 0
        elements = []
        ok = True
        for part in parts:
            name, frm, to, paint = part[:4]
            faces = {}
            for face, (fw, fh) in face_dims(frm, to).items():
                w, h = max(1, round(fw * D)), max(1, round(fh * D))
                if cx + w > T:
                    cx, cy, row_h = 0, cy + row_h, 0
                if cy + h > T:
                    ok = False
                    break
                for y in range(h):
                    for x in range(w):
                        P = texel_point(face, (x + 0.5) / w, (y + 0.5) / h, frm, to)
                        px[cx + x, cy + y] = g["pal"][paint(face, *P, (*frm, *to))] + (255,)
                s = 16 / T
                faces[face] = {"uv": [cx * s, cy * s, (cx + w) * s, (cy + h) * s], "texture": "#0"}
                cx += w
                row_h = max(row_h, h)
            if not ok:
                break
            el = {"name": name, "from": list(frm), "to": list(to), "faces": faces}
            if len(part) > 4:
                el["rotation"] = part[4]
            elements.append(el)
        if ok:
            return img, elements
    raise SystemExit(f"{g['id']}: 텍스처가 모자랍니다")


GUI_ROT = [25, 140, -20]


def rot_xyz(p, r):
    x, y, z = p
    ax, ay, az = (math.radians(v) for v in r)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    return x, y, z


def fit(parts, rot, half):
    pts = []
    for part in parts:
        frm, to = part[1], part[2]
        for i in range(8):
            c = [(to if i >> k & 1 else frm)[k] - 8 for k in range(3)]
            pts.append(rot_xyz(c, rot))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    s = min(1.6, half / max(max(xs) - cx, max(ys) - cy))
    return round(s, 3), [round(-cx * s, 2), round(-cy * s, 2), 0]


def display(parts):
    gs, gt = fit(parts, GUI_ROT, 7.0)
    fs, ft = fit(parts, [0, 180, 0], 6.5)
    return {
        "thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
        "firstperson_righthand": {"rotation": [15, 25, 5], "translation": [-3.5, 5, -1], "scale": [0.8, 0.8, 0.8]},
        "gui": {"rotation": GUI_ROT, "translation": gt, "scale": [gs] * 3},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.6, 0.6, 0.6]},
        "fixed": {"rotation": [0, 180, 0], "translation": ft, "scale": [fs] * 3},
        "head": {"rotation": [0, 0, 0], "translation": [0, 6, 0], "scale": [1, 1, 1]},
    }


# ---------------------------------------------------------------- 아이템
def stat_list(g):
    out = [f"공격력 +{g['dmg']}"] if g["dmg"] else []
    return out + [ATTR_TEXT[x].format(p=round(v * 100)) for x, v in g.get("attrs", [])]


def lore(g):
    color, _ = TIERS[g["tier"]]
    t = lambda s, c="gray", **k: dict({"text": s, "color": c, "italic": False}, **k)   # noqa: E731
    dot = lambda s, c: {"text": "", "italic": False, "extra": [t("  · ", "dark_gray"), t(s, c)]}   # noqa: E731
    out = [t(f"{g['tier']} 등급 · 장갑", color), t(""), t("주 손에 끼어도 맨손과 같다 (무술 기술도 그대로)", "gray")]
    if stat_list(g):
        out += [t(""), t("능력치", "gold", bold=True)] + [dot(x, "white") for x in stat_list(g)]
    if g["abil"]:
        out += [t(""), t("고유 능력", "gold", bold=True)] + [dot(x, "aqua") for x in g["abil"]]
    out += [t(""), t(g["desc"], "gray", italic=True)]
    return out


def components(g):
    color, _ = TIERS[g["tier"]]
    c = {
        "minecraft:item_model": f"{NS}:{g['id']}",
        "minecraft:custom_name": {"text": g["name"], "color": color, "italic": False},
        "minecraft:lore": lore(g),
        "minecraft:enchantment_glint_override": False,
        "minecraft:max_stack_size": 1,
    }
    mods = []
    if g["dmg"]:
        mods.append({"type": "minecraft:attack_damage", "amount": float(g["dmg"]), "operation": "add_value",
                     "slot": "mainhand", "id": "minecraft:base_attack_damage"})
    for a, v in g.get("attrs", []):
        mods.append({"type": f"minecraft:{a}", "amount": v, "operation": ATTR_OP[a], "slot": "mainhand",
                     "id": f"{NS}:{a}"})
    if mods:
        c["minecraft:attribute_modifiers"] = mods
        c["minecraft:tooltip_display"] = {"hidden_components": ["minecraft:attribute_modifiers"]}
    c["minecraft:custom_data"] = {"glove": {"id": g["id"]}}
    return c


def give_body(g):
    comps = ",".join(f"{k}={ml.snbt(v)}" for k, v in components(g).items())
    return f"minecraft:debug_stick[{comps}]"


def sk_text(s):
    return s.replace('"', '""').replace("%", "%%")


# ---------------------------------------------------------------- Skript
def skript():
    L = []
    a = L.append
    a("# 장갑 (Skript 2.17 이상, Paper 26.3). custom-items/tools/gloves.py 가 만든다. 직접 고치지 말고 그쪽을 고치세요.")
    a("# 넣을 곳: plugins/Skript/scripts/gloves.sk  ->  /sk reload gloves")
    a("# 모양은 장갑 리소스팩(gloves:*) 이 있어야 보인다.")
    a("#")
    a("# 장갑은 주 손에 끼어도 맨손으로 보므로 무술(fist.sk) 기술이 그대로 나간다.")
    a("# (fist.sk, race.sk 가 설명 첫 줄 '<등급> 등급 · 장갑' 으로 알아본다)")
    a("# 무술에 붙는 능력은 {-glove::fx::<장갑 이름>::<값>} 으로 정하고 fist.sk 가 손에 든 장갑 이름으로 읽는다.")
    a("#   skillmul 기술 피해 배수, cdmul 쿨타임 배수, strike 강타 피해 더 (하트 단위)")
    a("#")
    a("#   /장갑                       장갑 목록")
    a("#   /장갑 <이름>                재료 보기")
    a("#   /장갑 <이름> 만들기         만들기 (작업대 근처에서, 재료는 인벤토리에서 빠진다)")
    a("#   /장갑 <이름> 줘 [플레이어]  (오피) 재료 없이 주기")
    a("")
    a("options:")
    a("\t# 작업대 몇 칸 안에서만 만들 수 있나 (0 이면 아무 데서나)")
    a("\ttable_radius: 5")
    a("")
    a("on load:")
    a("\tdelete {-glove::*}")
    for g in GLOVES:
        k = g["id"]
        a(f'\tadd "{k}" to {{-glove::list::*}}')
        a(f'\tset {{-glove::title::{k}}} to "{g["name"]}"')
        a(f'\tset {{-glove::color::{k}}} to "{TIERS[g["tier"]][1]}"')
        for nm in [g["name"].replace(" ", "")] + g.get("alias", []):
            a(f'\tset {{-glove::key::{nm}}} to "{k}"')
        a(f'\tset {{-glove::needtext::{k}}} to "{sk_text(need_text(g))}"')
        a(f'\tset {{-glove::desc::{k}}} to "{sk_text(g["desc"])}"')
        if stat_list(g) or g["abil"]:
            a(f'\tset {{-glove::abiltext::{k}}} to "{sk_text(", ".join(stat_list(g) + g["abil"]))}"')
        for fk, fv in g["fx"].items():
            a(f'\tset {{-glove::fx::{g["name"]}::{fk}}} to {fv}')
    a("")
    a("# 입력한 이름(띄어쓰기 없어도 됨) -> 장갑 아이디, 없으면 \"\"")
    a("function gloveFind(t: text) :: text:")
    a('\treplace all " " with "" in {_t}')
    a("\tif {-glove::key::%{_t}%} is set:")
    a("\t\treturn {-glove::key::%{_t}%}")
    a("\tif {-glove::title::%{_t}%} is set:")
    a("\t\treturn {_t}")
    a('\treturn ""')
    a("")
    a("# 몹 재료 세기 / 빼기: 바탕이 debug_stick 이고 이름이 같은 것 (몹 갑옷과 같은 방법)")
    a("function gloveLootCount(p: player, name: text) :: number:")
    a("\tset {_n} to 0")
    a("\tloop items in {_p}'s inventory:")
    a("\t\tif loop-item is a debug stick:")
    a("\t\t\tif uncolored name of loop-item is {_name}:")
    a("\t\t\t\tadd item amount of loop-item to {_n}")
    a("\treturn {_n}")
    a("")
    a("function gloveLootTake(p: player, name: text, n: number):")
    a("\tset {_left} to {_n}")
    a("\tloop items in {_p}'s inventory:")
    # 조건 줄만 쓰면 맞지 않는 첫 칸에서 함수 전체가 멈추므로 if 로 감싼다
    a("\t\tif {_left} > 0:")
    a("\t\t\tif loop-item is a debug stick:")
    a("\t\t\t\tif uncolored name of loop-item is {_name}:")
    a("\t\t\t\t\tset {_a} to min(item amount of loop-item, {_left})")
    a("\t\t\t\t\tset {_one} to 1 of loop-item")
    a("\t\t\t\t\tremove {_a} of {_one} from {_p}'s inventory")
    a("\t\t\t\t\tremove {_a} from {_left}")
    a("")
    a("function gloveCanMake(p: player, k: text) :: boolean:")
    for g in GLOVES:
        a(f'\tif {{_k}} is "{g["id"]}":')
        for n in g["need"]:
            if n[0] == "v":
                a(f"\t\tif {{_p}} does not have {n[3]} {n[1]}:")
            else:
                a(f'\t\tif gloveLootCount({{_p}}, "{LOOT_NAME[n[1]]}") < {n[2]}:')
            a("\t\t\treturn false")
        a("\t\treturn true")
    a("\treturn false")
    a("")
    a("function gloveTake(p: player, k: text):")
    for g in GLOVES:
        a(f'\tif {{_k}} is "{g["id"]}":')
        for n in g["need"]:
            if n[0] == "v":
                a(f"\t\tremove {n[3]} {n[1]} from {{_p}}'s inventory")
            else:
                a(f'\t\tgloveLootTake({{_p}}, "{LOOT_NAME[n[1]]}", {n[2]})')
    a("")
    a("function gloveGive(p: player, k: text):")
    for g in GLOVES:
        a(f'\tif {{_k}} is "{g["id"]}":')
        a(f'\t\texecute console command "give %{{_p}}% {sk_text(give_body(g))} {g.get("pair", 1)}"')
    a("")
    a("function gloveNearTable(p: player) :: boolean:")
    a("\tif {@table_radius} <= 0:")
    a("\t\treturn true")
    a("\tloop blocks in radius {@table_radius} around {_p}:")
    a("\t\tif loop-block is a crafting table:")
    a("\t\t\treturn true")
    a("\treturn false")
    a("")
    a("command /장갑 [<text>] [<text>] [<player>]:")
    a("\taliases: /gloves")
    a("\ttrigger:")
    a("\t\tif arg-1 is not set:")
    a('\t\t\tsend "&6&l[장갑] &f손에 끼는 장갑 &7(이름을 누르면 재료 보기)" to sender')
    a("\t\t\tloop {-glove::list::*}:")
    a("\t\t\t\tset {_k} to loop-value")
    a('\t\t\t\tsend formatted "<cmd:/장갑 %{_k}%><tooltip:%{-glove::needtext::%{_k}%}%>%{-glove::color::%{_k}%}%%{-glove::title::%{_k}%}%<reset> &8- &7%{-glove::desc::%{_k}%}%" to sender')
    a("\t\t\tstop")
    a("\t\tset {_k} to gloveFind(arg-1)")
    a("\t\tset {_act} to arg-2")
    a("\t\t# '/장갑 백열 권갑' 처럼 이름을 띄어 쓴 경우: 두 낱말을 붙여 이름으로 본다")
    a("\t\tif arg-2 is set:")
    a('\t\t\tif gloveFind("%arg-1%%arg-2%") is not "":')
    a('\t\t\t\tset {_k} to gloveFind("%arg-1%%arg-2%")')
    a("\t\t\t\tdelete {_act}")
    a('\t\tif {_k} is "":')
    a('\t\t\tsend "&c[장갑] 그런 장갑이 없어요: %arg-1% &7(/장갑 으로 목록 보기)" to sender')
    a("\t\t\tstop")
    a("\t\tif {_act} is not set:")
    a('\t\t\tsend "%{-glove::color::%{_k}%}%&l%{-glove::title::%{_k}%}% &7- %{-glove::desc::%{_k}%}%" to sender')
    a('\t\t\tsend "&7주 손에 끼어도 맨손과 같아요 (무술 기술도 그대로)." to sender')
    a("\t\t\tif {-glove::abiltext::%{_k}%} is set:")
    a('\t\t\t\tsend "&d능력: &f%{-glove::abiltext::%{_k}%}%" to sender')
    a('\t\t\tsend "&e재료: &f%{-glove::needtext::%{_k}%}% &7(작업대 근처에서)" to sender')
    a("\t\t\tif sender is a player:")
    a('\t\t\t\tsend formatted "<cmd:/장갑 %{_k}% 만들기><tooltip:작업대 근처에서 누르기><yellow><u>[만들기]</u>" to sender')
    a("\t\t\tstop")
    a('\t\tif {_act} is "줘" or "give" or "주기":')
    a('\t\t\tif sender does not have permission "customitems.give":')
    a('\t\t\t\tsend "&c[장갑] 오피만 재료 없이 받을 수 있어요." to sender')
    a("\t\t\t\tstop")
    a("\t\t\tset {_p} to arg-3")
    a("\t\t\tif {_p} is not set:")
    a("\t\t\t\tif sender is a player:")
    a("\t\t\t\t\tset {_p} to player")
    a("\t\t\t\telse:")
    a('\t\t\t\t\tsend "&c받을 플레이어를 적어 주세요." to sender')
    a("\t\t\t\t\tstop")
    a("\t\t\tgloveGive({_p}, {_k})")
    a('\t\t\tsend "&6[장갑] &f%{_p}%에게 %{-glove::title::%{_k}%}% 한 쌍을 줬어요." to sender')
    a("\t\t\tstop")
    a('\t\tif {_act} is not "만들기":')
    a('\t\t\tif {_act} is not "make":')
    a('\t\t\t\tsend "&c[장갑] 할 수 있는 것: 만들기, 줘 &7(예: /장갑 %{_k}% 만들기)" to sender')
    a("\t\t\t\tstop")
    a("\t\tif sender is not a player:")
    a('\t\t\tsend "&c[장갑] 만들기는 플레이어만 할 수 있어요." to sender')
    a("\t\t\tstop")
    a("\t\tif gloveNearTable(player) is false:")
    a('\t\t\tsend "&c[장갑] 작업대 근처({@table_radius}칸 안)에서 만들 수 있어요." to player')
    a("\t\t\tstop")
    a("\t\tif gloveCanMake(player, {_k}) is false:")
    a('\t\t\tsend "&c[장갑] 재료가 모자라요: &f%{-glove::needtext::%{_k}%}%" to player')
    a("\t\t\tstop")
    a("\t\tgloveTake(player, {_k})")
    a("\t\tgloveGive(player, {_k})")
    a('\t\tplay sound "item.armor.equip_leather" with volume 1 and pitch 1 at player')
    a('\t\tsend "&6[장갑] %{-glove::color::%{_k}%}%%{-glove::title::%{_k}%}%&f 한 쌍을 만들었어요! &7하나는 보조 손(F키)에 끼우세요." to player')
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- README
def readme():
    w = []
    a = w.append
    a("# 장갑 (무술용 주먹 장비)")
    a("")
    a("![미리보기](preview.png)")
    a("")
    a("장갑은 **주 손에 끼어도 맨손으로 봅니다.** 그래서 무술(`../fist/`) 기술이 그대로 나가고 수련치도 오릅니다.")
    a("한 번 만들면 **한 쌍(2개)**이 나와서, 하나는 주 손, 하나는 보조 손(왼손)에 끼면 양손에 다 보입니다.")
    a("왼손에 낄 때는 좌우를 뒤집은 모델을 써서 엄지가 몸 쪽에 옵니다 (아이템 정의의 `display_context`로 고름).")
    a("")
    a("| 장갑 | 등급 | 능력 | 재료 |")
    a("|---|---|---|---|")
    for g in GLOVES:
        ab = ", ".join(stat_list(g) + g["abil"]) or "없음 (평범한 장갑)"
        a(f"| **{g['name']}** | {g['tier']} | {ab} | {need_text(g)} |")
    a("")
    a("- **검은 가죽 장갑**: 손에 꼭 맞는 검은 가죽, 손등의 회색 박음질 세 줄, 손목의 어두운 띠와 작은 은색 버클.")
    a("- **백열 권갑**: 무술가용 주먹 무기. 흰 강철 너클 판(손가락 사이 홈 세 줄) 위로 금 띠 한 줄, "
      "금 테두리 손등 판과 가운데 솟은 등줄, 금 띠 두 줄 두른 손목 보호대. 밑에는 검은 천 장갑.")
    a("  - 공격력 +4는 맨손 공격력(1)과 무술 수련 보너스(최대 +8)에 더해집니다.")
    a("  - 무술 기술 피해 +25%는 돌진 정권, 어퍼컷, 진각, 백열권에 붙습니다 (극복의 힘 3배와도 곱해짐).")
    a("  - 쿨타임 -15%는 경지(`realm/`)의 쿨타임 감소와 곱해집니다.")
    a("  - 무술 능력은 `fist.sk`가 손에 든 장갑의 **이름**으로 찾습니다. 모루 등으로 이름을 바꾸면 능력이 사라집니다.")
    a("")
    a("## 만들기: `/장갑`")
    a("")
    a("`skript/gloves.sk`를 `plugins/Skript/scripts/`에 넣고 `/sk reload gloves`. 무술 능력을 쓰려면 `fist.sk`도 새 것으로 바꿔야 합니다.")
    a("")
    a("| 명령어 | 하는 일 |")
    a("|---|---|")
    a("| `/장갑` | 장갑 목록 |")
    a("| `/장갑 백열권갑` | 재료와 능력 보기. 아래 [만들기]를 눌러도 됩니다 |")
    a("| `/장갑 백열권갑 만들기` | 작업대 5칸 안에서 한 쌍 만들기 (재료가 인벤토리에서 빠짐) |")
    a("| `/장갑 백열권갑 줘 [플레이어]` | 오피: 재료 없이 한 쌍 주기 (`/무기 백열 권갑`도 됨) |")
    a("")
    a("이름은 띄어쓰기 없이 써도 됩니다. 백열 권갑은 `/장갑 권갑`, 검은 가죽 장갑은 `/장갑 가죽장갑`으로도 찾습니다.")
    a("몹 재료(매머드 엄니, 회색곰 발톱, 폭군의 심장)는 몹 전리품 아이템을 그대로 씁니다.")
    a("")
    a("## 아이템 받기 (바닐라 명령어)")
    a("")
    a("바탕 아이템은 `debug_stick`입니다 (조합법에 안 쓰이고 서바이벌에서 써도 아무 일이 없음).")
    a("")
    a("```")
    for g in GLOVES:
        a(f"/give @s {give_body(g)} {g.get('pair', 1)}")
    a("```")
    a("")
    a("## 파일")
    a("")
    a("| 파일 | 설명 |")
    a("|---|---|")
    a("| `장갑_리소스팩.zip` | 리소스팩 (`assets/gloves/...`). 통합 리소스팩에도 들어 있습니다 |")
    a("| `skript/gloves.sk` | `/장갑`, 무술 능력 값 |")
    a("| `models/*.json`, `.png` | Blockbench로 열어 볼 수 있는 모델과 텍스처 |")
    a("| `preview.png` | 미리보기 (인벤토리, 3인칭, 1인칭, 가까이) |")
    a("")
    a("모두 `../tools/gloves.py`가 만듭니다. 색, 능력, 재료를 바꾸려면 그 파일의 `GLOVES`와 팔레트를 고치고 다시 실행하세요.")
    a("")
    a("> 게임 안에서 직접 테스트하지 않았습니다. 미리보기는 모델 파일을 바닐라 방식대로 렌더링한 것입니다.")
    return "\n".join(w) + "\n"


# ---------------------------------------------------------------- 저장
def zip_dir(src, dst):
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in sorted(os.walk(src)):
            for n in sorted(names):
                full = os.path.join(root, n)
                zi = zipfile.ZipInfo(os.path.relpath(full, src).replace(os.sep, "/"), FIXED_TIME)
                zi.compress_type = zipfile.ZIP_DEFLATED
                with open(full, "rb") as f:
                    zf.writestr(zi, f.read())


def main():
    if os.path.isdir(RP):
        shutil.rmtree(RP)
    mdir = os.path.join(OUT, "models")
    if os.path.isdir(mdir):
        shutil.rmtree(mdir)
    os.makedirs(mdir)
    os.makedirs(os.path.join(OUT, "skript"), exist_ok=True)
    os.makedirs(RP)
    with open(os.path.join(RP, "pack.mcmeta"), "w", encoding="utf-8") as f:
        json.dump({"pack": {"description": "장갑 장비 (gloves:*)", "pack_format": 46,
                            "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
                            "min_format": 46, "max_format": 999}}, f, ensure_ascii=False, indent=2)
    for g in GLOVES:
        k = g["id"]
        # 오른손용 모델과, 왼손(보조 손)에 낄 때 쓰는 좌우를 뒤집은 모델 (엄지가 몸 쪽에 오게)
        for name, parts in ((k, g["parts"]), (k + "_left", mirror_parts(g["parts"]))):
            img, elements = build(g, parts)
            model = {"textures": {"0": f"{NS}:item/{name}", "particle": f"{NS}:item/{name}"}, "gui_light": "side",
                     "display": display(g["parts"]), "elements": elements}
            full = os.path.join(RP, f"assets/{NS}/models/item/{name}.json")
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                json.dump(model, f, ensure_ascii=False, indent=1)
            tex = os.path.join(RP, f"assets/{NS}/textures/item/{name}.png")
            os.makedirs(os.path.dirname(tex), exist_ok=True)
            img.save(tex)
            with open(os.path.join(mdir, f"{name}.json"), "w", encoding="utf-8") as f:
                json.dump(dict(model, textures={"0": name, "particle": name}), f, ensure_ascii=False, indent=1)
            img.save(os.path.join(mdir, f"{name}.png"))
            print(f"{name}: {len(elements)} elements, texture {img.size[0]}")
        # 아이템 정의: 왼손에 들었을 때(1인칭·3인칭)만 왼손용 모델
        item = {"model": {"type": "minecraft:select", "property": "minecraft:display_context",
                          "cases": [{"when": ["thirdperson_lefthand", "firstperson_lefthand"],
                                     "model": {"type": "minecraft:model", "model": f"{NS}:item/{k}_left"}}],
                          "fallback": {"type": "minecraft:model", "model": f"{NS}:item/{k}"}}}
        full = os.path.join(RP, f"assets/{NS}/items/{k}.json")
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=1)
    zip_dir(RP, os.path.join(OUT, "장갑_리소스팩.zip"))
    with open(os.path.join(OUT, "skript", "gloves.sk"), "w", encoding="utf-8") as f:
        f.write(skript())
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme())
    with open(os.path.join(OUT, "give_commands.txt"), "w", encoding="utf-8") as f:
        for g in GLOVES:
            f.write(f"# {g['name']} ({g['tier']}, 한 쌍)\n/give @s {give_body(g)} {g.get('pair', 1)}\n\n")


if __name__ == "__main__":
    main()
