tag @s remove bfx
summon minecraft:item_display ~ ~1.2 ~ {Tags:["bossfx","bossfx_new"],brightness:{sky:15,block:15},view_range:3f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:arc_plum_0","minecraft:custom_data":{k:"p_dash"}}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0.7071f,0.7071f],scale:[5f,1f,5f],right_rotation:[0f,0f,0f,1f]}}
summon minecraft:item_display ~ ~0.35 ~ {Tags:["bossfx"],brightness:{sky:15,block:15},view_range:3f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:shock_plum_0","minecraft:custom_data":{k:"p_shock_s"}}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[1f,1f,1f],right_rotation:[0f,0f,0f,1f]}}
execute rotated ~ 0 as @e[type=minecraft:item_display,tag=bossfx_new,distance=..40] run rotate @s ~ ~
tag @e[type=minecraft:item_display,tag=bossfx_new] remove bossfx_new
