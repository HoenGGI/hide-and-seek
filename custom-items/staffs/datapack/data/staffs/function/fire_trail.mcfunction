# 화염구가 날아가는 중 (매 틱)
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_trail_f","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_orb_f"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[1.4f,1.4f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
particle minecraft:flame ~ ~ ~ 0.15 0.15 0.15 0.02 6
particle minecraft:smoke ~ ~ ~ 0.1 0.1 0.1 0.01 3
