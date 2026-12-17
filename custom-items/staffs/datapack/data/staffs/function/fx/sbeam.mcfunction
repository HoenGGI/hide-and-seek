execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:6,transformation:{translation:[0f,8f,0f],scale:[4f,16f,1f]}}
execute if score @s staffs_age matches 82 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_sbeam_1"}}}
execute if score @s staffs_age matches 86 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_sbeam_2"}}}
execute if score @s staffs_age matches 90 run kill @s
