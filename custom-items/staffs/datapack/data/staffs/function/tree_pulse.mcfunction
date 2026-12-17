# 생명의 나무: 0.5초마다 꽃 고리와 하트
summon minecraft:item_display ~ ~0.1 ~ {Tags:["staffs_fx","tfx_tpulse","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_sring"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 0.6 1.2
particle minecraft:heart ~ ~1.5 ~ 4 0.6 4 0 4
particle minecraft:happy_villager ~ ~1 ~ 4.5 1 4.5 0 20
particle minecraft:end_rod ~ ~3 ~ 0.4 2.5 0.4 0.03 8
