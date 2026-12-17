"""몹 전리품 (갑옷 재료) 만들기: python3 custom-items/tools/mob_loot.py

커스텀 몹들이 죽을 때 떨구는 재료 아이템을 만든다. 나중에 커스텀 갑옷을 만들 때 쓰도록
몹마다 두 가지를 떨군다.
  주재료   갑옷 몸체 (가죽, 털가죽, 비늘, 깃털, 막 ...). 죽이면 거의 항상 나온다
  핵심 재료 세트 효과용 (뿔, 발톱, 이빨, 심장, 결정 ...). 낮은 확률

만드는 것
  custom-items/mob-loot/resourcepack/            텍스처(32x32)와 아이템 모델 (네임스페이스 loot:)
  custom-items/mob-loot/몹전리품_리소스팩.zip
  custom-items/mob-loot/README.md, give_commands.txt, preview.png
  mythicmobs-<몹>/MythicMobs/Skills/<몹>Loot.yml  죽을 때 재료를 떨구는 스킬
  mythicmobs-<몹>/MythicMobs/Mobs/*.yml         ~onDeath 로 위 스킬을 부르는 줄 (없을 때만 넣는다)

아이템 바탕은 debug_stick (서바이벌에서 구할 수 없고 써도 아무 일이 없다. 티렉스 이빨과 같은 방식).
모든 재료에 minecraft:custom_data={mob_loot:{id,mob,role,tier}} 가 붙어서 나중에 갑옷 제작 스크립트가
이름 대신 이 값으로 재료를 알아볼 수 있다.
"""

import json
import math
import os
import re
import shutil
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armor_recipes  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "custom-items", "mob-loot")
RP = os.path.join(OUT, "resourcepack")
NS = "loot"
S = 32                                   # 텍스처 크기
FIXED_TIME = (2026, 1, 1, 0, 0, 0)

TIERS = {"일반": ("white", 1), "고급": ("green", 2), "희귀": ("aqua", 3), "영웅": ("light_purple", 4), "전설": ("gold", 5)}

