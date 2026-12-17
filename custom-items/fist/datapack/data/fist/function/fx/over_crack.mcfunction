execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[3.6f,3.6f,1f]}}
execute if score @s fist_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_over_crack_1"}}}
execute if score @s fist_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_over_crack_2"}}}
execute if score @s fist_age matches 9 run kill @s
