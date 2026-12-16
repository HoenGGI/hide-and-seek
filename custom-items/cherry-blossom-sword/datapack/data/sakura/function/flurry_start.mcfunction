# 벚꽃 난무 시작: 발밑 작은 마법진 + 꽃잎
summon minecraft:item_display ~ ~0.06 ~ {Tags:["sakura_fx","sfx_circle_s","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_circle_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[3.8f,1f,3.8f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new
playsound minecraft:block.beacon.power_select player @a ~ ~ ~ 0.8 2
particle minecraft:cherry_leaves ~ ~0.5 ~ 1.5 0.3 1.5 0 40
