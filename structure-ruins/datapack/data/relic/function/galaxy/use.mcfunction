advancement revoke @s only relic:galaxy
tag @a remove relic.user
tag @s add relic.user
execute as @e[type=minecraft:interaction,tag=relic.galaxy,distance=..10] if data entity @s interaction at @s run function relic:galaxy/click
tag @s remove relic.user
