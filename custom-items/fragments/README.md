# 차원의 조각과 은하의 조각

![미리보기](preview.png)

둥근 인장 하나를 넷으로 쪼갠 조각 4종입니다. 세계마다 새로 생긴 유적의 **보물 상자에서 반드시 하나** 나옵니다.
2 x 2 로 놓으면 (천상·대지 / 업화·공허) 원이 맞춰집니다.

| 조각 | 세계 | 얻는 곳 | id |
|---|---|---|---|
| 천상의 조각 | 천국 | 별의 천문대 (천국) | `heaven` |
| 대지의 조각 | 오버월드 | 거목 성소 (오버월드) | `earth` |
| 업화의 조각 | 네더 | 업화의 용광로 (네더) | `nether` |
| 공허의 조각 | 엔드 | 공허의 고리 (엔드) | `end` |

- 능력치는 없는 재료 아이템이고, 64개까지 겹쳐집니다.
- 구분 표시: `custom_data = {fragment:{id:"heaven"}}` (id 는 위 표). 은하의 조각은 `galaxy`. 제단이 이것으로 알아봅니다.
- 유적 설명: `structure-ruins/README.md`

## 은하의 조각

네 조각을 **태양 대신전 한가운데의 은하 제단**에 하나씩 꽂으면 하나로 합쳐집니다. 조합대에서는 만들 수 없습니다.
합쳐진 조각은 제단에 꽂힌 채로 돌고, 빈손으로 우클릭하면 빼서 가질 수 있습니다. 다시 꽂을 수도 있습니다.
제단 설명: `structure-sun-temple/README.md`

## 주는 방법 (오피)

`/무기 대지의조각`, `/무기 업화의조각`, `/무기 천상의조각`, `/무기 공허의조각` (한 번에 넷 다: `/무기 조각전부`), `/무기 은하의조각`

Skript 없이 (256자가 넘어서 명령 블록에):

천상의 조각
```
/give @s minecraft:debug_stick[minecraft:item_model="fragment:heaven",minecraft:custom_name={text:"천상의 조각",color:"yellow",italic:false},minecraft:lore=[{text:"차원의 조각 · 천국",color:"yellow",italic:false},{text:"",color:"gray",italic:false},{text:"둥근 인장을 넷으로 쪼갠 조각 하나",color:"gray",italic:false},{text:"다른 세계의 조각과 맞물리는 자리가 있다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"구름 위 천문대에 떨어진 별의 한 귀퉁이",color:"dark_gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64,minecraft:rarity="epic",minecraft:custom_data={fragment:{id:"heaven"}}]
```

대지의 조각
```
/give @s minecraft:debug_stick[minecraft:item_model="fragment:earth",minecraft:custom_name={text:"대지의 조각",color:"green",italic:false},minecraft:lore=[{text:"차원의 조각 · 오버월드",color:"green",italic:false},{text:"",color:"gray",italic:false},{text:"둥근 인장을 넷으로 쪼갠 조각 하나",color:"gray",italic:false},{text:"다른 세계의 조각과 맞물리는 자리가 있다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"거목의 뿌리가 천 년 동안 끌어안은 돌",color:"dark_gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64,minecraft:rarity="epic",minecraft:custom_data={fragment:{id:"earth"}}]
```

업화의 조각
```
/give @s minecraft:debug_stick[minecraft:item_model="fragment:nether",minecraft:custom_name={text:"업화의 조각",color:"red",italic:false},minecraft:lore=[{text:"차원의 조각 · 네더",color:"red",italic:false},{text:"",color:"gray",italic:false},{text:"둥근 인장을 넷으로 쪼갠 조각 하나",color:"gray",italic:false},{text:"다른 세계의 조각과 맞물리는 자리가 있다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"꺼지지 않는 용광로에서 식지 않은 쇳조각",color:"dark_gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64,minecraft:rarity="epic",minecraft:custom_data={fragment:{id:"nether"}}]
```

공허의 조각
```
/give @s minecraft:debug_stick[minecraft:item_model="fragment:end",minecraft:custom_name={text:"공허의 조각",color:"light_purple",italic:false},minecraft:lore=[{text:"차원의 조각 · 엔드",color:"light_purple",italic:false},{text:"",color:"gray",italic:false},{text:"둥근 인장을 넷으로 쪼갠 조각 하나",color:"gray",italic:false},{text:"다른 세계의 조각과 맞물리는 자리가 있다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"부서진 고리가 놓지 못한 마지막 어둠",color:"dark_gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64,minecraft:rarity="epic",minecraft:custom_data={fragment:{id:"end"}}]
```

은하의 조각
```
/give @s minecraft:debug_stick[minecraft:item_model="fragment:galaxy",minecraft:custom_name={text:"은하의 조각",color:"aqua",italic:false},minecraft:lore=[{text:"차원의 조각 · 네 세계",color:"aqua",italic:false},{text:"",color:"gray",italic:false},{text:"네 조각이 다시 하나가 된 둥근 인장",color:"gray",italic:false},{text:"태양 대신전의 은하 제단에 꽂을 수 있다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"흩어진 네 세계가 다시 한 하늘 아래 돈다",color:"dark_gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64,minecraft:rarity="epic",minecraft:custom_data={fragment:{id:"galaxy"}}]
```

## 다시 만들기

`python3 custom-items/tools/fragments.py` -> 구조물 생성기 셋 -> `make_give.py` -> `downloads/make_downloads.py`
