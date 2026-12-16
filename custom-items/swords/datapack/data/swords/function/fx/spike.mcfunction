execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{translation:[0f,1.15f,0f],scale:[1.8f,2.4f,1f]}}
execute if score @s swords_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_spike_1"}}}
execute if score @s swords_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_spike_2"}}}
execute if score @s swords_age matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_spike_3"}}}
execute if score @s swords_age matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_spike_4"}}}
execute if score @s swords_age matches 10 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,0f,0f],scale:[1.8f,0.05f,1f]}}
execute if score @s swords_age matches 13 run kill @s
