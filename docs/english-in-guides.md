# 中文指南里还夹着的英文

口径：`translations/zhCN/guides.json` + `overrides.json` 合并后，值里有中文、并仍含
3 个字母以上的拉丁词（已剔除 `{token}`、`/命令` 与 Polestar/GitHub 这类固定词）。
当前 **186 条字符串、224 个不同的词、328 处**。

前一类「单个英文专名」已按客户端译名自动补掉 82 条、90 处；剩下的都是整句或半句没译，
需要人工重译，不能靠换词解决。按英文词数排序，先处理多的：

| 英文词 | 指南 | 出现的词 | 中文片段（前 90 字） |
|---|---|---|---|
| 9 | `forever/50-60/mount-hyjal` | Fleshflay, Ravener, Forgotten, Soldier, Eternal, Sentry, Death, Wailer | 天灾占据着{area:16848}以东{area:16868}的废墟：到处是 Fleshflay Ravener 和 Forgotten Soldier，其中夹着 Eternal  |
| 6 | `forever/50-60/mount-hyjal` | Fleshflay, Ravener, Death, Wailer, Spectral, Frostwyrm | 被太阳晒白的骨头散落在{area:16868}各处；那里的 Fleshflay Ravener 身上带着被偷走的生命之滴。 注意：Death Wailer（61 级，稀有精英）在{ |
| 6 | `forever/50-60/mount-hyjal` | Blackthorne, Outrunners, Priests, Courier, Ghansurok, Thisalee | Blackthorne 邪教徒在峰顶东北的坡上扎营（60级，其中有精英 Outrunners、Priests 和 Courier：小心拉怪）。带领他们的精英{npc:260674} |
| 5 | `forever/40-50/shendralas` | Repair, and, Recharge, Pylon, Corpsefeeder | 塔正南那条路靠西的一侧是清静的一面，背后没有守卫，从那儿一次引一个{npc:252711}出来，先引最靠近塔南侧的那个。用{item:271882}的「Repair and Rec |
| 5 | `forever/50-60/mount-hyjal` | Predatory, Hyjal, Stags, Spectral, Frostwyrms | Predatory Hyjal Stags 也在{npc:255693}东面的同一片草甸上游荡。 注意：Spectral Frostwyrms（61 级，精英）在西面草甸上空盘旋： |
| 5 | `forever/alliance/dwarf/01-dun-morogh` | Grif, Wildheart, Large, Crag, Boars | Grif Wildheart 的每个任务都配一根{item:15908}，对应他点名的野兽，驯服棒之后要还给他，在{area:131}的铁匠铺。Large Crag Boars、雪 |
| 4 | `forever/50-60/mount-hyjal` | Defiling, Hounds, Legion, Hulks | 往东北回到{npc:263394}所在的{area:16866}角落、{npc:267097}那里：他周围的 Defiling Hounds 会掉你还缺的尖刺。 注意：Legion |
| 4 | `forever/50-60/mount-hyjal` | Defiling, Hounds, Legion, Hulks | 往东北到{area:16866}北面废墟的{npc:267097}：接下{quest:97009}，这样你在这里办别的事时，Defiling Hounds 会顺便掉尖刺。 注意：L |
| 4 | `forever/50-60/mount-hyjal` | Awakened, Fel, Ash, Slimes | 灰烬侍僧占据着裂痕北面的营地。不是每个侍僧都带笔记：杀够十二个之后继续杀，直到十二张笔记齐全。 注意：Awakened Fel Ash Slimes（58 级，精英）在裂痕一带游荡 |
| 4 | `forever/50-60/mount-hyjal` | Hyjal, Death, Wailers, Grimroot | Hyjal 猫头鹰栖息在{npc:264089}与树皮洞穴之间的山坡上：它们的羽毛是给{area:16848}的。 注意：Death Wailers（61 级，稀有精英）在西面山坡 |
| 4 | `forever/50-60/mount-hyjal` | Awakened, Fel, Ash, Slime | 毒性软泥怪爬满裂痕的南半部，但不是每只都掉软泥：从这里开始，路过的都杀掉。 注意：Awakened Fel Ash Slime（精英，58 级）混在软泥怪里：别碰它们。 |
| 4 | `forever/50-60/mount-hyjal` | Awakened, Fel, Ash, Slimes | 三个术士和{npc:260440}在裂痕北面灰烬营地内外。 注意：Awakened Fel Ash Slimes（58 级，精英）在裂痕一带游荡：避开它们。 |
| 4 | `forever/50-60/mount-hyjal` | Defiling, Hounds, Legion, Hulks | 向西一路办回{area:16866}：邪能守卫哨兵和 Defiling Hounds 遍地都是，精华在猎犬身上，部落基地的瓦砾（铁丝、废铁和粪便）到处都是。顺路点燃两处篝火，侦察中 |
| 4 | `forever/class/rogue/poisons-horde` | Fizzule, Silixiz's, Tower, Key | 顶层的{npc:7288}是23级精英：23级或带个朋友更轻松。不用哨子的话，Fizzule 见谁靠近都敌对。先从塔边走来走去的{npc:7287}（22级）身上偷 Silixiz |
| 3 | `forever/50-60/mount-hyjal` | Scarlet, Dart, Tuber | 向北进入灌木原：{npc:248395}会掉叶子，Scarlet Dart Tuber 长在空地上，多数在原的西半边。避开原里的精英{quest:91923}和{npc:24870 |
| 3 | `forever/alliance/50-60/03-winterspring` | Rogue, Ice, Thistles | 月触羽毛散落在通往{npc:9298}的西边整条路旁，那里有破碎的枭兽（53 级）游荡：一边骑一边捡。 同一条路还经过 Rogue Ice Thistles 的地盘（约三分之一掉一 |
| 3 | `forever/class/hunter/taming-the-beast-alliance` | Large, Crag, Boars | Large Crag Boars（6-7级）在{area:131}西面、南面和西北的田里拱食，3分钟刷一次。驯服棒的光束只对活着的野兽有效，读条时你得站着挨打。移动、反击、离得太远 |
| 3 | `forever/class/hunter/taming-the-beast-horde` | Dire, Mottled, Boars | Dire Mottled Boars（6-7级）在{area:362}北面和西面一带游荡。驯服棒的光束只对活着的野兽有效，并且要在射程内，读条时你得站着挨野兽的打。移动、反击、别人 |
| 3 | `forever/class/paladin/tyrs-watch` | Leonid, Righteous, Cause | {area:16602}位于{area:156}西北的峭壁上（向西的路从29,46附近开始）。{npc:246349}在大门等你。城堡的训练师{npc:246389}和兽栏管理员{ |
| 3 | `forever/class/shaman/call-of-air-alliance` | The, Tempest's, Weapons | {quest:94789}和The Tempest's Weapons（联盟） |
| 3 | `forever/horde/02-the-barrens` | Sunscale, Scytheclaws, Sunscale | Sunscale Scytheclaws 守着那三个巢。大多数 Sunscale 迅猛龙会掉{item:5165}，每个巢要一个。 |
| 3 | `forever/horde/06-hillsbrad-foothills` | Darthalia, Samsa, Lydon | Darthalia 的下一个{quest:528}、Samsa 的「死亡的纪念品」和 Lydon 的「痛苦药剂」留到约 30 级下次来。 |
| 3 | `forever/horde/30-40/04-dustwallow-marsh` | Burning, Blade, Summoners | {item:14547}能打开六个传送门的环，每个放出一个{npc:11937}（38-39级）。地狱火、末日守卫和 Burning Blade Summoners 在许多传送门附 |
| 3 | `forever/horde/40-50/02-feralas` | Bilgewhizzle, FTZ, Scrimshank | 留着 Bilgewhizzle 给你的 4711-FTZ 型电源：它能开启「塔纳利斯野外采样」，两小时计时，留给约 48 级时的{zone:1446}指南，从 Scrimshank |
| 3 | `forever/horde/50-60/03-winterspring` | Salve, via, Hunting | {npc:9529}：给{item:11511}，用于「Salve via Hunting」 |
| 3 | `forever/horde/tauren/01-mulgore` | Kaga, Camping, Bloodhoof | {npc:265810}在{area:222}正南的路上等着，从{area:220}往北出来的路上，坐在她的营火旁能给{spell:1229451}。学过专业的话，Kaga 还会提 |
| 3 | `forever/legacy/legacy-challenges` | Darkspear, Islands, Reputation | 与四个战场阵营都达到崇拜各算一点。Polestar 的声望指南《战歌峡谷声望》《阿拉希盆地声望》《奥特兰克山谷声望》和 Darkspear Islands Reputation（F |
| 3 | `forever/professions/fishing` | Zephras, Zephras, Zephras | 钓到技能 50，约 50 竿：75 以下每竿都涨技能，所以你阵营任何新手区的岸边都行，箭头会带你去最近的：森金海岸（{zone:1411}）、{area:223}（{zone:14 |
| 3 | `forever/professions/fishing` | Zephras, Zephras, Zephras | 钓到技能 50，约 50 竿：75 以下每竿都涨技能，所以你阵营任何新手区的岸边都行，箭头会带你去最近的：{area:18}（{zone:1429}）、{area:211}（{zo |
| 3 | `forever/reputation/cenarion-circle` | Kaldon, Templar, Kaldon | {npc:15540}站在{area:3425}的月井旁。{quest:8507}（25声望，可重复）让你带着未签的文件去找本阵营的队长：{area:2743}外{npc:1544 |
| 3 | `forever/reputation/centaur-clans` | Well, Cursed, Bones | 从任务数据看：{npc:253136}的{item:254870}能让他摆在自己岗哨正东小山上的两具骷髅站起来，新生亡灵撕裂者会给 Well Cursed Bones。 |
| 3 | `forever/reputation/merchants-favor` | MacKinley, Sea, Wolf | 把工单带到{area:35}旅店顶层的 MacKinley（Sea Wolf） |
| 2 | `forever/50-60/mount-hyjal` | Fleshflay, Raveners | {area:16868}北端：有东西把坟墓刨开了。周围的 Fleshflay Raveners 身上带着被拿走的东西。 |
| 2 | `forever/50-60/mount-hyjal` | Osi, Osi | 回到 Osi 那里，然后去洞穴深处的两位长者。{npc:260661}站在 Osi 旁边，{npc:256660}在他们西北一点，就是录制时遇到他的位置。{npc:260661}要 |
| 2 | `forever/50-60/mount-hyjal` | Legion, Hulks | 往东北到{npc:263394}。先吸干他：对他使用{npc:263406}的眼睛，然后再打。没吸干时，他和{npc:252457}都是 60 级精英。精英{npc:267439} |
| 2 | `forever/50-60/mount-hyjal` | Death, Wailer | 从老兵那里往东北上坡，到{area:16868}以北：{npc:244512}要的海加尔罗盘草就长在那边的草甸上，录制里部落玩家就是从那里采的。然后向西骑回{area:16848} |
| 2 | `forever/50-60/mount-hyjal` | The, Crow | The Crow 就在完好水晶的正南。 |
| 2 | `forever/50-60/mount-hyjal` | The, Crow | 松果在骨堆正南那些健康树下、裂痕的西南边缘，The Crow 以东还有几棵。 |
| 2 | `forever/50-60/mount-hyjal` | Hyjal, Stags | 未被污染的泥土在前哨南面和东面的田里；Hyjal Stags 也在那里吃草，它们的鹿肉是给{npc:256222}炖汤用的。 注意：精英树人{npc:248709}（56 级）在东 |
| 2 | `forever/alliance/30-40/03-ashenvale` | Flying, Osprey | Flying Osprey 号的残骸在城堡南边的浅水中。 |
| 2 | `forever/alliance/50-60/01-burning-steppes` | Danneth, Danneth | 从库米沙的山丘向东骑到{area:1440}洞窟的入口，就在{area:1438}正南：Danneth 藏在里面。 注意：尖牙龙母（60 级）在库米沙山丘与洞窟之间走动：来回路上都 |
| 2 | `forever/alliance/50-60/04-western-plaguelands` | Haunting, Visions | 圣契在{area:190}里、精英血色卫兵当中，{item:12955}在{area:201}的 Haunting Visions 身上：组队任务。 |
| 2 | `forever/alliance/50-60/04-western-plaguelands` | Marduk, Horgus | 向西进入区域中部：Marduk 的剑在{area:2623}，Horgus 的头骨在它以北的{area:2624}，都在幽灵交战的地方；成年的瘟疫犬在中间的平原上游猎。 |
| 2 | `forever/alliance/human/01-elwynn-forest` | Fishing, Net | Fishing Net分布在湖的西岸。 |
| 2 | `forever/alliance/human/01-elwynn-forest` | Rockhide, Boars | {npc:251507}和{area:87}的训练师站在一起。她的每个任务都配一根{item:266158}，对应她点名的野兽，驯服棒之后要还给她。Rockhide Boars 和 |
| 2 | `forever/alliance/skyborne/01-zephras-isle` | Stormchaser, Footsoldier | 奥拉凯斯Stormchaser和Footsoldier在{npc:257944}北边不远处扎营，会掉落传家宝；她西边的尖啸幼兽掉落羽毛和利爪；{item:265105}生长在她西边 |
| 2 | `forever/alliance/skyborne/01-zephras-isle` | Wind, Hollow | 球果北边：Wind Hollow在难民营地周围飘荡，{item:266433}在帐篷之间，{npc:259013}躺在营地北端。 |
| 2 | `forever/alliance/skyborne/01-zephras-isle` | Windstone, Charm | {npc:252378}驻守{area:16638}北边的瞭望塔。奥拉凯斯营地就在塔的西边，其治疗者在65,68和65,65附近；{npc:252666}站在营地北端。那里的奥拉凯 |
| 2 | `forever/class/hunter/rhokdelar` | Simone, Simone | {npc:14527}，带着一头狼的巨魔，走一条很长的路线，从安戈洛西部的湖开始，可能走到火山口南边，{spell:19878}能看见她。和她对话她就变成{npc:14533}，她 |
| 2 | `forever/class/hunter/taming-the-beast-horde` | Adult, Plainstriders | Adult Plainstriders（6-7级）在{area:222}西南和西北的平原上走动。驯服棒的光束只对活着的野兽有效，读条时你得站着挨打；移动、反击或有别人帮忙都会打断， |
| 2 | `forever/class/paladin/cloak-of-the-divine-storm` | Strange, Orb | {area:444}顶端的 Strange Orb：右键点击它给的奥萨拉克斯宝珠 |
| 2 | `forever/class/rogue/plundering-the-plunderers` | Tide, Razor | 从{area:392}沿海南下到第一艘搁浅的海盗船 Tide Razor，从船头爬上去。中层甲板的海盗的保险箱刷得快：开它们，直到你的开锁大约 30（有几个带冰霜新星陷阱或把你变成 |
| 2 | `forever/horde/04-the-barrens` | Sun, Rock | {area:465}在 Sun Rock 西南，它的火元素掉{item:16312}。血怒鹰身女妖和伏击者在北侧筑巢，杀戮者和盗羽者在南边。注意：燃烧毁灭者、焦灼蜥蜴和血怒风暴女巫 |
| 2 | `forever/horde/50-60/02-felwood` | Makrinni, Burrowers | Makrinni Burrowers（50-51 级）和这片沙上的埋藏宝箱也给碎片。 |
| 2 | `forever/horde/50-60/03-winterspring` | Tharlendris, Seeds | {npc:9087}收{item:11103}换一包包 Tharlendris Seeds。{quest:3782}给{item:11020}，用一个种子包和两个{quest:37 |
| 2 | `forever/horde/50-60/05-eastern-plaguelands` | Radley, Durgen | Radley 与 Durgen |
| 2 | `forever/horde/50-60/05-eastern-plaguelands` | Derrington, Dithers | 第一次到{area:152}时还不到 55 级？Derrington 的{quest:838}现在可以接了：Dithers 的{quest:964}从{area:201}向西回程路 |
| 2 | `forever/horde/50-60/06-silithus` | Bronzebeard's, Encampment | 交给铜须营地（Bronzebeard's Encampment）的{npc:15170}，本指南后面 |
| 2 | `forever/horde/50-60/07-felwood` | Vizzie, Mau'ari | 在这里把等级补到约 59.7，再去交最后几趟：乌米、Vizzie、Mau'ari、{area:2244}、{npc:9298}、{npc:11556}、{npc:10306}和{n |
| 2 | `forever/horde/skyborne/01-zephras-isle` | Nightfang, Den | 治疗Nightfang Den里受伤的德鲁伊 |
| 2 | `forever/horde/skyborne/01-zephras-isle` | Thornpaw, Shrieking | {item:265105}生长在{npc:257944} Thornpaw的营地周围，Shrieking在上空飞行。她东边的奥拉凯斯营地里有{item:265141}。 |
| 2 | `forever/horde/skyborne/01-zephras-isle` | Nightfang, Den | {npc:253622}、{npc:258130}和{npc:258134}在{npc:257944}东边的教派营地里。{npc:254151}站在营地边缘。指挥官哈利恩还会掉落{ |
| 2 | `forever/horde/skyborne/01-zephras-isle` | forever, the-barrens | {npc:3033}在{area:1639}训练德鲁伊。他教你{spell:18960}；{npc:11802}的任务等你21级左右用{spell:499}旅行时再去拜访（fore |
| 2 | `forever/horde/skyborne/01-zephras-isle` | forever, the-barrens | {npc:3033}在{area:1639}训练德鲁伊。他教你{spell:18960}；{npc:11802}的任务等你23级左右用{spell:499}旅行时再去拜访（fore |
| 2 | `forever/horde/tauren/01-mulgore` | Prospector's, Picks | {area:404}的矮人带着 Prospector's Picks。 |
| 2 | `forever/horde/undead/01-tirisfal-glades` | Leonid, Leonid | 从{area:159}往西北经过{area:157}到{area:16616}。Leonid 站在{npc:246389}的营地正北。 {npc:246389}和{npc:2591 |
| 2 | `forever/legacy/legacy-challenges` | Barrow, Deeps | 团队副本：Barrow Deeps |
| 2 | `forever/legacy/legacy-challenges` | Hyjal, Summit | 团队副本：Hyjal Summit |
| 2 | `forever/legacy/legacy-challenges` | Field, Honor | Field of Honor PvP赛季有每周的旅程任务；完成第4、7和10周的任务各计1点。这些任务是 Forever 新增的，不在我们的数据中，所以请自行勾选每一项。 |
| 2 | `forever/professions/enchanting` | Motes, Magic | 买19个 Motes of Magic |
| 2 | `forever/professions/lockpicking` | Practice, Lockbox | 开练习锁箱（Practice Lockbox），直到 80·赤脊山{area:68}以北·{spell:1804}：法术书（默认按 P） |
| 2 | `forever/professions/lockpicking` | Practice, Lockbox | 开练习锁箱（Practice Lockbox），直到 100·赤脊山{area:68}以北·{spell:1804}：法术书（默认按 P） |
| 2 | `forever/professions/lockpicking` | Waterlogged, Footlocker | 开浸水的手提箱（Waterlogged Footlocker），直到 150·{zone:1440}{area:414}岸边·{spell:1804}：法术书（默认按 P） |
| 2 | `forever/professions/lockpicking` | Battered, Footlocker | 开破旧的手提箱（Battered Footlocker），直到 225·{zone:1418}{area:338}·{spell:1804}：法术书（默认按 P） |
| 2 | `forever/professions/lockpicking` | Dented, Footlocker | 开凹陷的手提箱（Dented Footlocker），直到 300·{zone:1427}{area:1443}或{zone:1446}{area:1336}·{spell:180 |
| 2 | `forever/professions/mining` | Chunk, Amber | 采琥珀块（Chunk of Amber）和铜矿，直到 65 |
| 2 | `forever/professions/mining-blacksmithing` | Chunk, Amber | 采琥珀块（Chunk of Amber）和铜矿，直到{skill:186}达到 50 |
| 2 | `forever/professions/mining-blacksmithing` | Chunk, Amber | 采琥珀块（Chunk of Amber）和铜矿，直到{skill:186}达到 65 |
| 2 | `forever/professions/mining-engineering` | Chunk, Amber | 采琥珀块（Chunk of Amber）和铜矿，直到{skill:186}达到 50 |
| 2 | `forever/professions/mining-engineering` | Chunk, Amber | 采琥珀块（Chunk of Amber）和铜矿，直到{skill:186}达到 65 |
| 2 | `forever/reputation/darnassus` | Legacy, Diplomat | {npc:14725}为{faction:69}收布料；他站在{faction:69}东北的{area:1659}，裁缝铺旁。首次各捐60个毛料、丝绸、魔纹布和{item:1404 |
| 2 | `forever/reputation/merchants-favor` | Merchant's, Favor | Forever 的贸易营地：最好的配方、迷你骡子和{npc:10636}需要声望等级，而不仅仅是商人的青睐（Merchant's Favor）。 |
| 2 | `forever/reputation/thorium-brotherhood` | Burninate, Burninate | 从中立到友善是3,000点声望。Burninate只在你处于中立时收“恢复炽热助熔剂补给”：2块炎蜥鳞片、1块煤，外加4个铁锭、4个{item:3356}或10个{item:423 |
| 2 | `forever/reputation/undercity` | Dillinger, Kristof | 死亡守卫在{area:159}一带：Dillinger 在镇西，Kristof 在镇东的中途站，{npc:10666}在路上。腐皮豺狼人在{area:159}北面的万人坑挖东西，{ |
| 1 | `forever/40-50/shendralas` | Mordent | 沿路向北到第一座水晶塔，路上顺手从法力裂隙取法力。停在箭头指的位置，就在水晶塔正南的路上，靠着它的西缘：那一侧安静，身后没有守卫。一次把一只{npc:252711}拉到那个位置，先 |
| 1 | `forever/50-60/mount-hyjal` | Ghansurok | 建议组队的环节：山顶东北的黑棘营地里，除了教徒和侍僧，还常有精英斥候、牧师和一名信使（60 级），中间站着{npc:260674}（60 级，精英），山脊上是 Ghansurok（ |
| 1 | `forever/50-60/mount-hyjal` | Wormwing | 从宁静摇篮向东去{area:16867}，Wormwing 鹰身人就在那里筑巢：神殿西坡上一处腐化的增生能给{npc:260825}的任务。 |
| 1 | `forever/50-60/mount-hyjal` | Thisalee | 向东上到{area:16849}，德鲁伊的营地。飞行管理员{npc:41861}在北端；{npc:264795}、{npc:243855}和{npc:254915}在南边的路旁；{ |
| 1 | `forever/50-60/mount-hyjal` | Fenwick | Fenwick 的生存背包 |
| 1 | `forever/50-60/mount-hyjal` | Ghansurok | 从{npc:260626}向北去工坊，先送箱子。留神在工坊附近游荡的精英奇美拉 Ghansurok（61 级）。 |
| 1 | `forever/50-60/mount-hyjal` | Ghansurok | 向北到工坊。转动两个齿轮，接上她那台投刃器两侧的两个电池端子。精英奇美拉 Ghansurok（61 级）在工坊附近游荡：干活时留神他。 |
| 1 | `forever/50-60/mount-hyjal` | Ghansurok | 往西北穿过灌木原，到原上方山坡上{npc:249235}的工坊。精英{quest:91923}（57 级）在原上巡逻，精英古树{npc:248709}（56 级）站在原中央：这两个 |
| 1 | `forever/50-60/mount-hyjal` | Ghansurok | 黑棘教徒在山顶东北的山坡上扎营（60 级，其中夹着精英斥候、牧师和一名信使：小心拉怪）。带领他们的精英{npc:260674}（60 级）就站在他们中间：别惹他。精英奇美拉 Gha |
| 1 | `forever/50-60/mount-hyjal` | Ghansurok | 黑棘教徒在山顶东北的山坡上扎营（60 级，其中夹着精英斥候、牧师和一名信使：小心拉怪）。带领他们的精英{npc:260674}（60 级）就站在他们中间：别惹他。精英奇美拉 Gha |
| 1 | `forever/50-60/mount-hyjal` | Grimroot | 熊果长在洞穴周围的山坡上：{npc:256978}北面的小坡上有几丛，多数在洞穴以东。 注意：精英树人 Grimroot（60 级）在洞穴西面约 16-20,58-66 一带的山坡 |
| 1 | `forever/alliance/05-duskwood` | down | 在{npc:7207}旁边输入 /lay down |
| 1 | `forever/alliance/40-50/01-stranglethorn-vale` | Rippa | 每个血帆成员都掉鼻烟，其中一个带着{npc:2493}的眼睛：从镇子正北海滩血帆营地的袭击者和法师（39-41 级）身上拿，就是你找到信的地方。镇南{area:43}的营地（术士和 |
| 1 | `forever/alliance/50-60/01-burning-steppes` | Danneth | 向北回{area:1438}：先找康纳尔，等他到家再找 Danneth。{npc:3546}也在这里收他的鳞片。 |
| 1 | `forever/alliance/50-60/01-burning-steppes` | Volchan | 打开{zone:1427}拿到的{item:10569}取出里面的{item:10575}，然后告诉{npc:9459}你带了他功绩的证明：不用打龙。 注意：Volchan（60  |
| 1 | `forever/alliance/50-60/01-burning-steppes` | Volchan | 在{area:251}东面坡上的{npc:7047}快死时对它使用{item:12284}，然后拾取它留下的精华。 注意：{npc:8981}（56 级，稀有）在雏龙旁的坡上走动， |
| 1 | `forever/alliance/50-60/02-felwood` | Horror | 沿道路向北前往布满弹坑的山谷，走到每个弹坑处，杀死途中的热能野兽和Horror。 |
| 1 | `forever/alliance/50-60/03-winterspring` | Gruff | 向西穿过环形山南部：恐龙骨头散落在西南的地上，就在剑龙中间：剑龙是精英，绕着它们捡骨头，其余从双帆龙身上取。探险队的{item:11112}在西南的丛林里。 注意：稀有魔暴龙 Gr |
| 1 | `forever/alliance/50-60/03-winterspring` | Hederine | {quest:980}的后续「奇怪的源头」在{area:2256}入口，周围是精英巨人和 Hederine：跳过。 |
| 1 | `forever/alliance/50-60/04-western-plaguelands` | Marduk | 掠夺者霍古斯的头骨在{area:2624}，Marduk的剑在{area:2623}，各在鬼魂交战的地方；成年的瘟疫犬在两地之间的平原上捕猎。 |
| 1 | `forever/alliance/50-60/04-western-plaguelands` | Arbington | Arbington 的下一个任务要去{area:976}，现在路线已经过了：跳过。 |
| 1 | `forever/alliance/50-60/04-western-plaguelands` | Valorfist | 回营地：先找 Valorfist，再找他旁边的{npc:11053}。 |
| 1 | `forever/alliance/50-60/04-western-plaguelands` | Clerist | 注意：血色圣骑士（55-56 级）和牧师守着{area:190}市政厅里的{item:12954}。他们是精英，书旁还站着一个{npc:1839}（63 级，精英）。跟队伍一起进去 |
| 1 | `forever/alliance/nightelf/01-teldrassil` | Shift | 通过传送门下到{area:702}。{npc:10118}站在码头上，{npc:3838}在角鹰兽旁。接到{quest:6342}后，再次与{npc:3838}交谈，选择飞往{ar |
| 1 | `forever/alliance/nightelf/01-teldrassil` | Duskstalker | 夜刃豹、枭首鹰和蛛网潜伏者在{area:186}周围和东边的路旁游荡；潜伏者还掉配方要的蜘蛛腿。月井在{area:260}西缘。注意：{area:186}西北约 47-52,34- |
| 1 | `forever/alliance/nightelf/02-darkshore` | Deth'ryll | 沿山丘向北。{npc:3650}在{quest:954}的废墟里等着；那里满是野生格雷尔和邪恶精灵，东缘是 Deth'ryll 萨特。{quest:1001}站在{npc:3650 |
| 1 | `forever/alliance/nightelf/02-darkshore` | Balthule | {npc:3657}，{npc:3693}旁边：交给{area:444}的 Balthule，等下次去{zone:1439} |
| 1 | `forever/class/druid/bear-form` | Thunderheads | {object:177525}立在{zone:1413}，就在{area:378}西南，位于离开{zone:1412}的路上。20级的Thunderheads在附近游荡：先把路清干 |
| 1 | `forever/class/druid/bear-form` | Thunderheads | {object:177525}立在{zone:1413}里，{area:378}西南，在从{zone:1412}出来的路边。20级的 Thunderheads 在附近游荡。{ite |
| 1 | `forever/class/druid/cure-poison` | Blackwood | {npc:12298}（5级）头顶有绿云，在{zone:1439}从{area:456}到{zone:1440}边界一带游荡，很多在 Blackwood 熊怪营地周围。被{spel |
| 1 | `forever/class/hunter/taming-the-beast-alliance` | Ornery | 先解散爬行者（右键点击宠物头像，{spell:2641}）。暴躁风行者（Ornery 疾风陆行鸟）在{area:16626}吃草，那片田野就在{area:16638}西面和西南面不 |
| 1 | `forever/class/hunter/taming-the-beast-alliance` | galestrider | 对活着的 galestrider 使用{item:15911} |
| 1 | `forever/class/hunter/taming-the-beast-alliance` | alpha | 对活着的 alpha 使用{item:15911} |
| 1 | `forever/class/hunter/taming-the-beast-horde` | Ornery | 先解散爬行者（右键点击宠物头像，{spell:2641}）。暴躁风行者（Ornery 疾风陆行鸟）在{area:16626}吃草，那片田野就在{area:16638}西面和西南面不 |
| 1 | `forever/class/hunter/taming-the-beast-horde` | galestrider | 对活着的 galestrider 使用{item:15914} |
| 1 | `forever/class/hunter/taming-the-beast-horde` | alpha | 对活着的 alpha 使用{item:15914} |

## 全部英文词（按出现次数）

| 词 | 次数 |
|---|---|
| Ghansurok | 7 |
| Zephras | 6 |
| Volchan | 5 |
| Chunk | 5 |
| Amber | 5 |
| Boars | 4 |
| Hyjal | 4 |
| Legion | 4 |
| Hulks | 4 |
| Death | 4 |
| Danneth | 3 |
| Leonid | 3 |
| The | 3 |
| Samsa | 3 |
| Rimtori | 3 |
| Corpsefeeder | 3 |
| Burninate | 3 |
| Fleshflay | 3 |
| Defiling | 3 |
| Hounds | 3 |
| Wailer | 3 |
| Awakened | 3 |
| Fel | 3 |
| Ash | 3 |
| Grimroot | 3 |
| Footlocker | 3 |
| Hederine | 2 |
| Marduk | 2 |
| Large | 2 |
| Crag | 2 |
| Thunderheads | 2 |
| Simone | 2 |
| Ornery | 2 |
| galestrider | 2 |
| alpha | 2 |
| Xylem | 2 |
| Fizzule | 2 |
| Sunscale | 2 |
| Darthalia | 2 |
| Bilgewhizzle | 2 |
| Invokers | 2 |
| Nightfang | 2 |
| Den | 2 |
| forever | 2 |
| the-barrens | 2 |
| Skyborne | 2 |
| Ctrl | 2 |
| Kaldon | 2 |
| Legacy | 2 |
| MacKinley | 2 |
| Osi | 2 |
| Thisalee | 2 |
| Slimes | 2 |
| Crow | 2 |
| Stags | 2 |
| Spectral | 2 |
| Ravener | 2 |
| Practice | 2 |
| Lockbox | 2 |
| Dented | 2 |
| down | 1 |
| Flying | 1 |
| Osprey | 1 |
| Rippa | 1 |
| Horror | 1 |
| Rogue | 1 |
| Ice | 1 |
| Thistles | 1 |
| Gruff | 1 |
| Arbington | 1 |
| Valorfist | 1 |
| Clerist | 1 |
| Haunting | 1 |
| Visions | 1 |
| Horgus | 1 |
| Grif | 1 |
| Wildheart | 1 |
| Fishing | 1 |
| Net | 1 |
| Rockhide | 1 |
| Shift | 1 |
| Duskstalker | 1 |
| Deth'ryll | 1 |
| Balthule | 1 |
| Stormchaser | 1 |
| Footsoldier | 1 |
| Wind | 1 |
| Hollow | 1 |
| Windstone | 1 |
| Charm | 1 |
| Blackwood | 1 |
| Dire | 1 |
| Mottled | 1 |
| Adult | 1 |
| Plainstriders | 1 |
| Athenaeum | 1 |
| Un'thuwa | 1 |
| plucky | 1 |
| Strange | 1 |
| Orb | 1 |
| Ashlam | 1 |
| Billmuth | 1 |
| Righteous | 1 |
| Cause | 1 |
| Tide | 1 |
| Razor | 1 |
| Silixiz's | 1 |
| Tower | 1 |
| Key | 1 |
| Tempest's | 1 |
| Weapons | 1 |
| Tab | 1 |
| Ordil'Aran | 1 |
| pfQuest | 1 |
| Ras | 1 |
| Saldean | 1 |
| En-Ay-Es-Tee-Why | 1 |
| Helbrim | 1 |
| Sapta | 1 |
| Scytheclaws | 1 |
| Kolkar | 1 |
| Zinge | 1 |
| Sun | 1 |
| Rock | 1 |
| Zamah | 1 |
| Masoj | 1 |
| Lydon | 1 |
| Grenka | 1 |
| Atrexis | 1 |
| Rackmore | 1 |
| Taiga | 1 |
| Burning | 1 |
| Blade | 1 |
| Summoners | 1 |
| Zaricotl | 1 |
| FTZ | 1 |
| Scrimshank | 1 |
| Zorbin | 1 |
| Uzer'i | 1 |
| Sandfury | 1 |
| Cuely | 1 |
| Talo | 1 |
| Magatha | 1 |
| Sanath | 1 |
| Makrinni | 1 |
| Burrowers | 1 |
| Ror | 1 |
| Salve | 1 |
| via | 1 |
| Hunting | 1 |
| Tharlendris | 1 |
| Seeds | 1 |
| Radley | 1 |
| Durgen | 1 |
| Putridius | 1 |
| Derrington | 1 |
| Dithers | 1 |
| Bronzebeard's | 1 |
| Encampment | 1 |
| Trey | 1 |
| Vizzie | 1 |
| Mau'ari | 1 |
| Thornpaw | 1 |
| Shrieking | 1 |
| Mu'sha | 1 |
| Herak | 1 |
| Kaga | 1 |
| Camping | 1 |
| Bloodhoof | 1 |
| Prospector's | 1 |
| Picks | 1 |
| Gretchen | 1 |
| Barrow | 1 |
| Deeps | 1 |
| Summit | 1 |
| Field | 1 |
| Honor | 1 |
| Darkspear | 1 |
| Islands | 1 |
| Reputation | 1 |
| Motes | 1 |
| Magic | 1 |
| Pexmit | 1 |
| Templar | 1 |
| Well | 1 |
| Cursed | 1 |
| Bones | 1 |
| Diplomat | 1 |
| Incendius | 1 |
| Merchant's | 1 |
| Favor | 1 |
| Sea | 1 |
| Wolf | 1 |
| Andorhal | 1 |
| Dillinger | 1 |
| Kristof | 1 |
| Mordent | 1 |
| Repair | 1 |
| and | 1 |
| Recharge | 1 |
| Pylon | 1 |
| Raveners | 1 |
| Wormwing | 1 |
| Fenwick | 1 |
| Scarlet | 1 |
| Dart | 1 |
| Tuber | 1 |
| Wailers | 1 |
| Slime | 1 |
| Predatory | 1 |
| Frostwyrms | 1 |
| Forgotten | 1 |
| Soldier | 1 |
| Eternal | 1 |
| Sentry | 1 |
| Frostwyrm | 1 |
| Blackthorne | 1 |
| Outrunners | 1 |
| Priests | 1 |
| Courier | 1 |
| Snufflesnout | 1 |
| Muckshell | 1 |
| Waterlogged | 1 |
| Battered | 1 |
