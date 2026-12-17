execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:6,transformation:{scale:[14f,1f,14f],left_rotation:{angle:1.0472f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 7 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:2.4435f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 27 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:3.8397f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 47 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:5.236f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 67 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:6.6323f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 86 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_s_1"}}}
execute if score @s staffs_age matches 89 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_s_2"}}}
execute if score @s staffs_age matches 92 run kill @s
