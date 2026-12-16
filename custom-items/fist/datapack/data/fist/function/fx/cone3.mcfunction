execute if score @s fist_age matches 3 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[4.2f,4.2f,1f]}}
execute if score @s fist_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_shock_1"}}}
execute if score @s fist_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_shock_2"}}}
execute if score @s fist_age matches 9 run kill @s
