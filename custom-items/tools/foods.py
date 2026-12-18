"""커스텀 음식 (작물·생선 요리) 만들기: python3 custom-items/tools/foods.py

바닐라 작물(감자, 당근, 비트, 호박, 밀, 사탕수수, 열매, 코코아, 사과, 버섯, 켈프, 대나무)과
물고기(대구, 연어, 열대어, 복어)로 조리 기구(가마솥, 철판 화덕)에서 만드는 음식 28가지.

만드는 것
  custom-items/custom-food/resourcepack/          16x16 텍스처와 아이템 모델 (네임스페이스 food:)
  custom-items/custom-food/커스텀음식_리소스팩.zip
  custom-items/custom-food/README.md, give_commands.txt, preview.png
  custom-items/custom-food/skript/cooking_food.sk  조리 기구 우클릭 -> 요리 메뉴 -> 재료 빼고 요리 -> 음식 주기
                                                   (cooking/skript/cooking_stations.sk 와 함께 쓴다)

아이템 바탕은 bread. minecraft:food / consumable 로 배고픔, 포만감, 먹는 시간, 효과를 덮어쓰고,
그릇·병 요리는 먹으면 그릇·빈 병이 돌아온다 (use_remainder).
모든 음식에 minecraft:custom_data={custom_food:{id,station}} 가 붙는다.
"""

import json
import math
import os
import re
import shutil
import zipfile

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "custom-items", "custom-food")
RP = os.path.join(OUT, "resourcepack")
SK = os.path.join(OUT, "skript", "cooking_food.sk")
NS = "food"
FIXED_TIME = (2026, 1, 1, 0, 0, 0)

STATIONS = {"pot": ("가마솥", "가마솥 요리"), "griddle": ("철판 화덕", "철판 요리")}

# 재료: 아이디 -> (Skript 이름, 한글 이름)
ING = {
    "potato": ("potato", "감자"), "carrot": ("carrot", "당근"), "beetroot": ("beetroot", "비트"),
    "pumpkin": ("pumpkin", "호박"), "wheat": ("wheat", "밀"), "sugar": ("sugar", "설탕"),
    "sweet_berries": ("sweet berries", "달콤한 열매"), "glow_berries": ("glow berries", "발광 열매"),
    "cocoa": ("cocoa beans", "코코아 콩"), "apple": ("apple", "사과"),
    "red_mushroom": ("red mushroom", "빨간 버섯"), "brown_mushroom": ("brown mushroom", "갈색 버섯"),
    "kelp": ("kelp", "켈프"), "dried_kelp": ("dried kelp", "말린 켈프"), "bamboo": ("bamboo", "대나무"),
    "cod": ("cod", "생대구"), "salmon": ("salmon", "생연어"),
    "tropical_fish": ("tropical fish", "열대어"), "pufferfish": ("pufferfish", "복어"),
    "bowl": ("bowl", "그릇"), "bottle": ("glass bottle", "유리병"),
}

# 효과: 아이디 -> 한글
EFFECTS = {"night_vision": "야간 투시", "regeneration": "재생", "water_breathing": "수중 호흡",
           "resistance": "저항", "absorption": "흡수", "speed": "신속", "haste": "성급함",
           "fire_resistance": "화염 저항", "strength": "힘", "dolphins_grace": "돌고래의 우아함"}

