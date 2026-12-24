"""커스텀 아이템 지급 명령어 스크립트 만들기: python3 custom-items/tools/make_give.py
각 아이템 폴더 README.md 의 바닐라 /give 줄을 읽어서 custom-items/give/give_items.sk 를 만든다.
README 의 /give 줄이 바뀌면 (아이템 설명, 능력치 등) 이 스크립트를 다시 실행하면 된다.

게임 안 명령어 (오피만)
  /무기                     받을 수 있는 아이템 목록
  /무기 <이름> [플레이어]   아이템 주기 (이름의 띄어쓰기는 없어도 된다. 플레이어를 안 쓰면 나에게)
  /무기 전부 [플레이어]     무기·장비 전부 한 개씩 (재료 빼고)
  /무기 재료전부 [플레이어] 몹 전리품 재료 전부 한 개씩
  /무기 조각전부 [플레이어] 차원의 조각 넷 다 한 개씩
"""

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = os.path.join(HERE, "..")
OUT = os.path.join(ITEMS, "give", "give_items.sk")

# (README 폴더, 목록에 보일 분류)
SOURCES = [
    ("cherry-blossom-sword", "검"),
    ("swords", "검"),
    ("staffs", "지팡이"),
    ("gloves", "장갑"),
    ("angel-wings", "장비"),
    ("mob-loot", "재료"),
    ("mob-armor", "갑옷"),
    ("musha-armor", "갑옷"),
    ("custom-food", "음식"),
    ("ender-gear", "엔더"),
    ("fragments", "조각"),
]
# /무기 전부 에서 빼는 분류 (재료는 /무기 재료전부 로 따로, 갑옷은 /갑옷 <세트> 전부 로)
BULK_SKIP = {"재료", "갑옷", "음식", "조각", "은하"}
# 예전 이름 등 더 받아 줄 이름 (띄어쓰기 뺀 이름 -> 더 받을 이름들)
EXTRA_NAMES = {"매화도": ["벚꽃검"]}


