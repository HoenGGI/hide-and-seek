# 유성 떨어짐: 별빛 폭발 + 바닥에 퍼지는 별 고리
summon minecraft:item_display ~ ~1 ~ {Tags:["staffs_fx","tfx_nova","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_nova"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.6f,0.6f,1f]}}
summon minecraft:item_display ~ ~0.08 ~ {Tags:["staffs_fx","tfx_cring","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_cring"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.generic.explode player @a ~ ~ ~ 0.8 1.3
playsound minecraft:block.amethyst_cluster.break player @a ~ ~ ~ 1 0.7
playsound minecraft:entity.firework_rocket.blast player @a ~ ~ ~ 1 0.8
particle minecraft:end_rod ~ ~0.6 ~ 1.6 0.5 1.6 0.15 50
particle minecraft:dust{color:[0.72f,0.6f,1.0f],scale:1.2f} ~ ~0.5 ~ 1.8 0.4 1.8 0 40
particle minecraft:dust{color:[1.0f,0.85f,0.5f],scale:1.2f} ~ ~0.5 ~ 1.2 0.4 1.2 0 20
particle minecraft:explosion ~ ~0.5 ~ 0.4 0.2 0.4 0 2
