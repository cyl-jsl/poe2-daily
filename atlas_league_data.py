"""瓦爾克拉斯征服者（1.0）最後堡壘與城堡兩頁共用的資料。

建築與部隊數值：vaal.tools 的遊戲檔案資料表（https://vaal.tools/mechanics/conquerors-of-wraeclast/），英文原名。
PoE2DB 正體中文站沒有收錄建築與部隊名稱，中文名只填玩家攻略（巴哈姆特、Ludens）出現過的，其餘留空、頁面顯示英文。
陣營代號：E 艾茲麥、M 馬拉克斯、K 卡魯、N 無陣營、S 桑古爾。改版時重新產生並更新 CHECKED。
"""
CHECKED = "1.0.1（2026-12-25）"

# (英文名, 中文名或空字串, 陣營, 補給, 類型, 效果, 圖示)；類型 U 新兵種、P 產速、T 升階、C 省花費
BUILDINGS = [
    ("Adventurer's Guild", '', 'E', 12200, 'T', 'Ezomyte Cleavers 可升階為 Adventurers', 'b-dfa55931'),
    ('Archery Range I', '射箭場 I', 'E', 2000, 'U', '可招募 Ezomyte Sharpshooters', 'b-b76c5047'),
    ('Archery Range II', '射箭場 II', 'E', 6000, 'P', 'Ezomyte Sharpshooters 產速提高', 'b-6820de2c'),
    ('Archery Range III', '射箭場 III', 'E', 17200, 'T', 'Ezomyte Sharpshooters 可升階為 Ezomyte Longbowmen', 'b-6006ba28'),
    ('Barracks I', '軍營 I', 'E', 0, 'U', '可招募 Ezomyte Soldiers', 'b-150b7dee'),
    ('Barracks II', '軍營 II', 'E', 5200, 'P', 'Ezomyte Soldier 產速提高', 'b-c84db631'),
    ('Barracks III', '軍營 III', 'E', 10800, 'T', 'Ezomyte Soldiers 可升階為 Ezomyte Champions', 'b-55535798'),
    ('Cathedral', '', 'E', 41503, 'U', '可招募 Seraphs', 'b-2ad1ac1c'),
    ('Clanless Thicket', '', 'E', 7800, 'U', '可招募 Cultist Archers', 'b-8d970c1b'),
    ('Draiocht Grove I', '', 'E', 4500, 'U', '可招募 Skeleton Spriggans', 'b-e1f35a45'),
    ('Draiocht Grove II', '', 'E', 13600, 'T', 'Skeleton Spriggans 可升階為 Druidic Spriggans', 'b-a44c04bd'),
    ('Iron Hall I', '', 'E', 5500, 'U', '可招募 Hedge Knights', 'b-5c8ad3f7'),
    ('Iron Hall II', '', 'E', 15400, 'T', 'Hedge Knights 可升階為 Royal Knights', 'b-0e7c4ffd'),
    ('Mage Academy I', '法師學院 I', 'E', 2800, 'U', '可招募 Iron Thaumaturgists', 'b-c2f77262'),
    ('Mage Academy II', '法師學院 II', 'E', 7900, 'P', 'Iron Thaumaturgists 產速提高', 'b-ea75e793'),
    ('Occult Altar', '', 'E', 14800, 'T', 'Cultist Witches 可升階為 Cultist Soothsayers', 'b-3347c5b8'),
    ('Ritual Site I', '', 'E', 3996, 'P', 'Cultist Witches and Cultist Archers 產速提高 +10%', 'b-8a672369'),
    ('Ritual Site II', '', 'E', 7992, 'P', 'Cultist Witches and Cultist Archers 產速提高 +15%', 'b-079f06a3'),
    ('Ritual Site III', '', 'E', 15984, 'P', 'Cultist Witches and Cultist Archers 產速提高 +25%', 'b-a7cef10c'),
    ('Tavern I', '酒館 I', 'E', 3000, 'U', '可招募 Ezomyte Cleavers', 'b-c45128d1'),
    ('Tavern II', '酒館 II', 'E', 5500, 'P', 'Ezomyte Cleavers 產速提高', 'b-5ec9f4b2'),
    ('Thaumaturgic Wing', '', 'E', 20400, 'T', 'Iron Thaumaturgists 可升階為 Iron Pyromancers', 'b-f5ae10e4'),
    ("Witchdoctor's Hut", '', 'E', 9100, 'U', '可招募 Cultist Witches', 'b-e5ff2c5a'),
    ('Blasphemous Spire', '褻瀆尖塔', 'M', 18800, 'T', 'Faridun Javelineers 可升階為 Faridun Corpse Striders', 'b-3010fe71'),
    ('Chimera Rookery', '', 'M', 37800, 'U', '可招募 Chained Chimeras', 'b-5c33c15b'),
    ('Crimson Blade Hall I', '腥紅之刃大廳 I', 'M', 2400, 'U', '可招募 Faridun Swordsmen', 'b-8d828aa6'),
    ('Crimson Blade Hall II', '腥紅之刃大廳 II', 'M', 6800, 'P', 'Faridun Swordsmen 產速提高', 'b-5e5f81ce'),
    ('Dekharas Arsenal', '', 'M', 8800, 'T', 'Faridun Spearwomen 可升階為 Faridun Impalers', 'b-7e045efb'),
    ('Javelin Range I', '標槍訓練場 I', 'M', 0, 'U', '可招募 Faridun Javelineers', 'b-0fcb7679'),
    ('Javelin Range II', '標槍訓練場 II', 'M', 4400, 'P', 'Faridun Javelineers 產速提高', 'b-86e7464f'),
    ('Kabala Clan Hatchery I', '', 'M', 2600, 'U', '可招募 Serpent Clan', 'b-b1692229'),
    ('Kabala Clan Hatchery II', '', 'M', 5400, 'P', 'Serpent Clan 產速提高', 'b-e9140245'),
    ('Kabala Spirit Lodge', '', 'M', 8000, 'T', 'Serpent Clan 可升階為 Bewitching Serpents', 'b-59eff59e'),
    ('Lost Men Haven I', '迷失者避難所 I', 'M', 7600, 'U', '可招募 Faridun Tormentors', 'b-ca2135ca'),
    ('Lost Men Haven II', '迷失者避難所 II', 'M', 12400, 'P', 'Faridun Tormentors 產速提高', 'b-2d3ea274'),
    ('Mescaline Den', '', 'M', 16800, 'T', 'Faridun Tormentors 可升階為 Faridun Plaguebringers', 'b-07faa8a8'),
    ('Red Guard Barracks I', '紅衛軍營 I', 'M', 2800, 'T', 'Faridun Spearwomen 可升階為 Faridun Heavy Infantry', 'b-23d294fa'),
    ('Red Guard Barracks II', '紅衛軍營 II', 'M', 9600, 'C', 'Faridun Heavy Infantry 升階金幣 −50%', 'b-baf120db'),
    ("Sekhema's Keep", '', 'M', 10400, 'T', 'Faridun Swordsmen 可升階為 Faridun Butchers', 'b-613b4da6'),
    ('Spearfighter Garrison I', '長矛戰士駐地 I', 'M', 1600, 'U', '可招募 Faridun Spearwomen', 'b-1d796452'),
    ('Spearfighter Garrison II', '長矛戰士駐地 II', 'M', 3600, 'P', 'Faridun Spearwomen 產速提高', 'b-eaf27827'),
    ('Trading Post I', '貿易站 I', 'M', 4800, 'P', '全部隊產速 +10%', 'b-16f26e93'),
    ('Trading Post II', '貿易站 II', 'M', 10800, 'P', '全部隊產速 +10%', 'b-a3eb08c7'),
    ('Trading Post III', '貿易站 III', 'M', 18000, 'P', '全部隊產速 +10%', 'b-d4ebed70'),
    ('Trading Post IV', '貿易站 IV', 'M', 27200, 'P', '全部隊產速 +20%', 'b-e132189e'),
    ('Trading Post V', '貿易站 V', 'M', 36800, 'P', '全部隊產速 +20%', 'b-35ef0c48'),
    ('Ancestral Shrine I', '先祖神殿 I', 'K', 5600, 'U', '可招募 Ancestral Channelers', 'b-8a72402e'),
    ('Ancestral Shrine II', '先祖神殿 II', 'K', 21200, 'P', 'Ancestral Channelers 產速提高', 'b-e3e61fa0'),
    ('Fishing Village I', '漁村 I', 'K', 0, 'U', '可招募 Spearfishers', 'b-775e5a09'),
    ('Fishing Village II', '漁村 II', 'K', 5000, 'P', 'Spearfishers 產速提高', 'b-5d830a93'),
    ('Fishing Village III', '漁村 III', 'K', 11800, 'T', 'Spearfishers 可升階為 Jade Spearwomen', 'b-f83d520c'),
    ('Forest of Tawhoa', '', 'K', 10000, 'U', '可招募 Primal Spirits', 'b-00c06ded'),
    ('Jade Carver', '', 'K', 16600, 'C', '翡翠升階花費 −40%', 'b-68ad748b'),
    ('Jade Quarry I', '', 'K', 2000, 'P', '開始產出翡翠（卡魯升階用）', 'b-197231fb'),
    ('Jade Quarry II', '', 'K', 11200, 'P', '翡翠產量提高', 'b-0da3ab01'),
    ('Jade Quarry III', '', 'K', 22400, 'P', '翡翠產量提高', 'b-48e5dd2a'),
    ('Naval Outpost I', '海軍前哨 I', 'K', 1600, 'U', '可招募 Tasalio Trawlers', 'b-64b49530'),
    ('Naval Outpost II', '海軍前哨 II', 'K', 7200, 'T', 'Tasalio Trawlers 可升階為 Honoured Warmasters', 'b-7cc0f52a'),
    ('Naval Outpost III', '海軍前哨 III', 'K', 11000, 'P', 'Tasalio Trawlers 產速提高', 'b-29fc1eed'),
    ('Pā Bulwark I', '', 'K', 3600, 'U', '可招募 Ancestral Warriors', 'b-898271ae'),
    ('Pā Bulwark II', '', 'K', 6800, 'P', 'Ancestral Warriors 產速提高', 'b-07602fcf'),
    ('Pā Bulwark III', '', 'K', 16000, 'P', 'Ancestral Warriors, Karui Warriors and Ancestral Hornbearers 產速提高', 'b-619bc10a'),
    ('Pā Stronghold I', '', 'K', 2000, 'U', '可招募 Karui Warriors', 'b-375c39e0'),
    ('Pā Stronghold II', '', 'K', 4000, 'U', '可招募 Ancestral Hornbearers', 'b-e1645eb8'),
    ('Pā Stronghold III', '', 'K', 13200, 'T', 'Karui Warriors 可升階為 Jade Warriors', 'b-513a55d7'),
    ('Sanctum of Hinekora', '', 'K', 16800, 'T', 'Ancestral Channelers 可升階為 Ancestral Guides', 'b-5e7a9cae'),
    ('Temple of Ngamahu', '', 'K', 16800, 'T', 'Ancestral Warriors 可升階為 Blackbark Demolishers', 'b-3c96c533'),
    ('Volcano I', '', 'K', 21600, 'T', 'Primal Spirits 可升階為 Ngamahu Ravagers', 'b-bce8ee4f'),
    ('Volcano II', '', 'K', 31600, 'T', 'Ngamahu Ravagers 可升階為 Ngamahu Devastators', 'b-8f4c8675'),
]

