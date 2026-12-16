execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[10f,1f,10f],left_rotation:{angle:-1.5708f,axis:[0f,1f,0f]}}}
execute if score @s swords_age matches 3 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{left_rotation:{angle:-3.1416f,axis:[0f,1f,0f]}}}
execute if score @s swords_age matches 5 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{left_rotation:{angle:-4.7124f,axis:[0f,1f,0f]}}}
execute if score @s swords_age matches 7 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{left_rotation:{angle:-6.2832f,axis:[0f,1f,0f]}}}
execute if score @s swords_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_whirl_1"}}}
execute if score @s swords_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_whirl_2"}}}
execute if score @s swords_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_whirl_3"}}}
execute if score @s swords_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_whirl_4"}}}
execute if score @s swords_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_whirl_5"}}}
execute if score @s swords_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_whirl_6"}}}
execute if score @s swords_age matches 9 run kill @s
