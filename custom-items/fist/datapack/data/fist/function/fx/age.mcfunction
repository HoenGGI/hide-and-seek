scoreboard players add @s fist_age 1
execute if entity @s[tag=ffx_aura] run function fist:fx/aura
execute if entity @s[tag=ffx_haze] run function fist:fx/haze
execute if entity @s[tag=ffx_kiring] run function fist:fx/kiring
execute if entity @s[tag=ffx_aura_long] run function fist:fx/aura_long
execute if entity @s[tag=ffx_haze_long] run function fist:fx/haze_long
execute if entity @s[tag=ffx_kiring_long] run function fist:fx/kiring_long
execute if entity @s[tag=ffx_flash] run function fist:fx/flash
execute if entity @s[tag=ffx_flash_big] run function fist:fx/flash_big
execute if entity @s[tag=ffx_impact] run function fist:fx/impact
execute if entity @s[tag=ffx_impact_big] run function fist:fx/impact_big
execute if entity @s[tag=ffx_shock] run function fist:fx/shock
execute if entity @s[tag=ffx_shock_s] run function fist:fx/shock_s
execute if entity @s[tag=ffx_cone1] run function fist:fx/cone1
execute if entity @s[tag=ffx_cone2] run function fist:fx/cone2
execute if entity @s[tag=ffx_cone3] run function fist:fx/cone3
execute if entity @s[tag=ffx_shock_g] run function fist:fx/shock_g
execute if entity @s[tag=ffx_shock_g2] run function fist:fx/shock_g2
execute if entity @s[tag=ffx_streak] run function fist:fx/streak
execute if entity @s[tag=ffx_rise] run function fist:fx/rise
execute if entity @s[tag=ffx_rise2] run function fist:fx/rise2
execute if entity @s[tag=ffx_pillar] run function fist:fx/pillar
execute if entity @s[tag=ffx_quake] run function fist:fx/quake
execute if entity @s[tag=ffx_fist] run function fist:fx/fist
kill @s[scores={fist_age=100..}]
