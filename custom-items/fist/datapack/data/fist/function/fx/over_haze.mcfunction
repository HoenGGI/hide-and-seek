execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.7f,0f],scale:[2.9f,3.5f,1f]}}
execute if score @s fist_age matches 23 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_over_haze_1"}}}
execute if score @s fist_age matches 26 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_over_haze_2"}}}
execute if score @s fist_age matches 30 run kill @s
