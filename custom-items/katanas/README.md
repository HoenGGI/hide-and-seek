# 동양도 세트 (커스텀 아이템)

![미리보기](preview.png)

벚꽃 검과 같은 복셀 카타나 스타일로, 칼마다 칼날·쓰바·자루 끝 모양을 다르게 만들었습니다.
전설 등급은 벚꽃 검 하나이고, 그 아래 네 등급이 이 세트입니다.

| 등급 | 이름 (이름 색) | 바탕 검 | 재료 | 모습 |
|---|---|---|---|---|
| 일반 | 목도 (흰색) | 나무 검 | 판자 2 + 막대기 | 두툼한 한 덩어리 나무 칼(목검). 둥근 끝, 작은 쓰바, 손잡이에 삼끈 두 줄 |
| 고급 | 철도 (초록) | 철 검 | 철괴 2 + 막대기 | 곧은 날(직도), 은 테를 두른 네모 코등이, 자루 끝 쇠고리 (환도) |
| 희귀 | 다이아도 (하늘색) | 다이아몬드 검 | 다이아몬드 2 + 막대기 | 길고 크게 휜 날(다치), 가운데 보석을 박은 네 잎 쓰바, 자루 끝 술 장식 |
| 영웅 | 폭군도 (보라) | 네더라이트 검 | **티렉스 이빨** 2 + 뼈 | 끝으로 갈수록 넓어지는 상아빛 날에 핏빛 물결, 칼등의 이빨, 송곳니가 솟은 턱뼈 쓰바, 비늘 손잡이, 뼈마디 자루 끝 |
| 전설 | 벚꽃 검 (금색) | 다이아몬드 검 | (조합 없음) | `../cherry-blossom-sword/` |

- 공격력과 내구도는 바탕 검을 그대로 따릅니다. 능력은 벚꽃 검에만 있습니다.
- 희귀 등급까지는 바닐라 재료만 씁니다. 영웅 등급만 커스텀 몹 사냥이 필요합니다.
- **티렉스 이빨**은 티라노사우루스(`mythicmobs-trex`)가 죽을 때 1개, 30% 확률로 1개를 더 떨굽니다.

## 조합법

작업대에 대각선으로 놓습니다. 바닐라 검은 세로 모양이라 겹치지 않습니다. 좌우를 뒤집어 놓아도 됩니다.

```
[  ] [  ] [재료]
[  ] [재료] [  ]
[손잡이] [  ] [  ]
```

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `동양도_리소스팩.zip` | 플레이어 `resourcepacks` 폴더 | 검 네 자루와 티렉스 이빨의 모양 |
| `동양도_데이터팩.zip` | 서버 `world/datapacks/` | 조합법 네 개 |
| `resourcepack/`, `datapack/` | | 위 압축 파일의 내용 |
| `<id>.json`, `<id>.png` | (서버에 넣지 않음) | Blockbench로 열어 볼 수 있는 모델과 텍스처 |
| `trex_fang.png` | (서버에 넣지 않음) | 티렉스 이빨 그림 |
| `give_commands.txt` | (서버에 넣지 않음) | 아래 명령어 모음 |

모두 `../tools/katana_set.py`로 만듭니다. 색, 등급, 재료를 바꾸려면 스크립트의 `KATANAS` 목록을 고치고 다시 실행하세요.

## 적용 방법

1. `동양도_데이터팩.zip`을 서버의 `world/datapacks/`에 넣고 `/reload` 합니다.
2. `동양도_리소스팩.zip`을 플레이어의 `resourcepacks` 폴더에 넣고 켭니다. 벚꽃 검·건틀릿 팩, 서버 팩(BetterModel)과 겹치는 파일이 없어서 함께 켜도 됩니다.
3. 티렉스 이빨이 떨어지게 하려면 바뀐 `mythicmobs-trex/MythicMobs/Mobs/TRex.yml`을 서버에 다시 넣고 `/mm reload` 합니다.

## 아이템 받기 (바닐라 명령어)

```
/give @s minecraft:wooden_sword[minecraft:item_model="katana:wooden_katana",minecraft:custom_name={text:"목도",color:"white",italic:false},minecraft:lore=[{text:"일반 등급",color:"white",italic:false}]]
/give @s minecraft:iron_sword[minecraft:item_model="katana:iron_katana",minecraft:custom_name={text:"철도",color:"green",italic:false},minecraft:lore=[{text:"고급 등급",color:"green",italic:false}]]
/give @s minecraft:diamond_sword[minecraft:item_model="katana:diamond_katana",minecraft:custom_name={text:"다이아도",color:"aqua",italic:false},minecraft:lore=[{text:"희귀 등급",color:"aqua",italic:false}]]
/give @s minecraft:netherite_sword[minecraft:item_model="katana:tyrant_katana",minecraft:custom_name={text:"폭군도",color:"light_purple",italic:false},minecraft:lore=[{text:"영웅 등급",color:"light_purple",italic:false}]]
/give @s minecraft:debug_stick[minecraft:item_model="katana:trex_fang",minecraft:custom_name={text:"티렉스 이빨",color:"light_purple",italic:false},minecraft:lore=[{text:"티라노사우루스에게서 얻은 거대한 이빨",color:"gray",italic:false},{text:"폭군도의 재료",color:"gray",italic:false}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64]
```

마지막 줄은 티렉스 이빨입니다.

## 참고

- 실제 게임에서는 아직 테스트하지 않았습니다.
- 손잡이는 네 자루 모두 벚꽃 검과 같은 자리에 있어서, 손에 쥐는 위치는 같고 칼 길이와 모양만 다릅니다.
- 티렉스 이빨의 바탕 아이템은 `debug_stick`입니다. 서바이벌에서는 구할 수 없는 아이템이라, 조합법이 평범한 아이템을 이빨로 착각하지 않습니다. 서바이벌에서 들고 우클릭해도 아무 일이 일어나지 않습니다.
- 조합법은 레시피 북에 자동으로 뜨지 않을 수 있지만, 모양대로 놓으면 만들어집니다.
