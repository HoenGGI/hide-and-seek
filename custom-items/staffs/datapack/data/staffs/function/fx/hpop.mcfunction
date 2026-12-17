execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,0.5f,0f],scale:[1.1f,1.1f,1f]}}
execute if score @s staffs_age matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_hcross_1"}}}
execute if score @s staffs_age matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_hcross_2"}}}
execute if score @s staffs_age matches 12 run kill @s