# ---------------------------------------------------------------- 음식
# id, 이름, 조리 기구, 재료 [(재료, 개수)], 조리 시간(초), 배고픔, 포만감, 효과 [(효과, 초, 단계)],
# 그림 (템플릿, 설정), 설명, 먹는 방식 {anim, secs, stack, remainder}
FOODS = [
    # ---------------- 가마솥 (끓이기)
    dict(id="potato_soup", name="감자 수프", st="pot", need=[("potato", 3), ("bowl", 1)], time=6,
         nut=7, sat=8.4, eff=[], desc="감자를 푹 삶아 곱게 으깬 걸쭉한 수프",
         art=("bowl", dict(liquid=(226, 210, 158), bits=[("potato", 4, 7), ("potato", 9, 8), ("herb", 7, 6)]))),
    dict(id="carrot_soup", name="당근 수프", st="pot", need=[("carrot", 3), ("bowl", 1)], time=6,
         nut=7, sat=8.4, eff=[("night_vision", 30, 1)], desc="눈이 맑아지는 주황빛 수프",
         art=("bowl", dict(liquid=(236, 126, 38), swirl=(250, 236, 208)))),
    dict(id="pumpkin_porridge", name="단호박죽", st="pot", need=[("pumpkin", 1), ("sugar", 1), ("bowl", 1)],
         time=8, nut=8, sat=9.6, eff=[("regeneration", 5, 1)], desc="달큰하고 부드러운 노란 죽",
         art=("bowl", dict(liquid=(246, 178, 44), bits=[("seed", 5, 7), ("seed", 8, 6), ("seed", 10, 8)]))),
    dict(id="veggie_stew", name="채소 스튜", st="pot",
         need=[("potato", 1), ("carrot", 1), ("beetroot", 2), ("bowl", 1)], time=10,
         nut=10, sat=13.0, eff=[("regeneration", 8, 1)], desc="밭에서 나는 건 다 넣고 오래 끓였다",
         art=("bowl", dict(liquid=(142, 74, 40), bits=[("potato", 3, 7), ("carrot", 7, 6), ("beet", 10, 7),
                                                      ("carrot", 6, 8)]))),
    dict(id="kelp_soup", name="미역국", st="pot", need=[("kelp", 4), ("bowl", 1)], time=8,
         nut=8, sat=9.6, eff=[("water_breathing", 60, 1)], desc="바다 내음 나는 맑은 국. 한 그릇이면 숨이 길어진다",
         art=("bowl", dict(liquid=(146, 116, 70), kelp=True))),
    dict(id="beet_soup", name="비트 수프", st="pot", need=[("beetroot", 3), ("potato", 1), ("bowl", 1)],
         time=8, nut=8, sat=9.6, eff=[("resistance", 30, 1)], desc="새빨간 비트를 졸여 만든 진한 수프",
         art=("bowl", dict(liquid=(150, 28, 58), bits=[("cream", 7, 7), ("herb", 4, 7)]))),
    dict(id="mushroom_hotpot", name="버섯 전골", st="pot",
         need=[("red_mushroom", 1), ("brown_mushroom", 2), ("carrot", 1), ("bowl", 1)], time=10,
         nut=9, sat=11.0, eff=[("absorption", 60, 1)], desc="버섯 세 송이가 보글보글 끓는 얼큰한 전골",
         art=("bowl", dict(liquid=(194, 84, 36), bits=[("bmush", 3, 6), ("rmush", 7, 6), ("bmush", 10, 7)]))),
    dict(id="berry_jam", name="열매 잼", st="pot", need=[("sweet_berries", 4), ("sugar", 1), ("bottle", 1)],
         time=8, nut=4, sat=3.0, eff=[("speed", 20, 1)], desc="달콤한 열매를 설탕에 졸였다. 한 숟갈이면 발이 가볍다",
         art=("jar", dict(jam=(176, 22, 44))), eat=dict(stack=16, remainder="glass_bottle", secs=1.2)),
    dict(id="hot_choco", name="핫초코", st="pot", need=[("cocoa", 2), ("sugar", 1), ("bottle", 1)], time=6,
         nut=4, sat=4.8, eff=[("haste", 60, 1)], desc="코코아 콩을 갈아 끓인 따뜻한 음료",
         art=("bottle", dict(liquid=(112, 64, 38), foam=(214, 180, 140))),
         eat=dict(anim="drink", stack=16, remainder="glass_bottle", secs=1.6)),
    dict(id="glow_tea", name="발광 열매 차", st="pot", need=[("glow_berries", 3), ("sugar", 1), ("bottle", 1)],
         time=6, nut=4, sat=4.8, eff=[("night_vision", 120, 1)], desc="동굴에서 딴 열매로 우린 차. 마시면 어둠이 걷힌다",
         art=("bottle", dict(liquid=(252, 196, 72), foam=(255, 238, 160), glow=True)),
         eat=dict(anim="drink", stack=16, remainder="glass_bottle", secs=1.6)),
    # ---------------- 가마솥 생선 요리
    dict(id="cod_stew", name="대구탕", st="pot", need=[("cod", 2), ("potato", 1), ("bowl", 1)], time=8,
         nut=9, sat=11.0, eff=[("regeneration", 5, 1)], desc="뽀얀 국물에 대구 살이 큼직하게 들었다",
         art=("bowl", dict(liquid=(226, 222, 196), bits=[("cod", 3, 7), ("cod", 8, 6), ("herb", 10, 8),
                                                      ("potato", 6, 8)]))),
    dict(id="salmon_chowder", name="연어 크림수프", st="pot",
         need=[("salmon", 2), ("potato", 1), ("brown_mushroom", 1), ("bowl", 1)], time=10,
         nut=9, sat=11.0, eff=[("absorption", 60, 1)], desc="연어와 감자를 넣고 진하게 끓인 크림수프",
         art=("bowl", dict(liquid=(240, 222, 186), bits=[("salmon", 3, 7), ("salmon", 9, 6), ("bmush", 6, 7),
                                                      ("herb", 10, 8)]))),
    dict(id="fish_spicy_stew", name="생선 매운탕", st="pot",
         need=[("tropical_fish", 2), ("cod", 1), ("carrot", 1), ("bowl", 1)], time=10,
         nut=10, sat=12.0, eff=[("strength", 30, 1)], desc="빨갛고 얼큰한 국물. 한 숟갈 뜨면 힘이 솟는다",
         art=("bowl", dict(liquid=(196, 58, 30), bits=[("cod", 3, 7), ("carrot", 7, 6), ("cod", 9, 8),
                                                      ("herb", 5, 6)]))),
    dict(id="puffer_soup", name="복어 맑은탕", st="pot", need=[("pufferfish", 1), ("kelp", 2), ("bowl", 1)],
         time=12, nut=8, sat=10.0, eff=[("water_breathing", 90, 1), ("dolphins_grace", 30, 1)],
         desc="독은 깨끗이 손질했다. 먹고 나면 물살을 가르듯 헤엄친다",
         art=("bowl", dict(liquid=(214, 220, 196), kelp=True, bits=[("cod", 8, 6), ("herb", 4, 6)]))),
    # ---------------- 철판 화덕 (볶기, 굽기)
    dict(id="potato_jeon", name="감자전", st="griddle", need=[("potato", 3), ("wheat", 1)], time=5,
         nut=7, sat=8.4, eff=[], desc="감자를 갈아 철판에 바삭하게 부쳤다",
         art=("flat", dict(base=(232, 194, 96), rim=(196, 132, 48), bits="scallion"))),
    dict(id="fries", name="감자튀김", st="griddle", need=[("potato", 2)], time=4,
         nut=5, sat=5.0, eff=[], desc="기름 두른 철판에 튀기듯 구운 감자. 손이 멈추지 않는다",
         art=("fries", {}), eat=dict(secs=0.8)),
    dict(id="pumpkin_jeon", name="호박전", st="griddle", need=[("pumpkin", 1), ("wheat", 1)], time=5,
         nut=7, sat=8.4, eff=[], desc="얇게 저민 호박에 밀가루 옷을 입혀 부쳤다",
         art=("flat", dict(base=(242, 176, 66), rim=(198, 116, 36), bits="slices"))),
    dict(id="veggie_skewer", name="채소 꼬치", st="griddle",
         need=[("potato", 1), ("carrot", 1), ("beetroot", 1), ("bamboo", 1)], time=6,
         nut=8, sat=10.0, eff=[("strength", 20, 1)], desc="대나무 꼬치에 꿰어 불맛을 입힌 채소",
         art=("skewer", dict(chunks=["potato", "carrot", "beet"]))),
    dict(id="mushroom_skewer", name="버섯 꼬치", st="griddle",
         need=[("brown_mushroom", 2), ("red_mushroom", 1), ("bamboo", 1)], time=6,
         nut=7, sat=8.4, eff=[("resistance", 20, 1)], desc="통버섯 세 개를 꿰어 노릇하게 구웠다",
         art=("skewer", dict(chunks=["bmush", "rmush", "bmush"]))),
    dict(id="berry_pancake", name="열매 팬케이크", st="griddle",
         need=[("wheat", 2), ("sweet_berries", 2), ("sugar", 1)], time=6,
         nut=8, sat=9.6, eff=[("speed", 30, 1)], desc="세 장 쌓은 팬케이크 위에 열매 시럽을 듬뿍",
         art=("stack", {})),
    dict(id="choco_crepe", name="초코 크레페", st="griddle", need=[("wheat", 2), ("cocoa", 2), ("sugar", 1)],
         time=6, nut=8, sat=8.0, eff=[("haste", 30, 1)], desc="얇게 부친 반죽을 접고 초코를 뿌렸다",
         art=("crepe", {})),
    dict(id="apple_pie", name="사과 파이", st="griddle", need=[("apple", 2), ("wheat", 2), ("sugar", 1)],
         time=8, nut=9, sat=10.8, eff=[("regeneration", 5, 1)], desc="격자 무늬 껍질 아래 설탕에 졸인 사과",
         art=("pie", {})),
    dict(id="kelp_bugak", name="켈프 부각", st="griddle", need=[("dried_kelp", 4), ("wheat", 1)], time=4,
         nut=4, sat=3.0, eff=[], desc="말린 켈프에 반죽을 입혀 바삭하게 튀겼다",
         art=("chips", {}), eat=dict(secs=0.8)),
    dict(id="hotteok", name="호떡", st="griddle", need=[("wheat", 2), ("sugar", 2)], time=5,
         nut=6, sat=7.2, eff=[("fire_resistance", 30, 1)], desc="속에 녹은 설탕이 뜨겁다. 한 입 먹으면 불도 무섭지 않다",
         art=("flat", dict(base=(214, 150, 66), rim=(160, 92, 34), bits="sugar"))),
    # ---------------- 철판 화덕 생선 요리
    dict(id="grilled_cod", name="대구 구이", st="griddle", need=[("cod", 2)], time=5,
         nut=7, sat=9.0, eff=[], desc="소금만 뿌려 통째로 노릇하게 구운 대구",
         art=("fish", dict(body=(200, 164, 112), belly=(236, 214, 170), back=(132, 100, 64)))),
    dict(id="salmon_steak", name="연어 스테이크", st="griddle", need=[("salmon", 2), ("carrot", 1)], time=6,
         nut=9, sat=12.8, eff=[("strength", 20, 1)], desc="두툼하게 썬 연어를 겉만 바삭하게 구웠다",
         art=("steak", {})),
    dict(id="fish_skewer", name="생선 꼬치", st="griddle",
         need=[("cod", 1), ("salmon", 1), ("tropical_fish", 1), ("bamboo", 1)], time=6,
         nut=9, sat=11.0, eff=[("speed", 30, 1)], desc="세 가지 생선 살을 꿰어 불맛을 입혔다",
         art=("skewer", dict(chunks=["cod", "salmon", "tropic"]))),
    dict(id="fish_cutlet", name="생선까스", st="griddle", need=[("cod", 2), ("wheat", 2)], time=6,
         nut=8, sat=10.0, eff=[("haste", 30, 1)], desc="대구 살에 빵가루 옷을 입혀 바삭하게 튀겼다",
         art=("cutlet", {})),
]


