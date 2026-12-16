"""Blockbench(.bbmodel) 몹 모델을 코드로 만드는 작은 라이브러리 (BetterModel 용).

- 좌표 단위는 픽셀(16px = 1블록). 몹은 북쪽(-Z)을 바라본다.
- 바닐라 몹처럼 큐브 크기는 정수, 모델 1픽셀 = 텍스처 1픽셀, 박스 UV 배치.
- 뼈 회전값과 애니메이션 값은 three.js(Blockbench 화면) 기준 각도로 적는다.
  애니메이션을 저장할 때 Blockbench 규칙(X, Y 회전과 X 위치 부호 반전)으로 바꾼다.
  · X 회전 + : 앞(-Z)을 향한 부분은 위로, 아래로 늘어진 부분은 앞으로
  · Y 회전 + : 위에서 볼 때 반시계
"""

import base64
import io
import json
import math
import os
import random
import uuid

from PIL import Image

FACES = ("up", "down", "east", "north", "west", "south")


def uid():
    return str(uuid.uuid4())


class Model:
    def __init__(self, name, tex_size, palette, seed=1, weights=(10, 3, 2, 1)):
        self.name = name
        self.tw, self.th = tex_size
        self.pal = palette
        self.rnd = random.Random(seed)
        self.weights = weights
        self.img = Image.new("RGBA", (self.tw, self.th), (0, 0, 0, 0))
        self.px = self.img.load()
        self._shelf = [0, 0, 0]          # x, y, 줄 높이
        self.elements = []
        self.bones = {}
        self.roots = []
        self.animations = []

    # ------------------------------------------------------------ 텍스처
    def col(self, name):
        p = self.pal[name]
        if isinstance(p, tuple):
            return p
        return self.rnd.choices(p, weights=self.weights[:len(p)])[0]

    def chance(self, p):
        return self.rnd.random() < p

    def alloc(self, w, h):
        x, y, line = self._shelf
        if x + w > self.tw:
            x, y, line = 0, y + line, 0
        assert y + h <= self.th, f"{self.name}: 텍스처가 모자람"
        self._shelf = [x + w, y, max(line, h)]
        return x, y

    def box_faces(self, w, h, d):
        u, v = self.alloc(2 * d + 2 * w, d + h)
        return {
            "up":    (u + d, v, w, d),
            "down":  (u + d + w, v, w, d),
            "east":  (u, v + d, d, h),
            "north": (u + d, v + d, w, h),
            "west":  (u + d + w, v + d, d, h),
            "south": (u + 2 * d + w, v + d, w, h),
        }

    def paint(self, rect, fn):
        u, v, w, h = rect
        for y in range(h):
            for x in range(w):
                c = fn(x, y, w, h)
                if isinstance(c, str):
                    c = self.col(c)
                c = tuple(c)
                self.px[u + x, v + y] = c if len(c) == 4 else c + (255,)   # (r,g,b,0) = 투명

    # ------------------------------------------------------------ 뼈와 큐브
    def bone(self, name, pivot, rot=(0, 0, 0), parent=None):
        g = {
            "name": name, "origin": list(pivot), "rotation": list(rot), "color": 0,
            "uuid": uid(), "export": True, "mirror_uv": False, "isOpen": True,
            "locked": False, "visibility": True, "autouv": 0, "children": [],
        }
        self.bones[name] = g
        if parent:
            self.bones[parent]["children"].append(g)
        else:
            self.roots.append(g)

    def cube(self, bone_name, name, frm, size, painters, tiny_uv=False):
        """painters: 면 -> fn(x, y, w, h). "*" 는 나머지 면 전부.
        tiny_uv: 모든 면이 텍스처의 2x2 칸 하나를 같이 쓴다 (히트박스용)."""
        w, h, d = size
        to = [frm[0] + w, frm[1] + h, frm[2] + d]
        if tiny_uv:
            spot = self.alloc(2, 2) + (2, 2)
            rects = {f: spot for f in FACES}
        else:
            rects = self.box_faces(*(math.ceil(s) for s in size))
        faces = {}
        for f, r in rects.items():
            self.paint(r, painters.get(f, painters["*"]))
            u, v, rw, rh = r
            faces[f] = {"uv": [u, v, u + rw, v + rh], "texture": 0}
        b = self.bones[bone_name]
        el = {
            "name": name, "box_uv": False, "rescale": False, "locked": False,
            "render_order": "default", "allow_mirror_modeling": True,
            "from": list(frm), "to": to, "autouv": 0, "color": 0,
            "origin": list(b["origin"]), "faces": faces, "type": "cube", "uuid": uid(),
            # 히트박스 큐브는 크기만 알려 주고 화면에는 그리지 않는다 (숨김).
            # BetterModel 은 숨기지 않은 히트박스 큐브를 그대로 그려 버린다.
            "visibility": not (bone_name == "hitbox" or bone_name.startswith("b_")),
        }
        self.elements.append(el)
        b["children"].append(el["uuid"])

    # ------------------------------------------------------------ 애니메이션
    @staticmethod
    def _kf(channel, t, xyz, interp):
        x, y, z = xyz
        if channel == "rotation":
            x, y = -x, -y
        elif channel == "position":
            x = -x
        fmt = lambda v: str(round(v + 0.0, 3))
        return {
            "channel": channel,
            "data_points": [{"x": fmt(x), "y": fmt(y), "z": fmt(z)}],
            "uuid": uid(), "time": round(t, 4), "color": -1, "interpolation": interp,
        }

    def hitbox(self, name, parent, frm, size):
        """BetterModel 히트박스 (b_ 뼈). 부모 뼈의 애니메이션을 따라 움직인다.
        히트박스는 회전하지 않는 상자라서, 몹이 돌아도 어긋나지 않게
        가로(x)와 세로(z)를 비슷하게 잡고 뼈 중심을 상자 한가운데에 둔다."""
        pivot = (frm[0] + size[0] / 2, frm[1], frm[2] + size[2] / 2)
        self.bone(name, pivot, parent=parent)
        self.cube(name, name, frm, size, {"*": lambda *a: (200, 40, 40)}, tiny_uv=True)

    def anim(self, name, length, loop, tracks, interp="linear"):
        """tracks: {(뼈 이름, "rotation"|"position"): [(시간, (x, y, z)), ...]}
        loop: "loop" 반복, "once" 한 번, "hold" 마지막 자세 유지."""
        animators = {}
        for (bname, channel), frames in tracks.items():
            b = self.bones[bname]
            a = animators.setdefault(b["uuid"], {"name": bname, "type": "bone", "keyframes": []})
            a["keyframes"] += [self._kf(channel, t, v, interp) for t, v in frames]
        self.animations.append({
            "uuid": uid(), "name": name, "loop": loop, "override": False,
            "length": length, "snapping": 20, "selected": False,
            "anim_time_update": "", "blend_weight": "", "start_delay": "",
            "loop_delay": "", "animators": animators,
        })

    # ------------------------------------------------------------ 저장
    def save(self, out_dir, visible_box=(2, 2.5, 1)):
        os.makedirs(out_dir, exist_ok=True)
        buf = io.BytesIO()
        self.img.save(buf, "PNG")
        self.img.save(os.path.join(out_dir, f"{self.name}.png"))
        model = {
            "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
            "name": self.name,
            "model_identifier": self.name,
            "visible_box": list(visible_box),
            "variable_placeholders": "",
            "variable_placeholder_buttons": [],
            "timeline_setups": [],
            "unhandled_root_fields": {},
            "resolution": {"width": self.tw, "height": self.th},
            "elements": self.elements,
            "outliner": self.roots,
            "textures": [{
                "path": "", "name": f"{self.name}.png", "folder": "", "namespace": "",
                "id": "0", "width": self.tw, "height": self.th,
                "uv_width": self.tw, "uv_height": self.th, "particle": False,
                "render_mode": "default", "render_sides": "auto", "frame_time": 1,
                "frame_order_type": "loop", "frame_order": "", "frame_interpolate": False,
                "visible": True, "internal": True, "saved": False, "uuid": uid(),
                "relative_path": "",
                "source": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(),
            }],
            "animations": self.animations,
        }
        path = os.path.join(out_dir, f"{self.name}.bbmodel")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(model, f, ensure_ascii=False, indent=1)
        used = self._shelf[1] + self._shelf[2]
        print(f"saved {os.path.normpath(path)}: {len(self.elements)} cubes, {len(self.bones)} bones, "
              f"{len(self.animations)} animations ({', '.join(a['name'] for a in self.animations)}), "
              f"texture {self.tw}x{self.th} used to y={used}")


# ---------------------------------------------------------------- 애니메이션 도우미
Z = (0, 0, 0)


def rx(v):
    return (v, 0, 0)


def ry(v):
    return (0, v, 0)


def rz(v):
    return (0, 0, v)


def py(v):
    return (0, v, 0)


def S(p, shift=0.0, k=1):
    """사인파. p: 0~1 위상, shift: 위상 밀기, k: 한 주기 안 반복 횟수."""
    return math.sin(2 * math.pi * (p * k - shift))


def wave(length, fn, steps=8):
    """한 주기를 steps 칸으로 나눈 (시간, 값) 목록. fn(위상 0~1) -> (x, y, z)."""
    return [(length * i / steps, fn(i / steps)) for i in range(steps + 1)]


def keys(times, values):
    assert len(times) == len(values), (times, values)
    return list(zip(times, values))
