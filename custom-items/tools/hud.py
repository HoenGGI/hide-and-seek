"""스킬 쿨타임 칸(핫바 오른쪽) 그림과 글꼴 만들기 - 매화도, 검 세트, 지팡이 세트, 무술이 같이 쓴다.
  python3 custom-items/tools/hud.py     네 리소스팩 폴더에 글꼴과 그림을 넣고 리소스팩 zip 을 다시 만든다
                                        (각 *_fx.py 도 압축하기 전에 build_set() 을 부른다)

방식 (플러그인 없이 바닐라 리소스팩만 쓴다)
  스크립트가 액션바(핫바 위 글자 자리)에 글꼴 <네임스페이스>:hud 의 글자를 보낸다.
  이 글꼴의 글자는 사실 스킬 아이콘 그림이고, ascent 를 크게 낮춰서 핫바와 같은 높이에 그려진다.
  맨 앞에 오른쪽으로 미는 빈칸, 맨 뒤에 그만큼 되돌리는 빈칸을 넣어 전체 폭을 0 으로 만들면
  (액션바는 가운데 정렬이라) 아이콘이 '화면 가운데 + SHIFT' 자리, 즉 핫바 바로 오른쪽에서 시작한다.

글자 배치 (글꼴마다 같다)
  스킬 칸 i 번째(0부터): U+E100 + 0x40*i 부터 31장. 0 = 준비됨, 1~30 = 남은 초 (숫자 + 어두운 부채꼴)
  빈칸: U+E000 = +SHIFT       (맨 앞)
        U+E001 = +GAP         (칸 사이)
        U+E004 = -ADV         (마지막 칸 다음, 칸 하나만큼 되돌림)
        U+E003 = -(ADV + GAP) (칸이 n 개면 n-1 번)
        U+E002 = -SHIFT       (맨 끝)
  예) 칸 셋: E000 a E001 b E001 c E004 E003 E003 E002  -> 전체 폭 0

골드 (shop.sk, 네 글꼴 모두에 들어 있다)
  U+E0F8 = 금화 그림 (9x9), 숫자 0~9 와 쉼표는 마인크래프트 기본 글씨(minecraft:font/ascii.png)를 그대로 쓰고 높이만 내린다
  (숫자 폭은 모두 6, 쉼표 2, 금화 10). 자리를 맞추는 빈칸: U+E0D0+k = +2^k, U+E0E0+k = -2^k (k = 0..9)
  shop.sk 가 스킬 칸 수(0~4)마다 '스킬 칸 바로 뒤 -> 금화 + 금액 -> 처음 자리로 되돌림' 글자열을 만들어 두고,
  스킬 스크립트는 자기 줄 뒤에 그것을 붙인다 (폭 0 이라 가운데 정렬이 흐트러지지 않는다).

극복의 힘 칸 (realm.sk, 네 글꼴 모두에 들어 있다)
  U+E0F0 = 꺼짐 (회색), U+E0F1 = 켜짐 (보라색, 체력 30% 이하로 3배 피해 중)
  스킬 칸 뒤에 한 칸 더 붙인다. 스킬 칸이 없을 때는 realm.sk 가 fist:hud 글꼴로 이 칸만 띄운다.
"""

import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = os.path.join(HERE, "..")

PX = 64                 # 그림 한 장 크기 (픽셀)
SS = 4                  # 4배로 크게 그린 뒤 줄인다 (선을 매끈하게)
HEIGHT = 20             # 화면에서 칸 높이 (GUI 픽셀). 핫바 높이는 22
ASCENT = -44            # 액션바 글자 줄(화면 아래에서 72) -> 핫바 칸(화면 아래에서 21) 높이로 내린다
SHIFT = 98              # 화면 가운데에서 첫 칸까지 (핫바 오른쪽 끝 = 91)
GAP = 2                 # 칸 사이
MAX_SEC = 30
ADV = HEIGHT + 1        # 그림이 좌우 끝까지 차 있으므로 글자 폭 = 높이 + 1
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
WHITE = (255, 250, 252)


def base_char(i):
    return 0xE100 + 0x40 * i


def glyphs(i):
    """칸 i 의 글자 31개 (스크립트에 그대로 넣는 문자열)"""
    return "".join(chr(base_char(i) + n) for n in range(MAX_SEC + 1))


# ---------------------------------------------------------------- 그리기 도구 (좌표는 64 기준, w = 배율)
def P(w, *xy):
    return [(x * w, y * w) for x, y in zip(xy[::2], xy[1::2])]


def slash(d, p0, p1, half, col, bow=0.08):
    """양 끝이 뾰족하고 가운데가 두꺼운 길쭉한 베기 자국 (살짝 휘게)"""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln, dx / ln
    pa, pb = [], []
    for i in range(21):
        t = i / 20
        b = math.sin(math.pi * t) * ln * bow
        wd = math.sin(math.pi * t) ** 0.8 * half
        cx, cy = x0 + dx * t + nx * b, y0 + dy * t + ny * b
        pa.append((cx + nx * wd, cy + ny * wd))
        pb.append((cx - nx * wd, cy - ny * wd))
    d.polygon(pa + pb[::-1], fill=col)


