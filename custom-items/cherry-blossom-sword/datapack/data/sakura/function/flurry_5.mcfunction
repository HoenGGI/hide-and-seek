# 벚꽃 난무 5번째 베기
execute rotated ~ 0 run summon minecraft:item_display ^0 ^1.1 ^2.2 {Tags:["sakura_fx","sfx_cut","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_cut"}},transformation:{left_rotation:{angle:0.8727f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.6f,0.6f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^0 ^1.1 ^2.2 {Tags:["sakura_fx","sfx_cut","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_cut"}},transformation:{left_rotation:{angle:-0.8727f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.6f,0.6f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^2.3 {Tags:["sakura_fx","sfx_flower","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_flower"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.3f,0.3f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1 1.65
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 0.8 2.0
execute rotated ~ 0 run particle minecraft:cherry_leaves ^ ^1.1 ^2.2 0.8 0.6 0.8 0 15
execute rotated ~ 0 run particle minecraft:sweep_attack ^ ^1.1 ^2 0.4 0.3 0.4 0 2
