# 별빛 화살 맞음 / 벽에 부딪힘
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_pop_s","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_star"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.4f,0.4f,1f]}}
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_leafpop","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_leaf"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.3f,0.3f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.amethyst_block.break player @a ~ ~ ~ 0.7 1.9
playsound minecraft:entity.shulker_bullet.hit player @a ~ ~ ~ 0.5 1.8
particle minecraft:dust{color:[0.45f,0.9f,0.5f],scale:1.2f} ~ ~ ~ 0.25 0.25 0.25 0 10
particle minecraft:end_rod ~ ~ ~ 0.1 0.1 0.1 0.1 6
