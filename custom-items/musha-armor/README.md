# 매화 무사 갑옷 (벚꽃 신사 보스 전리품)

벚꽃 신사 보스 **매화 검령**(`mythicmobs-plumwraith`)을 쓰러뜨리면 떨어지는 무사 갑옷 한 벌입니다.
바닐라 갑옷 틀을 조금 벗어났습니다.

- **투구**: 평평한 갑옷 그림이 아니라 **3D 모델**입니다. 투구 사발, 이마 위 금 초승달과 분홍 매화 장식, 아래로 갈수록 넓게 벌어지는 목가리개 4단, 얼굴 양옆에서 뒤로 젖혀진 날개판.
  (장착 칸은 머리인데 장비 그림을 주지 않으면 게임이 아이템 모델을 그대로 머리에 씌웁니다. 조각한 호박과 같은 방식)
- **흉갑·각반·부츠**: 바닐라 갑옷(64x32)보다 4배 촘촘한 256x128 그림. 옻칠한 검은 미늘 판을 분홍 끈으로 엮은 줄무늬, 금 테, 가슴의 금 매화 문장, 등의 분홍 매듭, 어깨 큰 판(소데), 미늘 치마(쿠사즈리), 정강이받이와 짚신.

![아이콘](preview.png)

![입은 모습](worn_preview.png)

![투구](kabuto_preview.png)

## 능력치

| 부위 | 방어력 | 방어 강도 | 부위 능력 | 내구도 |
|---|---|---|---|---|
| 매화 무사 투구 | 3 | 3 | 밀치기 저항 +1 | 450 |
| 매화 무사 흉갑 | 8 | 3 | 밀치기 저항 +1, 공격력 +1 | 650 |
| 매화 무사 각반 | 6 | 3 | 밀치기 저항 +1, 이동 속도 +5% | 610 |
| 매화 무사 부츠 | 3 | 3 | 밀치기 저항 +1, 안전 낙하 높이 +2블록 | 530 |

네더라이트 갑옷과 같은 방어력에 부위마다 작은 능력이 붙어 있습니다. 불·용암에 타서 없어지지 않고, 모루에서 네더라이트 주괴로 고칠 수 있습니다. 마법 부여도 됩니다.

### 세트 효과 (네 부위 모두, `musha_armor.sk`)

- 힘 I
- 매화도 스킬 쿨타임 20% 감소
- 무사의 각오 (체력이 30% 아래로 떨어지면 저항 II·신속 II 6초, 60초마다)
- 달릴 때 매화 꽃잎이 흩날림

매화도 쿨타임 감소는 `cherry_sword.sk`가 세트 효과를 보고 줄입니다 (경지·언데드 감소와 곱해짐).

## 얻는 법

매화 검령을 쓰러뜨리면 네 부위 중 **한 부위는 꼭**, **35% 확률로 한 부위 더** 떨어집니다 (같은 부위가 겹칠 수 있음).
MythicMobs 스킬 `PlumWraith_ArmorLoot` (`mythicmobs-plumwraith/MythicMobs/Skills/PlumWraithLoot.yml`)이 떨어뜨립니다.

## 서버에 넣기

- 리소스팩: `매화무사갑옷_리소스팩.zip` (통합 리소스팩 `downloads/플레이어용_통합_리소스팩.zip`에 들어 있음)
- Skript: `skript/musha_armor.sk` -> `plugins/Skript/scripts/` (세트 효과)
- MythicMobs: `mythicmobs-plumwraith/MythicMobs/` 의 `Mobs`, `Skills` 폴더 (전리품 스킬 포함)

## 오피용 /give

`give_items.sk`가 있으면 `/무기 매화무사투구` 처럼 받을 수 있습니다.

