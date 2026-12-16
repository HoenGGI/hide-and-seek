# 벚꽃 돌진 도착: 양쪽으로 휘어지는 큰 베기 궤적
summon minecraft:item_display ~ ~1 ~ {Tags:["sakura_fx","sfx_sweep","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_sweep_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[6.4f,1f,6.4f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1 1.2
playsound minecraft:entity.player.attack.strong player @a ~ ~ ~ 1 1.3
particle minecraft:cherry_leaves ~ ~1 ~ 1.5 0.5 1.5 0 20