def arrow_head(d, cx, cy, r, deg, size, col):
    """호의 끝(deg, PIL 각도: 3시에서 시계 방향)에 시계 방향을 가리키는 삼각형"""
    t = math.radians(deg)
    px, py = cx + r * math.cos(t), cy + r * math.sin(t)
    tx, ty = -math.sin(t), math.cos(t)
    nx, ny = math.cos(t), math.sin(t)
    d.polygon([(px + tx * size * 1.3, py + ty * size * 1.3),
               (px + nx * size - tx * size * 0.3, py + ny * size - ty * size * 0.3),
               (px - nx * size - tx * size * 0.3, py - ny * size - ty * size * 0.3)], fill=col)


def blossom(d, cx, cy, r, col, heart):
    """꽃 한 송이: 둥근 꽃잎 다섯 장 + 가운데"""
    for k in range(5):
        a = math.radians(-90 + 72 * k)
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
        d.ellipse([px - r * 0.5, py - r * 0.5, px + r * 0.5, py + r * 0.5], fill=col)
    d.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3], fill=heart)


def bolt_shape(w, x0, y0, sc):
    """번개 모양 (위에서 아래로 꺾이는 다각형). (x0, y0) = 위 끝, sc = 크기"""
    pts = [(0, 0), (10, 0), (5, 14), (13, 14), (-3, 38), (2, 20), (-6, 20)]
    return [((x0 + x * sc) * w, (y0 + y * sc) * w) for x, y in pts]


# ---------------------------------------------------------------- 스킬 그림 (c1 주색, c2 밝은색, c3 짙은 강조색)
def sym_sakura_dash(d, w, c1, c2, c3):
    d.line(P(w, 14, 50, 50, 14), fill=c1, width=6 * w)
    d.polygon(P(w, 50, 14, 40, 17, 47, 24), fill=c1)
    d.line(P(w, 10, 38, 32, 16), fill=c2, width=3 * w)
    d.line(P(w, 26, 54, 48, 32), fill=c2, width=3 * w)


def sym_sakura_storm(d, w, c1, c2, c3):
    d.arc(P(w, 10, 10, 54, 54), 200, 450, fill=c1, width=5 * w)
    arrow_head(d, 32 * w, 32 * w, 19.5 * w, 450, 5 * w, c1)
    d.arc(P(w, 18, 18, 46, 46), 20, 270, fill=c2, width=3 * w)
    arrow_head(d, 32 * w, 32 * w, 12.5 * w, 270, 3.5 * w, c2)
    blossom(d, 32 * w, 32 * w, 8 * w, c2, c3)


def sym_xslash(d, w, c1, c2, c3):
    for p0, p1 in (((12, 54), (54, 10)), ((52, 54), (10, 10))):
        a, b = (p0[0] * w, p0[1] * w), (p1[0] * w, p1[1] * w)
        slash(d, a, b, 5 * w, c1)
        slash(d, a, b, 1.6 * w, c2)


def sym_lunge(d, w, c1, c2, c3):
    # 앞으로 쭉 뻗는 가는 칼날 찌르기 + 끝의 수정 + 뒤따르는 바람 줄
    d.line(P(w, 10, 50, 46, 18), fill=c2, width=3 * w)
    d.polygon(P(w, 46, 18, 40, 22, 43, 25), fill=c2)
    d.polygon(P(w, 52, 9, 58, 15, 52, 21, 46, 15), fill=c1)            # 수정 (마름모 판)
    d.line(P(w, 6, 40, 22, 26), fill=c1, width=2 * w)
    d.line(P(w, 18, 56, 34, 42), fill=c1, width=2 * w)
    d.line(P(w, 8, 52, 16, 58), fill=c3, width=4 * w)                   # 손잡이 가드


def sym_twin_x(d, w, c1, c2, c3):
    # 이빨 두 개가 위아래로 다문 모양 + X 베기
    d.polygon(P(w, 14, 8, 24, 8, 19, 24), fill=c2)
    d.polygon(P(w, 40, 8, 50, 8, 45, 24), fill=c2)
    d.polygon(P(w, 27, 56, 37, 56, 32, 40), fill=c2)
    sym_xslash(d, w, c1, c2, c3)


def sym_roar(d, w, c1, c2, c3):
    # 왼쪽 입에서 퍼지는 음파 세 겹 + 빙 도는 회전베기 호
    d.polygon(P(w, 8, 22, 20, 32, 8, 42), fill=c3)
    for r, wd in ((12, 4), (20, 4), (28, 3)):
        d.arc([(20 - r) * w, (32 - r) * w, (20 + r) * w, (32 + r) * w], -50, 50, fill=c1 if r < 28 else c2, width=wd * w)
    d.arc(P(w, 6, 6, 58, 58), 120, 330, fill=c2, width=2 * w)


