execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[7f,1f,7f],left_rotation:{angle:0.6981f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 5 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:1.7453f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 25 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:2.7925f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 45 run data merge entity @s {start_interpolation:0,interpolation_duration:15,transformation:{left_rotation:{angle:3.4907f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 52 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_n_1"}}}
execute if score @s staffs_age matches 57 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_n_2"}}}
execute if score @s staffs_age matches 62 run kill @s
