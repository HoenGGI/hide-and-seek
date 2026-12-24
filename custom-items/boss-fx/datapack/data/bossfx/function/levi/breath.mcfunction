tag @s remove bfx
execute positioned ^ ^1.2 ^2 facing entity @p[tag=bfx_t] eyes run function bossfx:levi/_orb
execute positioned ^ ^1.2 ^2 unless entity @a[tag=bfx_t] run function bossfx:levi/_orb
tag @a remove bfx_t
