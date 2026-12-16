# 测试

## 构建期检查

1. `python tools\build.py` 输出两行都必须以 `nothing missing` 结尾。
2. 对照计数：
   - `zhCN Texts.lua: 260 guides, 10085 entries`
   - `zhTW Texts.lua: 260 guides, 10085 entries`
   - `zhCN Names.lua: 36958 names`（随官方包升级会变化）
   - `zhTW Names.lua: 37577 names`
3. 仓库内 `Polestar_zhCN/`、`Polestar_zhTW/` 已包含本次生成结果；`translations/` 不参与打包（`.pkgmeta` 已忽略）。

## Lua 结构检查

用 Lua 运行时加载生成文件（无需游戏）：

- `Texts.lua`：stub `Polestar.RegisterGuideTexts`，确认 locale、kind、guides 数量、条目数。
- `Names.lua`：stub `Polestar.Names.AddChunk`，确认 chunk 数与 `<id>\t<name>` 行格式。
- `Locales/<locale>.lua`：`GetLocale()` 返回目标语言，`ns.L` 为普通表，确认无语法错误且键数正确。

## 游戏内检查

1. 执行 `python tools\build.py --deploy`，把生成文件写进 `E:\Games\Wow\_forever_\Interface\AddOns`（无需 mklink）。
2. zhCN 客户端：
   - 指南窗口正文为简体，`/polestar` 命令与设置界面为中文。
   - 任务/NPC/物品名称与客户端一致。
   - 打开一个含 `{npc:...}` 的步骤，确认名称能正确解析。
3. zhTW 客户端重复上述检查，重点看：
   - 官方已有译文保持繁体原样（例如任务 8「盜賊的交易」，不是「潛行者的交易」）。
   - 机器转换段落无明显简繁混用。
4. 切换语言或禁用语言包时，应回退英文而不是报错。

## 回归重点

- 新增指南（上游升级）后 `MISSING` 是否为 0。
- `terms.json` 改动是否引入过度替换（如把普通「薩爾」都变成「索爾」）。
