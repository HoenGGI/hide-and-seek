execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[10f,1f,10f],left_rotation:{angle:0.3491f,axis:[0f,1f,0f]}}}
execute if score @s fist_age matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_quake_1"}}}
execute if score @s fist_age matches 14 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_quake_2"}}}
execute if score @s fist_age matches 18 run kill @s
