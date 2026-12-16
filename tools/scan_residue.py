r"""Count the English that the translation layer cannot reach.

check.py only sees ``L[...]`` keys, so text that the client renders straight out
of upstream *data* stays invisible: the compiled guide's objective lines
(``objs[].text``), its place labels (``goal.text``), and anything a module
prints from a hard-coded literal.  This walks the shipped guide data and the
module code and reports, per class, how many such strings exist and whether the
zhCN pack has a key for them at all.

Classes, and what each one means for a fix:

  objs      objective lines of a `complete` goal (Polestar_Guides*/Guides.lua).
            Never a translation key: the compiler writes them into the data.
            Shown when the client cannot name the line (today's report).
  goaltext  a goal's own display text (`text = ...` on goto/explore goals).
            Never a key, but only tokens survive, so it reads clean.
  step-note step `note = ...` inside a step.
  step-title a step's `title = ...`.
  quest-title a goal's `title = ...`: the quest name, resolved at runtime
            through Polestar.Names by quest id, so English here means the id is
            missing from the zhCN name pack (Forever-only or new quests).

The modules' own UI strings are not scanned: they all go through `L[...]`
(checked by grep — no literal reaches SetText/format).  What still leaks from
code is a *data* name read in the wrong order (JourneyPanel's `placeName`
prefers the travel data's English `name`), which is the P01 candidate in
docs/UPSTREAM-PATCHES.md, not a countable string list.

Usage:
  python tools\scan_residue.py                  # counts and a sample per class
  python tools\scan_residue.py --list <class>   # every uncovered string
  python tools\scan_residue.py --report docs\residual-english.md
"""

from __future__ import annotations

import argparse
import re
from collections import defaultdict
from pathlib import Path

from build import REPO, ROOT

GUIDES = sorted(REPO.glob("Polestar_Guides*/Guides.lua"))
TEXTS = REPO / "Polestar_zhCN" / "Texts.lua"
NAMES = REPO / "Polestar_zhCN" / "Names.lua"

SOURCE = re.compile(r"^-- Source: (.+)\.guide$")
KEY = re.compile(r'^t\.guides\["([^"]+)"\]')
ENTRY = re.compile(r'^\[\s*"((?:[^"\\]|\\.)*)"\s*\]\s*=', re.S)
OBJ = re.compile(r'\{ text = "((?:[^"\\]|\\.)*)", count = [0-9]+ \}')
STEP_TITLE = re.compile(r'^title = "((?:[^"\\]|\\.)*)",$')
GOAL_TEXT = re.compile(r'text = "((?:[^"\\]|\\.)*)"')
NOTE = re.compile(r'note = "((?:[^"\\]|\\.)*)"')
QUEST_TITLE = re.compile(r'title = "((?:[^"\\]|\\.)*)"')
QUEST_ID = re.compile(r'quest = ([0-9]+)')
CHUNK = re.compile(r'^R\("(\w+)", [0-9]+, [0-9]+, \[\[$')
CHUNK_END = re.compile(r"\]\]\)")

TOKEN = re.compile(r"\{\w+:[0-9]+\}")
WORDS = re.compile(r"[A-Za-z]{2,}")


def translation_keys() -> dict[str, set[str]]:
    """gid -> the guide strings the zhCN pack carries."""
    out: dict[str, set[str]] = defaultdict(set)
    current = None
    for line in TEXTS.read_text(encoding="utf-8").splitlines():
        found = KEY.match(line)
        if found:
            current = found.group(1)
            continue
        if current is None:
            continue
        if line.startswith("} end)()"):
            current = None
            continue
        entry = ENTRY.match(line.strip())
        if entry:
            out[current].add(entry.group(1))
    return out


def unescape(text: str) -> str:
    """The Codex pack's own escaping: %XX means the byte (Lookup/Codex.lua unesc)."""
    return re.sub(r"%([0-9A-Fa-f]{2})", lambda m: chr(int(m.group(1), 16)), text)


