"""지팡이 세트 모델 생성: python3 custom-items/tools/staff_set.py
(보통은 staffs_fx.py 를 실행하면 이 파일도 같이 돌아서 모델 + 이펙트 + 데이터팩이 한 번에 만들어진다)

등급마다 원소가 다른 마법 지팡이 다섯 개. 검 세트 고급판과 같은 방식(텍스처 밀도 6, 3차원 위치로 칠하기)으로 만든다.
모양은 staff_models.py 에 있다 (아래 shape_* 함수는 예전 저해상도 모양으로, 지금은 쓰지 않는다).
  일반 견습 지팡이(비전) / 고급 화염 지팡이 / 희귀 서리 지팡이 / 영웅 뇌전 지팡이 / 전설 성좌 지팡이(별)
지팡이 머리의 수정·보석·구슬은 어두운 곳에서도 빛난다 (모델 light_emission).

결과 (custom-items/staffs/):
  resourcepack/                리소스팩 폴더 (assets/staffs/...)
  <이름>.json / .png           Blockbench 로 열어 볼 수 있는 모델과 텍스처
  give_commands.txt            지급 명령어
"""

import json
import os
import shutil
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cherry_sword as cs  # noqa: E402  (텍스처 배치)
import sword_set as ss  # noqa: E402  (칠하기 규칙, 인벤토리 크기 계산, 명령어 문자열)
import staff_models as smod  # noqa: E402  (고급판 모양: 텍스처 밀도 6, 3차원 위치로 칠하기)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "staffs")
NS = "staffs"

solid, rim, rows, spiral = cs.solid, ss.rim, ss.rows, ss.spiral

# 모델은 세로로 세워 만든 뒤 (8, 8, 8) 을 축으로 -45도 돌린다 (검과 같은 좌표).
# 손에 쥐는 자리(y -1 ~ 4, 가운데 x 8.25)는 검 손잡이와 같고, 아래로 자루 끝이, 위로 지팡이 머리가 길게 뻗는다.
# 이름이 GLOW 로 시작하는 부품은 빛을 낸다.
GLOW = ("gem", "orb", "ice", "crys")


