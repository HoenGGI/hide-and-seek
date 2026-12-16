execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[0.3f,0.3f,1f]}}
execute if score @s staffs_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_orb_f_1"}}}
execute if score @s staffs_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_orb_f_2"}}}
execute if score @s staffs_age matches 6 run kill @s
