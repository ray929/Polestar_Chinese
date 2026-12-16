# 进展记录

## 2026-11-20 补译 0.4.1.1 遗留的 10 条界面文本

用户报「已完成任务的经验」的鼠标提示仍是英文。查证结果：官方 zhCN 语言包里这批键以
`-- L["..."] = ""` 的形式整段注释掉，运行时 `L` 的 `__index` 返回键本身，所以显示英文。

补译 10 条（写进 `translations/zhCN/ui.json`，键为英文原文）：

- Quests 页：掉落几率、任务发布者与交还、替换游戏的任务行 三条 help
- QoL 页：已完成任务的经验 help
- 目标列表样式、头像名称位置、3D/2D 头像 三条 help
- 先装备备用背包 help
- 文字大小、指南窗口文字大小 两条 help（上游刚改写措辞，旧译文对不上新键）

流程：`gen_zhTW.py` → `build.py --deploy`。`check.py` 输出 `OK: every pack loads,
no placeholder lost`，游戏目录 8 个语言包文件 md5 一致。本地提交 `23bcb15`，未推送。

### `check.py` 的英文残留统计盲区：已修

原来只统计 `Polestar.L` 表里已存在的键（`value == key`），官方注释掉、值为空的键
根本不在表里，因此既不报「英文残留」也不计入键数。这次 10 条缺口全程 `OK` 就是因此。

改动（`D:\Work\wow-addon\Polestar_Chinese\tools\check.py`）：

- 新增 `missing` 一节：按各 `.toc` 实际加载的脚本（跟随 `.xml` 里的 `<Script file>`）
  收集代码中 `L["..."]` 的键，再向已加载的语言包要值，取不到的逐条列出并标注来源文件。
- 只扫 TOC 加载链，未加载的目录（仓库根还留着 0.4.x 重构前的 `UI/`、`QoL/` 等）不参与，
  否则会多出 45 条无关命中。
- 键里的十进制转义（`\194\183` 表示中点）先解码再比对，源码行尾注释先剥掉。
- `missing` 非 0 时退出码为 1，末尾打印 FAIL 提示补进 `translations/<locale>/ui.json`。

反向验证：把 `ui.json` 临时换回补译前的版本重建，`missing` 精确报出 10 条并指名文件；
换回后归零，`check.py` 输出 `OK`。`AGENTS.md` 校验一节已补上这一项要求。

### 发版 v0.4.1.1-zh.2（2026-11-20）

纯译文修补版，上游仍是 0.4.1.1。`package.py` 产出 `Polestar-v0.4.1.1-zh.2.zip`
（1763 文件、54.0 MiB），`verify_package.py` 6088 块全部可解压。changelog 已并列生成
`.release\Polestar-v0.4.1.1-zh.2-changelog.txt`。main 与 annotated tag 均已推送，
远端 main = `23bcb15`。剩下手工步骤：上传 CurseForge 后把包下回来再跑一次
`verify_package.py`。

### 行程面板地名显示英文（2026-11-20 定位，不回修）

「前往 Stormwind」的 Stormwind 不是漏译：`UI/JourneyPanel.lua` 的 `placeName` 先读旅行数据里
硬编码的英文 `name`，从不问客户端；同一功能里 `Maps/TravelPins.lua` 走的是
`Nav.travel.PlaceName`（按 `area` 取客户端译名），行程面板这套是旧的。

当天先改了代码（`b99cca7`），随后按「不改上游代码」的原则 revert（`3a9e7e2`），
`--deploy-full` 已把游戏目录恢复成官方版本。这是上游的 i18n 缺陷，德语等其它语言同样存在，
写在这里备查，可向上游反馈。要彻底解决只能改 `placeName`，本包不做。

## 2026-11-22 跟进 0.4.2.1，补齐官方未译的 1324 条指南文本

官方 0.4.2 的 GitHub Release 只挂了 Recorder 包和 SHA256SUMS，主包 `Polestar-0.4.2.zip`
自始至终是 404；CurseForge 当天也没更新。次日 06:46（北京时间）官方补发热修 0.4.2.1，
主包 92.6 MB 才出现。所以本版直接以 0.4.2.1 为基座，0.4.2 的内容一并包含。

### 基座与结构

- `update.py` 全流程跑通：同步 1877 文件，全量部署 1895 文件，官方包 sha256 校验通过。
- 模块 41 个，与 0.4.1.1 相同：0.4.2 引入的 127 个 `Polestar_Nav_R*` 区域包已被上游在
  0.4.2.1 收回（issue #3396），`.pkgmeta` 不需要动。
- 官方包从 64.4 MB 涨到 92.6 MB，增量主要在行走地图与指南数据。

### 译文缺口（本轮的主要工作）

