data remove entity @s interaction
# 우클릭을 누르고 있으면 4틱마다 다시 불린다. 앞 클릭과 6틱 안이면 무시 (꽂자마자 빠지지 않게)
execute store result score #now relic.click run time query gametime
scoreboard players operation #gap relic.click = #now relic.click
scoreboard players operation #gap relic.click -= @s relic.click
scoreboard players operation @s relic.click = #now relic.click
execute if score #gap relic.click matches 0..6 run return 0
execute if entity @s[tag=relic.fusing] run return 0
execute if entity @s[tag=relic.storm] run return 0
execute if items entity @a[tag=relic.user,limit=1] weapon.mainhand #minecraft:lightning_rods run return run function relic:galaxy/put_rod
execute if items entity @a[tag=relic.user,limit=1] weapon.mainhand minecraft:debug_stick[minecraft:custom_data~{fragment:{id:"heaven"}}] run return run function relic:galaxy/put_heaven
execute if items entity @a[tag=relic.user,limit=1] weapon.mainhand minecraft:debug_stick[minecraft:custom_data~{fragment:{id:"earth"}}] run return run function relic:galaxy/put_earth
execute if items entity @a[tag=relic.user,limit=1] weapon.mainhand minecraft:debug_stick[minecraft:custom_data~{fragment:{id:"nether"}}] run return run function relic:galaxy/put_nether
execute if items entity @a[tag=relic.user,limit=1] weapon.mainhand minecraft:debug_stick[minecraft:custom_data~{fragment:{id:"end"}}] run return run function relic:galaxy/put_end
execute if items entity @a[tag=relic.user,limit=1] weapon.mainhand minecraft:debug_stick[minecraft:custom_data~{fragment:{id:"galaxy"}}] run return run function relic:galaxy/put_galaxy
execute unless items entity @a[tag=relic.user,limit=1] weapon.mainhand * run return run function relic:galaxy/take
function relic:galaxy/look