def ui_keys() -> set[str]:
    """The English keys the zhCN interface pack carries (Polestar_zhCN/Interface.lua)."""
    out: set[str] = set()
    pattern = re.compile(r'^\s*L\["((?:[^"\\]|\\.)*)"\]\s*=')
    for line in (REPO / "Polestar_zhCN" / "Interface.lua").read_text(encoding="utf-8").splitlines():
        found = pattern.match(line)
        if found:
            out.add(re.sub(r"\\(.)", r"\1", found.group(1)))
    return out


def named(kind: str) -> set[int]:
    """The ids the zhCN name pack carries for one kind (quest, npc, item...)."""
    out: set[int] = set()
    active = None
    for line in NAMES.read_text(encoding="utf-8").splitlines():
        chunk = CHUNK.match(line)
        if chunk:
            active = chunk.group(1)
            continue
        if active is None:
            continue
        if CHUNK_END.search(line):
            active = None
            continue
        if active == kind:
            head = line.split("\t", 1)[0]
            if head.isdigit():
                out.add(int(head))
    return out


def is_english(text: str) -> bool:
    """Text with two or more English words left once the tokens go."""
    plain = TOKEN.sub("", text)
    return len(WORDS.findall(plain)) >= 2


def scan_data(keys: dict[str, set[str]], quest_names: set[int]):
    """(class -> [(gid, text, covered)], the quest ids the name pack lacks)"""
    rows: dict[str, list[tuple[str, str, bool]]] = defaultdict(list)
    missing_quests: set[int] = set()
    for path in GUIDES:
        gid = None
        for line in path.read_text(encoding="utf-8").splitlines():
            source = SOURCE.match(line)
            if source:
                gid = source.group(1)
                continue
            if gid is None or 't = "' not in line and not line.strip().startswith("title"):
                continue
            covered = keys.get(gid, set())
            if "objs = {" in line:
                for text in OBJ.findall(line.split("objs = {", 1)[1]):
                    rows["objs"].append((gid, text, text in covered))
                line = line.split("objs = {", 1)[0]
            for text in NOTE.findall(line):
                rows["step-note"].append((gid, text, text in covered))
            title = STEP_TITLE.match(line.strip())
            if title:
                rows["step-title"].append((gid, title.group(1), title.group(1) in covered))
                continue
            if 't = "' not in line:
                continue
            text = GOAL_TEXT.findall(line)
            if text:
                rows["goaltext"].append((gid, text[0], text[0] in covered))
            quest = QUEST_TITLE.findall(line)
            if quest:
                ids = QUEST_ID.findall(line)
                # A quest's name comes from the zhCN name pack by id first, then
                # the compiled English title, and only then the client's own
                # title, so an id the pack lacks reads English.
                known = ids and int(ids[0]) in quest_names
                if ids and not known:
                    missing_quests.add(int(ids[0]))
                rows["quest-title"].append((gid, quest[0], bool(known)))
    return rows, missing_quests


def codex_how() -> list[tuple[str, str]]:
    """(quest id, text) for every Codex `h` field: the author's words on how a
    quest is done beyond its objectives (Lookup/Codex.lua: rec.how). Shown by
    Dungeons/Pickup, Dungeons/Handin, Lookup/Guide and read out as-is: no
    translation key exists for it and no client API can answer instead, so a
    Chinese client reads English prose."""
    out = []
    for path in sorted(REPO.glob("Polestar_Codex/Quests*.lua")):
        for record in path.read_text(encoding="utf-8").split("\\n"):
            head = re.match(r"(\d+)\\t", record)
            if not head:
                continue
            # Fields are letter-prefixed and ';'-separated; the hint is the one
            # that starts with 'h' (Lookup/Codex.lua: rec.how). Later fields
            # ('d', 'y', …) still follow it in the record.
            fields = record.split(";")
            texts = [f[1:] for f in fields if f[:1] == "h" and len(f) > 1]
            if texts:
                out.append((head.group(1), unescape(texts[-1])))
    return out


