execute if score @s sakura_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[4.5f,1f,4.5f],left_rotation:{angle:0.7854f,axis:[0f,1f,0f]}}}
execute if score @s sakura_age matches 5 run data merge entity @s {start_interpolation:0,interpolation_duration:10,transformation:{left_rotation:{angle:2.0944f,axis:[0f,1f,0f]}}}
execute if score @s sakura_age matches 15 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:{angle:2.9671f,axis:[0f,1f,0f]}}}
execute if score @s sakura_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_circle_1"}}}
execute if score @s sakura_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_circle_2"}}}
execute if score @s sakura_age matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_circle_3"}}}
execute if score @s sakura_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_circle_4"}}}
execute if score @s sakura_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_circle_5"}}}
execute if score @s sakura_age matches 16 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_circle_6"}}}
execute if score @s sakura_age matches 18 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_circle_7"}}}
execute if score @s sakura_age matches 20 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_circle_8"}}}
execute if score @s sakura_age matches 22 run kill @s
