tag @s remove bfx
summon minecraft:item_display ~ ~2.4 ~ {Tags:["bossfx","bossfx_new"],brightness:{sky:15,block:15},view_range:3f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:spear_gold_0","minecraft:custom_data":{k:"z_thrust"}}},transformation:{translation:[0f,0f,2f],left_rotation:[0f,0f,0.7071f,0.7071f],scale:[6f,1f,6f],right_rotation:[0f,0f,0f,1f]}}
summon minecraft:item_display ^ ^1.8 ^4.5 {Tags:["bossfx"],brightness:{sky:15,block:15},view_range:3f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:burst_gold_0","minecraft:custom_data":{k:"z_hit"}}},transformation:{translation:[0f,0f,0f],left_rotation:[-0.7071f,0f,0f,0.7071f],scale:[1.44f,1f,1.44f],right_rotation:[0f,0f,0f,1f]}}
execute rotated ~ 0 as @e[type=minecraft:item_display,tag=bossfx_new,distance=..40] run rotate @s ~ ~
tag @e[type=minecraft:item_display,tag=bossfx_new] remove bossfx_new
