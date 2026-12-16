execute if score @s sakura_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[11f,1f,11f],right_rotation:{angle:-0.3491f,axis:[0f,1f,0f]}}}
execute if score @s sakura_age matches 3 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{right_rotation:{angle:-0.6981f,axis:[0f,1f,0f]}}}
execute if score @s sakura_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_wave_1"}}}
execute if score @s sakura_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_wave_2"}}}
execute if score @s sakura_age matches 9 run kill @s
