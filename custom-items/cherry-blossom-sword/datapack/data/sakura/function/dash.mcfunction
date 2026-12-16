# 벚꽃 돌진 출발: 앞으로 길게 뻗는 검기 빔 (가로 한 장 + 세로 한 장을 엇갈려 입체로 보이게)
execute rotated ~ 0 run summon minecraft:item_display ^ ^0.9 ^3 {Tags:["sakura_fx","sfx_streak","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_streak_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.4f,1f,6.8f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^0.9 ^3 {Tags:["sakura_fx","sfx_streak","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_streak_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[0f,0f,1f]},translation:[0f,0f,0f],scale:[1.4f,1f,6.8f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new
playsound minecraft:item.trident.riptide_1 player @a ~ ~ ~ 1 1.4
playsound minecraft:entity.breeze.wind_burst player @a ~ ~ ~ 0.8 1.3
