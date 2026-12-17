execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{translation:[0f,0f,0f]}}
execute if score @s staffs_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_star_c_1"}}}
execute if score @s staffs_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_star_c_2"}}}
execute if score @s staffs_age matches 7 run kill @s