# (英文名, 陣營, 戰力, 生命, 傷害, 堡壘金幣或 None, 翡翠或 None, 是否升階取得, 前哨金幣或 None, 類型標籤, 圖示)；只收一般階級
# 老兵戰力 ×1.5、精英 ×2（官方 1.0.0c）。金幣是資料表數值；1.0.0c 把終局招募與升級花費減半，資料表是否已反映未確認。
UNITS = [
    ('Adventurer', 'E', 9, 1208, 56, 67, None, True, None, 'Human Melee', 'u-bcb80b07'),
    ('Cultist Archer', 'E', 7, 64, 19, 133, None, False, 175, 'Human Lightweight Ranged', 'u-8c72a204'),
    ('Cultist Soothsayer', 'E', 10, 128, 32, 126, None, True, None, 'Human Ranged', 'u-78d45f9f'),
    ('Cultist Witch', 'E', 6, 96, 24, 126, None, False, 150, 'Human Ranged', 'u-9a26f7b8'),
    ('Druidic Spriggans', 'E', 9, 192, 35, 57, None, True, None, 'Ranged', 'u-bfc2289f'),
    ('Ezomyte Champion', 'E', 8, 1024, 52, 88, None, True, None, 'Human Melee', 'u-91b51613'),
    ('Ezomyte Cleaver', 'E', 6, 736, 52, 113, None, False, 150, 'Human Melee', 'u-93d72927'),
    ('Ezomyte Longbowman', 'E', 9, 144, 12, 99, None, True, None, 'Human Melee', 'u-a3c520a6'),
    ('Ezomyte Sharpshooter', 'E', 4, 160, 10, 82, None, False, 100, 'Human Ranged', 'u-83273a4d'),
    ('Ezomyte Soldier', 'E', 4, 512, 26, 75, None, False, 100, 'Human Melee', 'u-f20dcba4'),
    ('Hedge Knight', 'E', 8, 608, 54, 155, None, False, 200, 'Human Melee', 'u-3fef81ec'),
    ('Iron Pyromancer', 'E', 13, 298, 33, 91, None, True, None, 'Human Ranged', 'u-9cf2b23c'),
    ('Iron Thaumaturgist', 'E', 8, 176, 21, 166, None, False, 200, 'Human Ranged', 'u-2dda5d44'),
    ('Royal Knight', 'E', 12, 912, 73, 90, None, True, None, 'Human Melee', 'u-8364d098'),
    ('Seraph of Blind Devotion', 'E', 40, 9000, 200, 777, None, False, 1000, 'Melee', 'u-705f5ab8'),
    ('Skeleton Spriggan', 'E', 6, 192, 23, 123, None, False, 150, 'Ranged', 'u-19d3ed05'),
    ('Bewitching Serpent', 'M', 11, 1360, 70, 106, None, True, None, 'Melee', 'u-ed3956ca'),
    ('Chained Chimera', 'M', 31, 4912, 78, 619, None, False, 775, 'Gargantuan Melee', 'u-2a29a56d'),
    ('Faridun Butcher', 'M', 13, 400, 100, 137, None, True, None, 'Human Melee', 'u-1f764115'),
    ('Faridun Corpse Strider', 'M', 21, 2448, 62, 333, None, True, None, 'Undead Melee', 'u-0166fc53'),
    ('Faridun Heavy Infantry', 'M', 7, 1163, 33, 44, None, True, None, 'Human Melee', 'u-a59bb6cf'),
    ('Faridun Impaler', 'M', 11, 752, 76, 124, None, True, None, 'Human Melee', 'u-fac39b90'),
    ('Faridun Javelineer', 'M', 5, 464, 24, 107, None, False, 125, 'Human Melee', 'u-6c516008'),
    ('Faridun Plaguebringer', 'M', 11, 144, 18, 71, None, True, None, 'Undead Ranged', 'u-902330db'),
    ('Faridun Spearwoman', 'M', 5, 464, 32, 97, None, False, 125, 'Human Lightweight Melee', 'u-5f14a12a'),
    ('Faridun Swordsman', 'M', 6, 352, 32, 122, None, False, 150, 'Human Melee', 'u-be2c707d'),
    ('Faridun Tormentor', 'M', 7, 80, 10, 139, None, False, 175, 'Undead Ranged', 'u-a992d880'),
    ('Serpent Clan', 'M', 6, 704, 28, 114, None, False, 150, 'Melee', 'u-899ecf91'),
    ('Ancestral Channeler', 'K', 8, 224, 31, 164, None, False, 200, 'Ranged', 'u-c7577687'),
    ('Ancestral Guide', 'K', 14, 480, 45, None, 30, True, None, 'Ranged', 'u-42bebd80'),
    ('Ancestral Hornbearer', 'K', 7, 720, 40, 144, None, False, 175, 'Human Melee', 'u-1ccdadca'),
    ('Ancestral Warrior', 'K', 9, 1760, 45, 181, None, False, 225, 'Human Melee', 'u-69b05bf2'),
    ('Blackbark Demolisher', 'K', 16, 2928, 64, None, 25, True, None, 'Melee', 'u-b00fbd78'),
    ('Honoured Warmaster', 'K', 13, 1568, 89, None, 30, True, None, 'Melee', 'u-01348aeb'),
    ('Jade Spearwoman', 'K', 15, 587, 80, None, 40, True, None, 'Melee', 'u-6c365b82'),
    ('Jade Warrior', 'K', 11, 1995, 44, None, 25, True, None, 'Melee', 'u-a40cadc4'),
    ('Karui Warrior', 'K', 6, 1376, 32, 120, None, False, 150, 'Human Melee', 'u-8b21efd6'),
    ('Ngamahu Devastator', 'K', 26, 1936, 152, None, 50, True, None, 'Melee', 'u-ccf8cc73'),
    ('Ngamahu Ravager', 'K', 16, 1880, 90, None, 30, True, None, 'Melee', 'u-42b1cd44'),
    ('Primal Spirit', 'K', 10, 1560, 70, 198, None, False, 250, 'Melee', 'u-e483717e'),
    ('Spearfisher', 'K', 7, 304, 26, 142, None, False, 175, 'Human Melee', 'u-e20d4966'),
    ('Tasalio Trawler', 'K', 7, 592, 46, 138, None, False, 175, 'Human Melee', 'u-7e569b70'),
    ('Azak Mauler', 'N', 11, 1360, 95, None, None, False, 275, 'Human Gargantuan Melee', 'u-26327faa'),
    ('Azak Shaman', 'N', 7, 184, 21, None, None, False, 175, 'Human Ranged', 'u-137f0c45'),
    ('Azak Spearfighter', 'N', 7, 611, 57, None, None, False, 175, 'Human Melee', 'u-0c390196'),
    ('Azak Throatcutter', 'N', 3, 336, 27, None, None, False, 75, 'Human Melee', 'u-d32b8681'),
    ('Drudge Osseodon', 'N', 12, 2368, 76, None, None, False, 300, 'Gargantuan Melee', 'u-adefd723'),
    ('Elephant Tortoise', 'N', 32, 3392, 120, None, None, False, 800, 'Gargantuan Melee', 'u-d9d7607d'),
    ('Faithful Archer', 'N', 9, 144, 24, None, None, False, None, 'Human Ranged', 'u-9c946f51'),
    ('Feral Kin', 'N', 2, 288, 8, None, None, False, 50, 'Lightweight Melee', 'u-313688a2'),
    ('Gargoyle Demon', 'N', 8, 825, 42, None, None, False, 200, 'Melee', 'u-e5d55060'),
    ('Gemling Shieldbearer', 'N', 11, 2038, 42, None, None, False, 275, 'Human Melee', 'u-cceeed47'),
    ('Gemling Sniper', 'N', 9, 144, 18, None, None, False, 225, 'Human Ranged', 'u-f8864641'),
    ('Lost Men Brute', 'N', 6, 789, 38, None, None, False, 150, 'Human Melee', 'u-c3783afe'),
    ('Lost Men Zealot', 'N', 7, 184, 14, None, None, False, 175, 'Human Ranged', 'u-2ac0307a'),
    ('Quadrilla', 'N', 10, 816, 87, None, None, False, 250, 'Melee', 'u-da8dd1d2'),
    ('Righteous Axewielder', 'N', 9, 672, 61, None, None, False, None, 'Human Melee', 'u-3481282d'),
    ('Shaman Kin', 'N', 5, 128, 13, None, None, False, 125, 'Lightweight Ranged', 'u-7104dc58'),
    ('Skulking Ghoul', 'N', 1, 144, 8, None, None, False, 25, 'Undead Melee', 'u-d57b06e1'),
    ('Spined Necromancer', 'N', 6, 672, 54, 155, None, False, 150, 'Melee', 'u-5ee7fafa'),
    ('Subdued Behemoth', 'N', 18, 1216, 37, None, None, False, 450, 'Gargantuan Melee', 'u-5d063bed'),
    ('Twilight Order Officer', 'N', 8, 736, 52, None, None, False, None, 'Human Melee', 'u-e8cf03e5'),
    ('Twilight Order Priest', 'N', 7, 1168, 17, None, None, False, None, 'Human Ranged', 'u-3a6a65ab'),
    ('Twilight Order Soldier', 'N', 6, 533, 50, None, None, False, None, 'Human Melee', 'u-27cfeb07'),
    ('Wardrum Kin', 'N', 9, 144, 8, None, None, False, 225, 'Lightweight Melee', 'u-96c974d4'),
    ('Blood Army', 'S', 14, 2304, 103, None, None, False, 350, 'Undead Melee', 'u-77cc254c'),
    ('Blood Horde', 'S', 7, 1392, 44, None, None, False, 175, 'Undead Melee', 'u-87e51d2b'),
    ('Bloodbound Archer', 'S', 13, 160, 40, None, None, False, 325, 'Undead Ranged', 'u-bb07208b'),
    ('Bloodbound Axewielder', 'S', 13, 1616, 280, None, None, False, 325, 'Undead Melee', 'u-adc33b50'),
    ('Bloodbound Officer', 'S', 10, 1664, 48, None, None, False, 250, 'Undead Melee', 'u-88a54d81'),
    ('Bloodbound Priest', 'S', 15, 2160, 40, None, None, False, 375, 'Undead Ranged', 'u-1d15b75c'),
    ('Bloodbound Retinue', 'S', 15, 2800, 100, None, None, False, 375, 'Undead Melee', 'u-721e7c7a'),
    ('Bloodbound Soldier', 'S', 6, 918, 32, None, None, False, 150, 'Undead Melee', 'u-fa03ed95'),
    ('Execratus Poleaxe', 'S', 7, 328, 21, None, None, False, 175, 'Undead Melee', 'u-e2245edd'),
    ('Sanguar Chimera', 'S', 36, 3600, 125, None, None, False, 900, 'Undead Melee', 'u-8ef9c4a3'),
    ('Winged Horror', 'S', 4, 64, 16, None, None, False, 100, 'Undead Ranged', 'u-f73cf4a7'),
    ('Wyvern Bat', 'S', 25, 2816, 87, None, None, False, 625, 'Undead Melee', 'u-ce17f88a'),
]

