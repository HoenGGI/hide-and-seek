execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[2.8f,2.8f,1f],left_rotation:{angle:0.5236f,axis:[0f,0f,1f]}}}
execute if score @s fist_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_over_impact_1"}}}
execute if score @s fist_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_over_impact_2"}}}
execute if score @s fist_age matches 8 run kill @s
