execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[6f,1f,6f]},item:{components:{"minecraft:item_model":"bossfx:portal_void_1"}}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:portal_void_2"}}}
execute if score @s bossfx matches 8 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[0.1f,1f,7.2f]},item:{components:{"minecraft:item_model":"bossfx:portal_void_3"}}}
execute if score @s bossfx matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:portal_void_4"}}}
execute if score @s bossfx matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:portal_void_5"}}}
execute if score @s bossfx matches 14.. run kill @s