# ---------------------------------------------------------------- 몹과 재료
# dir: mythicmobs-<dir>, mobs: 이 재료를 떨구는 MythicMobs 내부 이름 (무리 따라다니는 몹 포함)
# main / core: (아이디, 이름, 등급, 종류, 설명, 그림)
# drops: 한 개씩 나올 확률 목록 (1 은 항상). 예) [1, 1, 0.5] = 2개 + 50% 로 1개 더
MOBS = [
    {"dir": "deer", "name": "사슴", "mobs": ["Deer", "DeerFollower"], "skill": "Deer",
     "main": ("deer_hide", "사슴 가죽", "일반", "가죽", "얇고 부드러워 움직임을 막지 않는다", "hide_deer"),
     "core": ("deer_antler", "사슴 뿔", "고급", "뿔", "해마다 새로 돋는 가지 뿔", "antler"),
     "main_drops": [1, 0.5], "core_drops": [0.15]},
    {"dir": "rattlesnake", "name": "방울뱀", "mobs": ["Rattlesnake"], "skill": "Snake",
     "main": ("snake_shed", "방울뱀 허물", "일반", "비늘", "벗어 놓은 허물. 마름모 무늬가 그대로 남았다", "snake_shed"),
     "core": ("snake_fang", "방울뱀 독니", "고급", "이빨", "끝에 아직 독이 맺혀 있다", "venom_fang"),
     "main_drops": [1, 0.4], "core_drops": [0.2]},
    {"dir": "salamander", "name": "불도롱뇽", "mobs": ["Salamander"], "skill": "Salamander",
     "main": ("salamander_slime", "불도롱뇽 점액", "일반", "점액", "불에 닿아도 마르지 않는 끈적한 점액", "vial"),
     "core": ("salamander_gland", "불꽃 분비샘", "고급", "분비샘", "손에 쥐면 미지근한 열이 돈다", "fire_gland"),
     "main_drops": [1, 0.5], "core_drops": [0.2]},
    {"dir": "troodon", "name": "트로오돈", "mobs": ["Troodon", "TroodonFollower"], "skill": "Troodon",
     "main": ("troodon_feather", "트로오돈 깃털", "일반", "깃털", "작은 공룡의 줄무늬 깃털", "feather_troodon"),
     "core": ("troodon_claw", "트로오돈 낫발톱", "고급", "발톱", "뒷발 둘째 발가락의 낫처럼 휜 발톱", "sickle_claw"),
     "main_drops": [1, 0.5], "core_drops": [0.15]},
    {"dir": "eagle", "name": "독수리", "mobs": ["Eagle"], "skill": "Eagle",
     "main": ("eagle_feather", "독수리 칼깃", "고급", "깃털", "바람을 가르는 날개 끝 깃털", "feather_eagle"),
     "core": ("eagle_talon", "독수리 발톱", "희귀", "발톱", "먹이를 놓치지 않는 갈고리 발톱", "talon"),
     "main_drops": [1, 0.6], "core_drops": [0.2]},
    {"dir": "sealion", "name": "바다사자", "mobs": ["SeaLion", "SeaLionFollower"], "skill": "SeaLion",
     "main": ("sealion_hide", "바다사자 가죽", "일반", "가죽", "물을 튕겨 내는 매끈한 가죽", "hide_sealion"),
     "core": ("sealion_whisker", "바다사자 수염", "고급", "수염", "물속의 작은 떨림까지 느끼는 수염", "whiskers"),
     "main_drops": [1, 0.5], "core_drops": [0.2]},
    {"dir": "snowleopard", "name": "눈표범", "mobs": ["SnowLeopard"], "skill": "SnowLeopard",
     "main": ("snowleopard_fur", "눈표범 모피", "고급", "모피", "눈보라 속에서도 체온을 지키는 두툼한 털", "fur_snowleopard"),
     "core": ("snowleopard_fang", "눈표범 송곳니", "희귀", "이빨", "설원의 사냥꾼이 남긴 송곳니", "fang_white"),
     "main_drops": [1, 0.6], "core_drops": [0.2]},
    {"dir": "skymanta", "name": "하늘가오리", "mobs": ["SkyManta"], "skill": "SkyManta",
     "main": ("skymanta_membrane", "하늘가오리 날개막", "희귀", "막", "구름 위를 헤엄치던 얇고 질긴 막", "membrane"),
     "core": ("cloud_crystal", "구름 결정", "영웅", "결정", "하늘가오리 몸속에서 굳은 구름", "cloud_crystal"),
     "main_drops": [1, 0.6], "core_drops": [0.15]},
    {"dir": "bison", "name": "들소", "mobs": ["Bison", "BisonFollower"], "skill": "Bison",
     "main": ("bison_hide", "들소 털가죽", "고급", "털가죽", "앞쪽은 덥수룩하고 뒤쪽은 짧은 묵직한 가죽", "fur_bison"),
     "core": ("bison_horn", "들소 뿔", "희귀", "뿔", "들이받기를 견뎌 온 짧고 굵은 뿔", "bison_horn"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.2]},
    {"dir": "shark", "name": "상어", "mobs": ["Shark"], "skill": "Shark",
     "main": ("shark_skin", "상어 가죽", "고급", "비늘", "결 반대로 쓸면 줄처럼 거친 가죽", "shark_skin"),
     "core": ("shark_tooth", "상어 이빨", "희귀", "이빨", "톱날이 선 세모 이빨", "shark_tooth"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.25]},
    {"dir": "crocodile", "name": "악어", "mobs": ["Crocodile"], "skill": "Croc",
     "main": ("croc_scale", "악어 비늘", "희귀", "비늘", "단단한 네모 비늘이 줄지어 붙은 가죽", "croc_scale"),
     "core": ("croc_osteoderm", "악어 골판", "영웅", "골판", "등 비늘 속에 박힌 뼈 판", "osteoderm"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.25]},
    {"dir": "grizzly", "name": "회색곰", "mobs": ["Grizzly"], "skill": "Grizzly",
     "main": ("grizzly_fur", "회색곰 털가죽", "고급", "털가죽", "끝이 은빛으로 센 두꺼운 털", "fur_grizzly"),
     "core": ("grizzly_claw", "회색곰 발톱", "희귀", "발톱", "땅을 파헤치던 길고 곧은 발톱", "bear_claw"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.3]},
    {"dir": "moose", "name": "말코손바닥사슴", "mobs": ["Moose"], "skill": "Moose",
     "main": ("moose_hide", "말코손바닥사슴 가죽", "고급", "가죽", "두껍고 질겨 화살도 잘 박히지 않는다", "hide_moose"),
     "core": ("moose_antler", "손바닥 뿔", "희귀", "뿔", "손바닥처럼 넓게 펼쳐진 뿔", "palm_antler"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.25]},
    {"dir": "skylion", "name": "하늘사자", "mobs": ["SkyLion"], "skill": "SkyLion",
     "main": ("skylion_mane", "하늘사자 갈기", "희귀", "갈기", "햇빛을 머금은 금빛 갈기", "mane"),
     "core": ("skylion_heart", "금빛 사자 심장", "영웅", "심장", "아직도 천천히 고동친다", "heart_gold"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.2]},
    {"dir": "elephant", "name": "코끼리", "mobs": ["Elephant"], "skill": "Elephant",
     "main": ("elephant_hide", "코끼리 가죽", "희귀", "가죽", "깊은 주름이 충격을 흩어 버리는 두꺼운 가죽", "hide_elephant"),
     "core": ("elephant_tusk", "코끼리 상아", "영웅", "상아", "매끈하고 단단한 흰 상아", "tusk"),
     "main_drops": [1, 1, 1, 0.5], "core_drops": [0.3]},
    {"dir": "orca", "name": "범고래", "mobs": ["Orca", "OrcaFollower"], "skill": "Orca",
     "main": ("orca_hide", "범고래 가죽", "희귀", "가죽", "검은 바탕에 흰 무늬가 선명한 가죽", "hide_orca"),
     "core": ("orca_fin", "범고래 등지느러미", "영웅", "지느러미", "바다의 지배자가 세우던 큰 지느러미", "fin"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.25]},
    {"dir": "mammoth", "name": "매머드", "mobs": ["Mammoth"], "skill": "Mammoth",
     "main": ("mammoth_fur", "매머드 털가죽", "희귀", "털가죽", "빙하기를 버틴 길고 거친 털", "fur_mammoth"),
     "core": ("mammoth_tusk", "매머드 엄니", "영웅", "상아", "크게 휘어 감긴 엄니", "mammoth_tusk"),
     "main_drops": [1, 1, 1, 0.5], "core_drops": [0.4]},
    {"dir": "seraph", "name": "천상의 수호자", "mobs": ["SeraphGuardian"], "skill": "Seraph",
     "main": ("seraph_feather", "수호자의 깃털", "영웅", "깃털", "끝이 금빛으로 물든 순백의 깃털", "feather_seraph"),
     "core": ("halo_shard", "후광 조각", "전설", "후광", "깨진 후광. 아직 빛이 꺼지지 않았다", "halo"),
     "main_drops": [1, 1, 1, 0.5], "core_drops": [0.25]},
    {"dir": "trex", "name": "티라노사우루스", "mobs": ["TRex"], "skill": "TRex",
     "main": ("trex_scale", "티렉스 비늘가죽", "영웅", "비늘", "폭군의 등을 덮던 울퉁불퉁한 비늘", "trex_scale"),
     "core": ("trex_heart", "폭군의 심장", "전설", "심장", "멈춘 뒤에도 뜨겁다", "heart_red"),
     "main_drops": [1, 1, 1, 1, 0.5], "core_drops": [0.5]},
    {"dir": "enderleviathan", "name": "엔더 레비아탄", "mobs": ["EnderLeviathan"], "skill": "Leviathan",
     "main": ("leviathan_scale", "레비아탄 비늘", "전설", "비늘", "공허를 헤엄치던 거대한 비늘", "leviathan_scale"),
     "core": ("void_core", "공허의 핵", "전설", "핵", "들여다보면 끝이 없다", "void_core"),
     "main_drops": [1, 1, 1, 1, 0.5], "core_drops": [1, 0.3]},
    {"dir": "voidstalker", "name": "공허 추적자", "mobs": ["VoidStalker"], "skill": "VoidStalker",
     "main": ("stalker_hide", "공허 추적자 가죽", "희귀", "가죽", "빛을 삼키는 검보라 가죽", "hide_stalker"),
     "core": ("phase_fang", "위상 송곳니", "영웅", "이빨", "물린 자리의 공간이 잠깐 일그러진다", "fang_phase"),
     "main_drops": [1, 0.5], "core_drops": [0.2]},
    {"dir": "chorusgolem", "name": "코러스 골렘", "mobs": ["ChorusGolem"], "skill": "ChorusGolem",
     "main": ("purpur_plate", "퍼퍼 갑판", "희귀", "판", "코러스 줄기가 엉겨 굳은 보랏빛 판", "purpur_plate"),
     "core": ("chorus_heart", "코러스 심장", "영웅", "심장", "꽃봉오리처럼 오므렸다 피었다 한다", "chorus_heart"),
     "main_drops": [1, 1, 0.5], "core_drops": [0.3]},
    {"dir": "voidjelly", "name": "공허 해파리", "mobs": ["VoidJelly"], "skill": "VoidJelly",
     "main": ("jelly_membrane", "공허 해파리 갓", "고급", "막", "차갑고 말랑한 보랏빛 막", "membrane_void"),
     "core": ("jelly_crystal", "해파리 결정", "희귀", "결정", "갓 꼭대기에서 자라던 작은 결정", "jelly_crystal"),
     "main_drops": [1, 0.5], "core_drops": [0.2]},
    {"dir": "bluewhale", "name": "대왕고래", "mobs": ["BlueWhale"], "skill": "Whale",
     "main": ("baleen_plate", "고래수염 판", "영웅", "판", "휘어도 부러지지 않는 질긴 수염 판", "baleen"),
     "core": ("abyss_pearl", "심해 진주", "전설", "진주", "깊은 바다의 압력이 빚은 진주", "pearl"),
     "main_drops": [1, 1, 1, 1, 1, 0.5], "core_drops": [0.6]},
    {"dir": "volcanotortoise", "name": "화산 거북", "mobs": ["VolcanoTortoise"], "skill": "VolcanoTortoise",
     "main": ("volcano_shell", "화산 등껍질 조각", "전설", "판", "판 사이 틈으로 아직 용암이 흐른다", "volcano_shell"),
     "core": ("magma_core", "분화구 핵", "전설", "핵", "식지 않는 화산의 심장", "magma_core"),
     "main_drops": [1, 1, 1, 1, 0.5], "core_drops": [0.6]},
]


# ---------------------------------------------------------------- 색
def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shades(base, hi_to=(255, 255, 240)):
    return {"hi": mix(base, hi_to, 0.32), "base": base, "mid": mix(base, (0, 0, 0), 0.14),
            "dark": mix(base, (0, 0, 0), 0.3), "line": mix(base, (0, 0, 0), 0.45), "out": mix(base, (0, 0, 0), 0.68)}


# ---------------------------------------------------------------- 그리기 바탕
class Canvas:
    """32x32 평면 아이템. 레이어(모양 마스크 + 색)를 차례로 칠하고 바깥 테두리를 두른다.
    점 무늬 대신 판(밝은 면/그늘 면)과 선으로 결을 낸다."""

    def __init__(self):
        self.img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        self.px = self.img.load()
        self.occ = set()

    @staticmethod
    def mask():
        m = Image.new("L", (S, S), 0)
        return m, ImageDraw.Draw(m)

    @staticmethod
    def pts(m):
        mp = m.load()
        return {(x, y) for x in range(S) for y in range(S) if mp[x, y] > 127}

    def layer(self, pix, pal, split=None, sep=False, outline=True):
        """pix: 칠할 칸. split(x, y) 이 참이면 그늘 면(mid). sep: 아래 레이어와 사이에도 테두리."""
        for (x, y) in pix:
            up, lf = (x, y - 1) in pix, (x - 1, y) in pix
            dn, rt = (x, y + 1) in pix, (x + 1, y) in pix
            if not up or not lf:
                c = pal["hi"]
            elif not dn or not rt:
                c = pal["dark"]
            elif split and split(x, y):
                c = pal["mid"]
            else:
                c = pal["base"]
            self.px[x, y] = c + (255,)
        if outline:
            for (x, y) in pix:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + dx, y + dy)
                    if 0 <= q[0] < S and 0 <= q[1] < S and q not in pix and (sep or q not in self.occ):
                        self.px[q] = pal["out"] + (255,)
        self.occ |= pix
        for (x, y) in list(self.occ):
            pass
        return pix

    def lines(self, pix, segs, color, width=1):
        """pix 안에만 선을 긋는다 (결, 주름, 깃 사이 틈)."""
        m, d = self.mask()
        for seg in segs:
            d.line(seg, fill=255, width=width)
        for p in self.pts(m) & pix:
            self.px[p] = color + (255,)

    def fill(self, pix, color):
        for p in pix:
            self.px[p] = color + (255,)

    def finish(self):
        # 테두리 칸도 차지한 칸으로 (다음 이미지에는 영향 없음)
        return self.img


