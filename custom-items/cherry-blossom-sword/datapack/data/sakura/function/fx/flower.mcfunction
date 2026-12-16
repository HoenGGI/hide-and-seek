execute if score @s sakura_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[2.2f,2.2f,1f],left_rotation:{angle:1.2566f,axis:[0f,0f,1f]}}}
execute if score @s sakura_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_flower_1"}}}
execute if score @s sakura_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_flower_2"}}}
execute if score @s sakura_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_flower_3"}}}
execute if score @s sakura_age matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_flower_4"}}}
execute if score @s sakura_age matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_flower_5"}}}
execute if score @s sakura_age matches 12 run kill @s
