tag @s remove bfx
summon minecraft:item_display ~ ~2 ~ {Tags:["bossfx","bossfx_new"],brightness:{sky:15,block:15},view_range:3f,teleport_duration:1,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:arc_void_0","minecraft:custom_data":{k:"v_slash"}}},transformation:{translation:[0f,0f,3.6f],left_rotation:[0f,0f,-0.3584f,0.9336f],scale:[10f,1f,10f],right_rotation:[0f,0f,0f,1f]}}
execute rotated ~ 0 as @e[type=minecraft:item_display,tag=bossfx_new,distance=..40] run rotate @s ~ ~
tag @e[type=minecraft:item_display,tag=bossfx_new] remove bossfx_new
