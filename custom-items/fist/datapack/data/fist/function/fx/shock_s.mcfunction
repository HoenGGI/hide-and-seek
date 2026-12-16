execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[1.8f,1.8f,1f]}}
execute if score @s fist_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_shock_1"}}}
execute if score @s fist_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_shock_2"}}}
execute if score @s fist_age matches 5 run kill @s
