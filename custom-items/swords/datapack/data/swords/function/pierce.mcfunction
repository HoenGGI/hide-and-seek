# 찌를 때: 맞은 대상 앞, 가슴 높이에 짧은 찌르기 빔 (가로 + 세로 두 장)
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^-0.4 {Tags:["swords_fx","wfx_pierce","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_pierce_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.8f,1f,2.8f]}}
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^-0.4 {Tags:["swords_fx","wfx_pierce","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_pierce_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[0f,0f,1f]},translation:[0f,0f,0f],scale:[0.8f,1f,2.8f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
playsound minecraft:item.trident.hit player @a ~ ~ ~ 0.6 1.7