0.4.2 重写了 50-60 段路线并新增海加尔山指南，但官方 zhCN 语言包没跟上：`mount-hyjal.lua`
225 条里 224 条是空串，全语言缺口 **1324 条**（73 个指南）。旧译文键全部对不上（同指南内
只有 41 条能高相似度匹配），只能逐条新译。

流程：按指南分批译，写进 `.temp/tr/*.json`，用 `.temp/merge_tr.py` 合并进
`translations/zhCN/overrides.json`，再 `build.py` 重建。每批做完看 `MISSING` 是否等量下降。

分批明细（合计 1324）：

| 批次 | 指南 | 条数 |
|---|---|---|
| 1 | 海加尔山 | 224 |
| 2 | 西瘟疫之地 / 冬泉谷 / 东瘟疫之地 / 湿地 | 83 / 70 / 56 / 51 |
| 3 | 菲拉斯 / 联盟费伍德 / 部落荆棘谷 / 联盟荆棘谷 | 38 / 33 / 33 / 30 |
| 4 | 部落费伍德 / 灰谷 / 黑海岸 / 希利苏斯部落 | 30 / 33 / 30 / 29 |
| 5 | 燃烧平原 / 河爪部落 / 暮色森林 | 29 / 27 / 22 |
| 6 | 灰谷 30-40 / 千针石林 / 冬泉谷部落 / 希利苏斯联盟 / 艾萨拉 / 安戈洛部落 | 22+22+20+19+19+19 |
| 7 | 部落费伍德 50-60 / 谢恩达拉 / 凄凉之地 / 灼热峡谷 | 19 / 16 / 16 / 15 |
| 8 | 杜隆塔尔（兽人/巨魔）/ 灰谷部落 / 希尔斯布莱德部落 / 荆棘谷 04b / 银松森林 | 15×2+14+14+13+13 |
| 9 | 菲拉斯部落 / 塔纳利斯 / 丹莫罗矮人 / 贫瘠之地 / 荒芜之地 / 莫高雷 | 13+12+12+11+11+11 |
| 10 | 阿拉希联盟 / 安戈洛联盟 / 荆棘谷部落 30-40 / 希尔斯布莱德联盟 / 凄凉 06b / 辛特兰 / 艾尔文 / 泰达希尔 | 10+10+9+8+8+8+8+8 |
| 11 | 黑海岸 / 阿拉希部落 / 荆棘谷 04 / 洛丹伦等零碎 | 6+7+7+其余 |
| 12 | 尾巴：西部荒野、赤脊山、湿地、洛克莫丹、职业与专业指南等 37 个 | 77 |

界面另补 21 条（暂停说明、等级提示、水下提示、角色记录说明等），`missing` 从 21 归零。

### 踩到的坑

- `.temp/merge_tr.py` 只做覆盖合并，**同一键在多个批次文件里重复时会以最后合并的为准**，
  改译文要改源批次文件而不是 overrides.json，否则下次合并会被旧值盖回去。
- 有一条译文漏了 `{zone:2548}`（河爪那条"不打他就到这里为止"），`check.py` 的
  `placeholders` 精确报出，补回后重跑 `gen_zhTW.py` + `build.py` 才通过。说明占位符校验
  必须放在最后一步跑，不能靠分批时的 `MISSING` 判断。

### Polestar_Arcade 的打包位置（修了老 bug）

`.pkgmeta` 的 `move-folders` 一直没有 `Polestar_Arcade`，于是它被当成仓库 `Polestar/` 的
子目录打进包里，游戏里落成 `AddOns/Polestar/Polestar_Arcade`（嵌套），不会被加载。这次把它
加进 `move-folders`，模块数 33 → 34，部署后位于 `AddOns/Polestar_Arcade`（有独立 toc），
旧的嵌套副本已删除。

### 结果

- `build.py`：简繁均 `nothing missing`，266 篇指南 12484 条。
- `check.py`：`OK: every pack loads, no placeholder lost`，`missing 0`、`placeholders 0`。
- 游戏目录 8 个语言包文件 md5 与仓库一致。
- `package.py` 产出 `.release\Polestar-v0.4.2.1-zh.1.zip`，1895 文件、81.5 MiB（85,501,951 字节）。
- `verify_package.py`：5916 块导航载荷全部可解压，无 UTF-8 替换损坏。
- 本地提交 `b78f847`，已推 `main`；tag `v0.4.2.1-zh.1` 已推，远端自检 `refs/heads/main`
  与 `refs/tags/v0.4.2.1-zh.1^{}` 都在，均指向 `b78f847`。

### 发版授权变更（2026-11-22）

