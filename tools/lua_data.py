"""Small parser for the generated Lua data files used by the Polestar packs.

The files we read are generated one entry per line, so a full Lua parser is
not needed.  The helpers below still parse quoted strings properly, including
escaped quotes and the escapes the generators use.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterator


_ESCAPE = {
    "a": "\a",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
    "v": "\v",
    "\\": "\\",
    '"': '"',
    "'": "'",
}


def read_string(text: str, pos: int) -> tuple[str, int]:
    """Read one Lua quoted string starting at text[pos] == '\"'."""
    if text[pos] != '"':
        raise ValueError(f"expected a string at {pos}: {text[pos:pos + 20]!r}")
    pos += 1
    out: list[str] = []
    while pos < len(text):
        ch = text[pos]
        if ch == '"':
            return "".join(out), pos + 1
        if ch != "\\":
            out.append(ch)
            pos += 1
            continue
        pos += 1
        if pos >= len(text):
            break
        esc = text[pos]
        if esc in _ESCAPE:
            out.append(_ESCAPE[esc])
            pos += 1
        elif esc == "x":
            out.append(chr(int(text[pos + 1:pos + 3], 16)))
            pos += 3
        elif esc.isdigit():
            j = pos
            while j < len(text) and j < pos + 3 and text[j].isdigit():
                j += 1
            out.append(chr(int(text[pos:j])))
            pos = j
        elif esc == "z":
            pos += 1
            while pos < len(text) and text[pos].isspace():
                pos += 1
        else:
            out.append(esc)
            pos += 1
    raise ValueError("unterminated Lua string")


def read_bracket_key(line: str, pos: int) -> tuple[str, int]:
    """Read ``["key"]`` and return the key and the position after ``]``."""
    if line[pos] != "[":
        raise ValueError(f"expected '[' at {pos}: {line[pos:pos + 20]!r}")
    pos += 1
    while pos < len(line) and line[pos].isspace():
        pos += 1
    key, pos = read_string(line, pos)
    while pos < len(line) and line[pos].isspace():
        pos += 1
    if pos >= len(line) or line[pos] != "]":
        raise ValueError(f"expected ']' at {pos}: {line[pos:pos + 20]!r}")
    return key, pos + 1


def _after_equals(line: str, pos: int) -> int:
    while pos < len(line) and line[pos].isspace():
        pos += 1
    if pos >= len(line) or line[pos] != "=":
        raise ValueError(f"expected '=' at {pos}: {line[pos:pos + 20]!r}")
    pos += 1
    while pos < len(line) and line[pos].isspace():
        pos += 1
    return pos


def _quoted_entry(line: str) -> tuple[str, str] | None:
    stripped = line.lstrip()
    if not stripped.startswith('["'):
        return None
    pos = len(line) - len(stripped)
    key, pos = read_bracket_key(line, pos)
    pos = _after_equals(line, pos)
    value, pos = read_string(line, pos)
    return key, value


def _numeric_entry(line: str) -> tuple[int, str] | None:
    stripped = line.lstrip()
    m = re.match(r"\[(\d+)\]\s*=", stripped)
    if not m:
        return None
    pos = len(line) - len(stripped) + m.end()
    while pos < len(line) and line[pos].isspace():
        pos += 1
    value, _ = read_string(line, pos)
    return int(m.group(1)), value


def _bracket_closing_entry(line: str) -> tuple[str, str] | None:
    """Read ``E.pack["key"] = "value"`` / ``T["key"] = "value"``."""
    m = re.match(r'\s*(?:E\.pack|T|E\.ui)\s*', line)
    if not m:
        return None
    pos = m.end()
    key, pos = read_bracket_key(line, pos)
    pos = _after_equals(line, pos)
    value, _ = read_string(line, pos)
    return key, value


def iter_quoted_entries(lines: list[str]) -> Iterator[tuple[str, str]]:
    for line in lines:
        entry = _quoted_entry(line)
        if entry:
            yield entry


def iter_numeric_entries(lines: list[str]) -> Iterator[tuple[int, str]]:
    for line in lines:
        entry = _numeric_entry(line)
        if entry:
            yield entry


def iter_pack_entries(lines: list[str]) -> Iterator[tuple[str, str]]:
    for line in lines:
        entry = _bracket_closing_entry(line)
        if entry:
            yield entry


def parse_texts(path: Path) -> dict[str, dict[str, str]]:
    """Parse a generated ``Texts.lua`` into ``{"pack": {...}, "guides": {...}}``."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    pack: dict[str, str] = {}
    guides: dict[str, dict[str, str]] = {}
    current: dict[str, str] | None = None
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("t.pack = {"):
            current = pack
            continue
        guide = re.match(r'\s*t\.guides\["', line)
        if guide:
            pos = guide.end() - 1
            gid, pos = read_string(line, pos)
            current = {}
            guides[gid] = current
            continue
        if current is not None and stripped.startswith("}"):
            current = None
            continue
        if current is not None:
            entry = _quoted_entry(line)
            if entry:
                current[entry[0]] = entry[1]
    return {"pack": pack, "guides": guides}


def parse_enhanced_guides(paths: list[Path]) -> dict[str, dict[str, str]]:
    guides: dict[str, dict[str, str]] = {}
    for path in paths:
        lines = path.read_text(encoding="utf-8").splitlines()
        current: dict[str, str] | None = None
        for line in lines:
            stripped = line.strip()
            header = re.match(r'G\["', line)
            if header:
                pos = header.end() - 1
                gid, pos = read_string(line, pos)
                current = guides.setdefault(gid, {})
                continue
            if current is not None and stripped == "}":
                current = None
                continue
            if current is not None:
                entry = _quoted_entry(line)
                if entry:
                    current[entry[0]] = entry[1]
    return guides


def parse_enhanced_pack(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        entry = _bracket_closing_entry(line)
        if entry:
            out[entry[0]] = entry[1]
    return out


def parse_enhanced_ui(path: Path) -> dict[str, str]:
    return parse_enhanced_pack(path)


def parse_enhanced_names(path: Path) -> dict[str, dict[int, str]]:
    out: dict[str, dict[int, str]] = {}
    current: dict[int, str] | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        header = re.match(r"E\.names\.(\w+)\s*=\s*{", line)
        if header:
            current = out.setdefault(header.group(1), {})
            continue
        if current is not None and stripped == "}":
            current = None
            continue
        if current is not None:
            entry = _numeric_entry(line)
            if entry:
                current[entry[0]] = entry[1]
    return out


def lua_string(value: str) -> str:
    """Encode a Python string as a Lua double-quoted string literal."""
    value = (
        value.replace("\\", "\\\\")
        .replace("\r", "\\r")
        .replace("\n", "\\n")
        .replace("\t", "\\t")
        .replace('"', '\\"')
    )
    return f'"{value}"'


def dump_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent="\t", sort_keys=True) + "\n",
        encoding="utf-8",
    )


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))
