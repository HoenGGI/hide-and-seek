execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[3f,1f,3f],left_rotation:{angle:1.0472f,axis:[0f,1f,0f]}}}
execute if score @s staffs_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_sring_1"}}}
execute if score @s staffs_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_sring_2"}}}
execute if score @s staffs_age matches 9 run kill @s
