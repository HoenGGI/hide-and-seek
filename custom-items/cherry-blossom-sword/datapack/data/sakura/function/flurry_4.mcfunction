# 벚꽃 난무 4번째 휘두르기
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^4.3 {Tags:["sakura_fx","sfx_arc_l","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_arc_l_0"}},transformation:{left_rotation:{angle:1.0472f,axis:[0f,0f,1f]},right_rotation:{angle:0.4363f,axis:[0f,1f,0f]},translation:[0f,0f,0f],scale:[10f,1f,10f]}}
execute rotated ~ 0 run summon minecraft:item_display ^0 ^1.1 ^2.5 {Tags:["sakura_fx","sfx_cut","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_cut_0"}},transformation:{left_rotation:{angle:1.1345f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[3.2f,3.2f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1.2 1.4
playsound minecraft:entity.player.attack.strong player @a ~ ~ ~ 0.7 1.4
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 0.8 1.8
execute rotated ~ 0 run particle minecraft:cherry_leaves ^ ^1.1 ^3 3 0.8 3 0 30
execute rotated ~ 0 run particle minecraft:sweep_attack ^ ^1.1 ^2.5 2 0.4 2 0 5
