execute if score @s sakura_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[11f,1f,11f],right_rotation:{angle:-0.1745f,axis:[0f,1f,0f]}}}
execute if score @s sakura_age matches 3 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{right_rotation:{angle:-0.5236f,axis:[0f,1f,0f]}}}
execute if score @s sakura_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_arc_l_1"}}}
execute if score @s sakura_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_arc_l_2"}}}
execute if score @s sakura_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_arc_l_3"}}}
execute if score @s sakura_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_arc_l_4"}}}
execute if score @s sakura_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_arc_l_5"}}}
execute if score @s sakura_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_arc_l_6"}}}
execute if score @s sakura_age matches 7 run kill @s
