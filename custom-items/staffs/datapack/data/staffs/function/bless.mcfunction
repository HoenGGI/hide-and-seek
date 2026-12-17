# 바람의 축복: 시전자 발밑에서 큰 바람 줄기
summon minecraft:item_display ~ ~0.1 ~ {Tags:["staffs_fx","tfx_wind_big","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_wind"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.01f,1f,0.01f]}}
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.breeze.wind_burst player @a ~ ~ ~ 1 1.2
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 0.8 1.6
particle minecraft:cloud ~ ~0.3 ~ 3 0.2 3 0.05 40
particle minecraft:dust{color:[1.0f,0.86f,0.4f],scale:1.2f} ~ ~0.5 ~ 3 0.4 3 0 30
