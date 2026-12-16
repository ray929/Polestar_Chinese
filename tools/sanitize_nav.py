r"""Keep the navigation payloads safe through CurseForge's text packaging.

CurseForge's GitHub auto-packager reads Lua/TOC/XML files as UTF-8 text in order
to expand @project-version@ style tokens, then writes them back.  Polestar ships
raw zlib bytes inside Lua string literals in Polestar_Nav*/Nav*.lua, so those
files are not valid UTF-8: every invalid byte is replaced with U+FFFD, the zlib
header (78 da) becomes 78 ef bf bd, and C_EncodingUtil.DecompressString fails
in game with "internal decompression error".

This script rewrites every byte >= 0x80 as a Lua \ddd decimal escape.  Lua turns
the escape back into the very same byte, so the addon's runtime behaviour, the
"blocks = \"zlib\"" declaration and the toc entries all stay untouched.  The
files become pure ASCII, hence immune to any UTF-8/text round trip.  PACK.json's
sha256 table is refreshed to match the new representation.

The transform is idempotent: running it again on an already-ASCII file changes
nothing, so it can be called after every sync_base.py run.

Usage:
  python tools\sanitize_nav.py            # rewrite in place, refresh PACK.json
  python tools\sanitize_nav.py --check    # only report, exit 1 if changes needed
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NAV_DIRS = (
    REPO / "Polestar_Nav" / "Nav",
    REPO / "Polestar_Nav_EK",
    REPO / "Polestar_Nav_Kalimdor",
)
PACK_JSON = REPO / "Polestar_Nav" / "PACK.json"

# Everything the packager may read as text must be valid UTF-8.
TEXT_SUFFIXES = {".lua", ".toc", ".xml", ".txt", ".md", ".json"}


def to_ascii(data: bytes) -> bytes:
    """Escape every >= 0x80 byte as a 3-digit Lua decimal escape."""
    out = bytearray()
    for byte in data:
        if byte >= 0x80:
            out.extend(b"\\%03d" % byte)
        else:
            out.append(byte)
    return bytes(out)


def nav_files() -> list[Path]:
    files: list[Path] = []
    for folder in NAV_DIRS:
        if folder.is_dir():
            files.extend(sorted(folder.rglob("*.lua")))
    return files


def invalid_utf8_files(root: Path = REPO) -> list[Path]:
    """All shipped text files that the packager would corrupt."""
    bad: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if "translations" in path.parts:  # .pkgmeta ignores it
            continue
        try:
            path.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            bad.append(path)
    return bad


def pack_path(key: str) -> Path:
    """PACK.json keys are relative to Polestar_Nav/ for Nav/*, else to the repo."""
    if key.startswith("Nav/"):
        return REPO / "Polestar_Nav" / key
    return REPO / key


def pack_hash_state() -> tuple[dict, list[str]]:
    """Return (parsed PACK.json, keys whose hash differs from the file)."""
    data = json.loads(PACK_JSON.read_text(encoding="utf-8"))
    stale = []
    for key, expected in data.get("files", {}).items():
        path = pack_path(key)
        if not path.is_file():
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            stale.append(key)
    return data, stale


def refresh_pack_hashes() -> int:
    data, stale = pack_hash_state()
    if not stale:
        return 0
    for key in stale:
        data["files"][key] = hashlib.sha256(pack_path(key).read_bytes()).hexdigest()
    PACK_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8")
    return len(stale)


def sanitize(check_only: bool = False) -> tuple[int, int]:
    """Return (files needing work, files rewritten)."""
    needing = 0
    rewritten = 0
    for path in nav_files():
        raw = path.read_bytes()
        converted = to_ascii(raw)
        if converted == raw:
            continue
        needing += 1
        if not check_only:
            path.write_bytes(converted)
            rewritten += 1
    return needing, rewritten


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="only report; exit 1 when any file needs sanitizing")
    args = parser.parse_args()

    needing, rewritten = sanitize(check_only=args.check)
    _data, stale = pack_hash_state()
    bad = invalid_utf8_files()

    if args.check:
        print(f"nav files needing conversion: {needing}")
        print(f"PACK.json sha256 entries out of date: {len(stale)}")
        print(f"shipped text files with invalid UTF-8: {len(bad)}")
        for path in bad[:10]:
            print(f"  {path.relative_to(REPO).as_posix()}")
        if needing or stale or bad:
            raise SystemExit(1)
        print("OK: every shipped text file is valid UTF-8 and PACK.json is current")
    else:
        refreshed = refresh_pack_hashes()
        print(f"sanitized {rewritten} nav files "
              f"({needing - rewritten} already ASCII), "
              f"refreshed {refreshed} PACK.json hashes")


if __name__ == "__main__":
    main()
