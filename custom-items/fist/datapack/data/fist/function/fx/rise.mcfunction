execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.6f,0f],scale:[3.4f,3.4f,1f]}}
execute if score @s fist_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_rise_1"}}}
execute if score @s fist_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_rise_2"}}}
execute if score @s fist_age matches 8 run kill @s