# 前哨會出老兵／精英的部隊（資料表有列出老兵、精英版本的）
HAS_RANKS = ['Ancestral Hornbearer', 'Azak Mauler', 'Azak Shaman', 'Azak Spearfighter', 'Azak Throatcutter', 'Bloodbound Archer', 'Bloodbound Axewielder', 'Bloodbound Priest', 'Bloodbound Soldier', 'Catapult', 'Chained Chimera', 'Cultist Archer', 'Drudge Osseodon', 'Elephant Tortoise', 'Execratus Poleaxe', 'Feral Kin', 'Gargoyle Demon', 'Gemling Shieldbearer', 'Gemling Sniper', 'Lost Men Brute', 'Lost Men Zealot', 'Quadrilla', 'Sanguar Chimera', 'Seraph of Blind Devotion', 'Shaman Kin', 'Skulking Ghoul', 'Spined Necromancer', 'Subdued Behemoth', 'Wardrum Kin', 'Winged Horror', 'Wyvern Bat']

# 陣營：代號 → (中文, 英文, 堡壘風格, 特色)；特色是官方介紹的說法（Ludens 轉述）
FACTIONS = {
    "E": ("艾茲麥", "Ezomyte", "河畔堡壘", "遠程部隊多，弓箭手到施法者都有"),
    "M": ("馬拉克斯", "Maraketh", "沙漠壁壘", "閃電與游擊，讓倒下的敵人為自己作戰"),
    "K": ("卡魯", "Karui", "島嶼要塞", "近戰凶猛，用翡翠升階、召喚先祖"),
}
FKEY = {"Ezomyte": "E", "Maraketh": "M", "Karui": "K"}

