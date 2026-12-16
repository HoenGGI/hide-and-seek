scoreboard players add @s swords_age 1
execute if entity @s[tag=wfx_heavy] run function swords:fx/heavy
execute if entity @s[tag=wfx_pierce] run function swords:fx/pierce
execute if entity @s[tag=wfx_beam] run function swords:fx/beam
execute if entity @s[tag=wfx_shard] run function swords:fx/shard
execute if entity @s[tag=wfx_claw] run function swords:fx/claw
execute if entity @s[tag=wfx_jaw_t] run function swords:fx/jaw_t
execute if entity @s[tag=wfx_jaw_b] run function swords:fx/jaw_b
execute if entity @s[tag=wfx_sigil_v] run function swords:fx/sigil_v
execute if entity @s[tag=wfx_sigil_g] run function swords:fx/sigil_g
execute if entity @s[tag=wfx_gem] run function swords:fx/gem
execute if entity @s[tag=wfx_spike] run function swords:fx/spike
execute if entity @s[tag=wfx_slash_a] run function swords:fx/slash_a
execute if entity @s[tag=wfx_slash_b] run function swords:fx/slash_b
execute if entity @s[tag=wfx_roar] run function swords:fx/roar
execute if entity @s[tag=wfx_ripple] run function swords:fx/ripple
execute if entity @s[tag=wfx_whirl] run function swords:fx/whirl
kill @s[scores={swords_age=100..}]
