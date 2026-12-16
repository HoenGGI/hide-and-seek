# 동양도 세트 (커스텀 아이템 모델)

![미리보기](preview.png)

벚꽃 검과 같은 모양(긴 날, 원형 쓰바, 끈을 감은 손잡이)으로 만든 기본 카타나 여섯 자루입니다.
바닐라 검 등급에 맞춰 재료와 색만 다릅니다.

| 이름 | 모델 ID | 바탕 검 | 모습 |
|---|---|---|---|
| 목도 | `katana:wooden_katana` | `wooden_sword` | 연습용 나무 칼. 결이 살아 있는 밝은 나무 날, 삼끈 손잡이 |
| 석도 | `katana:stone_katana` | `stone_sword` | 돌을 갈아 만든 투박한 칼. 회색 날에 밝은 회색 물결, 금 간 돌 쓰바 |
| 철도 | `katana:iron_katana` | `iron_sword` | 기본 강철 카타나. 흰 물결 무늬 날, 네 잎 구멍을 뚫은 검은 쇠 쓰바, 남색 끈 |
| 금도 | `katana:golden_katana` | `golden_sword` | 금 날에 옅은 금빛 물결, 붉은 옻칠 쓰바에 금 해 무늬, 붉은 끈 |
| 다이아몬드도 | `katana:diamond_katana` | `diamond_sword` | 푸른빛 맑은 날에 하늘색 물결, 남색 쓰바에 다이아몬드 문장, 청록 끈 |
| 네더라이트도 | `katana:netherite_katana` | `netherite_sword` | 검게 그을린 날에 잿빛 물결, 검은 쓰바에 불꽃 무늬, 검붉은 끈 |

## 들어 있는 것

| 파일 | 설명 |
|---|---|
| `동양도_리소스팩.zip` | 리소스팩. 플레이어가 적용해야 모양이 보입니다 |
| `resourcepack/` | 위 압축 파일의 내용 (`assets/katana/...`) |
| `<id>.json`, `<id>.png` | Blockbench로 열어 보거나 고칠 수 있는 모델과 텍스처 |
| `preview.png` | 미리보기 (인벤토리, 손잡이·쓰바 가까이, 전체) |

모델은 `../tools/katana_set.py`로 만듭니다. 벚꽃 검 스크립트(`cherry_sword.py`)의 모양을 그대로 쓰고
색과 쓰바 무늬만 바꿉니다. 색을 바꾸려면 `KATANAS` 목록의 팔레트를 고치고 다시 실행하세요.

## 적용 방법

다른 팩과 같습니다. `동양도_리소스팩.zip`을 마인크래프트 `resourcepacks` 폴더에 넣고 켜면 됩니다.
벚꽃 검·건틀릿 팩, 서버 팩(BetterModel)과 겹치는 파일이 없어서 함께 켜도 됩니다.

## 아이템 받기 (바닐라 명령어, 1.21.5 이상)

```
/give @s minecraft:wooden_sword[minecraft:item_model="katana:wooden_katana",minecraft:custom_name={text:"목도",italic:false}]
/give @s minecraft:stone_sword[minecraft:item_model="katana:stone_katana",minecraft:custom_name={text:"석도",italic:false}]
/give @s minecraft:iron_sword[minecraft:item_model="katana:iron_katana",minecraft:custom_name={text:"철도",italic:false}]
/give @s minecraft:golden_sword[minecraft:item_model="katana:golden_katana",minecraft:custom_name={text:"금도",color:"gold",italic:false}]
/give @s minecraft:diamond_sword[minecraft:item_model="katana:diamond_katana",minecraft:custom_name={text:"다이아몬드도",color:"aqua",italic:false}]
/give @s minecraft:netherite_sword[minecraft:item_model="katana:netherite_katana",minecraft:custom_name={text:"네더라이트도",color:"dark_red",italic:false}]
```

- 모양은 `item_model`이 정하고, 공격력·내구도는 바탕 검을 그대로 따릅니다.
- 지금은 모델만 있고 능력은 없습니다.

## 참고

- 실제 게임에서는 아직 테스트하지 않았습니다.
- 손에 든 위치와 각도는 벚꽃 검과 같습니다.
