execute if score @s staffs_age matches 3 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.05f,0f],scale:[1.3f,2.2f,1f]}}
execute if score @s staffs_age matches 54 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{translation:[0f,0f,0f],scale:[1.3f,0.01f,1f]}}
execute if score @s staffs_age matches 56 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_icespike_1"}}}
execute if score @s staffs_age matches 58 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_icespike_2"}}}
execute if score @s staffs_age matches 60 run kill @s
