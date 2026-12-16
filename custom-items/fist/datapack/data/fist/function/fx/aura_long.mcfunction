execute if score @s fist_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.75f,0f],scale:[3f,3.6f,1f]}}
execute if score @s fist_age matches 10 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[3.2f,3.4f,1f]}}
execute if score @s fist_age matches 16 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[3f,3.6f,1f]}}
execute if score @s fist_age matches 22 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[3.2f,3.4f,1f]}}
execute if score @s fist_age matches 28 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_aura_1"}}}
execute if score @s fist_age matches 31 run data merge entity @s {item:{components:{"minecraft:item_model":"fist:fx_aura_2"}}}
execute if score @s fist_age matches 34 run kill @s
