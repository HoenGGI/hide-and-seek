execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[3.4f,1f,3.4f],left_rotation:{angle:1.0472f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 4 run data merge entity @s {start_interpolation:0,interpolation_duration:6,transformation:{left_rotation:{angle:2.9671f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_c_1"}}}
execute if score @s staffs_age matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_c_2"}}}
execute if score @s staffs_age matches 13 run kill @s
