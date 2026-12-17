# 꽃보라 회오리 한 번 벨 때마다: 세 갈래로 도는 원형 베기
summon minecraft:item_display ~ ~1 ~ {Tags:["sakura_fx","sfx_ring","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_ring_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[11.5f,1f,11.5f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1 0.9
particle minecraft:cherry_leaves ~ ~1 ~ 3.6 0.5 3.6 0 40
