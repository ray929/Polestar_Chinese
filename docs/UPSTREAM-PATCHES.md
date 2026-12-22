# 上游代码的本地补丁登记表

> 上游代码允许改，但只允许**非破坏性**的最小修改，并且必须登记在这里、以 `.patch` 落盘在
> `docs/upstream-patches/`。每次跟进上游，`tools\update.py` 同步完基座就自动重放这些补丁，
> 并把每条的结论打出来。没登记、没落成补丁文件的改动等于会被下次同步静默抹掉。

## 规矩

1. **只做最小替换。** 一处问题一个补丁；不改函数签名、不改数据结构语义、不重构、不删上游注释，
   `polestar` 里的代码一个字不动（补丁只打在本仓库 `Polestar_Chinese/` 的副本上）。补丁里在改动处
   留一行 `-- Polestar-zhCN patch <编号>: <理由>`，方便下次比对时一眼认出。
2. **能走译文层就不用补丁。** `translations/*`、`overrides.json`、`names.json` 能解决的，一律不用补丁；
   补丁只留给「字符串或取词逻辑硬编码在上游代码里、译文层够不着」的情况。
3. **一个补丁一个文件**：`docs/upstream-patches/<编号>-<短名>.patch`，
   用 `git -C Polestar_Chinese diff -- <文件>` 生成（路径相对仓库根，即 `UI/…`、`Nav/…`）。
   刚跟完版、基座还没提交时不要用 `git diff`（会把整份上游改动写进补丁）：
   改为拿 `.upstream/<版本>/<模块>/<文件>` 作 a、工作树文件作 b 生成统一 diff，文件头只留
   `diff --git a/<路径> b/<路径>`、`--- a/<路径>`、`+++ b/<路径>`，`git apply` 照样认。
4. **上游自己修好了**：重放时 `--reverse --check` 会通过，脚本会打印 `already in upstream`。
   这时删掉补丁文件，本表状态改 `FIXED-UPSTREAM`，changelog 里写一句「上游已修」。
5. **上游把这段代码动了**：两个方向都不通过，脚本打印 `FAILED` 并以退出码 1 停下更新流程。
   按新代码重做同一处改动，重新生成 patch，并在本表更新「上游原文」一栏。
6. **玩家可见的变化要进 changelog 的 Fixed 段**，不要只写「打了补丁」。

## 登记表

| 编号 | 补丁文件 | 改什么 | 为什么要改 | 状态 | 上游 |
|---|---|---|---|---|---|
| 01 | `docs/upstream-patches/01-update-banner-our-page.patch` | `UI/GuideFrameBanner.lua` 的 `kind == "update"` 分支：横幅「更新／How to update」不再调 `UI.UpdateCard.Show(true)`，改为 `UI.ShowCopy` 弹可复制窗口，内容是本汉化版仓库 `https://github.com/ray929/Polestar_Chinese` | 上游那张卡片由 `UI/ClassToast.lua` 承载，必须靠指南窗口定位（`CT.Place`：窗口没显示就直接 `f:Hide()`），点了常常什么都不出现；而且汉化包该把人引到本汉化版发布页，不是上游 GitHub | ACTIVE | `elseif kind == "update" then` / `UI.UpdateCard.Show(true)`（0.5.1 原文，位于 `PressBanner` 第 1040 行；0.5.1 新增了 `headsup` 分支，补丁随之改到新行号并重新生成） |
| 02 | ~~`docs/upstream-patches/02-codex-how.patch`~~ | 曾把九处取 Codex 的 `how` / `howAccept` / `visit.how` 改成读 `L[…]` | `h<text>` 是上游写在任务数据里的「怎么做」原话，语言包没有这些键，中文客户端只能读英文散文 | FIXED-UPSTREAM（0.5.0） | 0.5.0 上游自己在九处都改成了 `… and L[h.rec.how] or nil` 这类读法（`Dungeons/Handin.lua`、`Dungeons/Pickup.lua`、`Lookup/Guide.lua`），译文照旧按英文原句作键即可 |
| 03 | `docs/upstream-patches/03-theme-secret-text.patch` | `Theme/Theme.lua` 五处读回字符串前加 `issecretvalue` 守卫：`Theme.ScriptFont`（1938）、`Theme.DotText`（2051）、`Theme.TipDots`（2070 起的外层循环整行跳过 secret 文本）、`textAgain`（2138）、`Dot.undo`（2530）。secret 值一律跳过（`TipDots` 保留原样，其余原样返回/跳过比较） | 12.x 的 secret value：Forever 战斗中，客户端填过的 tooltip 行与控件文本是 secret string，`text:find` / `text ~= ""` 当场抛 Lua 错。实际报错：`Theme.lua:1817 attempt to index local 'text' (a secret string value, while execution tainted by 'Polestar')`，由 `QoL/Buttons.lua:1062` 的按钮悬停触发。`type()` 对 secret 返回真实类型，挡不住，只有 `issecretvalue()` 能判 | ACTIVE | `if type(text) ~= "string" then return nil end`（`ScriptFont`）、`if type(text) ~= "string" or not text:find(Dot.CHAR, 1, true) or …`（`DotText`）、`if text then`（`TipDots`，0.5.0.3 重写后循环内先 `Dot.hasTurkish(text)` 再 `Theme.ScriptFont(text)`，会读 secret 文本）、`if text and text ~= "" then`（`textAgain`）、`if type(text) == "string" and text:find(Dot.CHAR, 1, true) then …`（`Dot.undo`）（0.5.0.3 原文，上游未修；TipDots 分支 0.5.0.3 重写过，补丁随之改到新代码上） |
| 04 | `docs/upstream-patches/04-freemode-how.patch` | `Polestar_FreeMode/Handins.lua:69` 取 Codex 的 `rec.how` 改读 `(L[rec.how] or rec.how)` | 自由模式的「交任务」指南把 `how` 直接当 note 显示，与补丁 02 同一类问题，上游 0.5.0 只在主插件的九处改了，这一处漏着，中文客户端会看到英文散文 | ACTIVE | `local how = rec and type(rec.how) == "string" and rec.how ~= "" and rec.how or nil`（0.5.0 原文） |

