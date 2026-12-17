execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:1,transformation:{scale:[2.2f,2.2f,1f],left_rotation:{angle:0.5236f,axis:[0f,0f,1f]}}}
execute if score @s staffs_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_star_1"}}}
execute if score @s staffs_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_star_2"}}}
execute if score @s staffs_age matches 4 run kill @s
