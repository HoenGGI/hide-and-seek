# 마법탄이 날아가는 중 (매 틱, 구슬 자리)
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_trail_a","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_orb_a"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.9f,0.9f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
particle minecraft:dust{color:[0.5f,0.78f,1.0f],scale:1.2f} ~ ~ ~ 0.08 0.08 0.08 0 3
particle minecraft:end_rod ~ ~ ~ 0.05 0.05 0.05 0.01 1