# 任務城堡：(城堡, 軍閥, 原屬陣營, 圖印英文名, 圖印圖示, 血瓶中文, 血瓶圖示, 血瓶部位)
QUEST_CASTLES = [
    ("拉斯米爾城堡", "拉斯米爾軍閥．艾爾德拉", "E", "Sevira's First Signet", "signet1", "艾爾德拉的血瓶", "vial-eldra", "護甲"),
    ("拉薩林城堡", "拉薩林軍閥．瑞瑟瓦", "M", "Sevira's Second Signet", "signet2", "瑞瑟瓦的血瓶", "vial-rithva", "項鍊、戒指"),
    ("莫魯克亞城堡", "莫魯克亞軍閥．勞科托", "K", "Sevira's Third Signet", "signet3", "科馬凱的血瓶", "vial-komaki", "武器"),
]

# 重鑄通貨：(英文, 中文, 圖示, 可用部位, 種類, 說明)；種類 n 熔爐標記、g 高階、p 完美、u 升級、b 鮮血標記
# 部位代號：w 武器 q 箭袋 a 護甲 b 腰帶 n 項鍊 r 戒指 j 珠寶
MARKS = [
    ("Crimson Iron", "腥紅鐵錠", "iron1", "wq", "n"), ("Sanguine Iron", "緋紅鐵錠", "iron2", "wq", "g"),
    ("Sovereign Iron", "君王鐵錠", "iron3", "wq", "p"), ("Sanguar Resin", "腥紅樹脂", "resin", "wq", "u"),
    ("Scarlet Hide", "鮮紅皮革", "hide1", "ab", "n"), ("Incurable Hide", "無救皮革", "hide2", "ab", "g"),
    ("Undying Hide", "不死皮革", "hide3", "ab", "p"), ("Sanguar Thread", "腥紅絲綢", "thread", "ab", "u"),
    ("Vermilion Gold", "朱紅金錠", "gold1", "nr", "n"), ("Auric Gold", "燦燿金錠", "gold2", "nr", "g"),
    ("Eternal Gold", "永恆金錠", "gold3", "nr", "p"), ("Sanguar Oil", "腥紅潤油", "oil", "nr", "u"),
    ("Raw Bloodstone", "粗劣血石", "bloodstone", "j", "n"),
    ("Bloodvial of Komaki", "科馬凱的血瓶", "vial-komaki", "w", "b"), ("Bloodvial of Eldra", "艾爾德拉的血瓶", "vial-eldra", "a", "b"),
    ("Bloodvial of Rithva", "瑞瑟瓦的血瓶", "vial-rithva", "nr", "b"), ("Bloodvial of Sevira", "瑟薇拉的血瓶", "vial-sevira", "nb", "b"),
]
SILAS = ("Mark of Silas", "賽拉斯之印", "silas")

