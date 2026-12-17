execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[2.6f,1f,2.6f],left_rotation:{angle:1.0472f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_n_1"}}}
execute if score @s staffs_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_n_2"}}}
execute if score @s staffs_age matches 9 run kill @s
