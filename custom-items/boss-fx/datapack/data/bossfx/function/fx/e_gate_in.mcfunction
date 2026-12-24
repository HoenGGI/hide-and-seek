execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[8f,1f,8f]},item:{components:{"minecraft:item_model":"bossfx:portal_ender_1"}}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:portal_ender_2"}}}
execute if score @s bossfx matches 28 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[0.1f,1f,9.6f]},item:{components:{"minecraft:item_model":"bossfx:portal_ender_3"}}}
execute if score @s bossfx matches 30 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:portal_ender_4"}}}
execute if score @s bossfx matches 32 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:portal_ender_5"}}}
execute if score @s bossfx matches 34.. run kill @s