def grain(base, dark, hi):
    """나뭇결: 세로로 흐르는 줄과 군데군데 옹이."""
    def fn(x, y, w, h):
        if (x * 7 + y // 3) % 5 == 0:
            return dark
        return hi if (x + y * 3) % 11 == 0 else base
    return fn


def embers(base, dark, glow):
    """불에 그을린 나무: 검은 나무에 붉은 불씨 금이 군데군데."""
    def fn(x, y, w, h):
        k = (x * 5 + y * 3) % 17
        if k == 0:
            return glow
        return dark if k in (4, 9) else base
    return fn


def facet(base, hi, dark):
    """수정 면: 왼쪽 위가 밝고 오른쪽 아래가 어둡다, 가운데 빛줄기."""
    def fn(x, y, w, h):
        if x == 0 or y == 0:
            return hi
        if x == w - 1:
            return dark
        return hi if (x + y) % 4 == 0 else base
    return fn


def shaft(prefix, y_segs, x0, x1, z0, z1, paint):
    """자루 마디들: (y0, y1, x 어긋남) 목록."""
    return [(f"{prefix}{i}", (x0 + dx, y0, z0), (x1 + dx, y1, z1), paint) for i, (y0, y1, dx) in enumerate(y_segs)]


# ---------------------------------------------------------------- 1. 견습 지팡이 (비전)
def shape_apprentice():
    """구불구불한 참나무 자루, 천을 감은 손잡이, 머리는 세 갈래 나뭇가지가 하늘빛 수정을 감싸 쥐고 잎 하나가 달렸다."""
    wood = {"*": grain("wood", "wood_d", "wood_hi"), "up": solid("wood_hi"), "down": solid("wood_d")}
    dark = {"*": rim("wood", "wood_d")}
    crys = {"*": facet("cr", "cr_hi", "cr_d"), "up": solid("cr_hi")}
    parts = [("butt", (7.65, -12, 7.4), (8.85, -11, 8.6), dark)]
    parts += shaft("shaft", [(-11, -6, 0), (-6, -1, 0.15)], 7.75, 8.75, 7.5, 8.5, wood)
    parts += [("grip", (7.6, -1, 7.35), (8.9, 4, 8.65), {"*": rows("cloth", "cloth", "cloth_d")}),
              ("grip_t", (7.5, 3.5, 7.25), (9.0, 4, 8.75), {"*": solid("cloth_d")})]
    parts += shaft("upper", [(4, 9, -0.15), (9, 14, 0), (14, 18, 0.2)], 7.75, 8.75, 7.5, 8.5, wood)
    parts += [
        ("knot", (7.35, 18, 7.2), (9.15, 19.5, 8.8), dark),                    # 갈라지는 옹이
        ("prong_l", (6.6, 19.5, 7.65), (7.4, 23.0, 8.35), wood),               # 왼쪽 가지: 올라가다 안으로 굽는다
        ("prong_l2", (7.0, 23.0, 7.7), (7.8, 24.0, 8.3), wood),
        ("prong_r", (9.1, 19.5, 7.65), (9.9, 22.5, 8.35), wood),               # 오른쪽 가지
        ("prong_r2", (8.7, 22.5, 7.7), (9.5, 23.6, 8.3), wood),
        ("prong_f", (8.05, 19.5, 6.85), (8.45, 21.2, 7.3), wood),              # 앞뒤 짧은 가지
        ("prong_b", (8.05, 19.5, 8.7), (8.45, 21.2, 9.15), wood),
        ("leaf", (9.9, 21.2, 7.8), (11.0, 21.9, 8.2), {"*": solid("leaf"), "up": solid("leaf_hi")}),
        ("crys0", (7.4, 20.0, 7.3), (9.1, 22.8, 8.7), crys),               # 수정 (가지 사이에 떠 있다)
        ("crys1", (7.85, 22.6, 7.6), (8.65, 23.6, 8.4), crys),
        ("crys2", (8.0, 19.4, 7.75), (8.5, 20.0, 8.25), crys),
    ]
    return parts


# ---------------------------------------------------------------- 2. 화염 지팡이
def shape_fire():
    """불씨가 스민 검은 나무 자루에 쇠 띠 세 줄, 쇠 송곳 자루 끝,
    머리는 쇠 발톱 네 개가 불꽃 모양 루비를 움켜쥐었다."""
    char = {"*": embers("char", "char_d", "ember"), "up": solid("char_d"), "down": solid("char_d")}
    iron = {"*": rim("iron", "iron_d"), "up": solid("iron_hi")}
    hi = {"*": solid("iron_hi"), "down": solid("iron_d")}
    gem = {"*": facet("ruby", "ruby_hi", "ruby_d"), "up": solid("ruby_hi")}
    parts = [("spike", (7.95, -13.5, 7.75), (8.55, -12.5, 8.25), hi),
             ("butt", (7.6, -12.5, 7.35), (8.9, -11, 8.65), iron)]
    parts += shaft("shaft", [(-11, -6, 0), (-6, -1, 0)], 7.7, 8.8, 7.45, 8.55, char)
    parts += [("grip", (7.55, -1, 7.3), (8.95, 4, 8.7), {"*": spiral("leather", "leather_d")})]
    parts += shaft("upper", [(4, 10, 0), (10, 18, 0)], 7.7, 8.8, 7.45, 8.55, char)
    for i, y in enumerate((-6.5, 6.5, 14)):
        parts.append((f"band{i}", (7.5, y, 7.25), (9.0, y + 0.7, 8.75), iron))
    parts += [
        ("collar", (7.15, 18, 6.9), (9.35, 19.5, 9.1), iron),
        ("collar2", (7.45, 17.4, 7.2), (9.05, 18, 8.8), hi),
        # 발톱 네 개: 바깥으로 벌어져 올라가다 끝이 안으로 굽는다
        ("claw_l", (6.45, 19.5, 7.7), (7.15, 22.5, 8.3), iron), ("claw_l2", (6.85, 22.5, 7.75), (7.45, 24.0, 8.25), hi),
        ("claw_r", (9.35, 19.5, 7.7), (10.05, 22.5, 8.3), iron), ("claw_r2", (9.05, 22.5, 7.75), (9.65, 24.0, 8.25), hi),
        ("claw_f", (8.05, 19.5, 6.6), (8.45, 21.6, 7.15), iron), ("claw_f2", (8.05, 21.6, 6.95), (8.45, 22.6, 7.35), hi),
        ("claw_b", (8.05, 19.5, 9.35), (8.45, 21.6, 9.9), iron), ("claw_b2", (8.05, 21.6, 9.15), (8.45, 22.6, 9.55), hi),
        # 불꽃 모양 루비: 아래가 둥글고 위로 가늘게 솟는다
        ("gem0", (7.75, 19.7, 7.6), (8.75, 20.4, 8.4), gem),
        ("gem1", (7.3, 20.4, 7.25), (9.2, 22.6, 8.75), gem),
        ("gem2", (7.6, 22.6, 7.5), (8.9, 24.0, 8.5), gem),
        ("gem3", (7.95, 24.0, 7.75), (8.6, 25.2, 8.25), gem),
        ("gem4", (8.25, 25.2, 7.88), (8.6, 25.9, 8.12), {"*": solid("ruby_hi")}),
    ]
    return parts


# ---------------------------------------------------------------- 3. 서리 지팡이
def shape_frost():
    """은빛 나무 자루에 푸른 은실을 비스듬히 감고, 머리는 은 받침 위에 큰 얼음 수정 하나와
    양옆·앞뒤로 비스듬히 솟은 작은 수정들. 자루 끝에도 작은 얼음 송곳."""
    pale = {"*": lambda x, y, w, h: "wire" if (x + y) % 6 == 0 else ("pale_hi" if x == 0 else "pale"), "up": solid("pale_hi"), "down": solid("pale_d")}
    silver = {"*": rim("silver", "silver_d"), "up": solid("silver_hi")}
    ice = {"*": facet("ice", "ice_hi", "ice_d"), "up": solid("ice_hi")}
    parts = [("ice_butt", (7.9, -13.2, 7.75), (8.6, -12, 8.25), ice),
             ("butt", (7.6, -12, 7.35), (8.9, -11, 8.65), silver)]
    parts += shaft("shaft", [(-11, -6, 0), (-6, -1, 0)], 7.75, 8.75, 7.5, 8.5, pale)
    parts += [("grip", (7.6, -1, 7.35), (8.9, 4, 8.65), {"*": rows("cloth", "cloth_d")}),
              ("grip_b", (7.5, -1.4, 7.25), (9.0, -0.9, 8.75), silver),
              ("grip_t", (7.5, 3.9, 7.25), (9.0, 4.4, 8.75), silver)]
    parts += shaft("upper", [(4.4, 11, 0), (11, 17, 0)], 7.75, 8.75, 7.5, 8.5, pale)
    parts += [
        ("cup", (7.1, 17, 6.85), (9.4, 18.5, 9.15), silver),
        ("cup_l", (6.6, 18.0, 7.6), (7.1, 19.3, 8.4), silver),
        ("cup_r", (9.4, 18.0, 7.6), (9.9, 19.3, 8.4), silver),
        # 가운데 큰 수정 (위로 가늘어진다)
        ("ice0", (7.4, 18.5, 7.3), (9.1, 21.5, 8.7), ice),
        ("ice1", (7.6, 21.5, 7.45), (8.9, 24.2, 8.55), ice),
        ("ice2", (7.85, 24.2, 7.65), (8.65, 26.2, 8.35), ice),
        ("ice3", (8.05, 26.2, 7.85), (8.45, 27.4, 8.15), {"*": solid("ice_hi")}),
        # 왼쪽 수정 (계단처럼 바깥 위로)
        ("ice_l0", (6.35, 19.0, 7.55), (7.4, 21.4, 8.45), ice),
        ("ice_l1", (5.9, 21.0, 7.65), (6.75, 23.0, 8.35), ice),
        ("ice_l2", (5.6, 23.0, 7.78), (6.2, 24.0, 8.22), {"*": solid("ice_hi")}),
        # 오른쪽 수정 (조금 작게)
        ("ice_r0", (9.1, 19.0, 7.6), (10.0, 20.9, 8.4), ice),
        ("ice_r1", (9.7, 20.7, 7.7), (10.4, 22.3, 8.3), ice),
        ("ice_r2", (10.05, 22.3, 7.82), (10.55, 23.1, 8.18), {"*": solid("ice_hi")}),
        # 앞뒤 작은 수정
        ("ice_f", (7.9, 18.8, 6.5), (8.6, 21.0, 7.3), ice),
        ("ice_b", (7.9, 18.8, 8.7), (8.6, 21.4, 9.5), ice),
    ]
    return parts


# ---------------------------------------------------------------- 4. 뇌전 지팡이
def shape_thunder():
    """검은 쇠 자루에 금 띠, 금 날개 장식 위로 팔각 금 고리가 서 있고, 고리 안에 번개 구슬이 떠 있다.
    고리 꼭대기에는 번개 모양 금 장식이 솟는다."""
    dark = {"*": rows("dark", "dark", "dark_hi"), "up": solid("dark_hi"), "down": solid("dark_d")}
    gold = {"*": rim("gold", "gold_d"), "up": solid("gold_hi"), "down": solid("gold_d")}
    ghi = {"*": solid("gold_hi"), "down": solid("gold")}
    orb = {"*": facet("orb", "orb_hi", "orb_d"), "up": solid("orb_hi")}
    parts = [("spike", (7.95, -13.5, 7.75), (8.55, -12.5, 8.25), ghi),
             ("butt", (7.6, -12.5, 7.35), (8.9, -11, 8.65), gold)]
    parts += shaft("shaft", [(-11, -6, 0), (-6, -1, 0)], 7.7, 8.8, 7.45, 8.55, dark)
    parts += [("grip", (7.55, -1, 7.3), (8.95, 4, 8.7), {"*": rows("leather", "leather", "gold_d")})]
    parts += shaft("upper", [(4, 10, 0), (10, 17, 0)], 7.7, 8.8, 7.45, 8.55, dark)
    for i, y in enumerate((-8, -3.2, 5.5, 12.5)):
        parts.append((f"band{i}", (7.5, y, 7.25), (9.0, y + 0.6, 8.75), gold))
    parts += [
        ("collar", (7.15, 17, 6.95), (9.35, 18.6, 9.05), gold),
        # 날개 장식 (양옆으로 펼친 깃 세 단)
        ("wing_l0", (5.9, 17.4, 7.75), (7.15, 18.2, 8.25), gold), ("wing_l1", (5.2, 17.9, 7.8), (6.2, 18.9, 8.2), ghi),
        ("wing_l2", (4.8, 18.6, 7.85), (5.5, 19.6, 8.15), gold),
        ("wing_r0", (9.35, 17.4, 7.75), (10.6, 18.2, 8.25), gold), ("wing_r1", (10.3, 17.9, 7.8), (11.3, 18.9, 8.2), ghi),
        ("wing_r2", (11.0, 18.6, 7.85), (11.7, 19.6, 8.15), gold),
        # 팔각 고리 (가운데 x 8.25, y 22.6)
        ("ring_b", (6.65, 18.6, 7.6), (9.85, 19.2, 8.4), gold),
        ("ring_t", (6.65, 26.0, 7.6), (9.85, 26.6, 8.4), gold),
        ("ring_l", (5.25, 20.1, 7.6), (5.85, 25.1, 8.4), gold),
        ("ring_r", (10.65, 20.1, 7.6), (11.25, 25.1, 8.4), gold),
        ("ring_bl", (5.85, 19.2, 7.6), (6.65, 20.1, 8.4), gold), ("ring_br", (9.85, 19.2, 7.6), (10.65, 20.1, 8.4), gold),
        ("ring_tl", (5.85, 25.1, 7.6), (6.65, 26.0, 8.4), gold), ("ring_tr", (9.85, 25.1, 7.6), (10.65, 26.0, 8.4), gold),
        # 번개 구슬 (상자 세 개를 엇갈려 둥글게)
        ("orb0", (7.05, 21.4, 7.05), (9.45, 23.8, 9.45), orb),
        ("orb1", (7.35, 21.05, 7.35), (9.15, 24.15, 9.15), orb),
        ("orb2", (6.7, 21.75, 7.35), (9.8, 23.45, 9.15), orb),
        # 꼭대기 번개 장식 (지그재그)
        ("bolt0", (7.95, 26.6, 7.85), (8.6, 27.8, 8.15), ghi),
        ("bolt1", (8.3, 27.6, 7.85), (9.2, 28.2, 8.15), ghi),
        ("bolt2", (8.6, 28.2, 7.85), (9.2, 29.4, 8.15), ghi),
        ("bolt3", (8.25, 29.2, 7.88), (8.75, 30.0, 8.12), {"*": solid("orb_hi")}),
    ]
    return parts


SHAPES = smod.SHAPES

TIERS = dict(ss.TIERS, 전설="gold")

# skills: 아이템 설명에 들어가는 줄. 스킬 숫자는 staffs.sk 와 같게 맞춘다
STAFFS = [
    {
        "id": "apprentice_staff", "name": "견습 지팡이", "tier": "일반", "shape": "apprentice",
        "skills": ["우클릭: 마법탄 (빛 구슬 한 발, 피해 7, 쿨타임 1초)"],
        "desc": "구불구불한 참나무 자루, 천을 감은 손잡이, 세 갈래 나뭇가지가 감싸 쥔 하늘빛 수정",
        "pal": {"wood": (150, 104, 62), "wood_d": (104, 70, 40), "wood_hi": (182, 136, 88),
                "cloth": (90, 120, 170), "cloth_d": (64, 88, 132), "leaf": (88, 160, 70), "leaf_hi": (130, 200, 100),
                "cr": (140, 205, 255), "cr_hi": (225, 245, 255), "cr_d": (80, 140, 220)},
    },
    {
        "id": "fire_staff", "name": "화염 지팡이", "tier": "고급", "shape": "fire",
        "skills": ["우클릭: 화염구 (맞은 자리 3칸 폭발, 피해 11, 불 붙음, 쿨타임 3초)"],
        "desc": "불씨가 스민 검은 나무 자루와 쇠 띠, 쇠 발톱 네 개가 움켜쥔 불꽃 모양 루비",
        "pal": {"char": (62, 44, 38), "char_d": (40, 28, 26), "ember": (240, 110, 40),
                "iron": (128, 128, 138), "iron_hi": (170, 170, 182), "iron_d": (84, 84, 94),
                "leather": (110, 60, 40), "leather_d": (78, 40, 28),
                "ruby": (226, 52, 34), "ruby_hi": (255, 170, 90), "ruby_d": (150, 22, 22)},
    },
    {
        "id": "frost_staff", "name": "서리 지팡이", "tier": "희귀", "shape": "frost",
        "skills": ["우클릭: 얼음 창 (꿰뚫고 날아가 지나간 적 모두 피해 9, 구속 2초, 쿨타임 4초)",
                   "웅크리고 우클릭: 빙결 (바라보는 곳에 얼음 가시, 주변 3.5칸 피해 12, 3초 얼림, 쿨타임 12초)"],
        "desc": "은빛 나무 자루에 감은 푸른 은실, 은 받침 위의 큰 얼음 수정과 비스듬히 솟은 작은 수정들",
        "pal": {"pale": (214, 222, 230), "pale_hi": (238, 242, 248), "pale_d": (170, 180, 196), "wire": (96, 140, 200),
                "silver": (196, 204, 218), "silver_hi": (236, 240, 248), "silver_d": (132, 142, 160),
                "cloth": (60, 96, 150), "cloth_d": (40, 66, 110),
                "ice": (150, 218, 250), "ice_hi": (230, 250, 255), "ice_d": (90, 166, 228)},
    },
    {
        "id": "thunder_staff", "name": "뇌전 지팡이", "tier": "영웅", "shape": "thunder",
        "skills": ["때리기: 감전 (맞은 적 주변 4칸의 다른 적에게 전기가 튀어 피해 4)",
                   "우클릭: 연쇄 번개 (앞의 적을 치고 가까운 적에게 3번 튄다, 한 번에 피해 9, 쿨타임 5초)",
                   "웅크리고 우클릭: 천둥벼락 (바라보는 곳에 벼락 세 번, 한 번에 주변 3칸 피해 9, 쿨타임 15초)"],
        "desc": "검은 쇠 자루와 금 띠, 금 날개 장식 위 팔각 금 고리 안에 떠 있는 번개 구슬, 꼭대기의 번개 장식",
        "pal": {"dark": (58, 58, 70), "dark_hi": (88, 88, 104), "dark_d": (36, 36, 46),
                "gold": (236, 196, 84), "gold_hi": (255, 232, 140), "gold_d": (184, 136, 48), "leather": (40, 36, 44),
                "orb": (255, 222, 80), "orb_hi": (255, 252, 214), "orb_d": (226, 160, 30)},
    },
    {
        "id": "celestial_staff", "name": "성좌 지팡이", "tier": "전설", "shape": "celestial",
        "skills": ["때리기: 별똥 (맞은 적 위로 작은 별이 떨어져 피해 5)",
                   "우클릭: 유성 (바라보는 곳에 유성이 떨어져 주변 3.5칸 피해 14, 밀어냄, 쿨타임 6초)",
                   "웅크리고 우클릭: 유성우 (바라보는 곳 주변에 유성 7개, 하나에 주변 2.5칸 피해 8, 쿨타임 16초)"],
        "desc": "별자리를 새긴 밤하늘빛 자루, 자수정을 박은 금 왕관 위로 은빛 초승달이 감싼 여덟 갈래 별 수정",
        "pal": {},
    },
]
BASE = "stick"          # 쓰기 동작이 없는 막대기 (우클릭해도 아무 일 없이 스킬만 나간다)


def staff_components(k):
    """give 명령어 컴포넌트. 스킬(staffs.sk)은 이름과 설명 첫 줄("<등급> 등급")로 지팡이를 알아본다."""
    color = TIERS[k["tier"]]
    return {
        "minecraft:item_model": f"{NS}:{k['id']}",
        "minecraft:custom_name": {"text": k["name"], "color": color, "italic": False},
        "minecraft:lore": [{"text": f"{k['tier']} 등급", "color": color, "italic": False}, {"text": "", "italic": False}]
        + [{"text": t, "color": "gray", "italic": False} for t in k["skills"]],
        "minecraft:max_stack_size": 1,
    }


def give_command(k):
    comps = ",".join(f"{kk}={ss.snbt(vv)}" for kk, vv in staff_components(k).items())
    return f"/give @s minecraft:{BASE}[{comps}]"


# 손·바닥·액자 등의 표시: 바닐라 handheld 값에 z 축 -45도를 더한다 (모델은 세워 두고 여기서 눕힌다)
HELD = {
    "thirdperson_righthand": ([0, -90, 55], [0, 4.0, 0.5], 0.85),
    "thirdperson_lefthand": ([0, 90, -55], [0, 4.0, 0.5], 0.85),
    "firstperson_righthand": ([0, -90, 25], [1.13, 3.2, 1.13], 0.68),
    "firstperson_lefthand": ([0, 90, -25], [1.13, 3.2, 1.13], 0.68),
    "ground": ([0, 0, 0], [0, 2, 0], 0.5),
    "head": ([0, 180, 0], [0, 13, 7], 1.0),
    "fixed": ([0, 180, 0], [0, 0, 0], 1.0),
}
TILT = -45


def gui_fit(elements, half_max=7.3):
    """인벤토리: 부품마다 자기 회전을 한 뒤 -45도 눕힌 실제 꼭짓점이 칸 안에 들도록 줄이고 가운데로 옮긴다."""
    xs, ys = [], []
    for e in elements:
        f, t = e["from"], e["to"]
        r = e.get("rotation")
        for x in (f[0], t[0]):
            for y in (f[1], t[1]):
                for z in (f[2], t[2]):
                    p = (x, y, z)
                    if r:
                        p = smod.rot_pt(p, r["axis"], r["angle"], r["origin"])
                    p = smod.rot_pt(p, "z", TILT, (8, 8, 8))
                    xs.append(p[0])
                    ys.append(p[1])
    half = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
    s = min(1.0, half_max / half)
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    return round(s, 3), [round(-(mx - 8) * s, 2), round(-(my - 8) * s, 2), 0]


def build_one(k):
    cs.PAL = dict(k["pal"])
    cs.PARTS = SHAPES[k["shape"]]()
    cs.D = smod.HQ_D
    for t in (256, 512, 1024, 2048):                      # 부품이 다 들어가는 가장 작은 텍스처
        cs.T = t
        try:
            img, elements = cs.build()
            break
        except SystemExit:
            continue
    # cherry_sword.build 는 모든 부품을 -45도 눕힌다. 지팡이는 부품마다 자기 회전을 쓰고 눕히기는 display 에서 한다
    dy = cs.DY
    for e in elements:
        r = smod.ROT.get(e["name"])
        if r:
            ax, ang, o = r
            e["rotation"] = {"angle": ang, "axis": ax, "origin": [round(o[0], 4), round(o[1] + dy, 4), round(o[2], 4)]}
        else:
            e.pop("rotation", None)
        e["from"] = [round(v, 4) for v in e["from"]]
        e["to"] = [round(v, 4) for v in e["to"]]
    names, level = smod.GLOW[k["shape"]]
    for e in elements:
        if e["name"].startswith(names):
            e["light_emission"] = level
    gui_scale, gui_move = gui_fit(elements)
    display = {n: {"rotation": [r[0], r[1], r[2] + TILT], "translation": t, "scale": [sc] * 3}
               for n, (r, t, sc) in HELD.items()}
    display["gui"] = {"rotation": [0, 0, TILT], "translation": gui_move, "scale": [gui_scale] * 3}
    model = {
        "parent": "minecraft:item/handheld",
        "textures": {"0": f"{NS}:item/{k['id']}", "particle": f"{NS}:item/{k['id']}"},
        "gui_light": "front",
        "display": display,
        "elements": elements,
    }
    return img, model


write = ss.write


def main():
    base_parts, base_pal, base_t, base_d = cs.PARTS, dict(cs.PAL), cs.T, cs.D
    rp = os.path.join(OUT, "resourcepack")
    if os.path.isdir(rp):
        shutil.rmtree(rp)
    write(os.path.join(rp, "pack.mcmeta"), json.dumps({"pack": {
        "description": "지팡이 세트 (staffs:*)",
        "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
        "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2))
    for k in STAFFS:
        img, model = build_one(k)
        kid = k["id"]
        write(os.path.join(rp, f"assets/{NS}/items/{kid}.json"),
              json.dumps({"model": {"type": "minecraft:model", "model": f"{NS}:item/{kid}"}}, indent=2))
        write(os.path.join(rp, f"assets/{NS}/models/item/{kid}.json"), json.dumps(model, ensure_ascii=False, indent=1))
        tex = os.path.join(rp, f"assets/{NS}/textures/item/{kid}.png")
        os.makedirs(os.path.dirname(tex), exist_ok=True)
        img.save(tex)
        write(os.path.join(OUT, f"{kid}.json"),
              json.dumps(dict(model, textures={"0": kid, "particle": kid}), ensure_ascii=False, indent=1))
        img.save(os.path.join(OUT, f"{kid}.png"))
        print(f"  {kid}: {len(model['elements'])} parts, texture {img.size[0]}")
    cs.PARTS, cs.PAL, cs.T, cs.D = base_parts, base_pal, base_t, base_d
    with open(os.path.join(OUT, "give_commands.txt"), "w", encoding="utf-8") as fh:
        for k in STAFFS:
            fh.write(give_command(k) + "\n")
    print("saved:", ", ".join(k["id"] for k in STAFFS), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
