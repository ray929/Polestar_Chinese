# 翻译数据

## 目录

```
translations/
  zhCN/
    guides.json     guide id -> { 英文原文: 译文 }
    pack.json       包标题/说明/目录名
    ui.json         界面文本（Lua 键 -> 译文）
    names.json      {"kind": {"id": "名称"}}
    overrides.json  最后合并的人工修正
  zhTW/
    base/           gen_zhTW.py 生成的基础数据（勿手改）
      guides.json pack.json ui.json names.json
    guides.json     手写补充（可选）
    pack.json
    ui.json
    names.json
    overrides.json  人工修正（最高优先级）
    terms.json      简转繁术语修正
```

## 合并顺序

`base/` → 手写 `*.json` → `overrides.json`。同键后者覆盖前者；空字符串视为「未翻译」。

## guides.json

键是 guide id，内层键是指南里的英文原文，值是译文。原文来自上游 `guides/locales/<locale>/` 的当前键集合；构建只输出这些键，陈旧键不会进包。

规则：

- 保留 `{npc:2104}`、`{object:671518}`、`{area:1036}`、`{item:725}`、`{quest:7819}`、`{faction:889}`、`{zone:1453}` 等 token，不翻译、不改 id。
- 保留格式符（`%.1f`、`%d`、`%s`）。
- 英文原文中表示复数形式的写法按中文习惯处理，不必逐字对应。
- 同名文本在多个指南出现时，需要分别写在各 guide 下。

## pack.json

包标题、说明和目录名（`Mounts · Drops` 等）。这些是 `t.pack`，不是文件夹名。

## ui.json

键是 `L["..."]` 中的英文原文。构建时以官方 `Locales/<locale>.lua` 原文为基座：官方已启用的键保持官方译文；被注释掉的键是未译占位，只要我们有译文就追加为启用状态。

## names.json

格式 `{"kind": {"id": "名称"}}`，kind 与官方名称包一致：`quest`、`npc`、`object`、`item`、`map`、`encounter`、`faction`、`taxi`、`objective`。官方名称包已有 id 优先，此处只补缺口。

## terms.json（仅 zhTW）

`{"繁体错误写法": "正确写法"}`，在 OpenCC 转换之后按最长键优先做全串替换。用于两岸译名差异，例如：

- `奧格瑞瑪` → `奧格瑪`
- `杜隆塔爾` → `杜洛塔`
- `提瑞斯法` → `提里斯法`
- `洛丹倫` → `羅德隆`
- `死亡礦井` → `死亡礦坑`
- `潛行者` → `盜賊`
- `薩滿祭司` → `薩滿`
- `阿爾薩斯` → `阿薩斯`

官方 zhTW 已有译文不参与转换，术语表只影响机器转换产生的文本。

## 覆盖率（当前）

| 项 | zhCN | zhTW |
|---|---|---|
| 指南 | 260 / 260 | 260 / 260 |
| 指南条目 | 10,085 | 10,085 |
| 名称 | 36,958 | 37,577 |
| 界面 | 2,748 + 7 | 2,446 + 7 |