用户确认：既然推 tag 不再触发 CurseForge 自动构建（`docs/RELEASE.md` 记录 2026-11-16 已关闭），
**以后每个版本收尾就直接推 `main` 与 tag，不必再等发话**。已写进 `AGENTS.md` 第 8 步。
注意两点不变：顺序仍是先 `main` 后 tag；zip 仍要用户手动上传 CurseForge。

### 发布说明语言（2026-11-22 修正）

v0.4.2.1-zh.1 的 changelog 和 tag 说明第一次写成了中文，而 v0.3.7.2 起的每一版都是英文。
已全部改回英文：`docs/changelog/v0.4.2.1-zh.1.md` 重写，`.release` 下的
`-changelog.txt` 同步替换，tag 删掉重打成英文说明（`main` 未动，仍指向 `b78f847`，
新 tag 对象 `24e5618`，peeled 仍指 `b78f847`）。`AGENTS.md` 第 6、8 步已写明
changelog 与 tag 说明都用英文，中文只用于本工作区内部文档。

### 官方 0.4.2.1 简繁覆盖率实测（2026-11-22）

以本版实际出货的键为基准统计（`guides/locales/<locale>` 12484 条 + `_pack` 18 条、界面 4528 键、
名称 39189/39697 个 id）。「已填」= 值非空且不等于英文键，纯占位符也算（游戏内会渲染成中文名）。

| 范围 | 官方 zhCN | 官方 zhTW |
|---|---|---|
| 指南已填 | 11058 / 12502（88.45%） | 10686 / 12502（85.47%） |
| 指南空串 | 1441 | 1809 |
| 界面中文 | 4377 / 4528（96.67%） | 4337 / 4528（95.78%） |
| 名称有中文 | 38998 / 39189（99.51%） | 38998 / 39697（98.24%） |

最弱的一块是 50-60 段：1306 条里简繁各只译了约 51%，其中海加尔山 225 条只译了 1 条
（`forever/50-60/mount-hyjal.lua` 0.44%）。其次 `alliance/50-60` 55%、`horde/50-60` 68%、
`horde/40-50` 79%。另有 `miscellaneous/the-drowned-city-alliance.lua` 仅 1/27。

官方自身缺口合计：指南 1444 条（简）/ 1816 条（繁）、界面 151 键、名称 191 个 id 未有中文值。
名称那 191 个 id 是本版从新版 `forge data names` 带来、官方 `Names.lua` 里还没有的，不算官方漏译。

### v0.4.2.2-zh.1（2026-11-22 晚）

上游 20:49 发布 v0.4.2.2，包齐全（不像 0.4.2 缺主包）。17 个提交全是修 bug
（箭头寻路两处、死亡后追灵魂医者、几个任务细节），数据与行走地图同 0.4.2.1，模块 41 个无增减。

官方 zhCN 这一版只改 6 篇指南，新增行里 16 条是空串，需要新译 15 条（`_pack` 那条
`The Drowned City` 已有译文，属重复计数）。指南条目 12484 → **12491**（上游新增 15、删除 8）。

顺带把上一版那条界面提示「先替 %s 接了 %s」改了：第一个 `%s` 是刚接的任务、第二个是后面的
指南，旧译读起来主客颠倒。新译「先接下 %s，等后面走到 %s 时再交」。

校验：`check.py` 输出 `OK: every pack loads, no placeholder lost`，`missing 0`、`placeholders 0`。
仍显示英文的只剩 `OOX-09/HL`、`OOX-17/TN` 两个任务编号和 `%d KB` 一类格式串。
`verify_package.py`：5916 块导航载荷全部可解压。

包：`.release\Polestar-v0.4.2.2-zh.1.zip`，1895 文件、81.5 MiB（85,507,016 字节），
35 个顶层文件夹（主插件 + 34 模块）。官方 zip 的 SHA-256 因代理拿不到 `SHA256SUMS`，
改用 GitHub API 的 asset digest 核对，一致（`f5e9166…`）。

提交 `5588f5e`（界面修正）+ `be26311`（跟版），已推 `main`；tag `v0.4.2.2-zh.1` 已推，
`refs/tags/…^{}` 指向 `be26311`。

### 2026-11-23 Vimes 译名统一

玩家反馈指南里同一人前面叫「盖兰·维米斯队长」、后面又写成英文 `Vimes`。
核对上游 `Guides.lua`：两处指的都是 NPC 4944（Captain Garran Vimes），
note 的原文 `Vimes's next errand...` 是简写。译名源在 `Names.lua` 已译「盖兰·维米斯队长」，
指南 note 却在 `translations/zhCN/overrides.json` 留了英文。