# ---------------------------------------------------------------- 그리기 (16x16)
def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def dark(c, k=0.7):
    return tuple(int(v * k) for v in c[:3])


def light(c, t=0.35):
    return mix(c, (255, 255, 240), t)


class C:
    """16x16 캔버스. px[(x,y)] = (r,g,b[,a])"""

    def __init__(self):
        self.px = {}

    def set(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < 16 and 0 <= y < 16:
            self.px[(x, y)] = c

    def rect(self, x, y, w, h, c):
        for i in range(w):
            for j in range(h):
                self.set(x + i, y + j, c)

    def ell(self, cx, cy, rx, ry, fn):
        for y in range(16):
            for x in range(16):
                dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                if dx * dx + dy * dy <= 1:
                    c = fn(x, y, dx, dy)
                    if c:
                        self.set(x, y, c)

    def line(self, pts, c):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0), 1)
            for i in range(int(n) + 1):
                self.set(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)

    def outline(self, k=0.6, keep=()):
        """가장자리 픽셀을 같은 색의 어두운 색으로 (바닐라 아이템처럼). keep 은 건드리지 않을 픽셀"""
        edge = []
        for (x, y), c in self.px.items():
            if (x, y) in keep or (len(c) == 4 and c[3] < 255):
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx, y + dy) not in self.px:
                    edge.append((x, y))
                    break
        for p in edge:
            self.px[p] = dark(self.px[p], k)

    def image(self):
        img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            img.putpixel((x, y), c if len(c) == 4 else c + (255,))
        return img


WOOD = (168, 116, 66)
WOOD_IN = (110, 72, 40)
GLASS = (200, 226, 236, 150)
GLASS_HI = (240, 250, 255)

# 건더기 조각 (2x2 판 + 밝은 윗줄)
BIT = {
    "potato": ((242, 214, 120), (252, 236, 170)), "carrot": ((236, 118, 28), (255, 166, 70)),
    "beet": ((150, 24, 54), (190, 56, 86)), "herb": ((84, 150, 52), (126, 196, 80)),
    "seed": ((246, 234, 196), (255, 250, 230)), "cream": ((244, 238, 226), (255, 255, 250)),
    "rmush": ((204, 40, 36), (240, 228, 220)), "bmush": ((150, 106, 72), (190, 146, 104)),
    "cod": ((232, 226, 210), (255, 252, 242)), "salmon": ((238, 122, 88), (255, 176, 140)),
}


def draw_bowl(c, liquid, bits=(), swirl=None, kelp=False):
    # 그릇 몸통 (아래 반원). 왼쪽이 밝고 오른쪽이 어둡다. 가운데 나뭇결 선 하나
    for y in range(8, 14):
        hw = 7.2 * math.sqrt(max(0, 1 - ((y - 7.5) / 6.6) ** 2))
        for x in range(16):
            dx = x + 0.5 - 8
            if abs(dx) <= hw:
                t = (dx / max(hw, 1) + 1) / 2
                col = mix(light(WOOD, 0.25), dark(WOOD, 0.72), t)
                if y == 11:
                    col = dark(col, 0.85)
                c.set(x, y, col)
    c.rect(5, 14, 6, 1, dark(WOOD, 0.7))
    # 테두리 안쪽 벽, 그 위에 국물
    c.ell(8, 7.4, 7.4, 3.0, lambda x, y, dx, dy: light(WOOD, 0.15) if dy > 0.55 else WOOD_IN)
    c.ell(8, 7.7, 6.0, 2.2, lambda x, y, dx, dy: light(liquid, 0.25) if dy < -0.3 and dx < 0.2 else liquid)
    if swirl:
        c.line([(4, 7), (6, 8), (9, 8), (11, 7)], swirl)
        c.line([(7, 6), (9, 6)], swirl)
    if kelp:
        g, g2 = (46, 92, 40), (70, 124, 54)
        c.line([(3, 7), (5, 8), (7, 7)], g)
        c.line([(8, 8), (10, 7), (12, 8)], g2)
        c.line([(6, 6), (8, 6)], g)
    for kind, x, y in bits:
        base, hi = BIT[kind]
        if kind in ("rmush", "bmush"):  # 버섯 갓: 위는 갓 색, 아래 줄은 밝은 자루
            c.rect(x, y, 3, 1, base)
            c.set(x + 1, y + 1, (236, 222, 200))
            if kind == "rmush":
                c.set(x + 1, y, hi)
        elif kind == "herb":
            c.line([(x, y), (x + 2, y)], base)
        else:
            c.rect(x, y, 2, 1, hi)
            c.rect(x, y + 1, 2, 1, base)
    c.outline(0.62)


