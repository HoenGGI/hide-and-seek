execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[4.6f,4.6f,1f],left_rotation:{angle:0.4363f,axis:[0f,0f,1f]}}}
execute if score @s fist_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_impact_1"}}}
execute if score @s fist_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_impact_2"}}}
execute if score @s fist_age matches 9 run kill @s
