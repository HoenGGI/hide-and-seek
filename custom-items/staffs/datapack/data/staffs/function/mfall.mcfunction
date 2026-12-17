# 별똥 (때리기): 맞은 적 머리 위에서 작은 별이 떨어진다
summon minecraft:item_display ~ ~1.2 ~ {Tags:["staffs_fx","tfx_mfall","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"vertical",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_star_c"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,4f,0f],scale:[0.9f,0.9f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 1 1.6