def curve(p0, p1, p2, p3, n=240):
    out = []
    for i in range(n):
        t = i / (n - 1)
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1], t))
    return out


def taper(cv, w0, w1, power=1.0, cut_root=True):
    """곡선을 따라 굵기가 w0 -> w1 로 줄어드는 모양 (뿔, 발톱, 이빨, 엄니)."""
    pix = {}
    for x in range(S):
        for y in range(S):
            best = None
            for cx, cy, t in cv:
                w = w0 + (w1 - w0) * (t ** power)
                dd = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if dd <= w and (best is None or t < best):
                    best = t
            if best is not None:
                pix[(x, y)] = best
    if cut_root:                       # 뿌리 쪽 둥근 끝은 잘라서 단면처럼
        x0, y0, _ = cv[0]
        x1, y1, _ = cv[6]
        dx, dy = x1 - x0, y1 - y0
        pix = {p: t for p, t in pix.items() if (p[0] + 0.5 - x0) * dx + (p[1] + 0.5 - y0) * dy >= -0.6}
    return pix


def poly(points):
    m, d = Canvas.mask()
    d.polygon(points, fill=255)
    return Canvas.pts(m)


def ellipse(box):
    m, d = Canvas.mask()
    d.ellipse(box, fill=255)
    return Canvas.pts(m)


def diag_split(k=0):
    return lambda x, y: x + y > S + k


# ---------------------------------------------------------------- 그림 종류
def pelt_shape(shaggy=False):
    """펼쳐 놓은 가죽: 목, 앞다리, 뒷다리, 꼬리 자락이 있는 모양."""
    pts = [(16, 3), (19, 4), (20, 7), (25, 6), (29, 9), (25, 11), (24, 17), (26, 22), (29, 26), (24, 26),
           (20, 25), (17, 29), (15, 29), (12, 25), (8, 26), (3, 26), (6, 22), (8, 17), (7, 11), (3, 9), (7, 6),
           (12, 7), (13, 4)]
    if shaggy:   # 털가죽: 가장자리를 술처럼 들쭉날쭉
        out = []
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            out.append(p)
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            nx, ny = mx - 16, my - 16
            ln = math.hypot(nx, ny) or 1
            out.append((mx + nx / ln * 1.6, my + ny / ln * 1.6))
        pts = out
    return poly(pts)


