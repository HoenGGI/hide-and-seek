# 꽃보라 회오리 시작: 바닥 마법진 + 등 뒤에 세운 마법진
summon minecraft:item_display ~ ~0.06 ~ {Tags:["sakura_fx","sfx_circle","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_circle_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[7.6f,1f,7.6f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.7 ^-1.3 {Tags:["sakura_fx","sfx_circle_v","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_circle_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[3f,3f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new
playsound minecraft:block.beacon.activate player @a ~ ~ ~ 1 1.8
playsound minecraft:block.amethyst_block.resonate player @a ~ ~ ~ 1.2 1.2
