# 커스텀 아이템

| 아이템 | 폴더 | 아이템 모델 ID |
|---|---|---|
| 매화도 (전설, 예전 이름 벚꽃 검) | `cherry-blossom-sword/` | `sakura:cherry_blossom_sword` |
| 검 세트 (일반 목도 · 고급 철 롱소드 · 희귀 다이아 레이피어 · 영웅 폭군 쌍검) | `swords/` | `swords:wooden_katana` 등 |
| 무술 (맨손 주먹 기술, 하얀 오라) | `fist/` | (아이템 없음, 몸에 익히는 기술) |
| 장갑 (주먹에 끼는 장비 5가지, 무술 기술이 그대로 나감, `/장갑`으로 제작) | `gloves/` | `gloves:steel_gauntlet` 등 |
| 지팡이 세트 (일반 견습 · 고급 화염 · 희귀 서리 · 영웅 뇌전) | `staffs/` | `staffs:apprentice_staff` 등 |
| 천사의 날개 (천국 느낌 겉날개) | `angel-wings/` | `heaven:angel_wings` |
| 몹 전리품 (갑옷 재료 44종, 커스텀 몹 22종이 떨굼) | `mob-loot/` | `loot:bison_hide` 등 |
| 몹 갑옷 세트 (6벌, 여러 몹 재료를 섞어 `/갑옷`으로 제작, 세트 효과) | `mob-armor/` | `mobarmor:hunter_helmet` 등, 입은 모습 `mobarmor:hunter` |
| 커스텀 음식 (작물 요리 20가지, 조리 기구 우클릭 → 요리 메뉴) | `custom-food/` | `food:potato_soup` 등 |


## 아이템 받기: `/무기` (Skript)

`give/give_items.sk`를 서버 `plugins/Skript/scripts/`에 넣고 `/sk reload give_items` 하면 (오피만):

```
/무기                      받을 수 있는 아이템 목록
/무기 <이름> [플레이어]    아이템 주기 (플레이어를 안 쓰면 나에게)
/무기 전부 [플레이어]      무기·장비 전부 한 개씩 (재료 빼고)
/무기 재료전부 [플레이어]  몹 전리품 재료 전부 한 개씩
```

이름은 **띄어쓰기 없이** 씁니다: 매화도, 목도, 철롱소드, 다이아레이피어, 폭군쌍검, 티렉스이빨,
견습지팡이, 화염지팡이, 서리지팡이, 뇌전지팡이, 수련붕대, 강철건틀릿, 맹수발톱장갑, 화산건틀릿, 천상의권갑, 천사의날개, 그리고 몹 전리품 재료(예: 들소털가죽). (`/weapon`, `/커스텀아이템`도 같은 명령어)
무술은 아이템이 아니라서 `/무술 전수 <플레이어>`로 줍니다.

## 쿨타임 표시 (핫바 오른쪽 스킬 칸)

스킬이 있는 무기(매화도, 다이아 레이피어, 폭군 쌍검, 지팡이 네 개, 무술)를 들면 핫바 바로 오른쪽에 스킬 칸이 뜨고 쿨타임이 줄어드는 게 보입니다.
스킬 이름이나 쿨타임 글자를 핫바 위에 띄우던 것은 없앴습니다. 플러그인 없이 리소스팩 글꼴로 그리므로 **새 리소스팩**이 필요합니다.

![스킬 칸 그림](hud_preview_all.png)

모델 생성 스크립트는 `tools/`에 있습니다. Python 3과 Pillow가 필요합니다.

```bash
python3 custom-items/tools/cherry_sword.py   # 검 모델 -> custom-items/cherry-blossom-sword/
python3 custom-items/tools/sakura_fx.py      # 스킬 이펙트 + 데이터팩 (꼭 cherry_sword.py 다음에 실행)
python3 custom-items/tools/gloves.py         # 장갑 5가지 (모델 + /장갑 스크립트) -> custom-items/gloves/ (mob_loot.py 다음에)
python3 custom-items/tools/sword_set.py      # 검 세트 -> custom-items/swords/
python3 custom-items/tools/swords_fx.py      # 검 세트 스킬 이펙트 + 데이터팩 (꼭 sword_set.py 다음에 실행)
python3 custom-items/tools/fist_fx.py        # 무술(주먹) 기술 이펙트 + 리소스팩 + 데이터팩 -> custom-items/fist/
python3 custom-items/tools/staffs_fx.py      # 지팡이 세트 모델 + 마법 이펙트 + 데이터팩 -> custom-items/staffs/ (staff_set.py 도 같이 실행됨)
python3 custom-items/tools/angel_wings.py    # 천사의 날개 (겉날개 텍스처 + 아이콘 + 리소스팩) -> custom-items/angel-wings/
python3 custom-items/tools/hud.py           # 핫바 오른쪽 스킬 칸(쿨타임) 글꼴 -> 네 리소스팩에 넣고 다시 압축 (각 *_fx.py 도 자동으로 부름)
python3 custom-items/tools/mob_loot.py      # 몹 전리품(갑옷 재료) 텍스처 + 리소스팩 + 몹 드롭 스킬 -> custom-items/mob-loot/, mythicmobs-*/
python3 custom-items/tools/mob_armor.py     # 몹 갑옷 세트 아이콘 + 입은 모습 + 리소스팩 + mob_armor.sk -> custom-items/mob-armor/ (세트와 레시피는 armor_recipes.py)
python3 custom-items/tools/foods.py         # 커스텀 음식 텍스처 + 리소스팩 + 요리 메뉴 cooking_food.sk -> custom-items/custom-food/
python3 custom-items/tools/make_give.py     # 아이템 지급 명령어 스크립트 -> custom-items/give/give_items.sk (README 의 /give 줄로 만듦)
```