def summarise(rows: dict[str, list[tuple[str, str, bool]]], missing_quests: set[int],
              how: list[tuple[str, str]], ui: set[str], sample: int) -> list[str]:
    lines = []
    for name in ("objs", "goaltext", "step-note", "step-title", "quest-title"):
        entries = rows.get(name, [])
        total, distinct = len(entries), len({t for _, t, _ in entries})
        covered = sum(1 for _, _, c in entries if c)
        guides = len({g for g, _, _ in entries})
        english = sum(1 for _, t, c in entries if not c and is_english(t))
        lines.append(f"{name:<12} {total:>7} occurrence(s)  {distinct:>6} distinct  "
                     f"reachable {covered:>6}  uncovered-English {english:>6}  in {guides} guide(s)")
        if name == "objs":
            listed = sorted({t for _, t, c in entries if not c})
            lines.append(f"    -> {len(listed)} distinct objective line(s) with no key at all")
        if name == "quest-title":
            classic = sum(1 for q in missing_quests if q < 90000)
            lines.append(f"    -> {len(missing_quests)} quest id(s) the zhCN name pack does not carry"
                         f" ({classic} classic id < 90000, {len(missing_quests) - classic} Forever-only)")
        if sample:
            shown = 0
            for gid, text, cov in entries:
                if cov or not is_english(text) or shown >= sample:
                    continue
                lines.append(f"    {gid}: {text[:110]}")
                shown += 1
    if how:
        reached = sum(1 for _, t in how if t in ui)
        lines.append(f"{'codex-how':<12} {len(how):>7} occurrence(s)  {len({t for _, t in how}):>6} distinct  "
                     f"reachable {reached:>6}  uncovered-English "
                     f"{sum(1 for _, t in how if is_english(t) and t not in ui):>6}  "
                     f"in {len({q for q, _ in how})} quest(s)")
        lines.append("    -> the Codex's own how-to words (rec.how): read through L, keyed by the English text")
        shown = 0
        for qid, text in how:
            if shown >= sample or not is_english(text):
                continue
            lines.append(f"    quest {qid}: {text[:110]}")
            shown += 1
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=int, default=3,
                        help="uncovered examples per class (default 3)")
    parser.add_argument("--list", dest="listing", metavar="CLASS",
                        help="print every uncovered string of one class")
    parser.add_argument("--report", type=Path, help="also write the summary here")
    args = parser.parse_args()

    keys = translation_keys()
    rows, missing_quests = scan_data(keys, named("quest"))

    lines = summarise(rows, missing_quests, codex_how(), ui_keys(), args.sample)
    if args.listing:
        lines = [f"{gid}\t{text}" for gid, text, covered in rows.get(args.listing, []) if not covered]
    text = "\n".join(lines) + "\n"
    print(text, end="")
    if args.report:
        target = args.report if args.report.is_absolute() else REPO / args.report
        target.write_text(
            f"# 译文层够不到的英文（上游 {_version()}）\n\n"
            "由 `python tools\\scan_residue.py --report docs\\residual-english.md` 生成。"
            "分类口径见脚本开头的说明；`reachable` = 该字符串在这一指南的 zhCN 键表里存在"
            "（`quest-title` 例外：它按任务 id 查 zhCN 名字包）。\n\n"
            "`objs` 这一类就是 2026-11-30 报的那条：任务目标文本被编译进指南数据，"
            "任何语言包里都没有它的键，`check.py` 也扫不到。\n\n"
            "```\n" + text + "```\n", encoding="utf-8")
        print(f"report: {target}")


def _version() -> str:
    toc = REPO / "Polestar.toc"
    found = re.search(r"^## Version:\s*(.+)$", toc.read_text(encoding="utf-8"), re.M)
    return found.group(1).strip() if found else "?"


if __name__ == "__main__":
    main()
