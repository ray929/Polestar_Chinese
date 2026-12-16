# 发布

## 方式

本地打包，手动上传 zip 到 CurseForge。

**不用 CurseForge 的 GitHub 自动构建。** 它会把每个 `.lua` 当 UTF-8 文本读入、替换 `@project-version@` 一类 token、再写回；而 `Polestar_Nav*/Nav*.lua` 把原始 zlib 字节内联在字符串字面量里，不是合法 UTF-8。非法字节被替换成 U+FFFD，zlib 头 `78 da` 变成 `78 ef bf bd`，游戏里报 `DecompressString(): internal decompression error`。

`v0.3.7.2-zh.1` 就是这么坏的：94 个导航 `.lua` 精确等于官方文件做一次 UTF-8 有损往返的结果，166 个 `.tga/.ttf/.ogg` 因为按字节复制而完好。官方 `Polestar-0.3.7.2.zip` 也是本地打包上传的，导航字节正常 —— 同一份源码，区别只在打包路径。

`tools\package.py` 逐文件字节复制，不解码、不重编码、不做 token 替换。

## 版本

- 跟随上游 Polestar 版本（不在这里写死，以上游最新 tag 为准）。
- **上游版本从 git 读，不读游戏安装。** 玩家机器上装的是本汉化包，它的 `## Version:` 永远停在发布时的官方版本，靠它判断上游有没有更新会一直落空。`update.py` 改成：`git fetch --tags` 后取 `--sort=-v:refname` 最新 tag，切过去再同步。
- 版本号在 `Polestar/Polestar.toc` 的 `## Version:`，保持官方值，不加后缀。它只用于生成文件头、包名与 changelog 文件名，不再用于识别上游 tag。
- 发布 tag 用「官方版本 + 中文修订号」：`v<官方版本>-zh.<n>`，例如 `v0.3.7.2-zh.1`；同一官方版本的中文修订依次为 `-zh.2`、`-zh.3`，上游升级后从 `-zh.1` 重新计数。
- 显示名称在 `Polestar/Polestar.toc` 的三行 Title：英文 `Polestar Unofficial Simplified and Traditional Chinese version`，中文 `Polestar 汉化版` / `Polestar 漢化版`。
- CurseForge 上传页的 File Version 是独立字段，不读 toc；历史上它正好等于 git tag 名（`v0.3.7.2-zh.1` 等），手动上传时手填同一格式。同一官方版本发第二个中文修订时填 `v0.3.7.2-zh.2`，否则会和上一个文件重名。
- `Polestar.toc` 的 `## Version:` 不加后缀，保持 `0.3.7.2`。

## 步骤

以下命令在仓库根目录 `Polestar_Chinese/` 下执行（在工作区根执行时给 `tools\` 加 `Polestar_Chinese\` 前缀）；`.upstream\`、`.release\` 在工作区根。

```powershell
python tools\update.py          # 上游有新 tag 时：切最新 tag + 下载校验官方 zip + 同步基座 + 重放补丁 + 重建 + 全量部署
# 或手动（基座必须显式指定 .upstream\<版本>，sync_base.py 不再有默认源）：
python tools\sync_base.py --source .upstream\<版本>
python tools\patches.py --base .upstream\<版本>
python tools\gen_zhTW.py
python tools\build.py

python tools\package.py         # 生成 .release\Polestar-<version>.zip
python tools\verify_package.py .release\Polestar-<version>.zip
```

1. 检查 `build.py` 输出的 `MISSING` 为 0。
2. 按 `docs/TESTING.md` 做 Lua 结构检查与游戏内抽查。
3. 提交生成后的 `Texts.lua` / `Names.lua` / `Interface.lua`，并打 tag。
4. `package.py` 出包，`verify_package.py` 必须输出 `OK: every navigation payload inflates`。
5. 上传到 CurseForge 项目 → Files → Upload File，填 Display Name 与 File Version，游戏版本选对应客户端。
6. 上传后下载一次自己的包，再跑一遍 `verify_package.py`，确认 CF 转发没改动字节。

## package.py 打的包长什么样

与官方包一致，zip 根下是多个平级文件夹：

```
Polestar/          仓库根内容（排除 .git/.pkgmeta/translations/README.md 等）
Polestar_Codex/    这些 Polestar_* 目录按 .pkgmeta 的 move-folders 从包内移到根
Polestar_Guides*/  Polestar_ItemDB/ Polestar_QuestDB/
Polestar_Nav/ Polestar_Nav_EK/ Polestar_Nav_Kalimdor/
Polestar_zhCN/ Polestar_zhTW/
```

不含 deDE/esES/esMX/frFR/koKR/ptBR/ruRU/trTR 八个非中文语言包（与 `sync_base.py` 的 `SKIP_LOCALES` 一致）—— 仓库里本来就没有，汉化版也不需要。

## CurseForge

- 仓库根目录是 Polestar 插件本体（`Polestar.toc` 在根），`package-as: Polestar` 决定主包名。
- `.pkgmeta` 的 `move-folders` 只是给 `package.py` 提供搬家清单，源路径带 `Polestar/` 前缀（相对包目录）。新增同级插件时两边都要加。
- `.pkgmeta` 忽略 `translations/`、`README.md`、`THIRD_PARTY.md`。
- 项目页面文案（功能、用法、致谢）与仓库 `README.md` 保持一致。
- 项目设置里**关闭** GitHub 自动构建，避免以后有人误开又把导航数据打坏。

## 备选：走回自动构建

必须先把 `Polestar_Nav*/Nav*.lua` 全部改成纯 ASCII（`\ddd` 转义每个 >= 0x80 的字节，Lua 解析结果不变），`tools\sanitize_nav.py` 做这件事。代价是仓库字节与上游不再一致，每次 `sync_base.py` 后都要重跑。除非上游自己改了载荷格式（例如改用 base64，`PathGrid.lua` 已支持 `DecodeBase64` 分支），否则不建议。

## 验证记录

手动上传这条路是否真的保字节，只能靠「上传后下载回来比对」确认，结论记在这里。

| 日期 | 包 | 结果 |
|---|---|---|
| 2026-11-16 | `Polestar-v0.3.7.2-zh.2.zip` | 从 CurseForge 下载（50,587,797 字节 / 48.2 MiB，566 文件），与本地 `.release` 同包**逐文件比对 566/566 字节相同，0 处不同**；6094 个导航载荷全部 inflate 成功；`verify_package.py` 输出 `OK: every navigation payload inflates; no UTF-8 replacement damage`。 |

对照样本：`v0.3.7.2-zh.1`（CurseForge 自动打包产物）有 95 个导航 `.lua` 精确等于「官方文件做一次 UTF-8 有损往返」的结果，6090 个载荷解压失败。同一工具、同一判据，两个包的结论完全分开，说明判据有效，也说明损坏只发生在自动打包环节。

2026-11-16 已确认项目设置里的 GitHub 自动构建处于关闭状态。

## 回滚

生成文件全部可重建：回到对应上游 tag，重跑 `gen_zhTW.py` 与 `build.py`，再 `package.py` 出包上传即可。
