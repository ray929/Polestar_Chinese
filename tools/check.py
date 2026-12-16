r"""Check the generated language packs without launching the game.

Loads Polestar_zhCN and Polestar_zhTW Texts.lua, Names.lua, Interface.lua and
Subzones.lua in a bare Lua state, with only the few API calls they make stubbed
out, then reports what a player would end up seeing: how many entries exist, how
many still fall back to English, and whether any placeholder was dropped.

The interface section walks the files the .toc files actually load and collects
every key they pass to L[...], then asks the pack for that key.  A key the code
uses but the pack never sets shows in English in the game, and upstream marks
those keys by commenting them out with an empty value -- which means they are
absent from L altogether, so a plain "value equals key" sweep cannot see them.
Those are reported as `missing`.  Files no .toc loads are skipped: they are dead
code, and their keys never reach the screen.

Exit code is 1 when a placeholder is missing from a translation (the red line in
AGENTS.md) or when the code asks for interface keys the pack never sets, 0
otherwise.

Usage:
  python tools\check.py
  python tools\check.py --locale zhTW
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

try:
    from lupa import LuaRuntime
except ImportError:  # pragma: no cover - environment problem, not a build problem
    raise SystemExit("lupa is missing: pip install lupa")

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO.parent  # workspace scratch: .upstream, .release, .update.lock
LOCALES = ("zhCN", "zhTW")
FILES = ("Texts.lua", "Names.lua", "Interface.lua", "Subzones.lua")
TOKEN = re.compile(r"\{(\w+):(\d+)\}")
PACK_DIRS = {"Polestar_zhCN", "Polestar_zhTW"}
LUA_KEY = re.compile(r'\bL\[\s*"((?:[^"\\]|\\.)*)"\s*\]')
# Layout and skin addons ask Polestar's locale table through Core.tr (and the
# local `tr` alias they set to it), so their keys never appear as L[...].
TR_KEY = re.compile(r'(?:\bCore\.tr|\btr)\(\s*"((?:[^"\\]|\\.)*)"')
SCRIPT = re.compile(r'<Script\s+file="([^"]+)"', re.IGNORECASE)

STUB = """
Polestar = { Names = {}, L = {} }
texts, names, ui = {}, {}, {}
function GetLocale() return curLoc end
-- 0.4.3 packs guard on the language Polestar itself was told to use.
function Polestar.Names.Language() return curLoc end
function Polestar.RegisterGuideTexts(loc, kind, t)
  for k, v in pairs(t.pack) do texts[#texts + 1] = { k, v } end
  for _, block in pairs(t.guides) do
    for k, v in pairs(block) do texts[#texts + 1] = { k, v } end
  end
end
function Polestar.Names.AddChunk(loc, kind, lo, hi, text)
  names[#names + 1] = { kind, text }
end
"""


def reset(lua: LuaRuntime, locale: str) -> None:
    lua.execute(f'curLoc = "{locale}"')
    lua.execute("Polestar.L = {}; texts = {}; names = {}")


def load(lua: LuaRuntime, locale: str) -> None:
    for name in FILES:
        path = REPO / f"Polestar_{locale}" / name
        if not path.is_file():
            raise SystemExit(f"missing {path}")
        # Lua string literals would treat the backslashes as escapes.
        lua.execute(f'dofile("{path.as_posix()}")')


def count_names(lua: LuaRuntime) -> int:
    rows = 0
    for _, entry in lua.eval("names").items():
        rows += sum(1 for line in (entry[2] or "").splitlines() if line.strip())
    return rows


def lua_unescape(text: str) -> str:
    """Turn a Lua short-string body into the bytes it would produce.

    The addon writes non-ASCII inside keys as decimal escapes (`\\194\\183` for
    a middle dot), so keys have to be decoded before they can be compared with
    what the pack registered.
    """
    out = bytearray()
    index = 0
    while index < len(text):
        char = text[index]
        if char == "\\" and index + 1 < len(text):
            digits = text[index + 1:index + 4]
            if digits.isdigit():
                out.append(int(digits))
                index += 4
                continue
            nxt = text[index + 1]
            if nxt == "n":
                out.append(10)
                index += 2
                continue
            if nxt in "\"'\\":
                out.extend(nxt.encode("utf-8"))
                index += 2
                continue
            out.extend(b"\\")
            index += 1
            continue
        out.extend(char.encode("utf-8"))
        index += 1
    return out.decode("utf-8", "replace")


def strip_comment(line: str) -> str:
    """Drop a trailing `--` comment, ignoring dashes inside string literals."""
    index = 0
    in_string = False
    quote = ""
    while index < len(line):
        char = line[index]
        if in_string:
            if char == "\\":
                index += 2
                continue
            if char == quote:
                in_string = False
        elif char in "\"'":
            in_string = True
            quote = char
        elif char == "-" and line[index:index + 2] == "--":
            return line[:index]
        index += 1
    return line


def loaded_files() -> list[Path]:
    """The .lua files every .toc loads, following the .xml manifests."""
    files: dict[str, Path] = {}

    def add(path: Path) -> None:
        if path.suffix.lower() == ".lua" and path.parent.name not in PACK_DIRS:
            files.setdefault(path.as_posix().lower(), path)

    for toc in sorted(REPO.rglob("*.toc")):
        base = toc.parent
        text = toc.read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            line = line.strip().lstrip("\ufeff")
            if not line or line.startswith("#"):
                continue
            path = base / line.replace("\\", "/")
            if path.suffix.lower() == ".xml":
                if path.is_file():
                    manifest = path.read_text(encoding="utf-8", errors="replace")
                    for name in SCRIPT.findall(manifest):
                        add(path.parent / name.replace("\\", "/"))
                continue
            add(path)
    return sorted(files.values())


_code_keys: dict[str, str] | None = None


def code_keys() -> dict[str, str]:
    """Every key the addon's own code passes to L[], with the file that uses it."""
    global _code_keys
    if _code_keys is not None:
        return _code_keys
    found: dict[str, str] = {}
    for path in loaded_files():
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:  # pragma: no cover - unreadable file, nothing to learn
            continue
        if "L[" not in text:
            continue
        source = path.relative_to(REPO).as_posix()
        for line in text.splitlines():
            code = strip_comment(line)
            for match in LUA_KEY.finditer(code):
                found.setdefault(lua_unescape(match.group(1)), source)
            if "Core.tr" in text:
                for match in TR_KEY.finditer(code):
                    found.setdefault(lua_unescape(match.group(1)), source)
    _code_keys = found
    return found


def check_locale(lua: LuaRuntime, locale: str) -> tuple[int, int]:
    reset(lua, locale)
    load(lua, locale)

    entries = lua.eval("texts")
    texts = [(entry[1] or "", entry[2] or "") for _, entry in entries.items()]
    same = [k for k, v in texts if v.strip() == k.strip()]
    lost = []
    for k, v in texts:
        diff = Counter(TOKEN.findall(k)) - Counter(TOKEN.findall(v))
        if diff:
            lost.append((k, diff))

    ui = lua.eval("Polestar.L")
    ui_pairs = [(key, ui[key]) for key in ui.keys()]
    ui_keys = len(ui_pairs)
    ui_same = [k for k, v in ui_pairs if (v or "").strip() == (k or "").strip()]
    wanted = code_keys()
    missing = sorted((key, source) for key, source in wanted.items() if ui[key] is None)

    print(f"{locale}:")
    print(f"  guides/pack   {len(texts)} entries, {len(same)} still English")
    for key in same[:5]:
        print(f"                {key[:100]}")
    print(f"  interface     {ui_keys} keys set, {len(wanted)} used in code, "
          f"{len(ui_same)} still English")
    for key in ui_same[:5]:
        print(f"                {key[:100]}")
    print(f"  missing       {len(missing)} keys the code uses but the pack never sets")
    for key, source in missing[:10]:
        print(f"                {source}: {key[:90]}")
    if len(missing) > 10:
        print(f"                ... and {len(missing) - 10} more")
    print(f"  names/subzone {count_names(lua)} rows")
    print(f"  placeholders  {len(lost)} entries lost a token")
    for key, diff in lost[:10]:
        print(f"                {key[:90]}  lost {dict(diff)}")
    return len(lost), len(missing)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--locale", action="append", choices=LOCALES,
                        help="locale to check (repeatable; default: both)")
    args = parser.parse_args()

    locales = args.locale or list(LOCALES)
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(STUB)

    bad = 0
    missing = 0
    for locale in locales:
        lost, gone = check_locale(lua, locale)
        bad += lost
        missing += gone
        print()
    if bad:
        print(f"FAIL: {bad} entries lost a placeholder")
        sys.exit(1)
    if missing:
        print(f"FAIL: {missing} interface keys still show English. Upstream leaves them "
              "commented out with an empty value; add them to "
              "translations/<locale>/ui.json (key is the English text).")
        sys.exit(1)
    print("OK: every pack loads, no placeholder lost")


if __name__ == "__main__":
    main()
