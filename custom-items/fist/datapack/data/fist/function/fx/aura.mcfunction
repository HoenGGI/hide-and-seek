execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.55f,0f],scale:[2.6f,3.2f,1f]}}
execute if score @s fist_age matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_aura_1"}}}
execute if score @s fist_age matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_aura_2"}}}
execute if score @s fist_age matches 14 run kill @s
