# 벚꽃 난무 검기가 벽에 부딪힘 (Skript 가 부딪힌 자리에서 실행): 가까운 검기를 지우고 벚꽃 문양으로 흩어진다
kill @e[type=minecraft:item_display,tag=sfx_wave,distance=..3,sort=nearest,limit=1]
kill @e[type=minecraft:item_display,tag=sfx_wave_v,distance=..3,sort=nearest,limit=2]
execute rotated ~ 0 run summon minecraft:item_display ^ ^ ^-0.6 {Tags:["sakura_fx","sfx_flower","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_flower_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[1.8f,1.8f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new
playsound minecraft:block.cherry_leaves.break player @a ~ ~ ~ 1.2 0.9
playsound minecraft:block.amethyst_block.break player @a ~ ~ ~ 1 1.2
particle minecraft:cherry_leaves ~ ~ ~ 0.8 0.8 0.8 0 30