매화 무사 투구:
```
/give @s minecraft:leather_helmet[minecraft:item_model="musha:helmet",minecraft:custom_name={text:"매화 무사 투구",color:"light_purple",italic:false},minecraft:lore=[{text:"전설 등급 · 매화 무사 갑옷",color:"gold",italic:false},{text:"방어력 3 · 방어 강도 3",color:"blue",italic:false},{text:"",color:"gray",italic:false},{text:"부위 능력",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"밀치기 저항 +1",color:"white",italic:false}]},{text:"",color:"gray",italic:false},{text:"세트 효과 (네 부위 모두)",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"힘 I",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"매화도 스킬 쿨타임 20% 감소",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무사의 각오 (체력이 30% 아래로 떨어지면 저항 II·신속 II 6초, 60초마다)",color:"aqua",italic:false}]},{text:"",color:"gray",italic:false},{text:"",italic:false,extra:[{text:"얻는 곳  ",color:"dark_gray",italic:false},{text:"매화 검령 (벚꽃 신사 보스)",color:"yellow",italic:false}]},{text:"초승달 아래 핀 매화. 검령이 쓰던 투구",color:"gray",italic:true}],minecraft:equippable={slot:"head",equip_sound:"minecraft:item.armor.equip_netherite"},minecraft:attribute_modifiers=[{type:"minecraft:armor",amount:3.0,operation:"add_value",slot:"head",id:"musha:helmet_armor"},{type:"minecraft:armor_toughness",amount:3.0,operation:"add_value",slot:"head",id:"musha:helmet_toughness"},{type:"minecraft:knockback_resistance",amount:0.1,operation:"add_value",slot:"head",id:"musha:helmet_knockback_resistance"}],minecraft:max_damage=450,minecraft:repairable={items:"minecraft:netherite_ingot"},minecraft:damage_resistant={types:"#minecraft:is_fire"},minecraft:enchantment_glint_override=false,minecraft:custom_data={musha_armor:{piece:"helmet"}},minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers","minecraft:dyed_color"]}]
```

매화 무사 흉갑:
```
/give @s minecraft:leather_chestplate[minecraft:item_model="musha:chestplate",minecraft:custom_name={text:"매화 무사 흉갑",color:"light_purple",italic:false},minecraft:lore=[{text:"전설 등급 · 매화 무사 갑옷",color:"gold",italic:false},{text:"방어력 8 · 방어 강도 3",color:"blue",italic:false},{text:"",color:"gray",italic:false},{text:"부위 능력",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"밀치기 저항 +1",color:"white",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"공격력 +1",color:"white",italic:false}]},{text:"",color:"gray",italic:false},{text:"세트 효과 (네 부위 모두)",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"힘 I",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"매화도 스킬 쿨타임 20% 감소",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무사의 각오 (체력이 30% 아래로 떨어지면 저항 II·신속 II 6초, 60초마다)",color:"aqua",italic:false}]},{text:"",color:"gray",italic:false},{text:"",italic:false,extra:[{text:"얻는 곳  ",color:"dark_gray",italic:false},{text:"매화 검령 (벚꽃 신사 보스)",color:"yellow",italic:false}]},{text:"분홍 끈 한 올 한 올이 아직 풀리지 않았다",color:"gray",italic:true}],minecraft:equippable={slot:"chest",equip_sound:"minecraft:item.armor.equip_netherite",asset_id:"musha:musha"},minecraft:attribute_modifiers=[{type:"minecraft:armor",amount:8.0,operation:"add_value",slot:"chest",id:"musha:chestplate_armor"},{type:"minecraft:armor_toughness",amount:3.0,operation:"add_value",slot:"chest",id:"musha:chestplate_toughness"},{type:"minecraft:knockback_resistance",amount:0.1,operation:"add_value",slot:"chest",id:"musha:chestplate_knockback_resistance"},{type:"minecraft:attack_damage",amount:1.0,operation:"add_value",slot:"chest",id:"musha:chestplate_attack_damage"}],minecraft:max_damage=650,minecraft:repairable={items:"minecraft:netherite_ingot"},minecraft:damage_resistant={types:"#minecraft:is_fire"},minecraft:enchantment_glint_override=false,minecraft:custom_data={musha_armor:{piece:"chestplate"}},minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers","minecraft:dyed_color"]}]
```