CASTLE_API = "https://web.poecdn.com/api/endgame-castles/Conquerors%20of%20Wraeclast"
_CACHE = {}


def castles(timeout=8):
    """官方城堡即時資料（國際服、標準模式聯盟）。產生網站時抓一次；抓不到回 None。不保留玩家帳號名稱。"""
    if "v" not in _CACHE:
        try:
            import json
            import urllib.request
            req = urllib.request.Request(CASTLE_API, headers={"User-Agent": "Mozilla/5.0"})
            raw = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8"))
            _CACHE["v"] = shape(raw)
        except Exception:
            _CACHE["v"] = None
    return _CACHE["v"]


def shape(raw):
    """API 原始資料 → 頁面用的精簡格式。c: [x, y, 陣營, 相對強度, 指揮官數, 相鄰城堡, 有武器, 佔領日]"""
    rows = sorted(raw["data"], key=lambda c: c["index"])
    cs = [[c["block_x"], c["block_y"], FKEY.get(c["faction"], ""), round(c.get("relative_strength") or 0, 2), c.get("commanders") or 0,
           c.get("adjacent_castle_indices") or [], 1 if (c.get("flags") or {}).get("HasWeapon") else 0, (c.get("captured") or "")[:10]]
          for c in rows]
    n = {k: sum(1 for c in cs if c[2] == k) for k in FACTIONS}
    cmd = {k: sum(c[4] for c in cs if c[2] == k) for k in FACTIONS}
    return {"t": (raw.get("meta") or {}).get("last_update", ""), "c": cs, "n": n, "cmd": cmd}


