# 架构

## 工作区

| 路径 | 作用 | 进 git |
|---|---|---|
| `Polestar_Chinese/` | 仓库根目录就是 Polestar 插件本体（`Polestar.toc` 在根）；`Polestar_*` 是随包发布的同级插件；`translations/` 是翻译源 | 是 |
| `tools/` | Python 构建脚本 | 否 |
| `docs/` | 文档 | 否 |

仓库根目录必须是主插件本体（根目录有 `Polestar.toc`）；zip 根下是 `Polestar/` 加若干同级插件文件夹，与官方包结构一致。`.pkgmeta` 用 `package-as: Polestar` 固定包名，再用 `move-folders` 把 33 个 `Polestar_*` 同级插件移到 zip 根目录；`package.py` 直接读这份清单，不再各写一份。

## 三个数据层

1. **指南文本**：英文原文为键，按 guide id 分组。运行时由 `Polestar.RegisterGuideTexts(locale, "guides", t)` 注册，`t.pack` 是包标题/目录文字。
2. **游戏名称**：按 kind（quest/npc/object/item/map/...）与 id 存放。运行时 `Polestar.Names.AddChunk(locale, kind, lo, hi, text)` 注册，`text` 为每行 `<id>\t<name>`，按需 `string.find` 读取。
3. **界面文本**：`Polestar_<locale>/Interface.lua` 中的 `L["English"] = "译文"`，只在对应客户端语言加载（0.3.6 起由主插件的 `Locales/` 移入语言包）。

指南正文里的 `{npc:2104}` 是运行时名称占位符，不翻译。

## 构建

`tools/build.py`：

- 从上游 `guides/locales/<locale>/` 读取当前指南键集合（避免输出陈旧键）。
- 读取 `translations/<locale>/`，合并顺序：`base/`（仅 zhTW）→ 手写 `*.json` → `overrides.json`。
- `overrides.json` 的 `ui_override` 段是界面强制覆盖：不像 `ui` 只补上游缺的键，它在 `Interface.lua` 末尾追加赋值、直接压过上游原文，值里的 `{version}` 由构建时填入上游版本号。目前只有一条：把上游的 AI 声明替换成「本汉化版基于官方 {version} 版本构建，未获得官方背书。」
- 生成 `Texts.lua`、`Names.lua`、`Interface.lua`（最后一个是上游原文 + 缺失键追加 + 强制覆盖）。
- 生成结果为幂等：基座永远来自上游 checkout，而不是上一次输出。

`tools/gen_zhTW.py`：以官方 zhTW 为优先，空缺点用 OpenCC `s2twp` 从 zhCN 转换，再套 `terms.json`。

## 运行时加载

- `Polestar_zhCN` / `Polestar_zhTW` 是 `LoadOnDemand` 插件，由 Polestar 按 `GetLocale()` 加载。
- 语言包缺失或加载失败时退回英文。
- 名称查询顺序：客户端已知名称 → 玩家在游戏中见到的名称（PolestarDB）→ 名称包。
