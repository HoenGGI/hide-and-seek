"""천국문 리소스팩: 네더 포탈처럼 일렁이는 천국문 막 그림을 만든다.

python3 dimension-heaven/make_portal_pack.py  ->  dimension-heaven/천국_리소스팩.zip (+ resourcepack/)

천국문 한 칸마다 item_display 하나를 띄우고 (heaven.sk), 이 팩의 아이템 모델 heaven:heaven_portal 로 그린다.
모델은 네더 포탈 블록처럼 가운데에 두께 4의 얇은 판 (앞뒤 면만), 그림은 16x16 32장짜리 애니메이션.
색은 하늘색 + 흰색 + 옅은 금빛, 반투명. 그림은 이어 붙여도 이음새가 없게(16칸 주기) 만든다.
"""
import json
import math
import os
import zipfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RP = os.path.join(HERE, "resourcepack")
NS = "heaven"
ID = "heaven_portal"
N = 32            # 프레임 수
T = 16            # 한 칸 크기

# 어두운 곳 -> 밝은 곳
PAL = [
    (0.00, (96, 160, 236, 150)),
    (0.30, (140, 200, 250, 170)),
    (0.55, (196, 232, 255, 195)),
    (0.78, (232, 246, 255, 215)),
    (0.92, (255, 252, 240, 230)),
    (1.00, (255, 244, 205, 240)),
]


def pal(v):
    v = max(0.0, min(1.0, v))
    for (a, ca), (b, cb) in zip(PAL, PAL[1:]):
        if v <= b:
            t = (v - a) / (b - a)
            return tuple(int(round(ca[i] + (cb[i] - ca[i]) * t)) for i in range(4))
    return PAL[-1][1]


def frame(k):
    img = Image.new("RGBA", (T, T))
    ph = 2 * math.pi * k / N
    for y in range(T):
        for x in range(T):
            u, w = 2 * math.pi * (x + 0.5) / T, 2 * math.pi * (y + 0.5) / T
            # 서로 반대로 흐르는 두 물결이 비틀려 네더 포탈처럼 일렁인다 (x, y 모두 16 주기라 이음새 없음)
            p1 = math.sin(u + ph + 1.4 * math.sin(w - ph))
            p2 = math.sin(w - ph + 1.4 * math.sin(u + 2 * ph))
            p3 = math.sin(u - w + ph)
            v = 0.5 + 0.27 * p1 + 0.27 * p2 + 0.1 * p3
            img.putpixel((x, y), pal(v))
    return img


def build():
    a = os.path.join(RP, "assets", NS)
    def dump(path, obj):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
    dump(os.path.join(RP, "pack.mcmeta"), {"pack": {
        "description": "천국문 (heaven:heaven_portal)",
        "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
        "min_format": 46, "max_format": 999}})
    dump(os.path.join(a, "items", ID + ".json"),
         {"model": {"type": "minecraft:model", "model": f"{NS}:item/{ID}"}})
    face = {"uv": [0, 0, 16, 16], "texture": "#portal"}
    dump(os.path.join(a, "models", "item", ID + ".json"), {
        "textures": {"particle": f"{NS}:item/{ID}", "portal": f"{NS}:item/{ID}"},
        "elements": [{"from": [0, 0, 6], "to": [16, 16, 10],
                      "faces": {"north": dict(face), "south": dict(face)}}]})
    strip = Image.new("RGBA", (T, T * N))
    for k in range(N):
        strip.paste(frame(k), (0, k * T))
    tp = os.path.join(a, "textures", "item", ID + ".png")
    os.makedirs(os.path.dirname(tp), exist_ok=True)
    strip.save(tp)
    dump(tp + ".mcmeta", {"animation": {"frametime": 2, "interpolate": True}})
    dst = os.path.join(HERE, "천국_리소스팩.zip")
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, names in os.walk(RP):
            for n in sorted(names):
                full = os.path.join(root, n)
                zf.write(full, os.path.relpath(full, RP))
    print("saved", os.path.relpath(dst))


if __name__ == "__main__":
    build()