# ── 換界石與碑牌怎麼配（兩頁共用） ──
# 碑牌詞綴原文取自 PoE2DB 碑牌頁（https://poe2db.tw/tw/Tablet）。(名稱, 搜尋字, 預設門檻, 數字最多幾位, 是否要避開, 說明)
TABLET_MODS = [
    ("換界石數量", "{n}%.*到的換界", 30, 2, False, "30–40%"),
    ("頭目掉的換界石", "{n}%.*落的換界", 18, 2, False, "18–30%"),
    ("金幣", "{n}%.*取的金幣", 25, 2, False, "25–35%，前哨買兵要金幣"),
    ("物品稀有度", "{n}%.*到的物品稀", 8, 2, False, "8–12%"),
    ("怪物效用", "{n}%.*物的效用", 10, 2, False, "10–15%"),
    ("稀有怪物數量", "{n}%.*含有的稀", 25, 2, False, "25–35%"),
    ("探險碑牌", "探險碑牌", None, 0, False, "指揮官用它跑圖會帶回維里西姆合金"),
]
_BASE = ["額外混沌傷害", "怪物暴擊率", "最大抗性降低"]
# 情境：n 名稱、d 怎麼配（含來源）、dir ge＝階級 N 以上／le＝N 以下、ws／tab 預設勾選（[名稱, 門檻] 可改預設門檻）、slots 碑牌幾張（None＝隨意）、tips
LOADOUTS = {
    "sh": [
        {"n": "刷補給", "d": "補給圖：階級 15 以上、換界石洗到 6 條詞綴、碑牌插滿 3 張（巴哈姆特、Gamerch 的做法）。",
         "dir": "ge", "tier": 15, "ws": _BASE, "slots": 3, "tab": ["換界石數量"],
         "tips": ["來源沒有指定碑牌種類；預設挑「換界石數量」，讓階級 15 的圖不會斷。",
                  "補給會不會跟著物品稀有度、怪群大小變多：沒查到，未確認。"]},
        {"n": "雙劍任務圖", "d": "只是推進或練兵用階級 1：補給消耗實例 750，階級 15 是 3,529（Gamerch）。",
         "dir": "le", "tier": 1, "ws": [], "slots": 0, "tab": [],
         "tips": ["碑牌對任務圖有沒有作用：沒查到，先不放。", "想在獎勵房召喚軍閥，要改用階級 15 以上（1.0.1）。"]},
        {"n": "指揮官代跑", "d": "給指揮官階級 1 開路；一張圖只會套用一枚碑牌（訪談說法）。",
         "dir": "le", "tier": 1, "ws": [], "slots": 1, "tab": ["換界石數量"],
         "tips": ["帶「換界石數量」免得他把圖跑斷（巴哈姆特）。", "想要維里西姆合金：改勾探險碑牌（1.0.0c）。"]},
        {"n": "補換界石", "d": "換界石快用完：滿詞綴的階級 1 換界石＋三枚加換界石的碑牌（巴哈姆特）。",
         "dir": "le", "tier": 1, "ws": [["換界石掉落機率", 100]], "slots": 3, "tab": ["換界石數量"],
         "tips": ["掉落機率門檻自己調：階級 1 的換界石能洗到多高沒查到。"]},
    ],
    "wr": [
        {"n": "城堡前的戰場", "d": "進城堡前的戰場用階級 1 就好（Gamerch）。",
         "dir": "le", "tier": 1, "ws": [], "slots": None, "tab": [],
         "tips": ["碑牌放便宜的就好，例如探險碑牌（Gamerch）。"]},
        {"n": "打任務城堡", "d": "城堡本體推薦階級 15；沒把握就用白色或魔法換界石（Gamerch）。",
         "dir": "ge", "tier": 15, "ws": _BASE + ["元素穿透"], "slots": None, "tab": [],
         "tips": ["不要為了多插碑牌把換界石洗出危險詞綴（Gamerch）。", "城堡裡死掉或中途退出，有回報圖印會不掉。"]},
        {"n": "召喚軍閥", "d": "雙劍任務圖要階級 15 以上，獎勵房才會出現「召喚軍閥」（1.0.1）。",
         "dir": "ge", "tier": 15, "ws": _BASE, "slots": 0, "tab": [],
         "tips": ["碑牌對任務圖有沒有作用：沒查到，先不放。", "階級 15 的任務圖補給消耗實例 3,529（Gamerch）。"]},
    ],
}


def loadout_data(page):
    """給前端的資料：換界石詞綴沿用 atlas_pages.MODS（階級另外處理，可選以上或以下）。"""
    from atlas_pages import MODS
    return {"ws": [m for m in MODS["ws"] if m[0] != "階級"], "tab": TABLET_MODS, "scenes": LOADOUTS[page]}


def loadout_html(p):
    """p：頁面的 class／id 開頭（sh、wr）。"""
    return (f"<section class='card {p}-lo' id='{p}Lo'><h2>換界石與碑牌怎麼配</h2>"
            f"<p class='muted'>選你現在要做的事，複製後到倉庫按 Ctrl+F 貼上。</p>"
            f"<div class='ex-seg' id='{p}LoScene'></div><div id='{p}LoBody'></div></section>")
