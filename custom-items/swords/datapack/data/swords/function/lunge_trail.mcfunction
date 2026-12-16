# 수정 찌르기 돌진 중 (매 틱): 도는 보석 하나 + 반짝이
summon minecraft:item_display ~ ~1.1 ~ {Tags:["swords_fx","wfx_gem","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_gem_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.7f,0.7f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
particle minecraft:dust{color:[0.55f,0.95f,1.0f],scale:1.3f} ~ ~1 ~ 0.25 0.35 0.25 0 8
particle minecraft:end_rod ~ ~1 ~ 0.2 0.3 0.2 0.02 3
particle minecraft:electric_spark ~ ~1 ~ 0.3 0.3 0.3 0.1 4
