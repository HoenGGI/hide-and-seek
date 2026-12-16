# 꽃보라: X 자 두 줄 베기 + 벚꽃 문양
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^-0.7 {Tags:["sakura_fx","sfx_cut","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_cut_0"}},transformation:{left_rotation:{angle:0.7854f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[4.4f,4.4f,1f]}}
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^-0.7 {Tags:["sakura_fx","sfx_cut","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_cut_0"}},transformation:{left_rotation:{angle:-0.7854f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[4.4f,4.4f,1f]}}
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^-0.75 {Tags:["sakura_fx","sfx_flower","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_flower_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[1.8f,1.8f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 1.5 1.4
playsound minecraft:block.cherry_leaves.break player @a ~ ~ ~ 1 1.2
particle minecraft:cherry_leaves ~ ~1 ~ 0.6 0.6 0.6 0 20
