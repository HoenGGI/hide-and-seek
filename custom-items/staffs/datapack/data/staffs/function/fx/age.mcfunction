scoreboard players add @s staffs_age 1
execute if entity @s[tag=tfx_rune_a] run function staffs:fx/rune_a
execute if entity @s[tag=tfx_rune_f] run function staffs:fx/rune_f
execute if entity @s[tag=tfx_rune_i] run function staffs:fx/rune_i
execute if entity @s[tag=tfx_rune_l] run function staffs:fx/rune_l
execute if entity @s[tag=tfx_trail_a] run function staffs:fx/trail_a
execute if entity @s[tag=tfx_trail_f] run function staffs:fx/trail_f
execute if entity @s[tag=tfx_pop_a] run function staffs:fx/pop_a
execute if entity @s[tag=tfx_pop_f] run function staffs:fx/pop_f
execute if entity @s[tag=tfx_burst] run function staffs:fx/burst
execute if entity @s[tag=tfx_boom] run function staffs:fx/boom
execute if entity @s[tag=tfx_fring] run function staffs:fx/fring
execute if entity @s[tag=tfx_spear] run function staffs:fx/spear
execute if entity @s[tag=tfx_shard] run function staffs:fx/shard
execute if entity @s[tag=tfx_frost] run function staffs:fx/frost
execute if entity @s[tag=tfx_spike_r] run function staffs:fx/spike_r
execute if entity @s[tag=tfx_spike_c] run function staffs:fx/spike_c
execute if entity @s[tag=tfx_zap] run function staffs:fx/zap
execute if entity @s[tag=tfx_thunder] run function staffs:fx/thunder
execute if entity @s[tag=tfx_scorch] run function staffs:fx/scorch
execute if entity @s[tag=tfx_spark] run function staffs:fx/spark
execute if entity @s[tag=tfx_storm] run function staffs:fx/storm
kill @s[scores={staffs_age=100..}]
