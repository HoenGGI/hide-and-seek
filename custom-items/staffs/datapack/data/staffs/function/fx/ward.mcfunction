execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[8.5f,1f,8.5f],left_rotation:{angle:0.6981f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 5 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:1.7453f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 25 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:2.7925f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 45 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:3.8397f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 65 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:{angle:4.8869f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 90 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_s_1"}}}
execute if score @s staffs_age matches 93 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_rune_s_2"}}}
execute if score @s staffs_age matches 96 run kill @s