매화 무사 각반:
```
/give @s minecraft:leather_leggings[minecraft:item_model="musha:leggings",minecraft:custom_name={text:"매화 무사 각반",color:"light_purple",italic:false},minecraft:lore=[{text:"전설 등급 · 매화 무사 갑옷",color:"gold",italic:false},{text:"방어력 6 · 방어 강도 3",color:"blue",italic:false},{text:"",color:"gray",italic:false},{text:"부위 능력",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"밀치기 저항 +1",color:"white",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"이동 속도 +5%",color:"white",italic:false}]},{text:"",color:"gray",italic:false},{text:"세트 효과 (네 부위 모두)",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"힘 I",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"매화도 스킬 쿨타임 20% 감소",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무사의 각오 (체력이 30% 아래로 떨어지면 저항 II·신속 II 6초, 60초마다)",color:"aqua",italic:false}]},{text:"",color:"gray",italic:false},{text:"",italic:false,extra:[{text:"얻는 곳  ",color:"dark_gray",italic:false},{text:"매화 검령 (벚꽃 신사 보스)",color:"yellow",italic:false}]},{text:"꽃잎이 질 때도 걸음은 흐트러지지 않는다",color:"gray",italic:true}],minecraft:equippable={slot:"legs",equip_sound:"minecraft:item.armor.equip_netherite",asset_id:"musha:musha"},minecraft:attribute_modifiers=[{type:"minecraft:armor",amount:6.0,operation:"add_value",slot:"legs",id:"musha:leggings_armor"},{type:"minecraft:armor_toughness",amount:3.0,operation:"add_value",slot:"legs",id:"musha:leggings_toughness"},{type:"minecraft:knockback_resistance",amount:0.1,operation:"add_value",slot:"legs",id:"musha:leggings_knockback_resistance"},{type:"minecraft:movement_speed",amount:0.05,operation:"add_multiplied_base",slot:"legs",id:"musha:leggings_movement_speed"}],minecraft:max_damage=610,minecraft:repairable={items:"minecraft:netherite_ingot"},minecraft:damage_resistant={types:"#minecraft:is_fire"},minecraft:enchantment_glint_override=false,minecraft:custom_data={musha_armor:{piece:"leggings"}},minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers","minecraft:dyed_color"]}]
```

매화 무사 부츠:
```
/give @s minecraft:leather_boots[minecraft:item_model="musha:boots",minecraft:custom_name={text:"매화 무사 부츠",color:"light_purple",italic:false},minecraft:lore=[{text:"전설 등급 · 매화 무사 갑옷",color:"gold",italic:false},{text:"방어력 3 · 방어 강도 3",color:"blue",italic:false},{text:"",color:"gray",italic:false},{text:"부위 능력",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"밀치기 저항 +1",color:"white",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"안전 낙하 높이 +2블록",color:"white",italic:false}]},{text:"",color:"gray",italic:false},{text:"세트 효과 (네 부위 모두)",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"힘 I",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"매화도 스킬 쿨타임 20% 감소",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무사의 각오 (체력이 30% 아래로 떨어지면 저항 II·신속 II 6초, 60초마다)",color:"aqua",italic:false}]},{text:"",color:"gray",italic:false},{text:"",italic:false,extra:[{text:"얻는 곳  ",color:"dark_gray",italic:false},{text:"매화 검령 (벚꽃 신사 보스)",color:"yellow",italic:false}]},{text:"눈 덮인 신사 돌계단을 오르던 발걸음",color:"gray",italic:true}],minecraft:equippable={slot:"feet",equip_sound:"minecraft:item.armor.equip_netherite",asset_id:"musha:musha"},minecraft:attribute_modifiers=[{type:"minecraft:armor",amount:3.0,operation:"add_value",slot:"feet",id:"musha:boots_armor"},{type:"minecraft:armor_toughness",amount:3.0,operation:"add_value",slot:"feet",id:"musha:boots_toughness"},{type:"minecraft:knockback_resistance",amount:0.1,operation:"add_value",slot:"feet",id:"musha:boots_knockback_resistance"},{type:"minecraft:safe_fall_distance",amount:2.0,operation:"add_value",slot:"feet",id:"musha:boots_safe_fall_distance"}],minecraft:max_damage=530,minecraft:repairable={items:"minecraft:netherite_ingot"},minecraft:damage_resistant={types:"#minecraft:is_fire"},minecraft:enchantment_glint_override=false,minecraft:custom_data={musha_armor:{piece:"boots"}},minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers","minecraft:dyed_color"]}]
```
