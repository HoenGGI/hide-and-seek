execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[3.4f,1f,3.4f]},item:{components:{"minecraft:item_model":"bossfx:portal_plum_1"}}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:portal_plum_2"}}}
execute if score @s bossfx matches 22 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[0.1f,1f,4.08f]},item:{components:{"minecraft:item_model":"bossfx:portal_plum_3"}}}
execute if score @s bossfx matches 24 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:portal_plum_4"}}}
execute if score @s bossfx matches 26 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:portal_plum_5"}}}
execute if score @s bossfx matches 28.. run kill @s
