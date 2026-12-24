tag @s remove bfx
summon minecraft:item_display ~ ~0.08 ~ {Tags:["bossfx"],brightness:{sky:15,block:15},view_range:3f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:circle_plum_plum_0","minecraft:custom_data":{k:"p_circle_w"}}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[10f,1f,10f],right_rotation:[0f,0f,0f,1f]}}
summon minecraft:item_display ~ ~1 ~ {Tags:["bossfx","bossfx_new"],brightness:{sky:15,block:15},view_range:3f,teleport_duration:1,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:arc_plum_0","minecraft:custom_data":{k:"p_whirl1"}}},transformation:{translation:[0f,0f,3.6f],left_rotation:[0f,0f,0f,1f],scale:[10f,1f,10f],right_rotation:[0f,0f,0f,1f]}}
execute rotated ~ 0 as @e[type=minecraft:item_display,tag=bossfx_new,distance=..40] run rotate @s ~ ~
tag @e[type=minecraft:item_display,tag=bossfx_new] remove bossfx_new
