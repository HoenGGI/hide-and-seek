execute if score @s sakura_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[13.5f,1f,13.5f],left_rotation:{angle:1.5708f,axis:[0f,1f,0f]}}}
execute if score @s sakura_age matches 4 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{left_rotation:{angle:3.1416f,axis:[0f,1f,0f]}}}
execute if score @s sakura_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_ring_1"}}}
execute if score @s sakura_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_ring_2"}}}
execute if score @s sakura_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_ring_3"}}}
execute if score @s sakura_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_ring_4"}}}
execute if score @s sakura_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_ring_5"}}}
execute if score @s sakura_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_ring_6"}}}
execute if score @s sakura_age matches 7 run kill @s
