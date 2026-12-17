# 유성우 한 개 떨어짐
summon minecraft:item_display ~ ~0.8 ~ {Tags:["staffs_fx","tfx_nova_s","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_nova"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.5f,0.5f,1f]}}
summon minecraft:item_display ~ ~0.09 ~ {Tags:["staffs_fx","tfx_cring_s","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_cring"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.firework_rocket.blast player @a ~ ~ ~ 0.8 1.1
playsound minecraft:block.amethyst_block.break player @a ~ ~ ~ 1 0.8
particle minecraft:end_rod ~ ~0.5 ~ 1 0.4 1 0.12 24
particle minecraft:dust{color:[0.72f,0.6f,1.0f],scale:1.2f} ~ ~0.4 ~ 1.2 0.3 1.2 0 20
