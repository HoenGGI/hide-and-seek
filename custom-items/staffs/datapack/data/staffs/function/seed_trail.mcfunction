# 치유의 잎: 금빛 씨앗이 날아가는 길
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_seed_t","tfx_new"],brightness:{sky:15,block:15},view_range:2f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_seed"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.6f,0.6f,1f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
particle minecraft:dust{color:[1.0f,0.86f,0.4f],scale:1.2f} ~ ~ ~ 0.05 0.05 0.05 0 2