把该文件三处 note 的 `Vimes` 改成「维米斯」（541、548、555 行），
跑 `gen_zhTW.py` + `build.py --deploy`，繁体基座同步成「維米斯」。
`check.py`：`OK: every pack loads, no placeholder lost`，missing 0、placeholders 0；
仓库与游戏目录 8 个语言包 md5 全部一致。

提交 `417be5f`，未推。

### 2026-11-23 Dizzywig 译名统一

同 Vimes 那条。指南 note 原文 `Dizzywig's next errand...` 留了英文，
与上一行的任务名「码头管理员迪兹维格」对不上；两者都是 NPC 3453（Wharfmaster Dizzywig）。
把 `translations/zhCN/overrides.json` 529 行改成「迪兹维格」，
重建后繁体同步为「迪茲維格」。`check.py` OK，8 个语言包 md5 与游戏目录一致。

提交 `eb03bd1`，未推。

### 2026-11-24 暗炉隧道工/暗炉巫师译名修正

玩家反馈荒芜之地指南 note 里的「隧道挖掘者和暗织者」游戏里不存在，
实际看到的是暗炉隧道工、暗炉巫师、暗炉战士、暗炉吟唱者。
核对 Names.lua：2739=暗炉隧道工、2740=暗炉巫师、2742=暗炉吟唱者、2743=暗炉战士；
上游英文原文的 Tunnelers and Darkweavers 就是 2739/2740，官方 zhCN 注释也译作「暗炉隧道工和暗炉巫师」。
把 `translations/zhCN/overrides.json` 645 行两处自造译名改成官方名，重建后繁体同步为「暗爐隧道工和暗爐巫師」。

顺带确认占位符方案在这条上不可行：该 guide 的 names 表没有登记 npc:2739/2740，
译文里写占位符会因取不到 en 而原样吐出 `{npc:2739}`，所以只能写中文名。

`check.py` OK，missing 0、placeholders 0；8 个语言包 md5 与游戏目录一致。
提交 `dbcc59e`，未推。

### 2026-11-24 Bogbean 译名修正

玩家截图指出指南 note 里 `Bogbean叶子` 留了英文。同一植物在同任务部落版 note 已译「沼泽豆叶」，把 `translations/zhCN/overrides.json` 的 `forever/alliance/40-50/01-stranglethorn-vale` 段补一条覆盖，统一为「沼泽豆叶」。繁体基座官方已译「藥草葉子」，按红线不覆盖，zhTW 未变。

`check.py` OK，missing 0、placeholders 0；8 个语言包 md5 与游戏目录一致。--deploy 已部署到 `E:/Games/Wow/_forever_/Interface/AddOns`。
提交 `0d025e6`，未推。

### 2026-11-24 睡菜叶译名更正

上一轮把 `Bogbean leaves` 译成「沼泽豆叶」，玩家指出游戏任务说明里叫「睡菜叶」（截图：摩根·斯特恩的厨师食谱，采集一点睡菜叶）。
以游戏内置用词为准，把 `translations/zhCN/overrides.json` 联盟段刚加的那条和部落段新增的一条都改成「睡菜叶」。
繁体官方已有「泥豆葉 / 藥草葉子」，按红线不动。

`check.py` OK，missing 0、placeholders 0；8 个语言包 md5 与游戏目录一致，`--deploy` 已部署。
提交 `188f3ef`，未推。上一轮的 `0d025e6` 被本次更正覆盖，两个提交都未推。

## 2026-11-30 新增 tools\scan_residue.py：把「译文层够不到的英文」数出来

结论（口径见 `docs/residual-english.md`，静态统计，不含运行时）：

| 来源 | 出现次数 | 独立文本 | 有键/可达 | 会读成英文 | 涉及 |
|---|---|---|---|---|---|
| `objs` 目标行（编译进指南数据） | 370 | 222 | 0 | 360 | 60 个指南 |
| 目标 `text`（goto/explore 标签） | 893 | 560 | 633 | 0 | 104 个指南 |
| 步骤 `note` | 3332 | 2489 | 2903 | 0 | 69 个指南 |
| 步骤 `title` | 4860 | 2659 | 1556 | 0 | 265 个指南 |
| 任务名（按 id 查 zhCN 名字包） | 9481 | 2010 | 7968 | 1504 | 69 个指南 |

- 前三类里没键的那些只剩纯 token（`{area:…}`、`{npc:…}`），落屏时由客户端填中文，不是残留。
- `objs` 就是 11-30 报的那条：222 条独立目标文本，语言包里一条键都没有，`check.py` 扫不到。
  是否真显示取决于任务是否在日志里（在日志里走客户端中文目标行），所以 222 是「潜在上限」。
