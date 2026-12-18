# 엔더 장비 (엔더 양날도끼 · 엔더 마법책)

![미리보기](preview.png)

엔드 느낌의 3D 아이템 두 개입니다. **스킬과 조합법은 없고 능력치만** 붙어 있습니다.
`/무기 엔더양날도끼`, `/무기 엔더마법책` (오피) 또는 아래 /give 명령어로 받습니다.

| 아이템 | 바탕 | 능력치 | 모양 |
|---|---|---|---|
| **엔더 양날도끼** (영웅) | 네더라이트 도끼 | 공격력 13 (네더라이트 도끼 10), 공격 속도 0.9, 공격 거리 +0.5칸. 나무 베기·껍질 벗기기는 네더라이트 도끼와 같음 | 손잡이 양쪽으로 뻗은 큰 초승달 날 두 개 (뿔 끝이 뾰족하게 휘어짐, 길이 43칸·폭 27칸으로 바닐라 도끼보다 훨씬 큼). 날은 몸 → 비스듬히 간 날 → 날끝 세 단으로 얇아지고, 소켓 옆에 도드라진 흑요석 판, 날끝을 따라 새긴 두 줄 보라 빛줄, 엔드 돌 틀에 박힌 엔드 수정, 위로 솟은 수정 왕관(가시 셋), 빛줄 홈을 판 코러스 나무 자루와 엔드 돌 띠, 랑겟, 가죽 감은 손잡이, 자루 끝 수정 |
| **엔더 마법책** (영웅) | debug_stick | 손에 들면 (왼손도 됨) 최대 체력 +4 (하트 2칸), 방어 +2, 공격 거리 +1칸, 블록 닿는 거리 +1.5칸, 떨어져도 안 다치는 높이 +3칸 | V 자로 펼친 보라 가죽 책. 왼쪽 장은 글줄, 오른쪽 장은 원과 선으로 그린 마법진, 엔드 돌 색 모서리 쇠, 가운데 골의 책갈피 끈. 책 위에 마름모꼴 엔드 수정이 떠 있고 둘레에 여덟 꼭지 별 모양 빛 고리 |

- 양날도끼는 3인칭에서 바닐라 도끼보다 크게 (배율 0.9) 들고, 1인칭은 날이 화면에 보이게 조금 줄였습니다.
- 수정과 빛줄 부분은 어두운 곳에서도 은은하게 빛납니다 (모델의 light_emission). 눈 모양은 없습니다.
- 마법책은 3인칭에서 손바닥 위에 펼쳐 든 모습, 1인칭에서 화면 오른쪽 아래에 책장이 보이게 기울여 듭니다.
- 마법책 바탕인 debug_stick 은 서바이벌에서 써도 아무 일이 없습니다 (크리에이티브 오피가 블록을 때리면 블록 상태가 바뀌는 것만 주의).
- 능력치는 바닐라 attribute_modifiers 라서 플러그인 없이 그대로 적용됩니다.

## 설치

1. 리소스팩: `엔더장비_리소스팩.zip` (통합 리소스팩 `downloads/플레이어용_통합_리소스팩.zip` 에도 들어 있음)
2. `/무기` 명령어: `custom-items/give/give_items.sk` (서버용 전체 zip 에 들어 있음)

## 아이템 받기 (바닐라 명령어)

채팅창은 256자까지라 명령 블록에 붙여 넣거나 `/무기 <이름>` 을 쓰세요.

```
/give @s minecraft:netherite_axe[minecraft:item_model="ender:ender_double_axe",minecraft:custom_name={text:"엔더 양날도끼",color:"light_purple",italic:false},minecraft:lore=[{text:"영웅 등급",color:"light_purple",italic:false},{text:"",color:"gray",italic:false},{text:"공허에서 벼린 두 날의 도끼",color:"gray",italic:false},{text:"날끝을 따라 보라 빛줄이 흐른다",color:"gray",italic:false}],minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:12.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"},{type:"minecraft:attack_speed",amount:-3.1,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_speed"},{type:"minecraft:entity_interaction_range",amount:0.5,operation:"add_value",slot:"mainhand",id:"ender:axe_reach"}],minecraft:enchantment_glint_override=false]
/give @s minecraft:debug_stick[minecraft:item_model="ender:ender_spellbook",minecraft:custom_name={text:"엔더 마법책",color:"light_purple",italic:false},minecraft:lore=[{text:"영웅 등급",color:"light_purple",italic:false},{text:"",color:"gray",italic:false},{text:"펼친 책장 위에 엔드 수정이 떠 있다",color:"gray",italic:false},{text:"어느 손에 들어도 힘이 깃든다",color:"gray",italic:false}],minecraft:attribute_modifiers=[{type:"minecraft:max_health",amount:4.0,operation:"add_value",slot:"hand",id:"ender:book_health"},{type:"minecraft:armor",amount:2.0,operation:"add_value",slot:"hand",id:"ender:book_armor"},{type:"minecraft:entity_interaction_range",amount:1.0,operation:"add_value",slot:"hand",id:"ender:book_reach"},{type:"minecraft:block_interaction_range",amount:1.5,operation:"add_value",slot:"hand",id:"ender:book_block_reach"},{type:"minecraft:safe_fall_distance",amount:3.0,operation:"add_value",slot:"hand",id:"ender:book_fall"}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=1]
```

## 다시 만들기

`python3 custom-items/tools/ender_gear.py` → 리소스팩 폴더, zip, `give_commands.txt`, Blockbench 용 `<이름>.json/.png` 를 다시 만듭니다.
/give 줄이 바뀌면 이 README 에 붙여 넣고 `python3 custom-items/tools/make_give.py` → `python3 downloads/make_downloads.py`.
