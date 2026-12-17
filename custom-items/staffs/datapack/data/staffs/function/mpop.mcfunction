# 별똥이 닿음
summon minecraft:item_display ~ ~1 ~ {Tags:["staffs_fx","tfx_mpop","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_star_c"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.5f,0.5f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.shulker_bullet.hit player @a ~ ~ ~ 0.6 1.6
particle minecraft:end_rod ~ ~1 ~ 0.2 0.3 0.2 0.08 8
particle minecraft:dust{color:[0.72f,0.6f,1.0f],scale:1.2f} ~ ~1 ~ 0.3 0.4 0.3 0 8