def draw_hide(c, base, marks=None, shaggy=False, accent=None):
    pal = shades(base)
    pix = pelt_shape(shaggy)
    c.layer(pix, pal, split=lambda x, y: x > 16)
    # 가운데 등줄기 선
    c.lines(pix, [[(16, 6), (16, 26)]], pal["mid"])
    if marks == "fur":           # 털결: 짧은 비스듬한 선을 줄지어
        segs = []
        for row in range(8, 26, 4):
            for col in range(7, 26, 4):
                o = (row // 4) % 2 * 2
                segs.append([(col + o, row), (col + o + 2, row + 2)])
        c.lines(pix, segs, pal["dark"])
    elif marks == "wrinkle":     # 코끼리 주름: 가로로 굽은 선
        segs = [[(8, y), (12, y + 1), (16, y), (20, y + 1), (24, y)] for y in (9, 13, 17, 21)]
        c.lines(pix, segs, pal["line"])
    elif marks == "slick":       # 젖은 듯한 광택 줄
        c.lines(pix, [[(11, 8), (10, 14), (11, 20)], [(21, 9), (22, 13)]], pal["hi"])
    elif marks == "stripes":     # 사슴 등 흰 줄무늬
        c.lines(pix, [[(13, 10), (12, 18)], [(19, 10), (20, 18)]], accent)
    elif marks == "orca":
        patch = poly([(17, 13), (24, 15), (26, 22), (21, 24), (18, 20)])
        c.fill(patch & pix, accent)
        c.lines(pix, [[(10, 9), (14, 8)]], accent)
    elif marks == "legs":        # 말코손바닥사슴: 다리 자락만 옅은 색 + 꿰맨 듯한 결
        legs = {(x, y) for (x, y) in pix if (x < 9 or x > 23) and (y < 12 or y > 21)}
        c.fill(legs, accent)
        c.lines(pix, [[(11, 9), (11, 23)], [(21, 9), (21, 23)]], pal["line"])
        c.lines(pix, [[(12, 12), (15, 11)], [(12, 17), (15, 16)], [(17, 11), (20, 12)], [(17, 16), (20, 17)]], pal["mid"])
    elif marks == "rosette":     # 눈표범: 작은 고리 대신 짧은 꺾인 선
        segs = []
        for (x, y) in ((10, 10), (20, 10), (14, 15), (22, 18), (9, 19), (16, 22)):
            segs.append([(x, y + 2), (x, y), (x + 2, y)])
        c.lines(pix, segs, accent)
    return pix


def draw_fur(c, base, tip, stroke, style=None):
    pal = shades(base)
    pix = pelt_shape(True)
    if style == "long":            # 매머드: 아래로 길게 늘어진 털 술
        for x in range(5, 28, 2):
            bottom = max((y for (xx, y) in pix if xx == x), default=None)
            if bottom is not None and bottom > 20:
                pix |= {(x, y) for y in range(bottom, min(S - 1, bottom + 3))}
    c.layer(pix, pal, split=lambda x, y: x > 16)
    if style == "hump":            # 들소: 앞쪽(위) 덥수룩한 짙은 털
        front = {(x, y) for (x, y) in pix if y < 13 + abs(x - 16) * 0.25}
        c.fill(front, tip)
        c.lines(front, [[(x, 3), (x - 1, 13)] for x in range(8, 26, 2)], mix(tip, (0, 0, 0), 0.3))
    # 털결: 아래로 흐르는 긴 선
    segs = []
    for x in range(7, 27, 3):
        segs.append([(x, 7 + (x % 2) * 2), (x - 1, 14 + (x % 3)), (x, 22 + (x % 2) * 2)])
    c.lines(pix, segs, stroke)
    if style == "silver":          # 회색곰: 털끝이 은빛으로 센 줄
        c.lines(pix, [[(x, 6 + (x % 2) * 2), (x - 1, 11 + (x % 3))] for x in range(8, 26, 3)], tip)
    elif style is None:
        for (x, y) in pix:
            if (x, y - 1) not in pix and y < 20:
                c.px[x, y] = tip + (255,)


def draw_scales(c, base, accent, kind="round"):
    pal = shades(base)
    if kind == "strip":            # 뱀 허물: 비스듬한 긴 띠
        cv = curve((5, 27), (4, 14), (25, 20), (26, 6))
        tp = taper(cv, 4.2, 2.6, cut_root=False)
        pix = set(tp)
        c.layer(pix, pal, split=lambda x, y: x > 16)
        segs = []
        for k in range(1, 9):
            i = int(k / 9 * 239)
            cx, cy, _ = cv[i]
            segs.append([(cx - 3, cy), (cx, cy - 3), (cx + 3, cy), (cx, cy + 3), (cx - 3, cy)])
        c.lines(pix, segs, accent)
        c.lines(pix, [[(x, y) for x, y, _ in cv[::20]]], pal["line"])
        return pix
    if kind == "plate":            # 판 모양 비늘 덩이 (방패 꼴)
        pix = poly([(6, 6), (26, 6), (27, 16), (22, 25), (16, 28), (10, 25), (5, 16)])
    else:
        pix = poly([(7, 4), (25, 4), (28, 12), (26, 24), (16, 29), (6, 24), (4, 12)])
    c.layer(pix, pal, split=lambda x, y: x > 16)
    m, d = Canvas.mask()
    if kind in ("round", "plate"):
        # 겹친 비늘: 위가 밝고 아래가 그늘진 반원 줄
        for row, y in enumerate(range(5, 28, 5)):
            off = (row % 2) * 3
            for x in range(2 + off, 30, 6):
                d.arc((x - 3, y - 3, x + 3, y + 3), 0, 180, fill=255)
        for p in Canvas.pts(m) & pix:
            c.px[p] = pal["line"] + (255,)
        # 비늘 윗면 밝은 줄
        c.lines(pix, [[(x - 2, y - 1), (x + 2, y - 1)] for row, y in enumerate(range(10, 28, 5))
                      for x in range(2 + (row % 2) * 3 + 3, 30, 6)], accent)
    elif kind == "grid":           # 악어: 네모 비늘 격자
        segs = [[(x, 4), (x, 29)] for x in range(9, 26, 5)] + [[(4, y), (28, y)] for y in range(8, 28, 5)]
        c.lines(pix, segs, pal["line"])
        c.lines(pix, [[(x + 1, y + 1), (x + 3, y + 1)] for x in range(9, 25, 5) for y in range(8, 27, 5)], accent)
    elif kind == "shark":          # 상어: 비스듬한 가는 결
        c.lines(pix, [[(x, 4), (x + 12, 29)] for x in range(-6, 28, 3)], pal["mid"])
        c.lines(pix, [[(6, 10), (26, 10)]], accent)
    elif kind == "ridge":          # 티렉스: 굵은 돌기 줄 + 비늘 판
        segs = [[(16, 4), (16, 29)], [(10, 6), (8, 27)], [(22, 6), (24, 27)]]
        segs += [[(5, y), (28, y - 2)] for y in range(10, 30, 6)]
        c.lines(pix, segs, pal["line"])
        for y in range(7, 27, 6):
            c.lines(pix, [[(14, y), (16, y - 2), (18, y)]], accent)
    elif kind == "void":           # 레비아탄: 육각 판 사이로 빛나는 틈
        segs = []
        for row, y in enumerate(range(4, 30, 7)):
            off = (row % 2) * 4
            for x in range(off, 32, 8):
                segs.append([(x, y), (x + 4, y + 2), (x + 4, y + 6), (x, y + 8)])
        c.lines(pix, segs, accent)
    return pix


def draw_feather(c, vane, tip, quill, bands=None, slits=2):
    cv = curve((5, 28), (9, 20), (18, 10), (27, 4))
    vp = shades(vane)
    # 깃 날개: 깃대 양쪽으로 넓다가 끝으로 좁아진다
    pix = set()
    for x in range(S):
        for y in range(S):
            for cx, cy, t in cv:
                if t < 0.18:
                    continue
                w = 4.6 * math.sin(math.pi * min(1.0, (t - 0.18) / 0.84)) ** 0.7 + 0.6
                if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= w:
                    pix.add((x, y))
                    break
    c.layer(pix, vp, split=lambda x, y: x + y > 32)
    # 끝 색
    for (x, y) in pix:
        if x + (S - y) > 46:
            c.px[x, y] = (tip if (x, y - 1) in pix and (x - 1, y) in pix else mix(tip, (255, 255, 255), 0.3)) + (255,)
    if bands:
        for k in (0.45, 0.62):
            cx, cy, _ = cv[int(k * 239)]
            c.lines(pix, [[(cx - 4, cy - 4), (cx + 4, cy + 4)]], bands, 2)
    # 깃 사이 틈 (비스듬한 선)
    segs = []
    for k in [0.38, 0.56, 0.74][:slits + 1]:
        cx, cy, _ = cv[int(k * 239)]
        segs.append([(cx, cy), (cx - 4, cy - 1)])
        segs.append([(cx, cy), (cx + 1, cy + 4)])
    c.lines(pix, segs, vp["out"])
    # 깃대
    qp = {(round(x - 0.5), round(y - 0.5)) for x, y, t in cv if t > 0.02}
    c.fill(qp, quill)
    c.occ |= qp


def draw_horn(c, cv, w0, w1, col, root, rings=0, ring_col=None, power=1.0, tipcol=None):
    tp = taper(cv, w0, w1, power)
    pal = shades(col)
    pix = set(tp)
    c.layer(pix, pal, split=lambda x, y: x + y > 32)
    # 뿌리 쪽
    rp = {p for p, t in tp.items() if t < 0.08}
    c.fill({p for p in rp if p in pix}, root)
    if tipcol:
        c.fill({p for p, t in tp.items() if t > 0.8}, tipcol)
    if rings:
        segs = []
        for i in range(1, rings + 1):
            k = int(i / (rings + 1) * 0.8 * 239)
            cx, cy, _ = cv[k]
            nx, ny = cv[k + 3][0] - cx, cv[k + 3][1] - cy
            ln = math.hypot(nx, ny) or 1
            px_, py_ = -ny / ln * 6, nx / ln * 6
            segs.append([(cx - px_, cy - py_), (cx + px_, cy + py_)])
        c.lines(pix, segs, ring_col or pal["line"])
    return pix


def draw_antler(c, palm=False):
    col, root = (196, 168, 124), (120, 92, 62)
    pal = shades(col)
    if palm:
        main = taper(curve((6, 28), (7, 22), (10, 18), (14, 15)), 2.4, 2.0)
        blade = poly([(12, 18), (12, 13), (10, 8), (14, 10), (15, 5), (18, 9), (20, 3), (22, 8), (25, 3),
                      (26, 9), (30, 7), (28, 12), (31, 14), (27, 16), (28, 20), (23, 20), (18, 21), (14, 21)])
        pix = set(main) | blade
        c.layer(pix, pal, split=lambda x, y: x + y > 32)
        c.lines(pix, [[(14, 19), (18, 14), (25, 10)], [(14, 19), (16, 12)], [(14, 19), (21, 9)],
                      [(15, 20), (27, 15)]], pal["line"])
        c.fill({p for p, t in main.items() if t < 0.1}, root)
        return
    beam = curve((7, 29), (6, 20), (14, 10), (24, 3))
    pix = set(taper(beam, 2.2, 1.0))
    for (a, b) in (((10, 18), (4, 10)), ((14, 12), (11, 4)), ((18, 8), (27, 9)), ((12, 15), (22, 16))):
        pix |= set(taper(curve(a, (a[0] + (b[0] - a[0]) * 0.3, a[1]), (b[0], b[1] + 3), b, 60), 1.3, 0.7, cut_root=False))
    c.layer(pix, pal, split=lambda x, y: x + y > 32)
    c.fill({(x, y) for (x, y) in pix if y > 26}, root)
    c.lines(pix, [[(8, 28), (7, 22)]], pal["mid"])


def draw_orb(c, base, ring, glow, inner=None):
    pal = shades(base, hi_to=glow)
    pix = ellipse((5, 5, 26, 26))
    c.layer(pix, pal, split=lambda x, y: (x - 16) ** 2 + (y - 16) ** 2 > 60 and x + y > 32)
    if inner == "flame":           # 속에서 타오르는 불꽃
        fl = poly([(16, 9), (19, 14), (21, 18), (19, 23), (13, 23), (11, 18), (13, 14)])
        c.fill(fl, ring)
        c.fill(poly([(16, 14), (18, 18), (17, 22), (15, 22), (14, 18)]), glow)
    elif inner == "void":          # 가운데 검은 구멍과 빛 고리
        m, d = Canvas.mask()
        d.ellipse((9, 9, 22, 22), outline=255, width=2)
        for p in Canvas.pts(m) & pix:
            c.px[p] = ring + (255,)
        c.fill(ellipse((12, 12, 19, 19)), (14, 6, 22))
        c.lines(pix, [[(16, 6), (16, 9)], [(16, 23), (16, 25)], [(6, 16), (9, 16)], [(23, 16), (25, 16)]], ring)
    else:                          # 진주: 둥근 광택 띠
        m, d = Canvas.mask()
        d.arc((8, 8, 23, 23), 110, 200, fill=255, width=2)
        for p in Canvas.pts(m) & pix:
            c.px[p] = glow + (255,)
        m, d = Canvas.mask()
        d.arc((9, 9, 24, 24), 300, 30, fill=255, width=1)
        for p in Canvas.pts(m) & pix:
            c.px[p] = ring + (255,)
    c.lines(pix, [[(9, 12), (12, 8)]], glow, 2)


def draw_heart(c, base, vessel, glow):
    pal = shades(base, hi_to=glow)
    pix = poly([(16, 29), (6, 19), (4, 13), (6, 8), (10, 6), (14, 8), (16, 11), (18, 8), (22, 6), (26, 8),
                (28, 13), (26, 19)])
    c.layer(pix, pal, split=lambda x, y: x > 16 and y > 12)
    # 위로 솟은 혈관 두 개
    tube = set(taper(curve((12, 8), (12, 5), (11, 3), (10, 2), 40), 1.8, 1.4, cut_root=False))
    tube |= set(taper(curve((19, 8), (20, 5), (22, 3), (24, 2), 40), 1.6, 1.2, cut_root=False))
    tube -= pix
    c.layer(tube, shades(vessel))
    c.lines(pix, [[(16, 12), (14, 18), (16, 25)], [(9, 12), (12, 16)]], pal["line"])
    c.lines(pix, [[(8, 11), (10, 9)]], glow)


def draw_vial(c, liquid):
    glass = (200, 224, 228)
    gp = shades(glass)
    body = ellipse((7, 11, 25, 29))
    neck = poly([(13, 5), (19, 5), (19, 12), (13, 12)])
    pix = body | neck
    c.layer(pix, gp)
    lq = {(x, y) for (x, y) in body if y > 16}
    lp = shades(liquid)
    for (x, y) in lq:
        edge = (x - 1, y) not in lq or (x + 1, y) not in lq or (x, y + 1) not in lq
        c.px[x, y] = (lp["dark"] if edge else (lp["hi"] if y == 17 else lp["base"])) + (255,)
    cork = poly([(12, 3), (20, 3), (20, 6), (12, 6)])
    c.layer(cork, shades((150, 106, 64)), sep=True)
    c.lines(pix, [[(10, 15), (10, 22)]], (250, 250, 250))


def draw_membrane(c, base, vein):
    pal = shades(base)
    pix = poly([(3, 26), (10, 10), (20, 4), (29, 3), (26, 10), (28, 16), (22, 20), (24, 25), (14, 25)])
    c.layer(pix, pal, split=lambda x, y: x + y > 34)
    c.lines(pix, [[(3, 26), (29, 3)], [(4, 26), (26, 11)], [(4, 26), (22, 20)], [(4, 26), (14, 25)]], vein)
    c.lines(pix, [[(12, 9), (20, 5)]], pal["hi"])


def draw_crystal(c, base, glow):
    pal = shades(base, hi_to=glow)
    pix = poly([(16, 2), (24, 10), (22, 26), (16, 30), (10, 26), (8, 10)])
    c.layer(pix, pal, split=lambda x, y: x > 16)
    c.lines(pix, [[(16, 2), (16, 30)], [(8, 10), (16, 14), (24, 10)], [(10, 26), (16, 22), (22, 26)]], pal["line"])
    side = poly([(6, 18), (10, 15), (11, 26), (7, 25)])
    c.layer(side - pix, shades(mix(base, glow, 0.3), hi_to=glow))
    c.lines(pix, [[(12, 8), (14, 6)]], glow, 1)


def draw_mane(c, gold, band):
    pal = shades(gold)
    pix = set()
    strands = []
    for i in range(6):
        x0 = 9 + i * 2.6
        cv = curve((x0, 9), (x0 - 5 + i, 15), (x0 + 4 - i * 0.8, 22), (x0 - 2 + i * 0.7, 29), 80)
        strands.append(cv)
        pix |= set(taper(cv, 2.0, 1.0, cut_root=False))
    top = poly([(10, 3), (22, 3), (24, 9), (8, 9)])
    pix |= top
    c.layer(pix, pal, split=lambda x, y: x > 17)
    c.lines(pix, [[(x, y) for x, y, _ in cv[::10]] for cv in strands[::2]], pal["line"])
    bp = poly([(8, 7), (24, 7), (24, 11), (8, 11)])
    c.layer(bp, shades(band), sep=True)
    c.lines(bp, [[(10, 9), (22, 9)]], mix(band, (255, 255, 255), 0.4))


def draw_whiskers(c):
    col = (232, 226, 210)
    segs = []
    for i in range(5):
        a = -0.55 + i * 0.22
        segs.append([(6 + j * 1.0 + 0, 26 - j * 1.0) if False else
                     (6 + 22 * math.cos(a) * j / 10, 26 - 22 * math.sin(a + 0.9) * j / 10 * 1.0 + j * j * 0.06)
                     for j in range(11)])
    m, d = Canvas.mask()
    for s_ in segs:
        d.line(s_, fill=255, width=1)
    pix = Canvas.pts(m)
    c.layer(pix, shades(col))
    c.fill(pix, col)
    tie = ellipse((3, 23, 10, 30))
    c.layer(tie, shades((80, 70, 66)), sep=True)
    c.lines(tie, [[(4, 26), (9, 26)]], (140, 120, 100))


def draw_fin(c):
    black, white = (40, 42, 50), (226, 230, 236)
    pal = shades(black, hi_to=(150, 160, 180))
    pix = poly([(4, 29), (10, 18), (15, 9), (19, 3), (21, 6), (21, 14), (24, 22), (28, 29)])
    c.layer(pix, pal, split=lambda x, y: x > 18)
    c.lines(pix, [[(8, 27), (17, 8)], [(13, 28), (19, 10)], [(18, 28), (20, 14)]], pal["mid"])
    c.lines(pix, [[(5, 28), (27, 28)]], white, 2)


def draw_baleen(c):
    col = (60, 58, 56)
    pal = shades(col, hi_to=(160, 150, 130))
    pix = poly([(6, 4), (26, 4), (27, 8), (24, 20), (20, 28), (16, 29), (8, 24), (5, 12)])
    c.layer(pix, pal, split=lambda x, y: x > 16)
    c.lines(pix, [[(x, 6), (x - 2 + (x - 16) * 0.2, 30)] for x in range(8, 27, 3)], pal["line"])
    c.lines(pix, [[(6, 6), (26, 6)]], (150, 140, 120), 2)
    fringe = {(x, y) for x in range(S) for y in range(S) if (x, y) not in pix and (x, y - 1) in pix and x % 2 == 0}
    c.fill(fringe, (176, 164, 140))


def draw_halo(c):
    gold, glow = (240, 198, 80), (255, 248, 200)
    m, d = Canvas.mask()
    d.arc((2, 5, 30, 29), 160, 390, fill=255, width=6)
    pix = Canvas.pts(m)
    pix = {(x, y) for (x, y) in pix if not (x > 24 and y > 18)}       # 깨진 끝
    pix -= poly([(3, 20), (7, 17), (8, 24), (3, 24)])
    c.layer(pix, shades(gold, hi_to=glow))
    m, d = Canvas.mask()
    d.arc((5, 8, 27, 26), 170, 380, fill=255, width=2)
    for p in Canvas.pts(m) & pix:
        c.px[p] = glow + (255,)
    # 갈라진 금
    c.lines(pix, [[(23, 9), (21, 12)], [(8, 11), (11, 13)]], shades(gold)["out"])


def draw_osteoderm(c):
    bone, dark = (184, 170, 128), (98, 104, 66)
    pal = shades(bone)
    pix = poly([(16, 3), (26, 9), (27, 22), (16, 29), (5, 22), (6, 9)])
    c.layer(pix, pal, split=lambda x, y: x > 16)
    keel = poly([(15, 4), (17, 4), (18, 28), (14, 28)])
    c.layer(keel & pix, shades(mix(bone, (255, 255, 255), 0.2)), sep=True)
    c.lines(pix, [[(8, 11), (13, 14)], [(24, 11), (19, 14)], [(8, 20), (13, 22)], [(24, 20), (19, 22)]], dark)


def draw_shark_tooth(c):
    col = (238, 236, 226)
    pal = shades(col)
    pix = poly([(6, 26), (16, 3), (26, 26), (22, 28), (16, 26), (10, 28)])
    c.layer(pix, pal, split=lambda x, y: x > 16)
    root = poly([(7, 24), (25, 24), (23, 29), (9, 29)])
    c.layer(root & pix | root, shades((150, 132, 112)), sep=True)
    # 톱니: 양쪽 날 바깥으로 작은 톱날 (선처럼 이어지는 계단)
    for t in range(3, 21, 3):
        lx, ly = 16 - t * 0.43, 3 + t
        rx = 16 + t * 0.43
        for p in ((round(lx) - 1, round(ly)), (round(rx) + 1, round(ly))):
            if p not in pix:
                c.px[p] = pal["out"] + (255,)
    c.lines(pix, [[(14, 8), (11, 20)]], (255, 255, 255))


def draw_sickle(c, col, root):
    draw_horn(c, curve((8, 28), (6, 18), (12, 6), (26, 5)), 3.4, 0.5, col, root, power=0.8)


def draw_fire_gland(c):
    draw_orb(c, (190, 70, 30), (255, 150, 50), (255, 236, 150), inner="flame")


ART = {
    "hide_deer": lambda c: draw_hide(c, (168, 112, 66), "stripes", accent=(226, 206, 170)),
    "hide_sealion": lambda c: draw_hide(c, (92, 70, 50), "slick"),
    "hide_moose": lambda c: draw_hide(c, (76, 52, 36), "legs", accent=(150, 120, 90)),
    "hide_elephant": lambda c: draw_hide(c, (128, 126, 124), "wrinkle"),
    "hide_orca": lambda c: draw_hide(c, (38, 40, 48), "orca", accent=(230, 234, 240)),
    "fur_snowleopard": lambda c: draw_hide(c, (214, 210, 200), "rosette", shaggy=True, accent=(70, 70, 76)),
    "fur_bison": lambda c: draw_fur(c, (140, 98, 60), (64, 44, 30), (104, 72, 44), "hump"),
    "fur_grizzly": lambda c: draw_fur(c, (98, 72, 50), (200, 190, 168), (70, 50, 34), "silver"),
    "fur_mammoth": lambda c: draw_fur(c, (134, 76, 42), (176, 112, 66), (90, 50, 28), "long"),
    "snake_shed": lambda c: draw_scales(c, (204, 186, 140), (132, 104, 66), "strip"),
    "shark_skin": lambda c: draw_scales(c, (110, 128, 146), (190, 204, 216), "shark"),
    "croc_scale": lambda c: draw_scales(c, (82, 110, 58), (140, 162, 96), "grid"),
    "trex_scale": lambda c: draw_scales(c, (66, 88, 52), (150, 120, 70), "ridge"),
    "leviathan_scale": lambda c: draw_scales(c, (52, 30, 72), (210, 120, 255), "void"),
    "feather_troodon": lambda c: draw_feather(c, (150, 108, 70), (90, 60, 40), (220, 204, 170), bands=(96, 66, 42)),
    "feather_eagle": lambda c: draw_feather(c, (96, 66, 44), (236, 232, 220), (210, 196, 160)),
    "feather_seraph": lambda c: draw_feather(c, (240, 240, 236), (244, 200, 90), (250, 226, 140)),
    "antler": lambda c: draw_antler(c),
    "palm_antler": lambda c: draw_antler(c, palm=True),
    "venom_fang": lambda c: draw_horn(c, curve((10, 27), (8, 18), (14, 9), (22, 4)), 3.6, 0.5, (236, 232, 214),
                                      (160, 140, 110), tipcol=(120, 210, 80), power=0.9),
    "fang_white": lambda c: draw_horn(c, curve((9, 28), (8, 18), (13, 9), (21, 3)), 4.2, 0.6, (240, 236, 222),
                                      (176, 150, 120), power=0.9),
    "sickle_claw": lambda c: draw_sickle(c, (70, 60, 52), (150, 120, 90)),
    "talon": lambda c: draw_horn(c, curve((6, 26), (8, 12), (20, 4), (27, 14)), 3.4, 0.6, (46, 44, 42),
                                 (230, 196, 60), power=0.8),
    "bear_claw": lambda c: draw_horn(c, curve((7, 28), (9, 18), (16, 10), (25, 5)), 3.2, 0.7, (62, 54, 48),
                                     (160, 130, 100), rings=2, power=0.7),
    "bison_horn": lambda c: draw_horn(c, curve((5, 27), (14, 27), (24, 20), (24, 6)), 4.6, 0.8, (52, 48, 46),
                                      (150, 136, 116), rings=3, ring_col=(90, 84, 80), power=0.8),
    "tusk": lambda c: draw_horn(c, curve((5, 28), (10, 20), (16, 8), (27, 4)), 3.6, 1.0, (238, 230, 206),
                                (176, 150, 112), power=1.2),
    "mammoth_tusk": lambda c: draw_horn(c, curve((4, 29), (26, 30), (30, 10), (14, 6)), 4.0, 1.0, (226, 212, 176),
                                        (150, 120, 84), rings=3, power=1.1),
    "shark_tooth": draw_shark_tooth,
    "vial": lambda c: draw_vial(c, (240, 120, 40)),
    "fire_gland": draw_fire_gland,
    "membrane": lambda c: draw_membrane(c, (150, 200, 236), (100, 150, 200)),
    "cloud_crystal": lambda c: draw_crystal(c, (200, 226, 248), (255, 255, 255)),
    "mane": lambda c: draw_mane(c, (236, 186, 70), (120, 160, 220)),
    "heart_gold": lambda c: draw_heart(c, (220, 160, 60), (190, 120, 50), (255, 240, 170)),
    "heart_red": lambda c: draw_heart(c, (150, 34, 30), (110, 30, 30), (240, 120, 80)),
    "whiskers": lambda c: draw_whiskers(c),
    "fin": lambda c: draw_fin(c),
    "osteoderm": lambda c: draw_osteoderm(c),
    "halo": lambda c: draw_halo(c),
    "void_core": lambda c: draw_orb(c, (60, 20, 90), (200, 110, 255), (230, 190, 255), inner="void"),
    "hide_stalker": lambda c: draw_hide(c, (46, 32, 64), "stripes", accent=(140, 86, 196)),
    "fang_phase": lambda c: draw_horn(c, curve((9, 28), (8, 18), (13, 9), (21, 3)), 4.2, 0.6, (232, 226, 210),
                                      (110, 70, 150), power=0.9, tipcol=(190, 150, 236)),
    "purpur_plate": lambda c: draw_scales(c, (172, 124, 172), (214, 178, 214), "plate"),
    "chorus_heart": lambda c: draw_heart(c, (156, 108, 168), (104, 72, 108), (236, 214, 246)),
    "membrane_void": lambda c: draw_membrane(c, (190, 148, 226), (130, 86, 176)),
    "jelly_crystal": lambda c: draw_crystal(c, (176, 128, 228), (246, 232, 255)),
    "baleen": lambda c: draw_baleen(c),
    "pearl": lambda c: draw_orb(c, (196, 212, 226), (150, 176, 206), (255, 255, 255)),
    "volcano_shell": lambda c: draw_scales(c, (64, 62, 68), (255, 130, 30), "void"),
    "magma_core": lambda c: draw_orb(c, (64, 30, 26), (255, 140, 30), (255, 220, 120), inner="flame"),
}


def render(art):
    c = Canvas()
    ART[art](c)
    return c.finish()


# ---------------------------------------------------------------- 아이템
def all_items():
    out = []
    for m in MOBS:
        for role in ("main", "core"):
            iid, name, tier, kind, desc, art = m[role]
            out.append({"id": iid, "name": name, "tier": tier, "kind": kind, "desc": desc, "art": art,
                        "role": role, "mob": m, "drops": m[role + "_drops"]})
    return out


def lore(it):
    color, _ = TIERS[it["tier"]]
    g = lambda t, c="gray": {"text": t, "color": c, "italic": False}
    role = "주재료 · 갑옷 몸체" if it["role"] == "main" else "핵심 재료"
    use = " / ".join(f"{name} 갑옷 " + " · ".join(f"{pn} {n}" for pn, n in parts)
                     for name, parts in armor_recipes.uses(it["id"])) or "-"
    return [g(f"{it['tier']} 등급 · 갑옷 재료", color), g(""),
            {"text": "", "italic": False, "extra": [g("종류  ", "dark_gray"), g(it["kind"], "white")]},
            {"text": "", "italic": False, "extra": [g("역할  ", "dark_gray"), g(role, "white")]},
            {"text": "", "italic": False, "extra": [g("쓰임  ", "dark_gray"), g(use, "white")]},
            g(""), {"text": it["desc"], "color": "gray", "italic": True},
            {"text": "", "italic": False, "extra": [g("얻는 곳  ", "dark_gray"), g(it["mob"]["name"], "yellow")]}]


def components(it):
    color, level = TIERS[it["tier"]]
    return {
        "minecraft:item_model": f"{NS}:{it['id']}",
        "minecraft:custom_name": {"text": it["name"], "color": color, "italic": False},
        "minecraft:lore": lore(it),
        "minecraft:enchantment_glint_override": it["tier"] == "전설",
        "minecraft:max_stack_size": 64,
        "minecraft:custom_data": {"mob_loot": {"id": it["id"], "mob": it["mob"]["dir"], "role": it["role"],
                                               "tier": level}},
    }


def snbt(v, q='"'):
    """SNBT. q: 문자열 따옴표 (MythicMobs 명령어 안에서는 작은따옴표)."""
    if isinstance(v, dict):
        return "{" + ",".join(f"{k if re.fullmatch(r'[A-Za-z0-9_]+', k) else q + k + q}:{snbt(x, q)}"
                              for k, x in v.items()) + "}"
    if isinstance(v, list):
        return "[" + ",".join(snbt(x, q) for x in v) + "]"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    s = str(v).replace("\\", "\\\\").replace(q, "\\" + q)
    return q + s + q


def give_command(it, count=1):
    comps = ",".join(f"{k}={snbt(v)}" for k, v in components(it).items())
    return f"/give @s minecraft:debug_stick[{comps}]" + (f" {count}" if count > 1 else "")


def summon_command(it, count):
    comps = "{" + ",".join(f"'{k}':{snbt(v, chr(39))}" for k, v in components(it).items()) + "}"
    return ("summon minecraft:item <caster.l.x> <caster.l.y> <caster.l.z> "
            f"{{Item:{{id:'minecraft:debug_stick',count:{count},components:{comps}}},Motion:[0.0,0.25,0.0]}}")


# ---------------------------------------------------------------- MythicMobs
def drop_lines(it):
    lines = []
    sure = sum(1 for p in it["drops"] if p >= 1)
    if sure:
        lines.append(f'  - command{{c="{summon_command(it, sure)}"}} @self')
    for p in it["drops"]:
        if p < 1:
            lines.append(f'  - command{{c="{summon_command(it, 1)}"}} @self {p}')
    return lines


def chance_text(drops):
    sure = sum(1 for p in drops if p >= 1)
    extra = [p for p in drops if p < 1]
    parts = []
    if sure:
        parts.append(f"{sure}개")
    for p in extra:
        parts.append(f"{round(p * 100)}%로 1개{' 더' if sure or len(parts) else ''}")
    return ", ".join(parts)


def write_mythic(m):
    d = os.path.join(ROOT, f"mythicmobs-{m['dir']}", "MythicMobs")
    skill = f"{m['skill']}_Loot"
    items = [it for it in all_items() if it["mob"] is m]
    out = [f"# {m['name']} 전리품 (갑옷 재료). custom-items/tools/mob_loot.py 가 만든다. 직접 고치지 말고 그쪽을 고치세요.",
           "# 모양은 몹 전리품 리소스팩(custom-items/mob-loot)이 입힌다.",
           f"# 몹 설정의 '- skill{{s={skill}}} @self ~onDeath' 줄이 이 스킬을 부른다.",
           "# 줄 끝 숫자는 확률 (없으면 항상).", f"{skill}:", "  Skills:"]
    for it in items:
        out.append(f"  # {it['name']} ({it['tier']}, {'주재료' if it['role'] == 'main' else '핵심 재료'}): "
                   f"{chance_text(it['drops'])}")
        out += drop_lines(it)
    path = os.path.join(d, "Skills", f"{m['skill']}Loot.yml")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    # 몹 설정에 부르는 줄 넣기
    for yml in os.listdir(os.path.join(d, "Mobs")):
        p = os.path.join(d, "Mobs", yml)
        with open(p, encoding="utf-8") as f:
            lines = f.read().split("\n")
        call = f"  - skill{{s={skill}}} @self ~onDeath   # 갑옷 재료 전리품 ({m['skill']}Loot.yml)"
        cur, res = None, []
        for ln in lines:
            mm = re.match(r"^([A-Za-z][A-Za-z0-9_]*):\s*$", ln)
            if mm:
                cur = mm.group(1)
            if ln.startswith("  Drops:") and cur in m["mobs"]:
                block_start = max(i for i, l in enumerate(res) if re.match(r"^[A-Za-z]", l))
                if not any(f"s={skill}}}" in l for l in res[block_start:]):
                    res.append(call)
            res.append(ln)
        if res != lines:
            with open(p, "w", encoding="utf-8") as f:
                f.write("\n".join(res))
    # 몹 README 표에 한 줄
    rd = os.path.join(ROOT, f"mythicmobs-{m['dir']}", "README.md")
    with open(rd, encoding="utf-8") as f:
        text = f.read()
    row = (f"| `MythicMobs/Skills/{m['skill']}Loot.yml` | `plugins/MythicMobs/Skills/` | "
           f"갑옷 재료 전리품 ({', '.join(it['name'] for it in items)}). 모양은 `custom-items/mob-loot` 리소스팩 |")
    if f"{m['skill']}Loot.yml" not in text:
        lines = text.split("\n")
        idx = max(i for i, l in enumerate(lines) if l.startswith("| `MythicMobs/"))
        lines.insert(idx + 1, row)
        with open(rd, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))


