# 폭군의 포효: 바닥 충격파 + 얼굴 앞에서 퍼지는 음파
summon minecraft:item_display ~ ~0.06 ~ {Tags:["swords_fx","wfx_roar","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_roar_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1f,1f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.6 ^0.8 {Tags:["swords_fx","wfx_ripple","wfx_new"],brightness:{sky:15,block:15},view_range:2f,teleport_duration:1,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_ripple_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.5f,0.5f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
playsound minecraft:entity.ravager.roar player @a ~ ~ ~ 1.5 0.7
playsound minecraft:entity.ender_dragon.growl player @a ~ ~ ~ 0.5 1.3
particle minecraft:large_smoke ~ ~0.2 ~ 2 0.1 2 0.05 30
