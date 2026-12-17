"""장갑 장비 만들기: python3 custom-items/tools/gloves.py

주먹에 끼는 장갑 5가지. 무술(fist.sk)을 쓰는 사람의 무기다.
장갑을 주 손에 끼면 맨손으로 치는 것과 같아서 무술 기술이 그대로 나가고, 장갑마다 공격력과 고유 능력이 붙는다.
(무술 기술은 인간만. 다른 종족이 끼면 공격력과 고유 능력만 받는다)

  일반  수련 붕대        공격력 +1, 무술 수련치가 50% 확률로 1 더
  고급  강철 건틀릿      공격력 +2, 밀쳐내기 저항, 연타 강타 피해 +6
  희귀  맹수 발톱 장갑   공격력 +3, 30% 할퀴기 (출혈: 0.5초마다 피해 2씩 3번)
  영웅  화산 건틀릿      공격력 +4, 때리면 불, 불붙은 적에게 피해 +2, 무술 기술 피해 +25%
  전설  천상의 권갑      공격력 +5, 무술 기술 쿨타임 -20%, 기술 피해 +20%, 백열권 +5타, 강타하면 체력 회복

만드는 것 (custom-items/gloves/)
  resourcepack/, 장갑_리소스팩.zip   3D 모델 (네임스페이스 gloves:)
  models/<id>.json, .png              Blockbench 로 열어 볼 수 있는 모델과 텍스처
  skript/gloves.sk                    /장갑 (목록, 재료, 만들기), 고유 능력. fist.sk 가 읽는 값도 여기서 정한다
  README.md, give_commands.txt
  preview.png 는 렌더 스크립트가 따로 만든다

모델 자리 (예전 gauntlet.py 와 같다): 바닐라는 손에 든 아이템의 원점을 손 앞면 가운데에 놓는다.
모델 좌표(0~16)로 손(4x4x4)은 x 6~10, y 4~8, z 8~12 이고 팔은 +Z 로 이어진다. 주먹 끝(너클)은 -Z, 손등은 +Y.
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
import mob_loot as ml   # noqa: E402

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


# ---------------------------------------------------------------- 판금 장갑 (강철, 화산, 천상이 같이 쓴다)
# 색 이름: plate / plate_hi / plate_d / seam(판 사이 줄) / trim / trim_hi / trim_d / gem / gem_hi / gem_d / pad / pad_d
def p_glove(face, X, Y, Z, b):
    """손을 덮는 판: 팔 방향(Z)으로 겹친 판. 손바닥(아래)은 안감."""
    x0, y0, z0, x1, y1, z1 = b
    if face == "down":
        return "pad_d" if near(Z, 9.75, 0.26) else "pad"
    if face in ("north", "south"):
        return "plate"
    side = X if face == "up" else Y
    lo, hi = (x0, x1) if face == "up" else (y0, y1)
    if min(side - lo, hi - side) < 0.3:
        return "plate_d"
    if near(Z, 9.25, 0.26):
        return "seam"
    if near(Z, 9.75, 0.26):
        return "plate_hi"
    return "plate"


def p_knuckle(face, X, Y, Z, b):
    """너클 판: 손가락 네 개 마디로 나뉜 두꺼운 판."""
    if face == "north":
        if Y < 4.5:
            return "plate_d"
        if Y < 6.5 and any(near(X, x, 0.26) for x in (6.75, 8, 9.25)):
            return "seam"
        return "plate_hi" if Y > 7.75 else "plate"
    if edge_dist(face, X, Y, Z, b) < 0.3:
        return "plate_d"
    return "plate_hi" if face == "up" else "plate"


def p_stud(face, X, Y, Z, b):
    return "trim_hi" if face == "north" and Y > (b[1] + b[4]) / 2 else ("trim" if face in ("north", "up") else "trim_d")


def p_back(face, X, Y, Z, b):
    """손등 판: 테두리 안쪽은 밝은 판."""
    if face == "up":
        return "trim" if edge_dist(face, X, Y, Z, b) < 0.5 else "plate_hi"
    return "trim_d"


def p_gem(face, X, Y, Z, b):
    x0, y0, z0, x1, y1, z1 = b
    if face == "up":
        if X < x0 + 0.6 and Z < z0 + 0.6:
            return "gem_hi"
        return "gem_d" if X > x1 - 0.5 or Z > z1 - 0.5 else "gem"
    return "gem_d"


def p_cuff(face, X, Y, Z, b):
    """손목 보호대: 장갑 쪽에 테 띠, 각 면 가운데에 리벳 한 줄."""
    if face in ("north", "south"):
        return "plate_d"
    if Z < 12.5:
        return "trim_d" if Z < 12.25 else "trim"
    if near(Z, 13.75, 0.3):
        mid = (b[0] + b[3]) / 2 if face in ("up", "down") else (b[1] + b[4]) / 2
        if near(X if face in ("up", "down") else Y, mid, 0.3):
            return "trim_hi"
    return "plate_d" if edge_dist(face, X, Y, Z, b) < 0.4 else "plate"


def p_rim(face, X, Y, Z, b):
    """손목 끝 테. 열린 쪽(south)은 안감이 보인다."""
    if face == "south":
        x0, y0, z0, x1, y1, z1 = b
        if X < x0 + 0.6 or X > x1 - 0.6 or Y < y0 + 0.6 or Y > y1 - 0.6:
            return "trim"
        return "pad_d" if 6 <= X <= 10 and 4 <= Y <= 8 else "pad"
    return "trim_hi" if face == "up" else "trim"


def p_spike(face, X, Y, Z, b):
    """화산 돌기: 앞쪽 끝은 달아오른 색, 나머지는 현무암."""
    if face == "north":
        return "gem_hi"
    if Z < b[2] + 0.5:
        return "gem"
    return "plate_hi" if face == "up" else "plate_d"


def p_ridge(face, X, Y, Z, b):
    """천상: 너클 위를 가로지르는 금 띠."""
    if face == "north":
        return "trim_hi"
    return "trim" if face == "up" else "trim_d"


def p_feather(face, X, Y, Z, b):
    """천상 날개깃: 흰 깃에 가운데 금빛 깃대 한 줄, 끝으로 갈수록 옅은 회색 줄."""
    x0, y0, z0, x1, y1, z1 = b
    if face in ("east", "west"):
        mid = (y0 + y1) / 2
        if near(Y, mid, 0.26) and Z < z1 - 0.6:
            return "trim"
        if Z > z1 - 1.0:
            return "plate_d"
        return "plate_hi" if Y > mid else "plate"
    return "plate_d"


def plate_parts(knuckle_top):
    parts = [
        ("glove",   (5.5, 3.5, 7),    (10.5, 8.5, 12),      p_glove),
        ("knuckle", (5.5, 4, 6.25),   (10.5, 8.75, 7),      p_knuckle),
        ("back",    (6, 8.5, 7.75),   (10, 9.25, 11.5),     p_back),
        ("gem",     (7.25, 9.25, 9),  (8.75, 9.75, 10.5),   p_gem),
        ("cuff",    (5, 3, 12),       (11, 9, 15),          p_cuff),
        ("rim",     (4.75, 2.75, 15), (11.25, 9.25, 15.75), p_rim),
    ]
    return parts + knuckle_top


STEEL_STUDS = [(f"stud{i}", (x, 6.5, 5.5), (x + 1, 7.75, 6.25), p_stud) for i, x in enumerate((5.6, 6.9, 8.1, 9.4))]

VOLCANO_SPIKES = []
for i, x in enumerate((5.75, 7.4, 9.05)):
    VOLCANO_SPIKES.append((f"spike{i}", (x, 6.4, 5.5), (x + 1.2, 7.9, 6.25), p_spike))
    VOLCANO_SPIKES.append((f"spike{i}_tip", (x + 0.3, 6.8, 4.5), (x + 0.9, 7.5, 5.5), p_spike))

CELESTIAL_TOP = [("ridge", (5.6, 7.75, 5.75), (10.4, 8.6, 6.5), p_ridge)]
# 손목 양옆 작은 날개 (깃 세 장씩, 뒤로 갈수록 위로 휘게 X 축으로 22.5도)
for side, (xa, xb) in (("r", (11.0, 11.5)), ("l", (4.5, 5.0))):
    for j, (y0, y1, z0, z1) in enumerate(((5.0, 6.25, 12.75, 16.0), (6.25, 7.5, 13.0, 16.75), (7.5, 8.75, 13.25, 17.25))):
        CELESTIAL_TOP.append((f"wing_{side}{j}", (xa, y0, z0), (xb, y1, z1), p_feather,
                              {"angle": -22.5, "axis": "x", "origin": [8, 6, 13]}))


# ---------------------------------------------------------------- 수련 붕대
def w_wrap(face, X, Y, Z, b):
    """흰 천을 감은 띠: 팔을 따라 일정한 간격의 가로 줄 (한 바퀴마다 겹친 자리)."""
    if face in ("north", "south"):
        return "cloth" if face == "north" else "cloth_d"
    if ((Z - b[2]) % 1.25) < 0.45:
        return "cloth_d"
    return "cloth_hi" if face == "up" else ("cloth_dd" if face == "down" else "cloth")


def w_pad(face, X, Y, Z, b):
    """너클을 두껍게 감은 부분: 가로 줄 두 개."""
    if face == "north":
        if near(Y, 5.6, 0.26) or near(Y, 7.1, 0.26):
            return "cloth_d"
        return "cloth_hi"
    return "cloth_hi" if face == "up" else "cloth"


def w_tape(face, X, Y, Z, b):
    """손목의 붉은 띠."""
    if face == "up":
        return "red_hi"
    return "red" if face != "down" else "red_d"


def w_tail(face, X, Y, Z, b):
    """늘어진 끈 끝: 끝에 붉은 줄."""
    if Z > b[5] - 0.6:
        return "red"
    return "cloth_d" if face == "down" else "cloth"


WRAP_PARTS = [
    ("wrap",  (5.75, 3.75, 7.25), (10.25, 8.25, 12),  w_wrap),
    ("pad",   (5.6, 4.25, 6.5),   (10.4, 8.5, 7.25),  w_pad),
    ("wrist", (5.6, 3.6, 12),     (10.4, 8.4, 14.5),  w_wrap),
    ("tape",  (5.45, 3.45, 12.5), (10.55, 8.55, 13.25), w_tape),
    ("tail",  (9.0, 2.9, 13.5),   (10.0, 3.45, 16.5), w_tail),
]


# ---------------------------------------------------------------- 맹수 발톱 장갑
def b_fur(face, X, Y, Z, b):
    """털가죽: 팔 방향(Z)으로 난 털결 줄."""
    x0, y0, z0, x1, y1, z1 = b
    if face == "down":
        return "leather"
    if face in ("north", "south"):
        return "fur_d"
    across = X if face in ("up", "down") else Y
    k = int(math.floor((across - (x0 if face in ("up", "down") else y0)) * 2)) % 3
    if k == 0:
        return "fur_d"
    return "fur_hi" if k == 1 and face == "up" else "fur"


def b_strap(face, X, Y, Z, b):
    """가죽 띠: 가장자리 어둡게."""
    if edge_dist(face, X, Y, Z, b) < 0.3:
        return "leather_d"
    return "leather"


def b_claw(face, X, Y, Z, b):
    """뼈 발톱: 아래는 어둡고, 끝 조각은 더 어둡다."""
    if b[5] - b[2] < 1.0:          # 끝 조각
        return "bone_dd" if face != "up" else "bone_d"
    if face == "down":
        return "bone_d"
    return "bone_hi" if face == "up" else "bone"


def b_fang(face, X, Y, Z, b):
    return "bone_hi" if face == "up" else ("bone" if Y > (b[1] + b[4]) / 2 else "bone_d")


BEAST_PARTS = [
    ("glove",   (5.5, 3.5, 7),     (10.5, 8.5, 12),       b_fur),
    ("knuckle", (5.4, 4.0, 6.25),  (10.6, 8.75, 7),       b_strap),
    ("strap",   (5.9, 8.5, 8.5),   (10.1, 8.9, 9.75),     b_strap),
    ("cuff",    (4.75, 2.75, 12),  (11.25, 9.25, 14.75),  b_fur),
    ("band",    (4.6, 2.6, 12.4),  (11.4, 9.4, 13.1),     b_strap),
    ("fang",    (7.55, 9.4, 12.45), (8.45, 10.75, 13.0),  b_fang),
]
for i, x in enumerate((5.85, 7.55, 9.25)):       # 너클 앞 뼈 발톱 세 개, 아래로 휜다
    BEAST_PARTS += [
        (f"claw{i}",   (x, 6.0, 4.75),        (x + 0.9, 7.4, 6.25),       b_claw),
        (f"claw{i}_m", (x + 0.1, 5.3, 3.5),   (x + 0.8, 6.6, 4.75),       b_claw),
        (f"claw{i}_t", (x + 0.2, 4.5, 2.75),  (x + 0.7, 5.5, 3.5),        b_claw),
    ]


# ---------------------------------------------------------------- 장갑 목록
STEEL_PAL = {
    "plate": (150, 158, 172), "plate_hi": (196, 204, 216), "plate_d": (104, 110, 126), "seam": (66, 70, 84),
    "trim": (228, 184, 92), "trim_hi": (250, 222, 140), "trim_d": (170, 124, 56),
    "gem": (196, 36, 58), "gem_hi": (255, 128, 136), "gem_d": (118, 18, 38),
    "pad": (104, 70, 48), "pad_d": (66, 44, 32),
}
VOLCANO_PAL = {
    "plate": (66, 61, 70), "plate_hi": (98, 90, 100), "plate_d": (42, 38, 46), "seam": (255, 122, 30),
    "trim": (228, 104, 28), "trim_hi": (255, 196, 84), "trim_d": (150, 54, 22),
    "gem": (255, 140, 40), "gem_hi": (255, 226, 132), "gem_d": (196, 66, 20),
    "pad": (52, 40, 36), "pad_d": (34, 26, 24),
}
CELESTIAL_PAL = {
    "plate": (230, 232, 238), "plate_hi": (252, 252, 255), "plate_d": (186, 192, 206), "seam": (232, 190, 78),
    "trim": (240, 198, 80), "trim_hi": (255, 234, 152), "trim_d": (184, 138, 48),
    "gem": (118, 184, 236), "gem_hi": (214, 242, 255), "gem_d": (66, 124, 188),
    "pad": (204, 210, 226), "pad_d": (166, 174, 196),
}
WRAP_PAL = {
    "cloth": (226, 220, 204), "cloth_hi": (246, 242, 230), "cloth_d": (184, 174, 154), "cloth_dd": (160, 150, 132),
    "red": (178, 40, 44), "red_hi": (214, 72, 70), "red_d": (120, 24, 30),
}
BEAST_PAL = {
    "fur": (122, 94, 70), "fur_hi": (152, 122, 94), "fur_d": (88, 66, 50),
    "leather": (70, 48, 36), "leather_d": (44, 30, 24),
    "bone": (230, 220, 194), "bone_hi": (248, 242, 224), "bone_d": (184, 170, 140), "bone_dd": (120, 108, 92),
}

# need: [("v", Skript 아이템 이름, 보이는 이름, 개수) | ("l", 전리품 아이디, 개수)]
# fx: fist.sk 와 이 스크립트가 읽는 값
#   xpchance  수련치가 1 더 오를 확률     strike  연타 강타 피해 더 (체력 칸 x2 가 아니라 Skript 하트 단위)
#   skillmul  무술 기술 피해 배수          cdmul   무술 기술 쿨타임 배수
#   hits      백열권 난타 횟수 더           heal    강타할 때 회복 (하트 단위)
GLOVES = [
    dict(id="training_wraps", name="수련 붕대", tier="일반", pal=WRAP_PAL, parts=WRAP_PARTS, dmg=1,
         need=[("v", "string", "실", 4), ("v", "white wool", "흰색 양털", 2), ("v", "leather", "가죽", 1)],
         abil=["무술 수련치가 50% 확률로 1 더 오른다"],
         fx={"xpchance": 0.5},
         desc="주먹을 처음 단련할 때 손에 감는 천"),
    dict(id="steel_gauntlet", name="강철 건틀릿", tier="고급", pal=STEEL_PAL, parts=plate_parts(STEEL_STUDS), dmg=2,
         attrs=[("knockback_resistance", 0.1)],
         need=[("v", "iron ingot", "철 주괴", 6), ("v", "gold ingot", "금 주괴", 2), ("v", "leather", "가죽", 2),
               ("v", "redstone", "레드스톤 가루", 1)],
         abil=["무술 연타의 강타(3번째 주먹) 피해 +6"],
         fx={"strike": 3},
         desc="금테 두른 손등 판과 금 돌기가 박힌 너클"),
    dict(id="beast_claw", name="맹수 발톱 장갑", tier="희귀", pal=BEAST_PAL, parts=BEAST_PARTS, dmg=3,
         need=[("l", "grizzly_fur", 3), ("l", "grizzly_claw", 2), ("l", "snowleopard_fang", 1)],
         abil=["때릴 때 30% 확률로 할퀴기: 0.5초마다 피해 2씩 3번 (출혈)"],
         fx={},
         desc="회색곰 털가죽에 발톱 세 개를 박았다. 손목엔 눈표범 송곳니"),
    dict(id="volcano_gauntlet", name="화산 건틀릿", tier="영웅", pal=VOLCANO_PAL, parts=plate_parts(VOLCANO_SPIKES),
         dmg=4, attrs=[("burning_time", -0.5)],
         need=[("l", "volcano_shell", 3), ("l", "salamander_gland", 2), ("l", "salamander_slime", 4)],
         abil=["때린 적에게 3초 동안 불을 붙인다", "이미 불붙은 적은 피해 +2", "무술 기술 피해 +25%"],
         fx={"skillmul": 1.25},
         desc="판 사이 틈으로 용암이 비친다"),
    dict(id="celestial_gauntlet", name="천상의 권갑", tier="전설", pal=CELESTIAL_PAL, parts=plate_parts(CELESTIAL_TOP),
         dmg=5, attrs=[("movement_speed", 0.05)],
         need=[("l", "seraph_feather", 4), ("l", "halo_shard", 1), ("l", "skylion_heart", 1), ("l", "cloud_crystal", 2)],
         abil=["무술 기술 쿨타임 -20%", "무술 기술 피해 +20%", "오의 · 백열권 난타 +5번", "강타(3번째 주먹)할 때 체력 2 회복"],
         fx={"skillmul": 1.2, "cdmul": 0.8, "hits": 5, "heal": 1},
         desc="천국의 수호자가 끼던 권갑. 손목에 작은 날개가 달렸다"),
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


def build(g):
    for T in (64, 128):
        img = Image.new("RGBA", (T, T), (0, 0, 0, 0))
        px = img.load()
        cx = cy = row_h = 0
        elements = []
        ok = True
        for part in g["parts"]:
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
def lore(g):
    color, _ = TIERS[g["tier"]]
    t = lambda s, c="gray", **k: dict({"text": s, "color": c, "italic": False}, **k)   # noqa: E731
    dot = lambda s, c: {"text": "", "italic": False, "extra": [t("  · ", "dark_gray"), t(s, c)]}   # noqa: E731
    out = [t(f"{g['tier']} 등급 · 장갑", color), t("")]
    out.append(t("주 손에 끼면 맨손처럼 무술 기술이 나간다", "gray"))
    out.append(t(""))
    out.append(t("능력치", "gold", bold=True))
    out.append(dot(f"공격력 +{g['dmg']}", "white"))
    for a, v in g.get("attrs", []):
        out.append(dot(ATTR_TEXT[a].format(p=round(v * 100)), "white"))
    out.append(t(""))
    out.append(t("고유 능력", "gold", bold=True))
    for a in g["abil"]:
        out.append(dot(a, "aqua"))
    out.append(t(""))
    out.append(t(g["desc"], "gray", italic=True))
    return out


def components(g):
    color, _ = TIERS[g["tier"]]
    mods = [{"type": "minecraft:attack_damage", "amount": float(g["dmg"]), "operation": "add_value",
             "slot": "mainhand", "id": "minecraft:base_attack_damage"}]
    for a, v in g.get("attrs", []):
        mods.append({"type": f"minecraft:{a}", "amount": v, "operation": ATTR_OP[a], "slot": "mainhand",
                     "id": f"{NS}:{a}"})
    return {
        "minecraft:item_model": f"{NS}:{g['id']}",
        "minecraft:custom_name": {"text": g["name"], "color": color, "italic": False},
        "minecraft:lore": lore(g),
        "minecraft:enchantment_glint_override": g["tier"] == "전설",
        "minecraft:max_stack_size": 1,
        "minecraft:attribute_modifiers": mods,
        "minecraft:tooltip_display": {"hidden_components": ["minecraft:attribute_modifiers"]},
        "minecraft:custom_data": {"glove": {"id": g["id"]}},
    }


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
    a("# 모양은 장갑 리소스팩(gloves:*), 재료 일부는 몹 전리품(loot:*) 이다.")
    a("#")
    a("# 장갑을 주 손에 끼면 맨손으로 치는 것과 같다: 무술(fist.sk) 기술이 그대로 나가고 수련치도 오른다.")
    a("# 무술 기술은 인간만 쓴다 (race.sk). 다른 종족이 끼면 공격력과 고유 능력만 받는다.")
    a("#")
    a("#   /장갑                       장갑 목록 (누르면 재료와 능력 보기)")
    a("#   /장갑 <이름>                재료와 능력")
    a("#   /장갑 <이름> 만들기         만들기 (대장장이 작업대 근처에서, 재료는 인벤토리에서 빠진다)")
    a("#   /장갑 <이름> 줘 [플레이어]  (오피) 재료 없이 주기")
    a("#")
    a("# 무술(fist.sk)이 읽는 값: {-glove::<값>::<uuid>} (5틱마다, 손에 든 것을 바꿀 때 다시 정한다)")
    a("#   xpchance 수련치 1 더 오를 확률, strike 강타 피해 더, skillmul 기술 피해 배수, cdmul 기술 쿨타임 배수,")
    a("#   hits 백열권 난타 더, heal 강타할 때 회복 (하트 단위)")
    a("")
    a("options:")
    a("\t# 대장장이 작업대 몇 칸 안에서만 만들 수 있나 (0 이면 아무 데서나)")
    a("\ttable_radius: 5")
    a("\t# 맹수 발톱 장갑 할퀴기 확률(%)")
    a("\tclaw_chance: 30")
    a("\t# 화산 건틀릿 불 붙이는 시간")
    a("\tburn_time: 3 seconds")
    a("")
    a("# ---------------------------------------------------------------- 장갑 정보")
    a("on load:")
    a("\tdelete {-glove::list::*}")
    for g in GLOVES:
        k = g["id"]
        a(f'\tadd "{k}" to {{-glove::list::*}}')
        a(f'\tset {{-glove::title::{k}}} to "{g["name"]}"')
        a(f'\tset {{-glove::color::{k}}} to "{TIERS[g["tier"]][1]}"')
        a(f'\tset {{-glove::tier::{k}}} to "{g["tier"]}"')
        a(f'\tset {{-glove::byname::{g["name"]}}} to "{k}"')
        a(f'\tset {{-glove::key::{g["name"].replace(" ", "")}}} to "{k}"')
        a(f'\tset {{-glove::needtext::{k}}} to "{sk_text(need_text(g))}"')
        stats = [f"공격력 +{g['dmg']}"] + [ATTR_TEXT[x].format(p=round(v * 100)) for x, v in g.get("attrs", [])]
        a(f'\tset {{-glove::stattext::{k}}} to "{sk_text(", ".join(stats))}"')
        for i, ab in enumerate(g["abil"], 1):
            a(f'\tset {{-glove::abil::{k}::{i}}} to "{sk_text(ab)}"')
    a("")
    a("# 아이템이 어느 장갑인지 (이름과 '<등급> 등급 · 장갑' 설명 줄로 알아본다). 장갑이 아니면 \"\"")
    a("function gloveKind(i: item) :: text:")
    a("\tset {_n} to uncolored name of {_i}")
    a("\tif {_n} is not set:")
    a('\t\treturn ""')
    a("\tset {_k} to {-glove::byname::%{_n}%}")
    a("\tif {_k} is not set:")
    a('\t\treturn ""')
    a("\tloop lore of {_i}:")
    a('\t\tif uncolored loop-value is "%{-glove::tier::%{_k}%}% 등급 · 장갑":')
    a("\t\t\treturn {_k}")
    a('\treturn ""')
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
    a("\t\t{_left} > 0")
    a("\t\tloop-item is a debug stick")
    a("\t\tuncolored name of loop-item is {_name}")
    a("\t\tset {_a} to min(item amount of loop-item, {_left})")
    a("\t\tset {_one} to 1 of loop-item")
    a("\t\tremove {_a} of {_one} from {_p}'s inventory")
    a("\t\tremove {_a} from {_left}")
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
        a(f'\t\texecute console command "give %{{_p}}% {sk_text(give_body(g))}"')
    a("")
    a("function gloveNearTable(p: player) :: boolean:")
    a("\tif {@table_radius} <= 0:")
    a("\t\treturn true")
    a("\tloop blocks in radius {@table_radius} around {_p}:")
    a("\t\tif loop-block is a smithing table:")
    a("\t\t\treturn true")
    a("\treturn false")
    a("")
    a("function gloveInfo(s: command sender, k: text):")
    a('\tsend "%{-glove::color::%{_k}%}%&l%{-glove::title::%{_k}%}% &7(%{-glove::tier::%{_k}%}% 등급 장갑)" to {_s}')
    a('\tsend "&6능력치: &f%{-glove::stattext::%{_k}%}%" to {_s}')
    a('\tsend "&6고유 능력:" to {_s}')
    a("\tloop {-glove::abil::%{_k}%::*}:")
    a('\t\tsend "&8  · &b%loop-value%" to {_s}')
    a('\tsend "&e재료: &f%{-glove::needtext::%{_k}%}%" to {_s}')
    a("\tif {_s} is a player:")
    a('\t\tsend formatted "<cmd:/장갑 %{_k}% 만들기><tooltip:대장장이 작업대 근처에서 누르기><yellow><u>[만들기]</u>" to {_s}')
    a("")
    a("command /장갑 [<text>] [<text>] [<player>]:")
    a("\taliases: /gloves, /장갑제작")
    a("\ttrigger:")
    a("\t\tif arg-1 is not set:")
    a('\t\t\tsend "&6&l[장갑] &f주먹에 끼는 장비 &7(이름을 누르면 재료와 능력 보기, 대장장이 작업대 근처에서 만들기)" to sender')
    a("\t\t\tloop {-glove::list::*}:")
    a("\t\t\t\tset {_k} to loop-value")
    a('\t\t\t\tsend formatted "<cmd:/장갑 %{_k}%><tooltip:%{-glove::needtext::%{_k}%}%>%{-glove::color::%{_k}%}%%{-glove::title::%{_k}%}%<reset> &8- &7%{-glove::stattext::%{_k}%}%, %{-glove::abil::%{_k}%::1}%" to sender')
    a('\t\t\tsend "&7/장갑 <이름> 으로 재료 보기, /장갑 <이름> 만들기 로 만들기" to sender')
    a("\t\t\tstop")
    a("\t\tset {_k} to gloveFind(arg-1)")
    a('\t\tif {_k} is "":')
    a('\t\t\tsend "&c[장갑] 그런 장갑이 없어요: %arg-1% &7(/장갑 으로 목록 보기)" to sender')
    a("\t\t\tstop")
    a("\t\tif arg-2 is not set:")
    a("\t\t\tgloveInfo(sender, {_k})")
    a("\t\t\tstop")
    a('\t\tif arg-2 is "줘" or "give" or "주기":')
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
    a('\t\t\tsend "&6[장갑] &f%{_p}%에게 %{-glove::title::%{_k}%}%을(를) 줬어요." to sender')
    a("\t\t\tstop")
    a("\t\tif sender is not a player:")
    a('\t\t\tsend "&c[장갑] 만들기는 플레이어만 할 수 있어요." to sender')
    a("\t\t\tstop")
    a("\t\tif gloveNearTable(player) is false:")
    a('\t\t\tsend "&c[장갑] 대장장이 작업대 근처({@table_radius}칸 안)에서 만들 수 있어요." to player')
    a("\t\t\tstop")
    a("\t\tif gloveCanMake(player, {_k}) is false:")
    a('\t\t\tsend "&c[장갑] 재료가 모자라요: &f%{-glove::needtext::%{_k}%}%" to player')
    a("\t\t\tstop")
    a("\t\tgloveTake(player, {_k})")
    a("\t\tgloveGive(player, {_k})")
    a('\t\tplay sound "block.smithing_table.use" with volume 1 and pitch 1 at player')
    a('\t\tsend "&6[장갑] %{-glove::color::%{_k}%}%%{-glove::title::%{_k}%}%&f을(를) 만들었어요! &7주 손에 끼고 싸우세요." to player')
    a("")
    a("# ---------------------------------------------------------------- 무술이 읽는 값")
    a("function gloveRefresh(p: player):")
    a("\tset {_id} to uuid of {_p}")
    a("\tset {_k} to gloveKind(tool of {_p})")
    a('\tset {_old} to {-glove::cur::%{_id}%} ? ""')
    a("\tif {_old} is {_k}:")
    a("\t\tstop")
    keys = ["xpchance", "strike", "skillmul", "cdmul", "hits", "heal"]
    a("\t" + "\n\t".join(f"delete {{-glove::{x}::%{{_id}}%}}" for x in keys))
    a('\tif {_k} is "":')
    a("\t\tdelete {-glove::cur::%{_id}%}")
    a("\t\tstop")
    a("\tset {-glove::cur::%{_id}%} to {_k}")
    for g in GLOVES:
        if not g["fx"]:
            continue
        a(f'\tif {{_k}} is "{g["id"]}":')
        for x, v in g["fx"].items():
            a(f"\t\tset {{-glove::{x}::%{{_id}}%}} to {v}")
    a("")
    a("every 5 ticks:")
    a("\tloop all players:")
    a("\t\tgloveRefresh(loop-player)")
    a("")
    a("on tool change:")
    a("\twait 1 tick")
    a("\tplayer is online")
    a("\tgloveRefresh(player)")
    a("")
    a("on quit:")
    a("\tloop " + ", ".join(f'"{x}"' for x in keys + ["cur"]) + ":")
    a("\t\tdelete {-glove::%loop-value%::%uuid of player%}")
    a("")
    a("# ---------------------------------------------------------------- 때릴 때 (고유 능력)")
    a("on damage:")
    a("\tattacker is a player")
    a("\tvictim is not attacker")
    a("\tvictim is not an armor stand")
    a("\tdamage cause is attack or sweep attack")
    a("\tset {_p} to attacker")
    a("\tset {_k} to gloveKind(tool of {_p})")
    a('\t{_k} is not ""')
    a('\tif {_k} is "beast_claw":')
    a("\t\tif chance of {@claw_chance}%:")
    a("\t\t\tgloveBleed({_p}, victim)")
    a('\telse if {_k} is "volcano_gauntlet":')
    a("\t\tif victim is burning:")
    a("\t\t\tadd 1 to damage")
    a("\t\tignite victim for {@burn_time}")
    a('\t\texecute console command "execute at %uuid of victim% run particle minecraft:flame ~ ~1 ~ 0.3 0.4 0.3 0.03 12"')
    a('\t\texecute console command "execute at %uuid of victim% run particle minecraft:lava ~ ~1 ~ 0.2 0.3 0.2 0 2"')
    a('\telse if {_k} is "celestial_gauntlet":')
    a('\t\texecute console command "execute at %uuid of victim% run particle minecraft:end_rod ~ ~1 ~ 0.25 0.4 0.25 0.04 6"')
    a("")
    a("# 할퀴기: 0.5초마다 피해 2 (1하트) 씩 3번, 붉은 출혈 입자")
    a("function gloveBleed(p: player, e: living entity):")
    a('\texecute console command "execute at %uuid of {_e}% run particle minecraft:sweep_attack ~ ~1 ~ 0.1 0.1 0.1 0 1"')
    a('\texecute console command "execute as %uuid of {_p}% at @s run playsound minecraft:entity.ravager.attack player @a ~ ~ ~ 0.6 1.6"')
    a("\tloop 3 times:")
    a("\t\twait 10 ticks")
    a("\t\tif {_e} is not alive:")
    a("\t\t\tstop")
    a("\t\tset invulnerability time of {_e} to 0 ticks")
    a("\t\tdamage {_e} by 1")
    a('\t\texecute console command "execute at %uuid of {_e}% run particle minecraft:dust{color:[0.62,0.04,0.06],scale:1.2} ~ ~1 ~ 0.25 0.45 0.25 0 10"')
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- README
def readme():
    w = []
    a = w.append
    a("# 장갑 장비")
    a("")
    a("![미리보기](preview.png)")
    a("")
    a("주먹에 끼는 장갑 5가지입니다. **주 손에 끼면 맨손으로 치는 것과 같아서** 무술(`../fist/`) 기술이 그대로 나가고,")
    a("수련치도 오르고, 장갑마다 공격력과 고유 능력이 붙습니다.")
    a("무술 기술은 인간만 쓸 수 있으니(`race/`), 다른 종족이 끼면 공격력과 고유 능력만 받습니다.")
    a("")
    a("공격 속도는 맨손 그대로(빠름)이고, 피해 숫자는 체력 칸 기준입니다 (피해 2 = 하트 1개).")
    a("")
    a("| 등급 | 장갑 | 능력치 | 고유 능력 | 재료 |")
    a("|---|---|---|---|---|")
    for g in GLOVES:
        stats = [f"공격력 +{g['dmg']}"] + [ATTR_TEXT[x].format(p=round(v * 100)) for x, v in g.get("attrs", [])]
        a(f"| {g['tier']} | **{g['name']}** | {', '.join(stats)} | {'<br>'.join(g['abil'])} | {need_text(g)} |")
    a("")
    a("- 맨손 공격력은 1이라서 공격력 +3 장갑이면 한 대에 4입니다. 여기에 인간 맨손 +2, 무술 수련 단계마다 +2가 더해집니다.")
    a("- 강타 = 무술의 연타에서 3번째 주먹. 기술 = 돌진 정권, 어퍼컷, 진각, 백열권.")
    a("- 모양: 수련 붕대는 사선으로 감은 흰 천과 붉은 손목 띠, 강철 건틀릿은 금테 판과 붉은 보석, 맹수 발톱 장갑은 털가죽과 뼈 발톱 세 개,")
    a("  화산 건틀릿은 판 사이로 용암이 비치는 현무암 판과 앞으로 솟은 돌기, 천상의 권갑은 흰 판과 금 띠, 손목 양옆의 작은 날개.")
    a("- 왼손에도 끼면 양손에 다 보입니다 (능력은 주 손 장갑만).")
    a("")
    a("## 만들기: `/장갑`")
    a("")
    a("`skript/gloves.sk`를 `plugins/Skript/scripts/`에 넣고 `/sk reload gloves`.")
    a("")
    a("| 명령어 | 하는 일 |")
    a("|---|---|")
    a("| `/장갑` | 장갑 목록 (이름을 누르면 재료와 능력) |")
    a("| `/장갑 <이름>` | 재료와 능력. 아래 [만들기]를 눌러도 됩니다 |")
    a("| `/장갑 <이름> 만들기` | 대장장이 작업대 5칸 안에서 만들기 (재료가 인벤토리에서 빠짐) |")
    a("| `/장갑 <이름> 줘 [플레이어]` | 오피: 재료 없이 주기 |")
    a("")
    a("이름은 띄어쓰기 없이 써도 됩니다 (`/장갑 맹수발톱장갑`). `/무기 <이름>`으로도 받을 수 있습니다.")
    a("몹 재료는 몹 전리품(`../mob-loot/`)입니다: 회색곰, 눈표범, 화산 거북, 불도롱뇽, 천상의 수호자, 하늘사자, 하늘가오리.")
    a("")
    a("## 무술과 같이 쓰기")
    a("")
    a("- `fist.sk`는 주 손에 장갑(설명 첫 줄이 `… 등급 · 장갑`)이 있으면 맨손으로 봅니다. 그래서 장갑을 끼고 F키를 누르면 백열권이 나갑니다.")
    a("- 장갑 능력 중 무술에 붙는 것(수련치, 강타, 기술 피해, 쿨타임, 백열권 횟수, 회복)은 `gloves.sk`가 정한 값을 `fist.sk`가 읽습니다.")
    a("  `gloves.sk`가 없어도 `fist.sk`는 그대로 돌아갑니다 (그 능력만 빠짐).")
    a("- `race.sk`의 인간 맨손 피해 +2도 장갑에 붙습니다.")
    a("")
    a("## 아이템 받기 (바닐라 명령어)")
    a("")
    a("바탕 아이템은 `debug_stick`입니다 (몹 전리품과 같음: 조합법에 안 쓰이고 서바이벌에서 써도 아무 일이 없음).")
    a("공격력·능력치는 `attribute_modifiers`로 붙고, 설명에 적었기 때문에 바닐라 능력치 줄은 숨겼습니다.")
    a("")
    a("```")
    for g in GLOVES:
        a(f"/give @s {give_body(g)}")
    a("```")
    a("")
    a("## 파일")
    a("")
    a("| 파일 | 설명 |")
    a("|---|---|")
    a("| `장갑_리소스팩.zip` | 리소스팩 (`assets/gloves/...`). 통합 리소스팩에도 들어 있습니다 |")
    a("| `skript/gloves.sk` | `/장갑`, 고유 능력 |")
    a("| `models/*.json`, `.png` | Blockbench로 열어 볼 수 있는 모델과 텍스처 |")
    a("| `preview.png` | 미리보기 (인벤토리, 3인칭, 1인칭, 가까이) |")
    a("")
    a("모두 `../tools/gloves.py`가 만듭니다. 능력·재료·모양을 바꾸려면 그 파일 위쪽 `GLOVES`를 고치고 다시 실행하세요.")
    a("예전 `custom-items/gauntlet/`(모양만 있던 강철 건틀릿)은 여기 강철 건틀릿으로 합쳤습니다. 예전 아이템(`gauntlet:steel_gauntlet`)은 모양이 사라지니 `/장갑 강철건틀릿 줘`로 새로 주세요.")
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
        img, elements = build(g)
        k = g["id"]
        model = {"textures": {"0": f"{NS}:item/{k}", "particle": f"{NS}:item/{k}"}, "gui_light": "side",
                 "display": display(g["parts"]), "elements": elements}
        for sub, data in ((f"assets/{NS}/items/{k}.json",
                           {"model": {"type": "minecraft:model", "model": f"{NS}:item/{k}"}}),
                          (f"assets/{NS}/models/item/{k}.json", model)):
            full = os.path.join(RP, sub)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
        tex = os.path.join(RP, f"assets/{NS}/textures/item/{k}.png")
        os.makedirs(os.path.dirname(tex), exist_ok=True)
        img.save(tex)
        with open(os.path.join(mdir, f"{k}.json"), "w", encoding="utf-8") as f:
            json.dump(dict(model, textures={"0": k, "particle": k}), f, ensure_ascii=False, indent=1)
        img.save(os.path.join(mdir, f"{k}.png"))
        print(f"{k}: {len(elements)} elements, texture {img.size[0]}")
    zip_dir(RP, os.path.join(OUT, "장갑_리소스팩.zip"))
    with open(os.path.join(OUT, "skript", "gloves.sk"), "w", encoding="utf-8") as f:
        f.write(skript())
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme())
    with open(os.path.join(OUT, "give_commands.txt"), "w", encoding="utf-8") as f:
        for g in GLOVES:
            f.write(f"# {g['name']} ({g['tier']})\n/give @s {give_body(g)}\n\n")


if __name__ == "__main__":
    main()
