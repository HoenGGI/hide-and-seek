tag @s remove bfx
execute positioned ~ ~3.6 ~ facing entity @p[tag=bfx_t] eyes run function bossfx:zeus/_spear
execute positioned ~ ~3.6 ~ unless entity @a[tag=bfx_t] run function bossfx:zeus/_spear
tag @a remove bfx_t
