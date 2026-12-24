tag @s remove relic.fusing
function relic:galaxy/clear_quarters
function relic:galaxy/show_whole
execute as @a[distance=..48] run function relic:galaxy/fuse_title
tellraw @a[distance=..48] [{"text": "  피뢰침을 들고 우클릭하면 신들의 왕을 부른다.", "color": "yellow"}]
particle minecraft:end_rod ~ ~2.2 ~ 0.4 0.4 0.4 0.25 120
particle minecraft:reverse_portal ~ ~2.2 ~ 1.5 1.5 1.5 0.3 200
playsound minecraft:ui.toast.challenge_complete block @a[distance=..48] ~ ~2.2 ~ 1 1
