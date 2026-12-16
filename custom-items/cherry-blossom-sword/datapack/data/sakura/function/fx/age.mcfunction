scoreboard players add @s sakura_age 1
execute if entity @s[tag=sfx_cut] run function sakura:fx/cut
execute if entity @s[tag=sfx_flower] run function sakura:fx/flower
execute if entity @s[tag=sfx_streak] run function sakura:fx/streak
execute if entity @s[tag=sfx_sweep] run function sakura:fx/sweep
execute if entity @s[tag=sfx_ring] run function sakura:fx/ring
execute if entity @s[tag=sfx_circle] run function sakura:fx/circle
execute if entity @s[tag=sfx_circle_v] run function sakura:fx/circle_v
execute if entity @s[tag=sfx_wave] run function sakura:fx/wave
execute if entity @s[tag=sfx_wave_v] run function sakura:fx/wave_v
execute if entity @s[tag=sfx_circle_s] run function sakura:fx/circle_s
kill @s[scores={sakura_age=100..}]
