# 마법탄 맞음 / 벽에 부딪힘: 빛 터짐 + 충격 별
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_pop_a","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_orb_a"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.5f,0.5f,1f]}}
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_burst","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_burst"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.4f,0.4f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.shulker_bullet.hit player @a ~ ~ ~ 0.8 1.5
playsound minecraft:block.amethyst_block.break player @a ~ ~ ~ 0.8 1.6
particle minecraft:dust{color:[0.5f,0.78f,1.0f],scale:1.2f} ~ ~ ~ 0.3 0.3 0.3 0 14
particle minecraft:end_rod ~ ~ ~ 0.1 0.1 0.1 0.12 8
