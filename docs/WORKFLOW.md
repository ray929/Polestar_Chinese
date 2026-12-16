# 工作流

## 环境

- 目录布局：`tools/` 与 `docs/` 在仓库（`Polestar_Chinese/`）内随 git 跟踪，`.pkgmeta` 的 `ignore` 与 `package.py` 的 `SKIP_DIRS` 把两者排除在插件 zip 之外；`.upstream/`（官方 zip 缓存）、`.release/`（发布包）、`.update.lock` 在工作区根，即仓库的上一级。下文 `python tools\...` 命令在仓库根目录执行（在工作区根则加 `Polestar_Chinese\` 前缀）。
- Python 3.10+，`pip install opencc-python-reimplemented`。
- 上游 checkout 固定在 `D:\Work\wow-addon\polestar`（只读，提供指南源与代码参照）。**基座不取自它的 `addon/`**：`Polestar_Codex` 和 `Polestar_QuestDB` 是构建产物，只在官方发布 zip 里。基座用 `.upstream\<版本>\`，由 `update.py` 从 GitHub Releases 下载并按 `SHA256SUMS` 校验。
- 游戏客户端 `_forever_`。CurseForge 上装的是本汉化包，**不会再自动更新成官方版本**：上游发版只能靠 `git fetch --tags` 感知，读游戏目录的 `## Version:` 永远读到旧值。

## 首次搭建

```powershell
python tools\import_tm.py
python tools\gen_zhTW.py
python tools\build.py --deploy-full
```

生成文件提交进 git；发布包由 `package.py` 本地打 zip 后手动上传 CurseForge（不用 CF 的 GitHub 自动构建，原因见 `docs/RELEASE.md`）。

仓库根目录是 Polestar 插件本体（`Polestar.toc` 在根），`.pkgmeta` 用 `move-folders` 把其余 16 个 `Polestar_*` 文件夹移到 zip 根目录，打包结果是 17 个顶层插件文件夹。

## 部署：两档

默认目标是 `E:\Games\Wow\_forever_\Interface\AddOns`。

### `--deploy`：日常改译文

```powershell
python tools\build.py --deploy
```

只动生成文件与 TOC：

- 覆盖每语言 4 个文件：`Texts.lua`、`Names.lua`、`Interface.lua`、`Subzones.lua`（`Subzones.lua` 原样来自上游，不参与生成）；
- 把 `Polestar/Polestar.toc` 的三行 Title 改成英文 `Polestar Unofficial Simplified and Traditional Chinese version`、中文 `Polestar 汉化版` / `Polestar 漢化版`（版本号等其他行不动）；
- 清理 AddOns 里本汉化版曾经带过、现已不再发布的 `Polestar*` 文件夹（名单记在 `docs\removed-modules.txt`；用户自装的其它 `Polestar*` 模块不动，只列出来）。

它**不复制**主插件和其他模块。上游一升级，游戏目录里的主插件与模块还是旧版，只换语言包会版本错配，所以上游升级后必须走下一档。

### `--deploy-full`：上游升级后

```powershell
python tools\build.py --deploy-full
```

按 `package.py` 的文件清单把整包铺进 AddOns：主插件、16 个模块、语言包全部覆盖，上游新增的模块会被创建，上游删掉的模块会被清理（只删 `docs\removed-modules.txt` 里记录的本包旧模块，用户自装的 `Polestar*` 文件夹保留并列出）。改了上游结构或模块清单时只能用这一档。

两档跑完，游戏里 `/reload` 即可。

## 日常修改

| 想改什么 | 改哪里 | 之后跑 |
|---|---|---|
| zhCN 指南译文 | `translations/zhCN/guides.json`，或 `overrides.json` | `build.py --deploy` |
| zhCN 名称 / 界面 | `names.json` / `ui.json`，或 `overrides.json` | `build.py --deploy` |
| zhTW 术语（如 奧格瑞瑪→奧格瑪） | `translations/zhTW/terms.json` | `gen_zhTW.py` → `build.py --deploy` |
| zhTW 个别译法 | `translations/zhTW/overrides.json` | `build.py --deploy` |
| 重新从旧增强包导入 zhCN | `import_tm.py` | `gen_zhTW.py` → `build.py --deploy` |

`import_tm.py` 会重写 `guides.json`、`pack.json`、`ui.json`、`names.json`，手改请优先写进 `overrides.json`（构建时最后合并、优先级最高）。

## 上游升级（git 感知）

上游发版后，一条命令完成全部同步：

```powershell
python tools\update.py
```

它会：

1. `git fetch --tags`（失败即停，不拿旧 tag 列表凑合），取 `--sort=-v:refname` 的最新 tag（如 `v0.4.0.1`），把上游 checkout 切过去，并断言 tag 与 `Polestar.toc` 的 `## Version:` 一致；
2. 下载官方 zip 并按 Release 的 `SHA256SUMS` 校验（取不到校验和或对不上都直接失败），解压到 `.upstream\<版本>\`；
3. 用 `sync_base.py --source .upstream\<版本>` 同步基座：官方包里的模块复制进来，官方主包没有的从仓库移除（并记入 `docs\removed-modules.txt`），八个外语包（`deDE`/`esES`/`esMX`/`frFR`/`koKR`/`ptBR`/`ruRU`/`trTR`）跳过，生成文件不动；
4. 用 `patches.py --base .upstream\<版本>` 重放本地补丁，并核对登记表与 `.patch` 文件一一对应；
5. 重建 `translations/zhTW/base`；
6. 重新生成并全量部署到 AddOns。

想看当前 checkout 的版本：`git -C D:\Work\wow-addon\polestar describe --tags`。只想用当前 checkout、不切 tag，加 `--skip-git`。

新增指南键会在构建里报缺失，补进 `translations/zhCN/overrides.json` 后重跑 `gen_zhTW.py` → `build.py --deploy`。之后 `package.py` 出包、`verify_package.py` 校验必须为 `OK`，再提交仓库。

## 幂等性

`build.py` 的基座文件只来自 `UPSTREAM`，生成文件可反复覆盖；`sync_base.py` 永不覆盖 `Texts.lua` / `Names.lua` / `Interface.lua`；`Subzones.lua` 随上游原样带过。不要以部署后的游戏文件作为下一次输入。