def read_gives():
    items = []
    for folder, group in SOURCES:
        with open(os.path.join(ITEMS, folder, "README.md"), encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line.startswith("/give @s "):
                    continue
                body = line[len("/give @s "):]
                m = re.search(r'minecraft:(?:custom_name|item_name)=\{text:"([^"]+)"', body)
                if not m:
                    raise SystemExit(f"이름을 못 찾았습니다: {folder}: {line[:80]}")
                count = 1
                cm = re.search(r"\]\s+(\d+)$", body)
                if cm:
                    count = int(cm.group(1))
                    body = body[:cm.start() + 1]
                if m.group(1) == "은하의 조각":            # /무기 조각전부 는 넷만
                    group = "은하"
                items.append((m.group(1), group, body, count))
    return items


def sk_text(s):
    """Skript 문자열 안에 넣기: 큰따옴표는 두 번, % 는 %% """
    return s.replace('"', '""').replace("%", "%%")


def main():
    items = read_gives()
    out = [
        "# 커스텀 아이템 지급 명령어 (Skript 2.17 이상, Paper 26.3)",
        "# 넣을 곳: plugins/Skript/scripts/give_items.sk  ->  /sk reload give_items",
        "# 이 파일은 custom-items/tools/make_give.py 가 각 아이템 README 의 /give 줄로 만든다. 직접 고치지 말고 그쪽을 고치세요.",
        "#",
        "#   /무기                     받을 수 있는 아이템 목록",
        "#   /무기 <이름> [플레이어]   아이템 주기 (이름의 띄어쓰기는 없어도 된다. 플레이어를 안 쓰면 나에게)",
        "#   /무기 전부 [플레이어]     무기·장비 전부 한 개씩 (재료 빼고)",
        "#   /무기 재료전부 [플레이어]  몹 전리품 재료 전부 한 개씩",
        "#   /무기 음식전부 [플레이어]  커스텀 음식 전부 한 개씩",
        "#   /무기 조각전부 [플레이어]  차원의 조각 넷 다 한 개씩",
        "# 오피(또는 customitems.give 권한)만 쓸 수 있다. 콘솔에서는 플레이어를 꼭 적는다.",
        "",
        "# 아이템 주기. 이름(띄어쓰기 뺀 것)을 모르면 false",
        "function giveCustomItem(p: player, key: text) :: boolean:",
    ]
    for name, group, body, count in items:
        key = name.replace(" ", "")
        names = [key] + EXTRA_NAMES.get(key, [])
        cond = " or ".join(f'"{n}"' for n in names)
        out += [f"\tif {{_key}} is {cond}:",
                f'\t\texecute console command "give %{{_p}}% {sk_text(body)} {count}"',
                "\t\treturn true"]
    out += ["\treturn false", "",
            "command /무기 [<text>] [<player>]:",
            "\taliases: /weapon, /커스텀아이템",
            "\tpermission: customitems.give",
            "\ttrigger:",
            "\t\tif arg-1 is not set:",
            '\t\t\tsend "&6&l[무기] &f받을 수 있는 아이템 &7(/무기 <이름> [플레이어])" to sender']
    groups = []
    for _, g, _, _ in items:
        if g not in groups:
            groups.append(g)
    for g in groups:
        names = ", ".join(n for n, gg, _, _ in items if gg == g)
        out.append(f'\t\t\tsend "&e{g}: &f{sk_text(names)}" to sender')
    out += ['\t\t\tsend "&7무기·장비 전부: /무기 전부 [플레이어]  &7재료 전부: /무기 재료전부 [플레이어]  &7음식 전부: /무기 음식전부 [플레이어]  &7조각 전부: /무기 조각전부 [플레이어]" to sender',
            "\t\t\tstop",
            "\t\tset {_p} to arg-2",
            "\t\tif {_p} is not set:",
            "\t\t\tif sender is a player:",
            "\t\t\t\tset {_p} to player",
            "\t\t\telse:",
            '\t\t\t\tsend "&c콘솔에서는 받을 플레이어를 적어 주세요: /무기 <이름> <플레이어>" to sender',
            "\t\t\t\tstop",
            "\t\tset {_key} to arg-1",
            '\t\treplace all " " in {_key} with ""',
            '\t\tif {_key} is "전부" or "all":']
    for name, g, _, _ in items:
        if g not in BULK_SKIP:
            out.append(f'\t\t\tset {{_ok}} to giveCustomItem({{_p}}, "{name.replace(" ", "")}")')
    out += ['\t\t\tsend "&6[무기] &f%{_p}%에게 무기·장비를 전부 줬어요." to sender',
            "\t\t\tstop",
            '\t\tif {_key} is "재료전부":']
    for name, g, _, _ in items:
        if g == "재료":
            out.append(f'\t\t\tset {{_ok}} to giveCustomItem({{_p}}, "{name.replace(" ", "")}")')
    out += ['\t\t\tsend "&6[무기] &f%{_p}%에게 재료를 전부 줬어요." to sender',
            "\t\t\tstop",
            '\t\tif {_key} is "음식전부":']
    for name, g, _, _ in items:
        if g == "음식":
            out.append(f'\t\t\tset {{_ok}} to giveCustomItem({{_p}}, "{name.replace(" ", "")}")')
    out += ['\t\t\tsend "&6[무기] &f%{_p}%에게 음식을 전부 줬어요." to sender',
            "\t\t\tstop",
            '\t\tif {_key} is "조각전부":']
    for name, g, _, _ in items:
        if g == "조각":
            out.append(f'\t\t\tset {{_ok}} to giveCustomItem({{_p}}, "{name.replace(" ", "")}")')
    out += ['\t\t\tsend "&6[무기] &f%{_p}%에게 차원의 조각을 전부 줬어요." to sender',
            "\t\t\tstop",
            "\t\tif giveCustomItem({_p}, {_key}) is true:",
            '\t\t\tsend "&6[무기] &f%{_p}%에게 &e%arg-1%&f을(를) 줬어요." to sender',
            "\t\telse:",
            '\t\t\tsend "&c[무기] 그런 아이템이 없어요: %arg-1% &7(/무기 로 목록 보기)" to sender',
            ""]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"{len(items)} items -> {os.path.relpath(OUT)}:", ", ".join(n for n, *_ in items))


if __name__ == "__main__":
    main()
