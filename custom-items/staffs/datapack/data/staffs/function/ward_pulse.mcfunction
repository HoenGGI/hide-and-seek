# 보호의 결계: 1초마다 꽃 고리가 솟는다
summon minecraft:item_display ~ ~0.1 ~ {Tags:["staffs_fx","tfx_wpulse","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_sring"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 0.6 1.4
particle minecraft:happy_villager ~ ~0.8 ~ 3 0.6 3 0 12
particle minecraft:dust{color:[1.0f,0.86f,0.4f],scale:1.2f} ~ ~0.6 ~ 3 0.5 3 0 16
