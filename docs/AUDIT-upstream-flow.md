# 跟版流程审计（2026-12-16）

审计对象：`tools\update.py` 驱动的「跟进上游 Polestar 发布」流程，以及围绕它的 `sync_base.py`、`patches.py`、`build.py`、`package.py`、`verify_package.py`、CI 打包链与相关文档。

方法：只读源码与文档、只看仓库结构与配置，不执行流程、不改动任何构建产物。本文件不记录任何一次具体跟版的进度，只审流程本身。

> **处理状态（2026-12-16 首批已落地）**：A3（互斥锁 `tools\flowlock.py` + `.update.lock`）、A5（tag 与 toc 版本断言）、B1（`sync_base.py` 的 `--source` 改为必填，docstring 与 `RELEASE.md` 同步）、B2（`SHA256SUMS` 取不到/缺条目直接失败；`git fetch --tags` 失败即停）、B3（`patches.py --base`，`update.py` 显式传入本次基座）、B4 的 `prune_extras`（只删 `docs\removed-modules.txt` 记录的旧模块，未知 `Polestar*` 保留并列出）、B5（`patches.py` 启动先核对登记表与 `.patch` 一一对应，不符即退出码 1）、D 段文档漂移（WORKFLOW / RELEASE / `build.py` docstring / `sync_base.py` docstring）已修。E2 的 `MISSING=0` 闸门按评估意见改放发版打包环节，未并入 `update.py`；其余（A1、A2、A4、B6、C1、C2、部署原子性）待做。
>
> **处理状态（2026-12-16 第二批已落地）**：A1（`tools/` 与 `docs/` 移入仓库随 git 跟踪，`.pkgmeta` 的 `ignore` 与 `package.py` 的 `SKIP_DIRS` 排除，不进 zip；运行期 `.upstream/`、`.release/`、`.update.lock` 留在工作区根）、A4（`build.py` 的语言包基线改读 `.upstream\<版本>` 官方 zip，`POLESTAR_BASE`/`POLESTAR_UPSTREAM` 可覆盖，checkout 的 `addon/` 仅作无缓存时兜底）、B4 部署原子性（`deploy_full` 先铺到旁边的暂存目录再逐模块交换，失败回滚；`extras_in` 抽出共用）、B6（`update.py` 收尾调用 `check.py`）、新增模块清单独立基准校验（`update.py` 的 `check_manifest`：官方 zip == 仓库 == `.pkgmeta` move-folders）、C1（`verify_package.py --compare-tag` 的期望布局改由 tag 树自身的顶层 `Polestar_*` 目录推导，不再依赖 `.pkgmeta`）、C2（`release.yml` 新增一步：拉上游对应 tag 与官方 release zip，重建简繁语言包并与 tag 比对，不一致即失败）。A2 仍未做（没有统一的「能不能发」入口）。

## 结论

流程骨架是对的：基座取官方发布 zip 而不是源码树、本地改动落成 `.patch` 加登记表、发布在本地打包后手动上传。缺陷集中在两处：

1. **所有保证都写在文档里，工具不设门。** AGENTS.md 的九步中，补缺口、校验、写 changelog、打包校验全靠人记；`update.py` 跑完不检查任何一项就返回 0。
2. **审计证据不在版本控制里。** `tools\` 与 `docs\` 都不进 git，「这个 tag 用了哪个基座、打了哪些补丁、为什么」只存在于本机磁盘。

## A. 结构性缺陷

### A1. 关键证据全在仓库外

`docs\UPSTREAM-PATCHES.md`（差异清单的唯一权威）、`docs\changelog\`（发布说明）、`tools\*.py`（全部构建逻辑）都不进 git，只有 `.github\ci\pack\` 下 `package.py`、`verify_package.py` 两个副本进 git。

后果：tag 无法自证是怎么构造出来的；换机器或清掉 `.upstream\` 之后无法复现「当时那个 zip 是怎么生成的」；`sync_base.py` 若被改坏也没有历史可 diff。

### A2. 没有能回答「现在能不能发」的入口

要判断一次跟版是否完成，得人工核对五件事：`MISSING=0`、`check.py` 通过、8 个语言包文件 md5 与游戏目录一致、changelog 已写、`verify_package.py` 输出 OK。没有命令或状态文件把它们串起来，中途被打断时下一个人只能靠 `git status` 和肉眼判断停在哪一步。

### A3. 并发没有约定，也没有互斥

流程默认只有一个执行者。两个会话同时跑 `update.py` 会争用同一份 `.upstream\`、同一棵工作树、同一个 AddOns 目录；`sync_base.py` 是整片覆盖，后到者覆盖先到者，不冲突、不报错。AGENTS.md 里没有「同一时间只允许一个跟版会话」的约定，脚本也没有锁。

### A4. 两套基座并存

代码基座取官方 release zip，但 `Names.lua`、`Interface.lua` 与指南键取自上游 git 源码树（[build.py:132](../tools/build.py#L132)、[build.py:263](../tools/build.py#L263)、[build.py:325](../tools/build.py#L325)）。文档只说「基座不是源码树」，代码却一半一半。zip 与 tag 内容一旦有偏差（热修重发、tag 后补包），症状只是「多出一些英文」，不报错。

### A5. 版本身份由三个来源互相解释

tag 来自 git，zip 资产名由 toc 的 `## Version:` 拼出（[update.py:153-156](../tools/update.py#L153-L156)），构建头又单独读一次 toc。流程里没有一处断言「checkout == 最新 tag == zip 版本 == 本次构建版本」。

