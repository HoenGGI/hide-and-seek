# 화염구 폭발: 번쩍 + 불꽃 덩이 + 바닥 불꽃 고리
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_pop_f","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_orb_f"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.5f,0.5f,1f]}}
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_boom","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_boom"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.6f,0.6f,1f]}}
summon minecraft:item_display ~ ~-0.4 ~ {Tags:["staffs_fx","tfx_fring","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_fring"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.generic.explode player @a ~ ~ ~ 0.9 1.3
playsound minecraft:item.firecharge.use player @a ~ ~ ~ 1 0.6
particle minecraft:explosion ~ ~ ~ 0.6 0.4 0.6 0 3
particle minecraft:flame ~ ~ ~ 0.3 0.3 0.3 0.2 40
particle minecraft:lava ~ ~ ~ 0.5 0.3 0.5 0 8
particle minecraft:large_smoke ~ ~0.5 ~ 0.8 0.4 0.8 0.03 20
