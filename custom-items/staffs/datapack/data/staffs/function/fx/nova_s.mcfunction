execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[3.8f,3.8f,1f],left_rotation:{angle:0.5236f,axis:[0f,0f,1f]}}}
execute if score @s staffs_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_nova_1"}}}
execute if score @s staffs_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_nova_2"}}}
execute if score @s staffs_age matches 8 run kill @s