def draw_bottle(c, liquid, foam, glow=False):
    cork = (150, 104, 62)
    c.rect(6, 1, 4, 2, cork)
    c.rect(6, 1, 4, 1, light(cork, 0.3))
    c.rect(6, 3, 4, 2, GLASS)
    c.set(6, 3, GLASS_HI)
    # 둥근 몸통: 위는 빈 유리, 아래는 음료. 맨 윗줄 거품
    def body(x, y, dx, dy):
        if y >= 8:
            t = (dx + 1) / 2
            col = mix(light(liquid, 0.2), dark(liquid, 0.8), t)
            if y == 8:
                col = foam
            return col
        return GLASS
    c.ell(8, 10.2, 5.6, 5.0, body)
    c.line([(4, 8), (4, 11)], GLASS_HI)
    c.set(5, 7, GLASS_HI)
    if glow:
        c.line([(9, 10), (10, 11)], (255, 250, 200))
        c.set(7, 12, (255, 250, 200))
    c.outline(0.6, keep=[p for p, v in c.px.items() if len(v) == 4])
    for (x, y), v in list(c.px.items()):  # 유리 가장자리는 불투명한 밝은 선
        if len(v) == 4 and any((x + a, y + b) not in c.px for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            c.px[(x, y)] = (176, 204, 216)


def draw_jar(c, jam):
    cloth, tie = (236, 226, 200), (190, 60, 60)
    c.rect(3, 2, 10, 3, cloth)
    c.rect(3, 2, 10, 1, (250, 244, 228))
    c.rect(4, 4, 8, 1, tie)
    c.rect(4, 5, 8, 10, GLASS)
    c.rect(5, 6, 6, 8, jam)
    c.rect(5, 6, 6, 1, light(jam, 0.25))
    c.rect(10, 7, 1, 7, dark(jam, 0.75))
    c.rect(5, 9, 6, 3, (240, 228, 196))          # 이름표
    c.rect(5, 10, 6, 1, (206, 84, 90))
    c.line([(5, 7), (5, 8)], GLASS_HI)
    c.set(5, 12, GLASS_HI)
    c.outline(0.62)


def draw_flat(c, base, rim, bits):
    # 둥근 전: 아랫면 두께 한 줄 + 윗면, 가장자리 바삭한 테
    c.ell(8, 9.4, 7.2, 5.0, lambda *a: dark(rim, 0.85))
    c.ell(8, 8.6, 7.2, 5.0, lambda x, y, dx, dy: rim if dx * dx + dy * dy > 0.62 else
          (light(base, 0.25) if dy < -0.35 and dx < 0 else base))
    if bits == "scallion":
        g = (88, 152, 56)
        c.line([(4, 7), (6, 7)], g)
        c.line([(9, 6), (11, 6)], g)
        c.line([(7, 10), (9, 10)], g)
        c.line([(10, 9), (11, 9)], dark(base, 0.8))
        c.line([(5, 9), (5, 10)], dark(base, 0.8))
    elif bits == "slices":
        o = (232, 132, 30)
        c.line([(4, 8), (7, 7)], o)
        c.line([(8, 10), (11, 9)], o)
        c.line([(7, 5), (9, 5)], o)
        c.line([(5, 10), (6, 10)], (110, 150, 60))
    elif bits == "sugar":
        s = (120, 60, 24)
        c.line([(6, 7), (9, 6), (11, 8), (9, 10), (6, 10), (5, 8)], s)
        c.line([(7, 8), (9, 8)], (250, 200, 110))
    c.outline(0.62)


def draw_fries(c):
    box, band = (206, 40, 38), (240, 226, 210)
    fry, fry_hi = (240, 196, 72), (255, 230, 130)
    tops = {4: 3, 5: 1, 6: 4, 7: 2, 8: 0, 9: 3, 10: 1, 11: 4}
    for x, top in tops.items():
        for y in range(top, 8):
            c.set(x, y, fry_hi if y == top else (fry if x % 2 else dark(fry, 0.88)))
    for y in range(7, 15):
        inset = (y - 7) // 4
        for x in range(3 + inset, 13 - inset):
            col = box if x < 8 else dark(box, 0.85)
            if y == 10:
                col = band
            c.set(x, y, col)
    c.outline(0.62)


CHUNK = {
    "potato": ((242, 214, 120), (252, 238, 176)), "carrot": ((234, 116, 28), (255, 168, 72)),
    "beet": ((146, 24, 54), (188, 60, 90)), "bmush": ((146, 104, 70), (186, 146, 104)),
    "rmush": ((202, 38, 34), (238, 90, 80)),
    "cod": ((226, 214, 186), (250, 244, 226)), "salmon": ((230, 110, 76), (255, 164, 128)),
    "tropic": ((236, 150, 40), (255, 204, 96)),
}


def draw_skewer(c, chunks):
    stick, stick_d = (200, 186, 110), (150, 132, 70)
    c.line([(1, 14), (14, 1)], stick)
    c.line([(2, 14), (14, 2)], stick_d)
    for i, kind in enumerate(chunks):
        cx = 4 + i * 3
        cy = 11 - i * 3
        base, hi = CHUNK[kind]
        c.rect(cx - 1, cy - 1, 4, 4, base)
        c.rect(cx - 1, cy - 1, 4, 1, hi)
        c.rect(cx - 1, cy - 1, 1, 4, hi)
        c.rect(cx + 2, cy, 1, 3, dark(base, 0.8))
        c.set(cx + 1, cy + 1, dark(base, 0.85))  # 그을린 자국 (가운데 한 줄)
        c.set(cx, cy + 1, dark(base, 0.85))
        if kind == "rmush":
            c.rect(cx, cy, 2, 1, (240, 226, 216))
    c.outline(0.6)
    for p in ((1, 14), (2, 13), (13, 2), (14, 1)):       # 꼬치 끝은 밝게
        c.set(*p, stick)


def draw_stack(c):
    cake, cake_d = (226, 168, 84), (176, 110, 46)
    for cy in (11.5, 9.0, 6.5):
        c.ell(8, cy + 1.2, 6.8, 2.4, lambda *a: cake_d)
        c.ell(8, cy, 6.8, 2.4, lambda x, y, dx, dy: light(cake, 0.25) if dy < -0.3 else cake)
    syrup = (150, 24, 50)
    c.ell(8, 6.4, 3.4, 1.3, lambda *a: syrup)
    c.line([(4, 7), (4, 9)], syrup)
    c.line([(11, 7), (11, 8)], syrup)
    for x, y in ((6, 4), (9, 4)):
        c.rect(x, y, 2, 2, (210, 30, 50))
        c.set(x, y, (250, 120, 130))
    c.set(8, 3, (90, 150, 60))
    c.outline(0.62)


def draw_crepe(c):
    """부채꼴로 접은 크레페. 둥근 가장자리는 노릇하고, 접힌 단과 초코 뿌림은 선으로"""
    dough, edge = (240, 206, 132), (204, 150, 74)
    ox, oy, r = 2.5, 13.5, 12.0
    for y in range(16):
        for x in range(16):
            dx, dy = x + 0.5 - ox, oy - (y + 0.5)
            d = math.hypot(dx, dy)
            ang = math.degrees(math.atan2(dy, dx))
            if d <= r and -8 <= ang <= 82:
                c.set(x, y, edge if d > r - 1.6 else (light(dough, 0.2) if ang > 55 else dough))
    ch = (84, 46, 26)
    c.line([(4, 6), (6, 4), (8, 7), (10, 5), (12, 8), (13, 7)], ch)   # 초코 뿌림 (지그재그 한 줄)
    c.line([(4, 11), (13, 11)], edge)                                  # 접힌 단
    c.outline(0.62)


def draw_pie(c):
    """윗면에 굵은 격자 껍질, 사이로 졸인 사과. 아래는 파이 틀"""
    crust, crust_hi = (214, 150, 66), (246, 204, 124)
    fill, fill_d = (196, 120, 44), (160, 90, 30)
    tin = (150, 150, 158)
    c.ell(8, 10.2, 7.4, 4.4, lambda *a: tin)
    c.ell(8, 9.2, 7.4, 4.4, lambda *a: dark(crust, 0.8))

    def top(x, y, dx, dy):
        if dx * dx + dy * dy > 0.6:
            return crust
        if x in (5, 8, 11) or y in (6, 9):               # 격자 (세로 세 줄, 가로 두 줄)
            return crust_hi
        return fill if (x + y) % 3 else fill_d
    c.ell(8, 8.0, 7.2, 4.3, top)
    c.line([(3, 6), (5, 4)], crust_hi)
    c.outline(0.6)


def draw_chips(c):
    """반죽 옷을 입힌 켈프 부각 세 장: 테두리는 반죽색, 안은 짙은 켈프. 겹쳐 쌓았다"""
    batter, batter_d = (232, 212, 162), (186, 160, 108)
    kelp, kelp_hi = (52, 88, 44), (86, 128, 64)
    for cx, cy, rx, ry in ((6.0, 11.5, 5.2, 3.0), (10.0, 8.0, 5.2, 3.0), (6.5, 5.0, 4.6, 2.8)):
        c.ell(cx, cy + 0.9, rx, ry, lambda *a: batter_d)

        def chip(x, y, dx, dy):
            if dx * dx + dy * dy > 0.5:
                return batter
            return kelp_hi if (x - y) % 4 == 0 else kelp   # 비스듬한 결
        c.ell(cx, cy, rx, ry, chip)
    c.outline(0.62)

def draw_fish(c, body, belly, back):
    """통째로 구운 생선 (왼쪽이 머리). 몸통은 판, 등과 배는 색 띠, 석쇠 자국은 비스듬한 선"""
    def fish(x, y, dx, dy):
        if dy < -0.45:
            return back
        if dy > 0.4:
            return belly
        return body
    c.ell(7.0, 8.0, 6.6, 4.2, fish)
    for x, h in ((12, 1), (13, 2), (14, 3), (15, 4)):        # 꼬리 지느러미
        c.line([(x, 8 - h), (x, 8 + h)], back)
    c.line([(5, 3), (9, 3)], back)                              # 등지느러미
    c.line([(3, 6), (3, 10)], dark(body, 0.75))                 # 아가미
    c.rect(1, 6, 2, 1, (40, 34, 30))                            # 눈
    grill = dark(body, 0.62)
    for x0 in (6, 9, 12):
        c.line([(x0, 5), (x0 - 3, 11)], grill)
    c.outline(0.6)


def draw_steak(c):
    """두툼한 연어 토막: 주황 살에 흰 결 선, 윗면에 석쇠 자국, 옆면은 한 단 어둡게. 당근 곁들임"""
    flesh, hi, fat = (240, 120, 80), (255, 162, 120), (255, 222, 200)
    skin = (120, 118, 124)
    for y in range(4, 13):
        for x in range(2, 14):
            k = abs(x + 0.5 - 8) / 6 + abs(y + 0.5 - 8.5) / 6.5
            if k > 1.15:
                continue
            col = hi if y < 6 else flesh
            if y >= 11:
                col = dark(flesh, 0.78)
            c.set(x, y, col)
    for pts in ([(3, 7), (6, 6), (9, 7)], [(5, 9), (8, 8), (12, 9)], [(7, 5), (10, 5)]):
        c.line(pts, fat)
    for x0 in (6, 10):                                           # 석쇠 자국
        c.line([(x0, 5), (x0 - 2, 10)], (150, 64, 36))
    c.line([(4, 12), (12, 12)], skin)
    c.line([(11, 13), (14, 11)], (236, 118, 28))                 # 당근 한 조각
    c.line([(12, 13), (14, 12)], (255, 166, 70))
    c.outline(0.6)


def draw_cutlet(c):
    """빵가루 옷을 입힌 길쭉한 생선까스 두 조각, 비스듬한 튀김결은 선으로. 레몬 한 조각"""
    gold, gold_d, gold_hi = (214, 148, 56), (170, 104, 34), (244, 196, 104)
    for cx, cy in ((6.5, 9.5), (9.5, 6.5)):
        c.ell(cx, cy + 0.9, 5.4, 2.8, lambda *a: gold_d)

        def piece(x, y, dx, dy):
            if dy < -0.4:
                return gold_hi
            return gold_d if (x + y) % 4 == 0 else gold
        c.ell(cx, cy, 5.4, 2.8, piece)
    lemon, lemon_hi = (240, 214, 60), (255, 246, 160)
    c.line([(11, 12), (14, 12)], lemon)
    c.line([(12, 11), (13, 11)], lemon_hi)
    c.outline(0.62)


ART = {"bowl": draw_bowl, "bottle": draw_bottle, "jar": draw_jar, "flat": draw_flat, "fries": draw_fries,
       "skewer": draw_skewer, "stack": draw_stack, "crepe": draw_crepe, "pie": draw_pie, "chips": draw_chips,
       "fish": draw_fish, "steak": draw_steak, "cutlet": draw_cutlet}


def render(f):
    kind, kw = f["art"]
    c = C()
    ART[kind](c, **kw)
    return c.image()


# ---------------------------------------------------------------- 아이템
def eat(f):
    e = {"anim": "eat", "secs": 1.6, "stack": 64, "remainder": None}
    if f["art"][0] == "bowl":
        e.update(stack=16, remainder="bowl")
    e.update(f.get("eat", {}))
    return e


def roman(n):
    return ["", "I", "II", "III", "IV"][n]


def need_text(f):
    return ", ".join(f"{ING[i][1]} {n}" for i, n in f["need"])


def eff_text(f):
    return ", ".join(f"{EFFECTS[e]} {roman(lv)} {s}초" for e, s, lv in f["eff"])


def lore(f):
    g = lambda t, c="gray", **k: dict({"text": t, "color": c, "italic": False}, **k)
    row = lambda a, b, cb="white": {"text": "", "italic": False, "extra": [g(a, "dark_gray"), g(b, cb)]}
    hunger = f["nut"] / 2
    out = [g(STATIONS[f["st"]][1], "gold"), g(""),
           row("배고픔  ", f"+{hunger:g}칸"), row("포만감  ", f"+{f['sat']:g}")]
    if f["eff"]:
        out.append(row("효과  ", eff_text(f), "aqua"))
    out += [row("재료  ", need_text(f), "yellow"), g(""), g(f["desc"], "gray", italic=True)]
    return out


def components(f):
    e = eat(f)
    cons = {"consume_seconds": e["secs"], "animation": e["anim"],
            "sound": "minecraft:entity.generic." + ("drink" if e["anim"] == "drink" else "eat"),
            "has_consume_particles": e["anim"] != "drink"}
    if f["eff"]:
        cons["on_consume_effects"] = [{"type": "minecraft:apply_effects", "effects": [
            {"id": "minecraft:" + ef, "duration": s * 20, "amplifier": lv - 1} for ef, s, lv in f["eff"]]}]
    comps = {
        "minecraft:item_model": f"{NS}:{f['id']}",
        "minecraft:custom_name": {"text": f["name"], "color": "yellow", "italic": False},
        "minecraft:lore": lore(f),
        "minecraft:food": {"nutrition": f["nut"], "saturation": f["sat"]},
        "minecraft:consumable": cons,
        "minecraft:max_stack_size": e["stack"],
        "minecraft:custom_data": {"custom_food": {"id": f["id"], "station": f["st"]}},
    }
    if e["remainder"]:
        comps["minecraft:use_remainder"] = {"id": "minecraft:" + e["remainder"], "count": 1}
    return comps


def snbt(v):
    if isinstance(v, dict):
        return "{" + ",".join(f"{k if re.fullmatch(r'[A-Za-z0-9_]+', k) else chr(34) + k + chr(34)}:{snbt(x)}"
                              for k, x in v.items()) + "}"
    if isinstance(v, list):
        return "[" + ",".join(snbt(x) for x in v) + "]"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        return f"{v:g}" + ("" if "." in f"{v:g}" else ".0") + "f"
    if isinstance(v, int):
        return str(v)
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'


def item_body(f):
    return "minecraft:bread[" + ",".join(f"{k}={snbt(v)}" for k, v in components(f).items()) + "]"


def give_command(f):
    return "/give @s " + item_body(f)


# ---------------------------------------------------------------- 리소스팩
def zinfo(name):
    zi = zipfile.ZipInfo(name, FIXED_TIME)
    zi.compress_type = zipfile.ZIP_DEFLATED
    return zi


def write_pack():
    if os.path.isdir(RP):
        shutil.rmtree(RP)
    tex = os.path.join(RP, "assets", NS, "textures", "item")
    mdl = os.path.join(RP, "assets", NS, "models", "item")
    defs = os.path.join(RP, "assets", NS, "items")
    for p in (tex, mdl, defs):
        os.makedirs(p)
    with open(os.path.join(RP, "pack.mcmeta"), "w", encoding="utf-8") as fp:
        json.dump({"pack": {"description": "커스텀 음식 (food:*)", "pack_format": 46,
                            "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
                            "min_format": 46, "max_format": 999}}, fp, ensure_ascii=False, indent=2)
        fp.write("\n")
    for f in FOODS:
        render(f).save(os.path.join(tex, f["id"] + ".png"))
        with open(os.path.join(mdl, f["id"] + ".json"), "w") as fp:
            json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{f['id']}"}}, fp, indent=2)
            fp.write("\n")
        with open(os.path.join(defs, f["id"] + ".json"), "w") as fp:
            json.dump({"model": {"type": "minecraft:model", "model": f"{NS}:item/{f['id']}"}}, fp, indent=2)
            fp.write("\n")
    with zipfile.ZipFile(os.path.join(OUT, "커스텀음식_리소스팩.zip"), "w") as z:
        for base, _, files in sorted(os.walk(RP)):
            for fn in sorted(files):
                full = os.path.join(base, fn)
                with open(full, "rb") as fp:
                    z.writestr(zinfo(os.path.relpath(full, RP).replace(os.sep, "/")), fp.read())


def preview(path):
    font = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 16)
    cols, cw, ch = 5, 200, 150
    groups = [[f for f in FOODS if f["st"] == st] for st in STATIONS]
    rows = sum(math.ceil(len(g) / cols) for g in groups)
    W, H = cols * cw + 20, rows * ch + 40 * len(groups) + 10
    img = Image.new("RGB", (W, H), (34, 32, 40))
    d = ImageDraw.Draw(img)
    y0 = 10
    for st, g in zip(STATIONS, groups):
        d.text((14, y0 + 6), f"{STATIONS[st][0]} ({STATIONS[st][1]})", font=font, fill=(255, 190, 60))
        y0 += 34
        for i, f in enumerate(g):
            col, row = i % cols, i // cols
            x, y = 10 + col * cw, y0 + row * ch
            d.rectangle((x + 4, y + 2, x + cw - 6, y + ch - 6), fill=(46, 44, 54), outline=(70, 66, 80))
            icon = render(f).resize((64, 64), Image.NEAREST)
            slot = (x + cw // 2 - 38, y + 10)
            d.rectangle((slot[0], slot[1], slot[0] + 75, slot[1] + 75), fill=(139, 139, 139), outline=(55, 55, 55))
            img.paste(icon, (slot[0] + 6, slot[1] + 6), icon)
            tw = d.textlength(f["name"], font=font)
            d.text((x + (cw - tw) / 2, y + 90), f["name"], font=font, fill=(255, 255, 85))
            sub = f"배고픔 {f['nut'] / 2:g}칸" + (f" · {EFFECTS[f['eff'][0][0]]}" if f["eff"] else "")
            tw = d.textlength(sub, font=font)
            d.text((x + (cw - tw) / 2, y + 110), sub, font=font, fill=(150, 146, 160))
        y0 += math.ceil(len(g) / cols) * ch + 6
    img.save(path)


# ---------------------------------------------------------------- Skript (요리 메뉴)
def sk_text(s):
    return s.replace('"', '""').replace("%", "%%")


def write_skript():
    L = []
    w = L.append
    w("# 요리 메뉴 (Skript 2.17 이상). custom-items/tools/foods.py 가 만든다. 직접 고치지 말고 그쪽을 고치세요.")
    w("# cooking/skript/cooking_stations.sk 와 함께 넣는다. 조리 기구를 우클릭하면 cookMenuOpen 이 불려")
    w("# 그 조리 기구로 만들 수 있는 요리 목록(상자 화면)이 열린다. 음식을 누르면 재료를 빼고 조리를 시작하고,")
    w("# 시간이 다 되면 완성 애니메이션과 함께 음식을 준다.")
    w("# 음식 모양은 커스텀 음식 리소스팩(food:*)이 입힌다.")
    w("")
    w("on load:")
    w("\tdelete {-cookfood::*}")
    for st in STATIONS:
        ids = [f["id"] for f in FOODS if f["st"] == st]
        for i, fid in enumerate(ids):
            w(f'\tset {{-cookfood::slot::{st}::{i}}} to "{fid}"')
        w(f"\tset {{-cookfood::count::{st}}} to {len(ids)}")
    for f in FOODS:
        fid = f["id"]
        w(f'\tset {{-cookfood::name::{fid}}} to "{sk_text(f["name"])}"')
        w(f'\tset {{-cookfood::time::{fid}}} to {f["time"]} seconds')
        w(f'\tset {{-cookfood::timetext::{fid}}} to "{f["time"]}초"')
        for k, (ing, n) in enumerate(f["need"], 1):
            w(f'\tset {{-cookfood::need::{fid}::{k}}} to {n} of {ING[ing][0]}')
            w(f'\tset {{-cookfood::needname::{fid}::{k}}} to "{ING[ing][1]} {n}"')
        info = [f"배고픔 +{f['nut'] / 2:g}칸 · 포만감 +{f['sat']:g}"]
        if f["eff"]:
            info.append("효과: " + eff_text(f))
        w(f'\tset {{-cookfood::info::{fid}::1}} to "&7{sk_text(info[0])}"')
        if len(info) > 1:
            w(f'\tset {{-cookfood::info::{fid}::2}} to "&b{sk_text(info[1])}"')
        w(f'\tset {{-cookfood::desc::{fid}}} to "&8{sk_text(f["desc"])}"')
    w("")
    w("# 재료가 다 있으면 true")
    w("function cookFoodCanMake(p: player, id: text) :: boolean:")
    w("\tloop {-cookfood::need::%{_id}%::*}:")
    w("\t\tif {_p} does not have loop-value:")
    w("\t\t\treturn false")
    w("\treturn true")
    w("")
    w("function cookFoodTake(p: player, id: text):")
    w("\tloop {-cookfood::need::%{_id}%::*}:")
    w("\t\tremove loop-value from {_p}'s inventory")
    w("")
    w("# 메뉴에 보일 음식 그림 (재료가 있으면 초록, 없으면 빨강)")
    w("function cookFoodIcon(p: player, id: text) :: item:")
    w('\tset {_i} to bread with item model "food:%{_id}%"')
    w("\tset {_lore::*} to {-cookfood::info::%{_id}%::*}")
    w('\tadd "" to {_lore::*}')
    w('\tadd "&e재료" to {_lore::*}')
    w("\tloop {-cookfood::need::%{_id}%::*}:")
    w("\t\tif {_p} has loop-value:")
    w('\t\t\tadd "&a  ✔ %{-cookfood::needname::%{_id}%::%loop-index%}%" to {_lore::*}')
    w("\t\telse:")
    w('\t\t\tadd "&c  ✘ %{-cookfood::needname::%{_id}%::%loop-index%}%" to {_lore::*}')
    w('\tadd "" to {_lore::*}')
    w('\tadd "&7조리 시간 %{-cookfood::timetext::%{_id}%}%" to {_lore::*}')
    w("\tadd {-cookfood::desc::%{_id}%} to {_lore::*}")
    w("\tif cookFoodCanMake({_p}, {_id}) is true:")
    w('\t\tadd "&a▶ 눌러서 요리하기" to {_lore::*}')
    w('\t\tset name of {_i} to "&e%{-cookfood::name::%{_id}%}%"')
    w("\telse:")
    w('\t\tadd "&c재료가 모자라요" to {_lore::*}')
    w('\t\tset name of {_i} to "&7%{-cookfood::name::%{_id}%}%"')
    w("\tset lore of {_i} to {_lore::*}")
    w("\treturn {_i}")
    w("")
    w("function cookMenuOpen(p: player, kind: text, station: entity):")
    w('\tif {_kind} is "pot":')
    w('\t\tset {_inv} to chest inventory with 2 rows named "가마솥 요리"')
    w("\telse:")
    w('\t\tset {_inv} to chest inventory with 2 rows named "철판 요리"')
    w("\tset {_n} to {-cookfood::count::%{_kind}%}")
    w("\tloop {_n} times:")
    w("\t\tset {_slot} to loop-value - 1")
    w("\t\tset {_id} to {-cookfood::slot::%{_kind}%::%{_slot}%}")
    w("\t\tset slot {_slot} of {_inv} to cookFoodIcon({_p}, {_id})")
    w("\topen {_inv} to {_p}")
    w("\tset {-cookmenu::kind::%uuid of {_p}%} to {_kind}")
    w("\tset {-cookmenu::station::%uuid of {_p}%} to {_station}")
    w("")
    w("on inventory close:")
    w("\tdelete {-cookmenu::kind::%uuid of player%}")
    w("\tdelete {-cookmenu::station::%uuid of player%}")
    w("")
    w("on inventory click:")
    w("\t{-cookmenu::kind::%uuid of player%} is set")
    w("\tcancel event")
    w("\tevent-inventory is not player's inventory")
    w("\tset {_kind} to {-cookmenu::kind::%uuid of player%}")
    w("\tset {_station} to {-cookmenu::station::%uuid of player%}")
    w("\tset {_id} to {-cookfood::slot::%{_kind}%::%index of event-slot%}")
    w("\t{_id} is set")
    w("\tclose player's inventory")
    w("\tcookFoodMake(player, {_station}, {_id})")
    w("")
    w("function cookFoodMake(p: player, station: entity, id: text):")
    w("\tif {_station} is not valid:")
    w("\t\tstop")
    w("\tif cookStationBusy({_station}) is true:")
    w('\t\tsend action bar "&e아직 요리 중이에요" to {_p}')
    w('\t\tset {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5')
    w("\t\tstop")
    w("\tif cookFoodCanMake({_p}, {_id}) is false:")
    w('\t\tsend action bar "&c재료가 모자라요" to {_p}')
    w('\t\tset {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5')
    w("\t\tplay sound \"block.note_block.bass\" to {_p}")
    w("\t\tstop")
    w("\tcookFoodTake({_p}, {_id})")
    w("\tcookStart({_station})")
    w('\tsend action bar "&6%{-cookfood::name::%{_id}%}% 만드는 중..." to {_p}')
    w('\tset {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5')
    w("\twait {-cookfood::time::%{_id}%}")
    w("\t# 그사이 회수되었거나 cookStop 으로 멈췄으면 끝")
    w("\tcookStationBusy({_station}) is true")
    w("\tcookDone({_station})")
    w("\tcookFoodGive({_p}, {_id})")
    w('\tsend action bar "&a%{-cookfood::name::%{_id}%}% 완성!" to {_p}')
    w('\tset {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5')
    w("")
    w("# 음식 주기 (바닐라 /give, 아이템 구성은 custom-items/custom-food/README.md 와 같다)")
    w("function cookFoodGive(p: player, id: text):")
    for f in FOODS:
        w(f'\tif {{_id}} is "{f["id"]}":')
        w(f'\t\texecute console command "give %{{_p}}% {sk_text(item_body(f))}"')
    os.makedirs(os.path.dirname(SK), exist_ok=True)
    with open(SK, "w", encoding="utf-8") as fp:
        fp.write("\n".join(L) + "\n")


# ---------------------------------------------------------------- 문서
def write_docs():
    gives = [give_command(f) for f in FOODS]
    with open(os.path.join(OUT, "give_commands.txt"), "w", encoding="utf-8") as fp:
        for f, g in zip(FOODS, gives):
            fp.write(f"# {f['name']} ({STATIONS[f['st']][0]})\n{g}\n\n")
    w = []
    a = w.append
    a("# 커스텀 음식 (작물·생선 요리)")
    a("")
    a("![미리보기](preview.png)")
    a("")
    a(f"바닐라 작물과 물고기로 **조리 기구**(가마솥, 철판 화덕)에서 만드는 음식 {len(FOODS)}가지입니다. 조리 기구는 `../../cooking/README.md`.")
    a("")
    a("## 만드는 법")
    a("")
    a("1. 조리 기구를 우클릭하면 그 기구로 만들 수 있는 요리 목록이 열립니다.")
    a("2. 음식 위에 마우스를 올리면 재료가 보입니다 (있는 재료는 초록 ✔, 없는 재료는 빨강 ✘).")
    a("3. 눌러서 요리하면 재료가 빠지고, 조리 기구가 끓이기/볶기 애니메이션을 시작합니다.")
    a("4. 조리 시간이 지나면 완성 애니메이션과 함께 음식이 인벤토리에 들어옵니다.")
    a("")
    a("그릇·유리병 요리는 먹고 나면 그릇·빈 병이 돌아옵니다.")
    a("")
    for st, (sname, label) in STATIONS.items():
        a(f"## {sname} ({label})")
        a("")
        a("| 음식 | 재료 | 조리 시간 | 배고픔 | 포만감 | 효과 |")
        a("|---|---|---|---|---|---|")
        for f in FOODS:
            if f["st"] == st:
                a(f"| {f['name']} | {need_text(f)} | {f['time']}초 | +{f['nut'] / 2:g}칸 | +{f['sat']:g} | "
                  f"{eff_text(f) or '-'} |")
        a("")
    a("참고: 빵 배고픔 2.5칸·포만감 6, 구운 소고기 4칸·12.8, 토끼 스튜 5칸·12, 구운 연어 3칸·9.6")
    a("")
    a("생선 요리(대구탕, 연어 크림수프, 생선 매운탕, 복어 맑은탕, 대구 구이, 연어 스테이크, 생선 꼬치, 생선까스)는 "
      "바닐라 날생선(대구, 연어, 열대어, 복어)을 씁니다. 복어는 요리하면 독이 없습니다.")
    a("")
    a("## 설치")
    a("")
    a("1. `skript/cooking_food.sk`와 `../../cooking/skript/cooking_stations.sk`를 `plugins/Skript/scripts/`에 넣고 `/sk reload all`.")
    a("2. 조리 기구 몹(`mythicmobs-cookpot`, `mythicmobs-cookgriddle`)도 들어 있어야 합니다.")
    a("3. 플레이어는 `커스텀음식_리소스팩.zip`(또는 `downloads/플레이어용_통합_리소스팩.zip`)을 켭니다.")
    a("4. 오피는 `/무기 <음식 이름>`으로 바로 받을 수 있습니다 (예: `/무기 감자수프`, `/무기 음식전부`).")
    a("")
    a("## 아이템")
    a("")
    a("- 16x16 평면 아이템 (`food:<아이디>`), 바탕 아이템은 `bread`.")
    a("- `minecraft:food`, `minecraft:consumable`로 배고픔, 포만감, 먹는 시간(감자튀김·부각 0.8초), 효과를 정합니다. 음료는 마시는 동작입니다.")
    a("- 그릇·병 요리는 16개, 나머지는 64개까지 쌓입니다.")
    a("- 모든 음식에 `minecraft:custom_data={custom_food:{id:\"...\",station:\"pot|griddle\"}}`가 붙어 있습니다.")
    a("- 다시 만들기: `python3 custom-items/tools/foods.py` (텍스처, 팩, 이 문서, 요리 메뉴 스크립트를 모두 새로 씀)")
    a("")
    a("| 아이디 | 이름 | 조리 기구 |")
    a("|---|---|---|")
    for f in FOODS:
        a(f"| `{f['id']}` | {f['name']} | {STATIONS[f['st']][0]} |")
    a("")
    a("## /give 명령어")
    a("")
    a("`give_commands.txt`에도 있습니다.")
    a("")
    a("```")
    w.extend(gives)
    a("```")
    a("")
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as fp:
        fp.write("\n".join(w))


def main():
    os.makedirs(OUT, exist_ok=True)
    ids = [f["id"] for f in FOODS]
    assert len(ids) == len(set(ids))
    for f in FOODS:
        for ing, _ in f["need"]:
            assert ing in ING, ing
        for e, _, _ in f["eff"]:
            assert e in EFFECTS, e
    write_pack()
    write_skript()
    write_docs()
    preview(os.path.join(OUT, "preview.png"))
    print(f"{len(FOODS)} foods -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