- 任务名一类另有独立问题：**445 个任务 id 不在 zhCN 名字包里**（20 个经典 id、425 个 Forever 独有），
  而 `Engine.questTitle` 的取值顺序是 `Names → goal.title（编译英文） → Compat().GetQuestTitle（客户端中文名）`，
  编译英文把客户端中文挡住了。已登记为候选补丁 P03（`docs/UPSTREAM-PATCHES.md`）。
- 代码里的界面串都过 `L[...]`，没有裸英文直出（grep 核实）；剩下的只有「取词顺序」类缺陷（P01 `placeName`）。

用 `python tools\scan_residue.py --list objs` 可列出全部 222 条，`--report docs\residual-english.md` 刷新报告。

## 2026-11-30 规则变更：允许非破坏性的上游代码补丁（必须登记）

用户改铁律：原来的「上游代码一个字都不改」作废，改为**允许在不进行破坏性修改的前提下改上游代码，
不局限于语言包**，但改动必须记在专门文件里，并在每次版本更新时比对。

落地：

- 新增 `docs/UPSTREAM-PATCHES.md`：补丁登记表 + 「非破坏性」判据 + 生命周期（重放 → `already in
  upstream` / `FAILED`）+ 候选清单（行程面板 `placeName`、目标行英文两例）。
- 新增 `tools\patches.py`：在仓库里用 `git apply --check` / `--reverse --check` 判定每条 `.patch`
  是 `applied`、`already in upstream` 还是 `FAILED`；`FAILED` 以退出码 1 停下，不拿旧补丁去构建。
  补丁文件放 `docs/upstream-patches/<编号>-<短名>.patch`，由 `git -C Polestar_Chinese diff` 生成。
- `tools\update.py` 在 `sync_base.py` 之后插入 `patches.py`，所以「每次版本更新比对」是强制的，
  不是靠人记得。
- `AGENTS.md`：该节整段重写为「上游代码的本地补丁（允许，必须登记）」；第 3 步补丁结论的处置、
  红线新增第 9 条、校验新增一条、目录与命令表补上 `docs/upstream-patches/` 与 `tools\patches.py`。

目前没有生效中的补丁，两个候选写在登记表里待定；下次跟进上游时这条链路会自动跑起来。

## 2026-11-30 目标行残留英文「Search for the Temple of Atal'Hakkar」

玩家截图：一行「5 📍 Search for the Temple of Atal'Hak… 2:37」（序号 + 定位图标 + 目标文本 + 预计时间）。
定位结论：**不是漏译，语言包管不到这条。**

字符串在本包（以及 0.4.3.1 实装目录里同版本的文件）只有三处，全是上游数据：

- `Polestar_Guides_Alliance/Guides.lua:9414`，该指南「The sunken temple」步骤的
  `{ t = "complete", quest = 1448, ..., objs = { { text = "Search for the Temple of Atal'Hakkar", count = 1 } } }`
  —— 任务 1448「In Search of The Temple」的目标文本，编译进指南数据的结构化字段；
  `sync_base.py` 每次跟版从官方 zip 整份覆盖，本包不重新生成它。
- `Polestar_Codex/Quests1.lua`、`Polestar_Codex/Dungeons1.lua` 的英文任务库各一份（同一条目标文本）。

`translations/*/guides.json` 与 `Polestar_zhCN/Texts.lua` 里都没有这个键（已 grep 核实），
所以 `build.py` 的 `MISSING`、`check.py` 的 `missing` 永远报不出它——后者只扫代码里的
`L["..."]` 与 `Core.tr("...")` 字面量，`objs` 这类编译数据不在统计口径内。

上游显示路径上，`Own.objectiveLines`（`Core/Engine.lua:3932`）在本地化客户端本应把编译英文
映射成 `Own.objectiveName` 给出的名字、映射不到就退回「Complete <quest>」（顶部会写上游说明）；
这条能原样吐出英文，说明走的是直接用编译文本的那条标签/hereText 路径。属上游 i18n 缺陷
（其它语言同样）。按 11-30 起生效的补丁规矩，它已登记为候选补丁（`docs/UPSTREAM-PATCHES.md`），
待确认具体面板后按「读客户端目标行、不直出编译英文」改写并落成 `.patch`。

## 2026-12-02 第二例英文「Fineous Darkvire carries Ironfel…」：是 Codex 的 how 字段

玩家截图：一段英文提示 + 一条中文尾巴（「弗兰克罗恩·铸铁的雕像，铁胆之锤:在黑石深渊内。」）。
两半来源不同，已分别钉死。

英文半边 = `rec.how`。`Lookup/Codex.lua:423` 把数据里的 `h<text>` 解析成
`rec.how`（注释「How it is done beyond its objectives, in our words」），即上游作者
写在任务数据里的做法说明。原文只此一份：`Polestar_Codex/Quests1.lua` 里 quest 3802
记录末尾（`i10999,1,Ironfel;x9450;hFineous Darkvire carries Ironfel inside …`）。
消费点全在 Dungeons/查找面板：

