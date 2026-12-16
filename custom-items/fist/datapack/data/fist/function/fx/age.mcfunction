scoreboard players add @s fist_age 1
execute if entity @s[tag=ffx_aura] run function fist:fx/aura
execute if entity @s[tag=ffx_aura_long] run function fist:fx/aura_long
execute if entity @s[tag=ffx_impact] run function fist:fx/impact
execute if entity @s[tag=ffx_impact_big] run function fist:fx/impact_big
execute if entity @s[tag=ffx_streak] run function fist:fx/streak
execute if entity @s[tag=ffx_rise] run function fist:fx/rise
execute if entity @s[tag=ffx_quake] run function fist:fx/quake
execute if entity @s[tag=ffx_fist] run function fist:fx/fist
kill @s[scores={fist_age=100..}]
