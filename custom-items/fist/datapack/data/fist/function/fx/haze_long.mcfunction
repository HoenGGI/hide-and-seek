execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.65f,0f],scale:[2.8f,3.4f,1f]}}
execute if score @s fist_age matches 29 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_haze_1"}}}
execute if score @s fist_age matches 32 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_haze_2"}}}
execute if score @s fist_age matches 35 run kill @s