- `Dungeons/Handin.lua:768`（限 `rec.timed` 的任务）与 `:915`（`note = how`，进 `plan.errands`）
- `Dungeons/Pickup.lua:2237` 与 `:2728`
- `Lookup/Guide.lua:873`

这些都是原样取 `rec.how`，没有经过 `L`，语言包也不含这些键——所以中文客户端读到英文散文。

中文半边 = `L["%s: inside %s."]`（`Polestar_zhCN/Interface.lua:2077`，译作「%s：在%s内。」），
由 `Handin.lua:919` 的 `format(L[...], concat(inside, ", "), d.name)` 拼出，
`Pickup`、`Attune`、`Lookup/Guide` 有同类行。也就是说：**同一块面板里，结构行是可译的，
作者原话那一行不可译**。

全量：`tools\scan_residue.py` 新增 `codex-how` 一类，扫 `Polestar_Codex/Quests*.lua` 的
`;h` 字段（按 `;` 分字段、取 `h` 开头那条、再按 `%XX` 解码，与 `Lookup/Codex.lua` 的
`unesc` 一致）。结果是 **77 条、77 个任务、2535 词、14542 字符、74 条互不重复**。

已修（2026-12-02 当天）：补丁 `02-codex-how`（`Dungeons/Handin.lua:768`、`:916`、
`Dungeons/Pickup.lua:2237`、`:2729`、`Lookup/Guide.lua:873` 改读 `L[how] or how`），
77 条译文按英文原句作键写进 `translations/zhCN/ui.json`（74 键，三条重复共用），
`gen_zhTW.py` 转出 zhTW 一份。重跑扫描器：`codex-how 77 occurrence(s) / 74 distinct /
reachable 77 / uncovered-English 0`。`check.py` 输出 `OK`，`missing 0`、占位符 0。
对照稿见 `docs/codex-how-zh.md`。专有名词取客户端译名，查不到可靠译名的保留英文
（`Iron Pommel`、`Legacy of the Aspects`、`Dustfire Valley`、`Fallrook Varietal`、
`Rog'mar` 等）。

已全量部署到 `E:\Games\Wow\_forever_\Interface\AddOns`（1975 个文件，无移除；
两语言 8 个语言包文件与仓库 md5 一致；游戏目录 `Polestar.toc` 为 0.4.4.2）。

## 2026-11-26 跟进上游 0.4.3

上游 0.4.3（11-25 发）是一次目录重构：官方插件从 45 个文件夹合并成 22 个。
`Polestar_Looks`、`Polestar_SkinAPI`、十个 `Polestar_Skin_*`、`Polestar_Experimental`、
各职业/种族指南模块以及 `Polestar_TabStyles`、`Polestar_Layout_Atlas` 全部并入主插件或
`Polestar_Skins` 与 `Polestar_Guides_Alliance/Horde`。`sync_base.py` 按官方 zip 的模块表
移除了 21 个旧模块目录，同步了 1905 个文件。

工具侧三处跟改：

- `.pkgmeta` 的 `move-folders` 改成官方新表（14 个模块），`package.py` 与 `build.py --deploy-full`
  直接读它。不改则 `package.py` 报 `missing folder: Polestar_Experimental`，整条构建中断。
- `check.py` 的 Lua stub 补上 `Polestar.Names.Language()`。0.4.3 的语言包开头新增
  `if not (ns.Names.Language() == "zhCN") then return end` 守卫，stub 里没有这个函数时
  两个包都在第一行 return，界面项统计成 0、`missing` 虚报 4714 条。
- 部署用 `--deploy-full`，`prune_extras` 把游戏目录里已经不再发布的 21 个旧模块文件夹删掉。

译文缺口：`Cloak of the Divine Storm`（圣骑士职业任务）有四条官方 zhCN 把
`{object:409289}` / `{object:409315}` 写成了「奇异宝珠 / 碎裂的宝珠」，占位符丢失。
按红线 1 在 `translations/zhCN/overrides.json` 的 `forever/class/paladin/cloak-of-the-divine-storm`
段写回 token，繁体的相应四条随基座一并复原。

结果：265 个指南、12603 条（比 0.4.2.2 多 112 条；新增「被遗忘者圣骑士战马」，撤掉
The Drowned City 联盟篇）；界面 4847 键；名字 39318 简体 / 39822 繁体；MISSING 0，
占位符 0，`check.py` 输出 OK，8 个语言包 md5 与游戏目录一致。

