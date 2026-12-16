execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[6f,1f,6f]}}
execute if score @s staffs_age matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_scorch_1"}}}
execute if score @s staffs_age matches 18 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_scorch_2"}}}
execute if score @s staffs_age matches 24 run kill @s
