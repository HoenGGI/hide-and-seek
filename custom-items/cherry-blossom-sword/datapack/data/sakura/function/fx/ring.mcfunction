execute if score @s sakura_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[9.5f,1f,9.5f],left_rotation:{angle:1.5708f,axis:[0f,1f,0f]}}}
execute if score @s sakura_age matches 4 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{left_rotation:{angle:3.1416f,axis:[0f,1f,0f]}},item:{components:{"minecraft:item_model":"sakura:fx_ring_1"}}}
execute if score @s sakura_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_ring_2"}}}
execute if score @s sakura_age matches 9 run kill @s