打包：`Polestar-v0.4.3-zh.1.zip`，1923 文件、83.1 MiB（87131299 字节），
`verify_package.py` 5916 块全部可解压。官方 zip 的 sha256 `d48e83c5…` 这次取到了
Release 的 `SHA256SUMS`，与 GitHub 公布的摘要一致（上一版只能靠大小核对）。
changelog 与 zip 并列在 `.release\`。

提交 `d4ffc8b`，main 与 annotated tag `v0.4.3-zh.1` 均已推送，`ls-remote` 自检到
`refs/heads/main` 与 `refs/tags/v0.4.3-zh.1^{}`。zip 仍需用户手动上传 CurseForge；
手装用户要删掉官方已撤的旧模块文件夹，changelog 里已写明。

### 0.4.3 译文评审（2026-11-26）

评审 `d4ffc8b` 时发现 `cloak-of-the-divine-storm` 把官方简中的 object 中文名改回
token 这处依据不足：上游 `docs/TRANSLATING.md` 对标了 `no name in this language:
may be words` 的 object 明确要求写本地词，`data/i18n/leaks-baseline.json` 也把
409311 / 409315 标为 `no-source`；本包 `check.py` 只做 token 差集，没有这条例外，
拿官方 0.4.3 基座实测会误报 33 条。409289 在简繁 `Names.lua` 都没有名字，运行时
会回退到指南 names 表登记的英文 `Strange Orb`；409311 / 409315 有中文名，改回
token 无害。

另两处文档不准：changelog 说「四条」实际改了五个键；上一节的「繁体相应四条随
基座一并复原」不成立，官方繁体原文本来就是 token。

用户决定不回退，按现状出货，理由是逐个清理 no-source token 不现实。记在这里，
下次跟进上游时不用重复排查。

### 2026-11-26 补译 Atlas 布局自带的 9 条界面文本（v0.4.3-zh.2）

玩家截图报「尚未完成」面板里 `5 quests off-guide`、`TRAINING DUE`、`New spells at your class trainer` 仍是英文。
查证：这些字符串由 `Polestar_Skins/Layouts/Atlas/Atlas.lua` 通过 `Core.tr(...)` 取词，
`Core.tr` 读的是 `Polestar.L`，但官方 zhCN 的 Interface 包根本没有这些键（上游把它们留在各语言包里没译），
而 `check.py` 只扫代码里的 `L["..."]` 字面量，`Core.tr("...")` 这一路从来没进过统计，所以一直显示 OK。

补 9 条进 `translations/zhCN/ui.json`（繁体经 gen_zhTW 随简中转出）：
`1 quest off-guide`、`%d quests off-guide`、`Training due`、`New spells at your class trainer`、
`View`、`Class quest`、`Get ahead, if possible`、`Still open from steps you have passed`、
`Optional objectives during this step`。

`check.py` 同步扩了统计口径：代码里出现过 `Core.tr` 的文件，额外扫描 `Core.tr("...")` 与本地 `tr("...")` 别名，
这类键从此会出现在 `missing` 里。改后 `interface` 由 4847 变 4856 键、`missing` 仍为 0，`check.py` OK。

打包 `Polestar-v0.4.3-zh.2.zip`（1923 文件、87131649 字节，5916 块全部可解压），
changelog `docs/changelog/v0.4.3-zh.2.md`。提交 `7af02f4`，main 与 tag `v0.4.3-zh.2` 已推送。

### 2026-11-26 跟进上游 0.4.3.1（v0.4.3.1-zh.1）

上游 0.4.3.1 是 0.4.3 的当日热修，目录结构没变（仍是 22 个文件夹，本包 15 个），
`update.py` 走完 checkout → 下载校验（sha256 `03931b56…`，与 Release 的 SHA256SUMS 一致）→ sync 1905 文件 → 全量部署。

这版上游改写了 43 条指南原文（修复 Seeping Corruption 药瓶用法、Shendralas 修塔改用塔件物品、
裁缝 150-225 材料与价格、60 级副本套装任务链的 9001/9008、阿拉希/湿地的寻路、东西瘟疫之地的警示、
牧师 2 级技能的提示等），英文键一变，旧译文就失配，`build.py` 报 43 MISSING。
按原文逐条改写中文写进 `translations/zhCN/overrides.json`（保住全部 token），繁体经 gen_zhTW 转出。
另有 `UI/Dungeons.lua` 两条新提示（副本物品指南的单复数文案），补进 `ui.json`。

结果：265 指南、12612 条；界面 4858 键（比 zh.2 多 2）；名字 39318/39822；MISSING 0、占位符 0，
`check.py` 输出 OK（它新加的 `Core.tr` 统计口径与 Dungeons 提示一并归零）。8 个语言包 md5 与游戏目录一致，
`Polestar.toc` 显示 `## Version: 0.4.3.1`、标题为「Polestar 汉化版」。

