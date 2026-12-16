# 수정 찌르기 출발: 앞으로 길게 뻗는 찌르기 빔
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^3 {Tags:["swords_fx","wfx_beam","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_pierce"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.4f,1f,1.5f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^3 {Tags:["swords_fx","wfx_beam","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_pierce"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[0f,0f,1f]},translation:[0f,0f,0f],scale:[0.4f,1f,1.5f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
playsound minecraft:item.trident.riptide_1 player @a ~ ~ ~ 1 1.8
playsound minecraft:block.amethyst_block.resonate player @a ~ ~ ~ 1 1.6
