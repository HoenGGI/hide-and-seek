# 수정 찌르기 출발: 앞에 수정 마법진이 펼쳐지며 돌고, 그 사이로 길게 뻗는 찌르기 빔
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^0.8 {Tags:["swords_fx","wfx_sigil_v","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_sigil"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.5f,0.5f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^3 {Tags:["swords_fx","wfx_beam","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_pierce"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.4f,1f,1.5f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^3 {Tags:["swords_fx","wfx_beam","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_pierce"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[0f,0f,1f]},translation:[0f,0f,0f],scale:[0.4f,1f,1.5f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
playsound minecraft:item.trident.riptide_1 player @a ~ ~ ~ 1 1.8
playsound minecraft:block.amethyst_block.resonate player @a ~ ~ ~ 1 1.6
playsound minecraft:block.beacon.power_select player @a ~ ~ ~ 0.6 2
execute rotated ~ 0 run particle minecraft:end_rod ^ ^1.2 ^0.8 0.5 0.5 0.1 0.05 15
