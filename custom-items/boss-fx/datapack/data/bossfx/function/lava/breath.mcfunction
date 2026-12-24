tag @s remove bfx
execute positioned ^ ^1.4 ^2 facing entity @p[tag=bfx_t] eyes run function bossfx:lava/_ball
execute positioned ^ ^1.4 ^2 unless entity @a[tag=bfx_t] run function bossfx:lava/_ball
tag @a remove bfx_t