def sym_orb(d, w, c1, c2, c3):
    # 빛 구슬 + 뒤로 늘어진 꼬리
    for k, (x0, y0) in enumerate(((10, 50), (14, 44), (8, 42))):
        d.line(P(w, x0, y0, 30, 30), fill=c1, width=(3 - k // 2) * w)
    d.ellipse(P(w, 26, 14, 50, 38), fill=c1)
    d.ellipse(P(w, 31, 19, 45, 33), fill=c2)


def sym_fireball(d, w, c1, c2, c3):
    # 꼬리가 뒤로 휘는 불덩이 (물방울 모양 판 두 겹)
    d.polygon(P(w, 8, 54, 22, 26, 36, 18, 50, 22, 54, 34, 46, 46, 30, 48), fill=c3)
    d.ellipse(P(w, 26, 16, 54, 44), fill=c1)
    d.polygon(P(w, 14, 48, 28, 30, 38, 26, 46, 30, 44, 40, 32, 44), fill=c1)
    d.ellipse(P(w, 33, 23, 47, 37), fill=c2)


def sym_lance(d, w, c1, c2, c3):
    # 길쭉한 얼음 창 (마름모 판) + 가운데 빛줄
    d.polygon(P(w, 56, 8, 46, 26, 12, 56, 38, 18), fill=c1)
    d.line(P(w, 54, 10, 16, 52), fill=c2, width=2 * w)
    d.line(P(w, 8, 40, 18, 30), fill=c3, width=2 * w)
    d.line(P(w, 24, 58, 34, 48), fill=c3, width=2 * w)


def sym_snowflake(d, w, c1, c2, c3):
    # 여섯 갈래 눈꽃 (선) + 가지
    cx = cy = 32
    for k in range(6):
        a = math.radians(90 + 60 * k)
        ex, ey = cx + math.cos(a) * 24, cy - math.sin(a) * 24
        d.line(P(w, cx, cy, ex, ey), fill=c1, width=4 * w)
        for t, ln in ((0.55, 8), (0.8, 5)):
            bx, by = cx + math.cos(a) * 24 * t, cy - math.sin(a) * 24 * t
            for s_ in (-1, 1):
                b = a + s_ * math.radians(50)
                d.line(P(w, bx, by, bx + math.cos(b) * ln, by - math.sin(b) * ln), fill=c2, width=2 * w)
    d.regular_polygon((cx * w, cy * w, 5 * w), 6, fill=c2)


def sym_chain(d, w, c1, c2, c3):
    # 꺾인 번개가 두 적(작은 판) 사이를 잇는다
    d.line(P(w, 8, 14, 24, 30, 18, 36, 36, 50, 30, 54, 54, 54), fill=c1, width=4 * w, joint="curve")
    d.line(P(w, 8, 14, 24, 30, 18, 36, 36, 50, 30, 54, 54, 54), fill=c2, width=1 * w)
    for x, y in ((8, 14), (54, 54), (24, 30)):
        d.regular_polygon((x * w, y * w, 4 * w), 4, rotation=45, fill=c3)


def sym_thunder(d, w, c1, c2, c3):
    # 큰 번개 + 아래 마법진 (납작한 고리)
    d.ellipse(P(w, 8, 44, 56, 58), outline=c3, width=3 * w)
    d.polygon(bolt_shape(w, 30, 4, 1.2), fill=c1)
    d.polygon(bolt_shape(w, 31.5, 8, 0.8), fill=c2)


def sym_fist_dash(d, w, c1, c2, c3):
    # 앞으로 뛰어드는 겹화살표 + 충격 별
    for x in (8, 22):
        d.line(P(w, x, 16, x + 14, 32, x, 48), fill=c1, width=6 * w, joint="curve")
    d.regular_polygon((46 * w, 32 * w, 12 * w), 4, rotation=45, fill=c2)
    d.regular_polygon((46 * w, 32 * w, 12 * w), 4, rotation=0, fill=c2)
    d.ellipse(P(w, 42, 28, 50, 36), fill=c3)


def sym_upper(d, w, c1, c2, c3):
    # 아래에서 위로 솟구치는 호 + 위 화살촉
    d.arc(P(w, 10, 14, 58, 78), 180, 270, fill=c1, width=6 * w)
    d.polygon(P(w, 34, 6, 26, 20, 42, 20), fill=c1)
    d.line(P(w, 34, 20, 34, 52), fill=c2, width=3 * w)
    d.line(P(w, 14, 56, 54, 56), fill=c3, width=3 * w)


def sym_slam(d, w, c1, c2, c3):
    # 위에서 내리꽂는 화살표 + 바닥에 퍼지는 충격파
    d.line(P(w, 32, 6, 32, 34), fill=c1, width=6 * w)
    d.polygon(P(w, 20, 30, 44, 30, 32, 44), fill=c1)
    d.line(P(w, 6, 50, 58, 50), fill=c2, width=3 * w)
    d.arc(P(w, 10, 42, 54, 62), 180, 360, fill=c3, width=2 * w)
    d.line(P(w, 12, 44, 6, 38), fill=c2, width=2 * w)
    d.line(P(w, 52, 44, 58, 38), fill=c2, width=2 * w)


def sym_barrage(d, w, c1, c2, c3):
    # 여러 갈래로 쏟아지는 짧은 주먹 줄기 + 가운데 큰 충격
    for y, x0 in ((14, 6), (24, 2), (34, 8), (44, 4), (54, 10)):
        d.line(P(w, x0, y, x0 + 20, y), fill=c1, width=4 * w)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        d.line(P(w, 44, 32, 44 + math.cos(a) * 16, 32 + math.sin(a) * 16), fill=c2, width=3 * w)
    d.ellipse(P(w, 38, 26, 50, 38), fill=c3)


def sym_blink(d, w, c1, c2, c3):
    # 점멸: 흐려지는 잔상 세 줄 + 오른쪽에 나타나는 마름모 빛
    for k, (x0, wd) in enumerate(((6, 2), (12, 3), (18, 4))):
        col = c3 if k == 0 else (c1 if k == 1 else c2)
        d.line(P(w, x0, 18 + k * 2, x0 + 18, 18 + k * 2), fill=col, width=wd * w)
        d.line(P(w, x0, 46 - k * 2, x0 + 18, 46 - k * 2), fill=col, width=wd * w)
    d.regular_polygon((46 * w, 32 * w, 13 * w), 4, rotation=0, fill=c1)
    d.regular_polygon((46 * w, 32 * w, 7 * w), 4, rotation=0, fill=c2)


def sym_vine(d, w, c1, c2, c3):
    # 덩굴 속박: 바닥에서 휘며 솟는 덩굴 두 줄기 + 잎 + 바닥 줄
    d.line(P(w, 8, 56, 56, 56), fill=c3, width=3 * w)
    for ph, x0 in ((0, 22), (math.pi, 42)):
        pts = []
        for i in range(21):
            v = i / 20
            pts += [x0 + 8 * math.sin(v * math.pi * 1.5 + ph), 54 - 46 * v]
        d.line(P(w, *pts), fill=c1, width=4 * w, joint="curve")
    for x, y, a in ((14, 30, 200), (50, 22, -20), (30, 14, 250)):
        t = math.radians(a)
        d.polygon(P(w, x, y, x + 6 * math.cos(t + 0.6), y + 6 * math.sin(t + 0.6),
                    x + 11 * math.cos(t), y + 11 * math.sin(t), x + 6 * math.cos(t - 0.6), y + 6 * math.sin(t - 0.6)), fill=c2)


def sym_starfall(d, w, c1, c2, c3):
    # 별빛 화살비: 부채꼴로 뻗는 다섯 줄기 + 끝의 작은 별
    for a in (-40, -20, 0, 20, 40):
        t = math.radians(a - 90)
        x1, y1 = 32 + 26 * math.cos(t), 54 + 44 * math.sin(t)
        d.line(P(w, 32, 54, x1, y1), fill=c3 if a else c1, width=(2 if a else 3) * w)
        d.regular_polygon((x1 * w, y1 * w, 5 * w), 4, rotation=45, fill=c2)
    d.ellipse(P(w, 27, 49, 37, 59), fill=c1)


def sym_grove(d, w, c1, c2, c3):
    # 숲의 심판: 바닥 마법진(납작한 고리) + 가운데 솟는 빛기둥 + 양옆 잎
    d.ellipse(P(w, 4, 44, 60, 60), outline=c3, width=3 * w)
    d.ellipse(P(w, 14, 48, 50, 56), outline=c1, width=2 * w)
    d.polygon(P(w, 26, 52, 29, 4, 35, 4, 38, 52), fill=c1)
    d.polygon(P(w, 30, 50, 31, 8, 33, 8, 34, 50), fill=c2)
    for s_ in (-1, 1):
        d.polygon(P(w, 32 + s_ * 4, 30, 32 + s_ * 14, 20, 32 + s_ * 22, 24, 32 + s_ * 12, 34), fill=c2)


def sym_meteor(d, w, c1, c2, c3):
    # 유성: 오른쪽 아래로 떨어지는 둥근 머리 + 뒤로 길게 늘어진 꼬리 세 줄
    for k, (dx, dy, wd) in enumerate(((0, 0, 5), (-5, 5, 2), (5, -5, 2))):
        d.line(P(w, 6 + dx, 6 + dy, 36 + dx * 0.4, 36 + dy * 0.4), fill=c3 if k else c1, width=wd * w)
    d.ellipse(P(w, 30, 30, 56, 56), fill=c1)
    d.ellipse(P(w, 36, 36, 50, 50), fill=c2)


def sym_shower(d, w, c1, c2, c3):
    # 유성우: 비스듬히 떨어지는 작은 유성 셋 + 바닥 고리
    d.ellipse(P(w, 6, 46, 58, 60), outline=c3, width=3 * w)
    for x, y, r in ((40, 30, 7), (22, 40, 6), (50, 12, 5)):
        d.line(P(w, x - 3 * r, y - 3 * r, x, y), fill=c1, width=3 * w)
        d.ellipse(P(w, x - r, y - r, x + r, y + r), fill=c1)
        d.ellipse(P(w, x - r / 2, y - r / 2, x + r / 2, y + r / 2), fill=c2)


def sym_heal(d, w, c1, c2, c3):
    # 치유의 잎: 날아가는 잎 한 장 + 오른쪽 위 둥근 십자
    d.polygon(P(w, 6, 52, 14, 34, 30, 26, 34, 30, 26, 46, 10, 56), fill=c1)
    d.line(P(w, 8, 54, 30, 30), fill=c3, width=2 * w)
    d.rounded_rectangle(P(w, 40, 8, 48, 36), 3 * w, fill=c2)
    d.rounded_rectangle(P(w, 30, 18, 58, 26), 3 * w, fill=c2)


def sym_ward(d, w, c1, c2, c3):
    # 보호의 결계: 바닥 고리 위로 덮인 반구 + 가운데 방패 줄
    d.ellipse(P(w, 4, 44, 60, 60), outline=c3, width=3 * w)
    d.arc(P(w, 8, 8, 56, 92), 180, 360, fill=c1, width=5 * w)
    d.arc(P(w, 20, 20, 44, 84), 180, 360, fill=c2, width=3 * w)
    d.line(P(w, 32, 10, 32, 50), fill=c2, width=2 * w)


def sym_bless(d, w, c1, c2, c3):
    # 바람의 축복: 휘감아 오르는 바람 줄기 둘 + 위 화살촉
    d.arc(P(w, 6, 22, 46, 62), 120, 300, fill=c1, width=5 * w)
    d.arc(P(w, 18, 14, 58, 54), 300, 480, fill=c3, width=4 * w)
    d.polygon(P(w, 32, 2, 20, 18, 44, 18), fill=c2)
    d.line(P(w, 32, 16, 32, 40), fill=c2, width=4 * w)


def sym_tree(d, w, c1, c2, c3):
    # 생명의 나무: 바닥 마법진 + 줄기 + 둥근 잎 세 덩이 + 가운데 십자
    d.ellipse(P(w, 4, 46, 60, 60), outline=c3, width=3 * w)
    d.polygon(P(w, 28, 54, 30, 30, 34, 30, 36, 54), fill=c1)
    for x0, y0, x1, y1 in ((8, 14, 32, 38), (32, 14, 56, 38), (18, 2, 46, 30)):
        d.ellipse(P(w, x0, y0, x1, y1), fill=c1)
    d.rounded_rectangle(P(w, 29, 8, 35, 28), 2 * w, fill=c2)
    d.rounded_rectangle(P(w, 22, 15, 42, 21), 2 * w, fill=c2)


# ---------------------------------------------------------------- 칸 한 장
def icon(sym, sec, cd, hint, pal):
    s = SS
    c1, c2, c3, edge = (c + (255,) for c in pal)
    im = Image.new("RGBA", (PX * s, PX * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ready = sec == 0
    r = 12 * s
    # 판이 좌우 끝 열까지 닿아야 글자 폭이 모든 칸에서 같다
    d.rounded_rectangle([0, 0, PX * s - 1, PX * s - 1], r, fill=(26, 18, 30, 225))
    d.rounded_rectangle([2 * s, 2 * s, PX * s - 1 - 2 * s, PX * s - 1 - 2 * s], r - 2 * s,
                        outline=edge if ready else (90, 80, 96, 255), width=3 * s)
    sym(d, s, c1, c2, c3)
    if not ready:
        # 남은 시간만큼 어두운 부채꼴 (12시에서 시계 방향, 시간이 갈수록 걷힌다)
        frac = min(1.0, sec / cd)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).pieslice([-20 * s, -20 * s, (PX + 20) * s, (PX + 20) * s], -90, -90 + 360 * frac,
                                    fill=(10, 0, 8, 185))
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([2 * s, 2 * s, PX * s - 1 - 2 * s, PX * s - 1 - 2 * s], 10 * s, fill=255)
        im.paste(sh, (0, 0), Image.composite(sh, Image.new("RGBA", im.size, (0, 0, 0, 0)), mask))
        f = ImageFont.truetype(FONT_B, (34 if sec < 10 else 28) * s)
        t = str(sec)
        bb = d.textbbox((0, 0), t, font=f, stroke_width=3 * s)
        x = (PX * s - (bb[2] - bb[0])) / 2 - bb[0]
        y = (PX * s - (bb[3] - bb[1])) / 2 - bb[1] - 2 * s
        d.text((x, y), t, font=f, fill=WHITE + (255,), stroke_width=3 * s, stroke_fill=(24, 10, 20, 255))
    # 키 안내 (오른쪽 아래 작은 글씨)
    f = ImageFont.truetype(FONT_B, 13 * s)
    bb = d.textbbox((0, 0), hint, font=f, stroke_width=2 * s)
    d.text((PX * s - 6 * s - bb[2], PX * s - 5 * s - bb[3]), hint, font=f,
           fill=((255, 230, 150) if ready else (170, 150, 120)) + (255,), stroke_width=2 * s, stroke_fill=(24, 10, 20, 255))
    return im.resize((PX, PX), Image.LANCZOS)


# ---------------------------------------------------------------- 극복의 힘 칸
OVER_OFF, OVER_ON = "\ue0f0", "\ue0f1"


def over_icon(on):
    """극복의 힘: 금이 간 심장을 위로 꿰뚫고 솟는 번개. 꺼져 있으면 회색, 켜지면 보라색으로 빛난다."""
    s = SS
    w = s
    if on:
        bg, edge, c1, c2, c3 = (52, 16, 84, 235), (214, 140, 255, 255), (186, 96, 255, 255), (248, 230, 255, 255), (110, 30, 170, 255)
    else:
        bg, edge, c1, c2, c3 = (30, 30, 34, 225), (92, 92, 100, 255), (104, 104, 112, 255), (150, 150, 158, 255), (64, 64, 70, 255)
    im = Image.new("RGBA", (PX * s, PX * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, PX * s - 1, PX * s - 1], 12 * s, fill=bg)
    if on:                                              # 안쪽에서 번지는 보라 빛
        glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse(P(w, 8, 10, 56, 58), fill=(150, 60, 230, 120))
        from PIL import ImageFilter
        glow = glow.filter(ImageFilter.GaussianBlur(9 * s))
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([2 * s, 2 * s, PX * s - 1 - 2 * s, PX * s - 1 - 2 * s], 10 * s, fill=255)
        im.paste(glow, (0, 0), Image.composite(glow, Image.new("RGBA", im.size, (0, 0, 0, 0)), mask))
        d = ImageDraw.Draw(im)
    d.rounded_rectangle([2 * s, 2 * s, PX * s - 1 - 2 * s, PX * s - 1 - 2 * s], 10 * s, outline=edge, width=3 * s)
    # 심장 (둥근 두 덩이 + 아래 꼭짓점), 짙은 테두리 한 겹 위에 주색
    def heart(m, col):
        d.ellipse(P(w, 8 + m, 11 + m, 33 - m, 36 - m), fill=col)
        d.ellipse(P(w, 31 + m, 11 + m, 56 - m, 36 - m), fill=col)
        d.polygon(P(w, 9.5 + m, 29, 32, 56 - m * 1.4, 54.5 - m, 29, 32, 20), fill=col)
    heart(0, c3)
    heart(3, c1)
    d.arc(P(w, 14, 17, 28, 31), 190, 250, fill=c2, width=3 * w)                         # 왼쪽 위 빛
    # 가운데를 위로 꿰뚫는 번개 (심장이 갈라진 금이 그대로 번개가 되어 위로 솟는다)
    bolt = [(30, 58), (36, 38), (28, 38), (38, 4), (34, 28), (42, 28)]
    d.polygon(P(w, *[v for xy in bolt for v in xy]), fill=c3)
    bolt_in = [(31.5, 52), (35, 36), (30.5, 36), (36.5, 12), (34.5, 30), (40, 30)]
    d.polygon(P(w, *[v for xy in bolt_in for v in xy]), fill=c2)
    f = ImageFont.truetype(FONT_B, 13 * s)
    hint = "x3"
    bb = d.textbbox((0, 0), hint, font=f, stroke_width=2 * s)
    d.text((PX * s - 6 * s - bb[2], PX * s - 5 * s - bb[3]), hint, font=f,
           fill=((255, 220, 255) if on else (130, 130, 136)) + (255,), stroke_width=2 * s, stroke_fill=(20, 10, 24, 255))
    return im.resize((PX, PX), Image.LANCZOS)


def over_sheet():
    img = Image.new("RGBA", (PX * 2, PX), (0, 0, 0, 0))
    img.paste(over_icon(False), (0, 0))
    img.paste(over_icon(True), (PX, 0))
    return img


# ---------------------------------------------------------------- 세트별 칸 목록
# 팔레트: (주색, 밝은색, 짙은 강조색, 준비됐을 때 테두리)
PINK = ((255, 150, 196), (255, 222, 236), (196, 64, 118), (255, 150, 196))
AQUA = ((110, 220, 245), (225, 250, 255), (40, 130, 170), (120, 225, 250))
VIOLET = ((200, 110, 245), (240, 210, 255), (110, 40, 150), (200, 120, 250))
WHITE_P = ((200, 225, 255), (255, 255, 255), (110, 150, 220), (210, 230, 255))
FIRE = ((255, 150, 50), (255, 240, 170), (210, 60, 30), (255, 160, 60))
ICE = ((150, 220, 255), (240, 252, 255), (70, 150, 220), (160, 225, 255))
VOLT = ((255, 225, 80), (255, 252, 220), (190, 140, 30), (255, 225, 90))
AURA = ((222, 228, 240), (255, 255, 255), (120, 132, 156), (226, 232, 244))
LEAF = ((120, 225, 140), (232, 255, 236), (40, 130, 80), (130, 230, 150))
COSMO = ((190, 150, 255), (255, 246, 214), (110, 60, 200), (255, 214, 120))
SUN = ((255, 205, 90), (255, 250, 222), (190, 120, 30), (255, 215, 110))

# 세트: (아이템 폴더, 네임스페이스, 리소스팩 zip, [(쿨타임 키, 그림, 기본 쿨타임, 키 안내, 팔레트), ...])
# 칸 번호(i)는 목록 순서다. 스크립트의 글자도 이 순서를 따른다.
SETS = {
    "sakura": ("cherry-blossom-sword", "sakura", "벚꽃검_리소스팩.zip", [
        ("dash", sym_sakura_dash, 6, "R", PINK),
        ("storm", sym_sakura_storm, 12, "⇧R", PINK),
        ("wave", sym_xslash, 10, "F", PINK),
    ]),
    "swords": ("swords", "swords", "검세트_리소스팩.zip", [
        ("lunge", sym_lunge, 7, "R", AQUA),
        ("xslash", sym_twin_x, 8, "R", VIOLET),
        ("roar", sym_roar, 15, "⇧R", VIOLET),
    ]),
    "staffs": ("staffs", "staffs", "지팡이세트_리소스팩.zip", [
        ("bolt", sym_orb, 1, "R", WHITE_P),
        ("fire", sym_fireball, 3, "R", FIRE),
        ("lance", sym_lance, 4, "R", ICE),
        ("glacier", sym_snowflake, 12, "⇧R", ICE),
        ("chain", sym_chain, 5, "R", VOLT),
        ("storm", sym_thunder, 15, "⇧R", VOLT),
        # 마법 수련 (엘프 전용, 어느 지팡이로든)
        ("m_blink", sym_blink, 6, "»L", LEAF),
        ("m_bind", sym_vine, 10, "⇧L", LEAF),
        ("m_star", sym_starfall, 9, "↑L", LEAF),
        ("m_grove", sym_grove, 20, "F", LEAF),
        # 전설 성좌 지팡이
        ("meteor", sym_meteor, 6, "R", COSMO),
        ("shower", sym_shower, 16, "⇧R", COSMO),
        # 마법 수련 지원의 길 (엘프)
        ("m_heal", sym_heal, 6, "»L", SUN),
        ("m_ward", sym_ward, 14, "⇧L", SUN),
        ("m_bless", sym_bless, 18, "↑L", SUN),
        ("m_tree", sym_tree, 30, "F", SUN),
    ]),
    "fist": ("fist", "fist", "주먹_리소스팩.zip", [
        ("dash", sym_fist_dash, 5, "»L", AURA),
        ("upper", sym_upper, 6, "⇧L", AURA),
        ("slam", sym_slam, 9, "↓L", AURA),
        ("barrage", sym_barrage, 15, "F", AURA),
    ]),
}


def sheet(sym, cd, hint, pal):
    img = Image.new("RGBA", (PX * (MAX_SEC + 1), PX), (0, 0, 0, 0))
    for n in range(MAX_SEC + 1):
        img.paste(icon(sym, n, cd, hint, pal), (PX * n, 0))
    return img


COIN = "\ue0f8"
COIN_PX = 9
DIGIT_ASCENT = -50      # 숫자 윗줄 = 화면 아래에서 15 (스킬 칸 가운데 높이에 숫자 가운데)
COIN_ASCENT = -49


def coin_png():
    """금화 9x9: 어두운 테두리, 판, 밝은 안쪽 선 (점무늬 없이 선과 판).
    회색으로 그리고, 스크립트가 <gold> 색을 입혀 금색이 된다 (숫자와 같은 색)"""
    S = 8
    img = Image.new("RGBA", (COIN_PX * S, COIN_PX * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, COIN_PX * S - 1, COIN_PX * S - 1), fill=(96, 96, 96, 255))
    d.ellipse((S, S, (COIN_PX - 1) * S - 1, (COIN_PX - 1) * S - 1), fill=(210, 210, 210, 255))
    d.ellipse((2 * S, 2 * S, (COIN_PX - 2) * S - 1, (COIN_PX - 2) * S - 1), outline=(255, 255, 255, 255), width=S)
    d.rectangle((4 * S, 3 * S, 5 * S - 1, 6 * S - 1), fill=(150, 150, 150, 255))
    return img.resize((COIN_PX, COIN_PX), Image.NEAREST)


def gold_providers(ns):
    rows = []
    for r in range(16):
        row = ""
        for c in range(16):
            ch = chr(r * 16 + c)
            row += ch if (ch.isdigit() or ch == ",") else "\u0000"
        rows.append(row)
    adv = {}
    for k in range(10):
        adv[chr(0xE0D0 + k)] = 2 ** k
        adv[chr(0xE0E0 + k)] = -(2 ** k)
    return [
        {"type": "bitmap", "file": f"{ns}:font/hud_coin.png", "height": COIN_PX, "ascent": COIN_ASCENT, "chars": [COIN]},
        {"type": "bitmap", "file": "minecraft:font/ascii.png", "height": 8, "ascent": DIGIT_ASCENT, "chars": rows},
        {"type": "space", "advances": adv},
    ]


def font_json(ns, skills):
    providers = []
    for i, (key, *_rest) in enumerate(skills):
        providers.append({"type": "bitmap", "file": f"{ns}:font/hud_{key}.png", "height": HEIGHT, "ascent": ASCENT,
                          "chars": [glyphs(i)]})
    providers.append({"type": "bitmap", "file": f"{ns}:font/hud_overcome.png", "height": HEIGHT, "ascent": ASCENT,
                      "chars": [OVER_OFF + OVER_ON]})
    providers.append({"type": "space", "advances": {
        "\ue000": SHIFT, "\ue001": GAP, "\ue002": -SHIFT, "\ue003": -(ADV + GAP), "\ue004": -ADV}})
    providers += gold_providers(ns)
    return {"providers": providers}


def build_set(name, rp=None):
    """세트 하나의 글꼴과 그림을 리소스팩 폴더에 쓴다"""
    folder, ns, _zip, skills = SETS[name]
    rp = rp or os.path.join(ITEMS, folder, "resourcepack")
    tex = os.path.join(rp, f"assets/{ns}/textures/font")
    os.makedirs(tex, exist_ok=True)
    for key, sym, cd, hint, pal in skills:
        sheet(sym, cd, hint, pal).save(os.path.join(tex, f"hud_{key}.png"))
    over_sheet().save(os.path.join(tex, "hud_overcome.png"))
    coin_png().save(os.path.join(tex, "hud_coin.png"))
    fdir = os.path.join(rp, f"assets/{ns}/font")
    os.makedirs(fdir, exist_ok=True)
    with open(os.path.join(fdir, "hud.json"), "w", encoding="utf-8") as f:
        json.dump(font_json(ns, skills), f, ensure_ascii=True, indent=1)
        f.write("\n")


def preview(path):
    """모든 세트의 칸: 준비 / 3초 남음 을 늘어놓은 그림"""
    rows = [(name, s) for name in SETS for s in SETS[name][3]]
    W = 96
    cols = 2
    per_row = 4
    nrow = math.ceil(len(rows) / per_row)
    img = Image.new("RGBA", (per_row * (W * cols + 16) + 8, nrow * (W + 8) + 8), (60, 80, 52, 255))
    for k, (name, (key, sym, cd, hint, pal)) in enumerate(rows):
        r, c = divmod(k, per_row)
        for j, n in enumerate((0, min(3, cd))):
            g = icon(sym, n, cd, hint, pal).resize((W - 8, W - 8), Image.LANCZOS)
            img.alpha_composite(g, (8 + c * (W * cols + 16) + j * W, 8 + r * (W + 8)))
    g = over_sheet().resize((2 * (W - 8), W - 8), Image.LANCZOS)          # 마지막 줄 끝: 극복의 힘 꺼짐 / 켜짐
    k = len(rows)
    r, c = divmod(k, per_row)
    if r >= nrow:
        big = Image.new("RGBA", (img.width, img.height + W + 8), (60, 80, 52, 255))
        big.paste(img, (0, 0))
        img = big
    img.alpha_composite(g, (8 + c * (W * cols + 16), 8 + r * (W + 8)))
    img.save(path)


def main():
    sys.path.insert(0, HERE)
    import sakura_fx as sf
    for name, (folder, ns, zname, skills) in SETS.items():
        rp = os.path.join(ITEMS, folder, "resourcepack")
        build_set(name, rp)
        sf.zipdir(rp, os.path.join(ITEMS, folder, zname))
        print(f"hud {name}: {len(skills)} skills -> {folder}/resourcepack/assets/{ns}/font/hud.json")
    preview(os.path.join(ITEMS, "hud_preview_all.png"))


if __name__ == "__main__":
    main()
