execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[1.5f,1.5f,1f]}}
execute if score @s staffs_age matches 3 run data merge entity @s {start_interpolation:0,interpolation_duration:6,transformation:{left_rotation:{angle:1.3963f,axis:[0f,0f,1f]}}}
execute if score @s staffs_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_s_1"}}}
execute if score @s staffs_age matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_s_2"}}}
execute if score @s staffs_age matches 10 run kill @s