# ---------------------------------------------------------------- 리소스팩, 문서, 미리보기
def zinfo(name):
    zi = zipfile.ZipInfo(name, FIXED_TIME)
    zi.compress_type = zipfile.ZIP_DEFLATED
    return zi


def write_pack(items):
    if os.path.isdir(RP):
        shutil.rmtree(RP)
    tex = os.path.join(RP, "assets", NS, "textures", "item")
    mdl = os.path.join(RP, "assets", NS, "models", "item")
    defs = os.path.join(RP, "assets", NS, "items")
    for p in (tex, mdl, defs):
        os.makedirs(p)
    with open(os.path.join(RP, "pack.mcmeta"), "w", encoding="utf-8") as f:
        json.dump({"pack": {"description": "몹 전리품 (loot:*)", "pack_format": 46,
                            "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
                            "min_format": 46, "max_format": 999}}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    for it in items:
        render(it["art"]).save(os.path.join(tex, it["id"] + ".png"))
        with open(os.path.join(mdl, it["id"] + ".json"), "w") as f:
            json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{it['id']}"}}, f, indent=2)
            f.write("\n")
        with open(os.path.join(defs, it["id"] + ".json"), "w") as f:
            json.dump({"model": {"type": "minecraft:model", "model": f"{NS}:item/{it['id']}"}}, f, indent=2)
            f.write("\n")
    zp = os.path.join(OUT, "몹전리품_리소스팩.zip")
    with zipfile.ZipFile(zp, "w") as z:
        for base, _, files in sorted(os.walk(RP)):
            for fn in sorted(files):
                full = os.path.join(base, fn)
                with open(full, "rb") as f:
                    z.writestr(zinfo(os.path.relpath(full, RP).replace(os.sep, "/")), f.read())


def preview(items, path):
    font = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 16)
    cols, cw, ch = 6, 210, 132
    mobs_n = len(MOBS)
    rows = math.ceil(mobs_n / 3)
    W, H = cols * cw + 20, rows * ch + 20
    img = Image.new("RGB", (W, H), (34, 32, 40))
    d = ImageDraw.Draw(img)
    rgb = {"white": (240, 240, 240), "green": (85, 255, 85), "aqua": (85, 255, 255),
           "light_purple": (255, 85, 255), "gold": (255, 170, 0)}
    for i, it in enumerate(items):
        col, row = i % cols, i // cols
        x, y = 10 + col * cw, 10 + row * ch
        if col % 2 == 0:
            d.rectangle((x + 2, y + 2, x + 2 * cw - 6, y + ch - 6), fill=(46, 44, 54), outline=(70, 66, 80))
        icon = render(it["art"]).resize((64, 64), Image.NEAREST)
        slot = (x + cw // 2 - 38, y + 10)
        d.rectangle((slot[0], slot[1], slot[0] + 75, slot[1] + 75), fill=(139, 139, 139), outline=(55, 55, 55))
        img.paste(icon, (slot[0] + 6, slot[1] + 6), icon)
        name = it["name"]
        tw = d.textlength(name, font=font)
        d.text((x + (cw - tw) / 2, y + 90), name, font=font, fill=rgb[TIERS[it["tier"]][0]])
        sub = ("주재료" if it["role"] == "main" else "핵심") + " · " + it["mob"]["name"]
        tw = d.textlength(sub, font=font)
        d.text((x + (cw - tw) / 2, y + 108), sub, font=font, fill=(150, 146, 160))
    img.save(path)


def write_docs(items):
    gives = [give_command(it) for it in items]
    with open(os.path.join(OUT, "give_commands.txt"), "w", encoding="utf-8") as f:
        for it, g in zip(items, gives):
            f.write(f"# {it['name']} ({it['mob']['name']})\n{g}\n\n")
    w = []
    w.append("# 몹 전리품 (갑옷 재료)")
    w.append("")
    w.append("![미리보기](preview.png)")
    w.append("")
    w.append(f"커스텀 몹 {len(MOBS)}종이 죽을 때 떨구는 재료입니다. **몹 갑옷**(`/갑옷`)을 만들 때 쓰고, 몹마다 두 가지를 떨굽니다.")
    w.append("")
    w.append("- **주재료**: 갑옷 몸체가 되는 가죽, 털가죽, 비늘, 깃털, 막. 죽이면 거의 항상 나옵니다.")
    w.append("- **핵심 재료**: 세트 효과를 넣을 뿔, 발톱, 이빨, 심장, 결정. 낮은 확률로 나옵니다.")
    w.append("- 등급 (이름 색): 일반(흰색) < 고급(초록) < 희귀(하늘) < 영웅(보라) < 전설(금색, 반짝임). 센 몹일수록 높습니다.")
    w.append("- 몹이 원래 떨구던 바닐라 아이템(가죽, 뼈 등)은 그대로 나옵니다.")
    w.append("")
    w.append("## 설치")
    w.append("")
    w.append("1. 몹 폴더(`mythicmobs-*/MythicMobs/`)를 서버에 다시 넣습니다. 몹마다 `Skills/<몹>Loot.yml`이 새로 생겼고,")
    w.append("   `Mobs/*.yml`에 `- skill{s=<몹>_Loot} @self ~onDeath` 줄이 들어갔습니다. 그다음 `/mm reload`.")
    w.append("2. 플레이어는 `몹전리품_리소스팩.zip`(또는 `downloads/플레이어용_통합_리소스팩.zip`)을 켭니다.")
    w.append("3. 오피는 `/무기 <재료 이름>`으로 바로 받을 수 있습니다 (예: `/무기 들소털가죽`).")
    w.append("")
    w.append("## 재료 목록")
    w.append("")
    w.append("| 몹 | 주재료 (종류, 등급) | 나오는 양 | 핵심 재료 (종류, 등급) | 나오는 양 |")
    w.append("|---|---|---|---|---|")
    for m in MOBS:
        a, b = m["main"], m["core"]
        w.append(f"| {m['name']} | {a[1]} ({a[3]}, {a[2]}) | {chance_text(m['main_drops'])} | "
                 f"{b[1]} ({b[3]}, {b[2]}) | {chance_text(m['core_drops'])} |")
    w.append("")
    w.append("티라노사우루스는 이것과 따로 **티렉스 이빨**(폭군 쌍검 재료, `custom-items/swords`)도 그대로 떨굽니다.")
    w.append("")
    w.append("## 갑옷 만들기")
    w.append("")
    w.append(f"갑옷은 몹마다 한 벌이 아니라, 비슷한 몹 여러 마리의 재료를 섞어 만드는 **세트 {len(armor_recipes.ARMOR_SETS)}벌**입니다: "
             "대장장이 작업대 근처에서 `/갑옷`. 자세한 내용은 `../mob-armor/README.md`.")
    w.append("")
    w.append("| 세트 | 등급 | 재료를 주는 몹 |")
    w.append("|---|---|---|")
    owner = {m[r][0]: m["name"] for m in MOBS for r in ("main", "core")}
    tier_name = {v[1]: k for k, v in TIERS.items()}
    for st in armor_recipes.ARMOR_SETS:
        mobs = []
        for need in st["recipe"].values():
            for mid, _ in need:
                if owner[mid] not in mobs:
                    mobs.append(owner[mid])
        w.append(f"| {st['name']} | {tier_name[st['tier']]} | {', '.join(mobs)} |")
    w.append("")
    w.append("재료마다 어느 세트의 어느 부위에 몇 개 드는지는 아이템 설명의 **쓰임** 줄에 적혀 있습니다.")
    w.append("")
    w.append("### 재료 데이터")
    w.append("")
    w.append("모든 재료에 `minecraft:custom_data={mob_loot:{id:\"...\",mob:\"...\",role:\"main|core\",tier:1~5}}`가 붙어 있습니다.")
    w.append("다른 플러그인(SkBee 등)으로 재료를 알아볼 때 이 값을 쓰면 됩니다. `/갑옷`(mob_armor.sk)은 바탕 아이템과 이름으로 셉니다.")
    w.append("")
    w.append("- `id`: 재료 아이디 (아래 표), `mob`: 몹 폴더 이름, `role`: `main` 주재료 / `core` 핵심 재료")
    w.append("- `tier`: 1 일반, 2 고급, 3 희귀, 4 영웅, 5 전설")

    w.append("")
    w.append("| 아이디 | 이름 | 역할 | 등급 |")
    w.append("|---|---|---|---|")
    for it in items:
        w.append(f"| `{it['id']}` | {it['name']} | {'주재료' if it['role'] == 'main' else '핵심'} | "
                 f"{it['tier']} ({TIERS[it['tier']][1]}) |")
    w.append("")
    w.append("## 아이템 모양")
    w.append("")
    w.append("- 32x32 평면 아이템 (`loot:<아이디>`). 바탕 아이템은 `debug_stick`이라 서바이벌에서 다른 아이템과 헷갈리지 않고, 64개까지 쌓입니다.")
    w.append("- 점 무늬 대신 밝은 면/그늘 면으로 나눈 판과 선(털결, 비늘 줄, 주름, 깃 사이 틈)으로 그렸습니다.")
    w.append("- 다시 만들기: `python3 custom-items/tools/mob_loot.py` (텍스처, 팩, 이 문서, 몹 스킬 파일을 모두 새로 씀)")
    w.append("")
    w.append("## /give 명령어")
    w.append("")
    w.append("`give_commands.txt`에도 있습니다.")
    w.append("")
    w.append("```")
    for g in gives:
        w.append(g)
    w.append("```")
    w.append("")
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(w))


def main():
    os.makedirs(OUT, exist_ok=True)
    items = all_items()
    ids = [it["id"] for it in items]
    assert len(ids) == len(set(ids))
    write_pack(items)
    for m in MOBS:
        write_mythic(m)
    write_docs(items)
    preview(items, os.path.join(OUT, "preview.png"))
    print(f"{len(items)} items, {len(MOBS)} mobs -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