打包 `Polestar-v0.4.3.1-zh.1.zip`（1923 文件、87140377 字节），`verify_package.py` 5916 块全可解压；
changelog `docs/changelog/v0.4.3.1-zh.1.md`。提交 `649ed26`，main 与 tag `v0.4.3.1-zh.1` 已推送。

## 2026-12-09 修 Theme 读 secret string 的崩溃（补丁 03）

玩家报 `Theme/Theme.lua:1817: attempt to index local 'text' (a secret string value, while execution tainted
by 'Polestar')`，栈从 `QoL/Buttons.lua:1062` 的按钮悬停进来。根因是 12.x 的 secret value：Forever 战斗中，
客户端填过的 tooltip 行（`SetSpellByID` / `SetBagItem` / 文本）是 secret string，`text:find` 等于**索引**它，
当场抛错；`type()` 对 secret 返回真实类型（`"string"`），所以 `type(text) ~= "string"` 一类判断挡不住，
只有 `issecretvalue()` 能判。报错里的「区域：贫瘠之地」说明当时在野外战斗中，与 `Quests/Tooltips.lua`
开头记的「战斗中 tooltip 文本会变 secret」一致。

改 `Theme/Theme.lua` 五处，读回文本前先过守卫：`Theme.ScriptFont`、`Theme.DotText`、`Theme.TipDots`
（1817 那行）、`textAgain`、`Dot.undo`。secret 值一律跳过（`TipDots` 让该行保留原样，游戏自带字体本来有 `·`，
这段本来只给俄服那种缺中点的字体用）。落成 `docs/upstream-patches/03-theme-secret-text.patch`、登记表加 03 一行，
提交 `04af769`；`build.py --deploy-full` 铺 1975 文件，游戏目录 `Polestar/Theme/Theme.lua` 与仓库 md5 一致
（`6E422049EBA06203A7FEA3F958484625`）。

**每次跟版（`update.py` → `patches.py`）都要看 03 的结论**：`applied` 正常；`already in upstream` 说明上游
自己修了，删补丁、登记表标 `FIXED-UPSTREAM`、changelog 的 Fixed 段写一句；`FAILED` 说明上游把这段代码动了，
按新代码重做同一处改动、重生成 patch。

## 2026-12-15 补齐 0.5.0.1 回落英文的 1,854 条指南正文

0.5.0.1 发布后仍有 1,854 条指南正文既没有我们的译文、也没有官方 zhCN 译文，运行时回落成英文，
散在 51 本指南（最大的 `merchants-favor` 183 条、`alliance/50-60/04-western-plaguelands` 167 条、
`alliance/50-60/03-winterspring` 160 条）。逐条清单落在 `docs/missing-0.5.0.1.tsv` 与同名 `.md`。

做法（脚本在 `.temp\`，不入库）：

1. `i18n_0501_plan.py` 重算缺口，先摘掉「同一英文句在别处已有译文」的 118 条直接复用，
   剩下 1,736 条按指南切成 6 批（每批 288–292 条，单本指南不拆开）。
2. 每批配一份 context：整本指南按源顺序列出，已译行给英文与中文，待译行标 `TODO <n>`，
   让译者能顺着上下的语感与术语译；另有 `glossary.md` 收 1,712 条既有术语。
3. 六个子 agent 并行译，输出按 **TODO 编号**而不是英文键回报（避免重打长句出错），
   合并脚本再按工单把编号映射回英文键。
4. `i18n_0501_apply.py` 逐条校验：编号齐全、`{npc:...}` 等 token 多重集合与原文一致、
   行内换行数量一致、非空、不与原文相同，通过后才写进 `translations/zhCN/overrides.json` 的 `guides` 段
   （+1,852 条新键、4 条改值，202 本指南）。
5. 名称审计：从上游指南注释（`-- {npc:7039} War Reaver`）配 `Polestar_zhCN/Names.lua` 建了 6,064 条
   英文→客户端中文名对照表，把译文里仍留英文而名称表有官方写法的地方回给各批修正
   （War Reaver→战争掠夺者、Zayus→萨尤斯、Krusk→克鲁斯克 等）。名称表没有的按红线 8 保留英文。

结果：`build.py` 两语言均 `nothing missing`，`check.py` 输出 `OK: every pack loads, no placeholder lost`，
`guides/pack` 两语言 **0 条仍英文**、`missing` 0、`placeholders` 0；界面层仍剩 33 条英文，只有
`Polestar`、`Tetris`、`PvP`、`%s %s` 这类品牌名与格式串。`--deploy-full` 铺 1,427 文件到游戏目录。

