tag @s remove bfx
execute positioned ~ ~2.5 ~ facing entity @p[tag=bfx_t] eyes run function bossfx:void/_orb
execute positioned ~ ~2.5 ~ unless entity @a[tag=bfx_t] run function bossfx:void/_orb
tag @a remove bfx_t