## B. 实现层会把错误变成绿灯

### B1. 默认值是危险的那一侧

[sync_base.py:27](../tools/sync_base.py#L27) 的默认源是上游源码树 `addon\`，正是 AGENTS.md 明令禁止的路径：那里没有 `Polestar_Codex`、`Polestar_QuestDB`，却有 `Arcade`、`Diagnostics`、`Recorder`、`Skin_Example`。安全路径要显式给 `--source`，危险路径是不带参数。而 [RELEASE.md:28](RELEASE.md#L28) 还在教这个裸命令。

### B2. 校验 fail-open

[update.py:92](../tools/update.py#L92) 在校验和拿不到时打印「size check only」，但 [update.py:122-127](../tools/update.py#L122-L127) 只有 `if want and want != got`，大小校验并不存在，等于未校验直接解压使用。同类问题：[update.py:58](../tools/update.py#L58) 的 `git fetch` 失败被忽略，断网时会拿旧 tag 继续跑。

### B3. 补丁比对用的基座可能与本次同步的基座不是同一个

[patches.py:64-70](../tools/patches.py#L64-L70) 取 `.upstream\` 里版本号最大的目录，而不是 `sync_base.py` 刚用的那个。配合 `--skip-git` / `--zip` 使用旧基座时，`applied` 与 `upstream` 两个结论都不可信，而这两个结论正是决定「删不删补丁」的依据。

### B4. 部署无原子性、无回退

`--deploy-full` 逐个 `copyfile` 再 `rmtree` 模块（[build.py:399-438](../tools/build.py#L399-L438)），中途失败会把 AddOns 留在半新半旧。[build.py:428-438](../tools/build.py#L428-L438) 的 `prune_extras` 还会删掉一切不在仓库里的 `Polestar*` 文件夹，用户自装的 `Recorder`、`Arcade`、`Diagnostics` 都在射程内。

### B5. 补丁登记表与 `.patch` 文件的一一对应没有机器校验

AGENTS.md 把「登记表与 `docs\upstream-patches\` 里文件一一对应」列为校验项，`patches.py` 不检查。补丁被删而登记表没改、或登记表标 ACTIVE 而补丁文件不在，两种情况都不会红。

### B6. `check.py` 不在任何自动化链里

`update.py` 不调用它，CI 也调不了（依赖 lupa）。语言包正确性实际上只在本机由人跑过才算数。

## C. 校验与被校验对象共享同一个假设

这几条比 B 类更值得改，因为**错了也会绿**。

### C1. 模块清单只有一份来源

`package.py` 的 `move_folders` 与 `verify_package.py --compare-tag` 的期望路径来自同一份 `.pkgmeta`。上游新增模块而人忘了补 `move-folders` 时，该模块会被打进 `Polestar/<模块>/`，而校验的期望路径也从同一份错清单算出来，[verify_package.py:211-218](../tools/verify_package.py#L211-L218) 于是通过，发布出去结构是错的。独立基准应当是 `.upstream\<版本>\` 里的模块清单。

### C2. CI 只比对 zip 与 tag 树，不校验语言包是否按该基座重建

tag 一个改了上游代码却忘了跑 `build.py` 的提交，CI 会照发不误。[.github/workflows/release.yml](../Polestar_Chinese/.github/workflows/release.yml) 只做打包、inflate 校验与 `--compare-tag`。

## D. 文档漂移

| 位置 | 现在写的 | 实际 |
|---|---|---|
| [WORKFLOW.md:19](WORKFLOW.md#L19) | 33 个模块、34 个顶层 | `move-folders` 16 项，加主包共 17 |
| [WORKFLOW.md:72](WORKFLOW.md#L72)、[RELEASE.md:55](RELEASE.md#L55) | 七个非中文语言包 | `SKIP_LOCALES` 是 8 个（多 `trTR`） |
| [WORKFLOW.md:61-78](WORKFLOW.md#L61-L78) | 跟版四步 | 缺 `patches.py` 这一步 |
| [sync_base.py:1-12](../tools/sync_base.py#L1-L12) | 基座来自上游 checkout 的 `addon\` | 基座是 `.upstream\<版本>\` 的官方 zip |
| [build.py:23](../tools/build.py#L23) | seven generated files | 每语言 4 个，共 8 个 |
| [RELEASE.md:28](RELEASE.md#L28) | 手动流程里的 `python tools\sync_base.py` | 该裸命令正是 B1 的危险默认值 |

## E. 修复清单

按价值排序，前五条覆盖了绝大多数「静默出错」路径。

| # | 动作 | 涉及文件 | 验收 |
|---|---|---|---|
| 1 | `sync_base.py` 去掉默认源，不给 `--source` 直接报错退出，并在文档里删掉裸命令 | `tools\sync_base.py`、`docs\RELEASE.md` | 不带参数运行，退出码非 0 且不写任何文件 |
| 2 | `update.py` 补三道闸：仓库 dirty 时拒绝运行、`MISSING != 0` 时非零退出、`check.py` 通过才算完成；`--deploy-full` 移到这些闸之后 | `tools\update.py`、`tools\build.py` | 制造一个缺译键，`update.py` 停在构建阶段且未部署 |
| 3 | `SHA256SUMS` 取不到时直接失败，不做「未校验继续」 | `tools\update.py` | 断开网络取校验和，流程退出非 0 |
| 4 | 新增独立基准校验：`.upstream\<版本>\Polestar_*` 模块清单、`.pkgmeta` 的 `move-folders`、仓库目录三者必须相等 | 新增检查函数，挂在 `update.py` 同步之后 | 手动删掉 `.pkgmeta` 一行，检查报错 |
| 5 | `patches.py` 的基座改为由 `update.py` 显式传入本次版本，而不是自己猜最大版本 | `tools\patches.py`、`tools\update.py` | 用旧版本基座运行时，结论与传入版本一致 |
| 6 | 登记表与 `.patch` 文件一一对应加进 `patches.py` | `tools\patches.py` | 删一条补丁但留下登记行，脚本报错 |
| 7 | `check.py` 接进 `update.py` 收尾，或独立成 `update.py --verify` | `tools\update.py`、`tools\check.py` | 收尾输出与手动 `check.py` 一致 |
| 8 | `prune_extras` 只清理本次发行版的模块名，遇到未知 `Polestar*` 时打印并跳过，不删除 | `tools\build.py` | 装一个 `Polestar_Recorder` 再部署，目录仍在且被列出 |
| 9 | 修正 D 段的六处文档漂移 | 见 D 段 | 文件内容与代码常量逐项核对 |

## 待定决策

### A1：`docs\` 与 `tools\` 是否入库

现状是刻意排除的（仓库根等于插件本体，`package.py` 只打插件）。若维持排除，至少要接受「本机损坏即失去全部审计线索」；若要入库，需要处理两件事：`.pkgmeta` 的 `ignore` 已挡 `translations\`、`README.md`、`THIRD_PARTY.md`，需再挡 `docs\`；`package.py` 的 `SKIP_DIRS` 也要同步加。

### A3：并发约定还是锁

两选一：在 AGENTS.md 写死「同一时间只允许一个会话跑跟版，跟版期间禁止另一个会话改译文或部署」，或加一个 `.update.lock` 文件；后者能真正拦住，前者只约束守规矩的人。

## 已确认无问题

- `.github\ci\pack\package.py`、`verify_package.py` 与 `tools\` 下同名文件 md5 完全一致。
- `patches.py --check` 的三条补丁状态判定正确；`UI/…` 走 `base_file()` 的 `root\Polestar\…` 分支，`Polestar_FreeMode\…` 走 `root\…` 分支，两条路径都对。
- `.pkgmeta` 的 16 条 `move-folders` 与仓库 16 个 `Polestar_*` 目录一一对应。
- 上游 zip 的模块清单与仓库一致；源码树独有的 `Arcade`、`Diagnostics` 没有被带进来。
