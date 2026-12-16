# 译文层够不到的英文（上游 0.4.4.2）

由 `python tools\scan_residue.py --report docs\residual-english.md` 生成。分类口径见脚本开头的说明；`reachable` = 该字符串在这一指南的 zhCN 键表里存在（`quest-title` 例外：它按任务 id 查 zhCN 名字包）。

`objs` 这一类就是 2026-11-30 报的那条：任务目标文本被编译进指南数据，任何语言包里都没有它的键，`check.py` 也扫不到。

```
objs             370 occurrence(s)     222 distinct  reachable      0  uncovered-English    360  in 60 guide(s)
    -> 222 distinct objective line(s) with no key at all
    forever/40-50/shendralas: Western pylon found
    forever/40-50/shendralas: Eastern pylon found
goaltext         891 occurrence(s)     561 distinct  reachable    632  uncovered-English      0  in 104 guide(s)
step-note       3338 occurrence(s)    2497 distinct  reachable   2907  uncovered-English      0  in 69 guide(s)
step-title      4876 occurrence(s)    2679 distinct  reachable   1565  uncovered-English      0  in 283 guide(s)
quest-title     9618 occurrence(s)    2011 distinct  reachable   8091  uncovered-English   1518  in 69 guide(s)
    -> 445 quest id(s) the zhCN name pack does not carry (20 classic id < 90000, 425 Forever-only)
    forever/40-50/shendralas: Tattered Journal
    forever/40-50/shendralas: Strange Pylons
codex-how         77 occurrence(s)      74 distinct  reachable     77  uncovered-English      0  in 77 quest(s)
    -> the Codex's own how-to words (rec.how): read through L, keyed by the English text
    quest 63: Drink the Water Sapta (Islen Waterseer's reward for the previous part) by the standing stone south-west of the
    quest 498: Jailor Eston in Durnholde Keep carries the Dull Iron Key: it opens Drull's lock. Jailor Marlgen in Durnholde K
```