## 比对与重放

```powershell
python tools\patches.py --check   # 只报告：ready / already in upstream / FAILED
python tools\patches.py           # 真的应用；update.py 在 sync_base.py 之后自动调用
```

`FAILED` 时 `update.py` 会在同步之后立刻停下（退出码 1），不会拿旧补丁去构建、打包、部署。
日常改译文（`build.py --deploy`）不重放补丁，补丁只在「跟进上游」时随基座同步一起重放；
在别的机器上第一次构建前，先跑一次 `python tools\patches.py`。

`--check` 里 `--reverse --check` 通过不等于「上游已修」：补丁本身是提交进树的，任何已打补丁的
checkout 都会命中。脚本因此再比一次 `.upstream/<最新版本>/` 的原文：

- `already in upstream` —— 文件与基座完全一致，才是上游自己修好了，删补丁、标 `FIXED-UPSTREAM`；
- `already applied to this tree` —— 文件与基座不同，是这棵树已经带着改动，什么都不用做；
- `already applied, or fixed upstream` —— 没有 `.upstream/` 可比，**不要删**，等 `update.py` 在干净基座上重放后再判断。

## 候选（看过、暂未打补丁）

| 情况 | 位置 | 为什么还没打 |
|---|---|---|
| 行程面板地名显示英文（「前往 Stormwind」） | `UI/JourneyPanel.lua` 的 `placeName` | 2026-11-20 打过又按旧规矩 revert，见 `docs/PROGRESS.md`。改法：`placeName` 改走 `Nav.travel.PlaceName`（按 `area` 取客户端译名），与 `Maps/TravelPins.lua` 一致 |
| 目标行残留英文 `Search for the Temple of Atal'Hakkar` | `Core/Engine.lua` 的 `Own.objectiveLines` / `hereText` 一类标签路径 | 2026-11-30 定位为上游编译数据（`Polestar_Guides_Alliance/Guides.lua` 的 `objs.text`）直出；全量口径见 `docs/residual-english.md`（370 处 / 222 条独立文本 / 60 个指南）。需先确认是哪个面板再定改法 |
| 任务名读英文：445 个任务 id 不在 zhCN 名字包里（20 个经典 id、425 个 Forever 独有） | `Core/Engine.lua` 的 `questTitle` / `titleOfQuest` | **不采用。** 曾打算把 `Compat().GetQuestTitle` 提到 `goal.title` 之前，复查发现 `Names.Quest`（`Core/Names.lua:189`）在 `native`（`loc == client`）时已经先问客户端，编译英文基本不上场，换顺序收益约为零；副作用却有五条（每次取名多一次 `C_QuestLog.GetTitleForQuestID`、绕过语言设置、同名任务两处不一致、客户端脏值盖掉稳定锚点、真缺口更难分辨）。445 个 id 的 1504 处是静态上限，不是可见量 |
