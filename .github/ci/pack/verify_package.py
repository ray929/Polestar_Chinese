r"""Verify a downloaded CurseForge zip before telling users it is fixed.

CurseForge's GitHub auto-packager reads .lua/.toc/.xml/.txt as UTF-8 text to
expand replacement tokens.  Any file that is not valid UTF-8 is silently
rewritten with U+FFFD, which destroys Polestar's inline zlib navigation payloads
and produces "DecompressString(): internal decompression error" in game.

The decisive test is to decode every navigation payload and decompress it.  A
package is good when all of them inflate; it does not matter whether the source
.lua files are valid UTF-8 (the official package ships raw zlib bytes and is
fine, because it never passes through the packager's text rewrite).

Usage:
  python tools\verify_package.py <package.zip>
  python tools\verify_package.py <package.zip> --compare-official <official.zip>
  python tools\verify_package.py <package.zip> --compare-tag v0.3.7.2-zh.1

Exit code is 0 when the package is clean, 1 when damage is found.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import zipfile
import zlib
from pathlib import Path

def find_repo() -> Path:
    """The plugin repository, wherever this script sits (see tools/package.py)."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "Polestar_Chinese"
        if (candidate / ".pkgmeta").is_file() and (candidate / "Polestar.toc").is_file():
            return candidate
        if (parent / ".pkgmeta").is_file() and (parent / "Polestar.toc").is_file():
            return parent
    raise SystemExit(f"cannot find the Polestar_Chinese repository above {here}")


REPO = find_repo()
GIT = shutil.which("git") or r"D:\Tools\PortableGit\bin\git.exe"

REPLACEMENT = bytes.fromhex("efbfbd")
# Only navigation charts carry zlib payloads, one assignment per line.
# TravelData.lua and similar plain string tables must not be matched here.
PAYLOAD_LINE = re.compile(
    rb'data\.packed\.\w+\[\d+\]\s*=\s*\{\s*"((?:[^\r\n"\\]|\\.)*)"\s*\}')

_ESCAPES = {ord("n"): 10, ord("r"): 13, ord("t"): 9, ord("a"): 7,
            ord("b"): 8, ord("f"): 12, ord("v"): 11, ord("\\"): 92,
            ord('"'): 34, ord("'"): 39}


def read_zip(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as archive:
        return {info.filename: archive.read(info.filename)
                for info in archive.infolist() if not info.is_dir()}


def lua_bytes(body: bytes) -> bytes:
    """Decode a Lua short-string literal body into the bytes Lua would produce."""
    out = bytearray()
    i, n = 0, len(body)
    while i < n:
        c = body[i]
        if c != 0x5C:  # backslash
            out.append(c)
            i += 1
            continue
        i += 1
        if i >= n:
            out.append(0x5C)
            break
        d = body[i]
        if 0x30 <= d <= 0x39:  # \ddd, at most three digits
            j = i
            while j < n and j < i + 3 and 0x30 <= body[j] <= 0x39:
                j += 1
            out.append(int(body[i:j]))
            i = j
        elif d in _ESCAPES:
            out.append(_ESCAPES[d])
            i += 1
        else:
            out.append(d)
            i += 1
    return bytes(out)


def check_payloads(files: dict[str, bytes]) -> tuple[list[str], int, int]:
    """Inflate every navigation payload; return (problems, ok, failed)."""
    problems = []
    ok = failed = 0
    for name, data in sorted(files.items()):
        if "/Nav" not in f"/{name}" and not Path(name).name.startswith("Nav"):
            continue
        if not name.endswith(".lua"):
            continue
        bodies = PAYLOAD_LINE.findall(data)
        if not bodies:
            continue
        replacements = data.count(REPLACEMENT)
        bad_here = 0
        for body in bodies:
            raw = lua_bytes(body)
            try:
                zlib.decompress(raw)
                ok += 1
            except zlib.error:
                failed += 1
                bad_here += 1
        if bad_here:
            problems.append(
                f"{name}: {bad_here}/{len(bodies)} payloads fail to inflate"
                + (f" ({replacements:,} U+FFFD)" if replacements else ""))
    return problems, ok, failed


def compare_to_official(package: dict[str, bytes],
                        official: dict[str, bytes]) -> list[str]:
    """Flag files that are exactly a lossy UTF-8 rewrite of the official bytes."""
    replaced = [
        name for name in sorted(set(package) & set(official))
        if package[name] != official[name]
        and package[name] == official[name].decode("utf-8", errors="replace").encode("utf-8")
    ]
    if not replaced:
        return []
    return [f"{len(replaced)} file(s) are a lossy UTF-8 rewrite of the official "
            "original: " + ", ".join(replaced[:5])
            + (" ..." if len(replaced) > 5 else "")]


def same_bytes(package: bytes, blob: bytes) -> bool:
    """Equal, or equal once CRLF is folded to LF.

    The packaged tree and the git blob can differ in line endings alone: git
    keeps LF in the blob, this machine's files come out of the official zip
    with CRLF, CI checks out LF.  Nothing else may differ; damaged navigation
    payloads are caught by the inflate check whatever their line endings.
    """
    if package == blob:
        return True
    return package.replace(b"\r\n", b"\n") == blob.replace(b"\r\n", b"\n")


def moved_folders() -> list[str]:
    """The sibling folders .pkgmeta lifts to the zip root."""
    meta = REPO / ".pkgmeta"
    if not meta.is_file():
        return []
    names, inside = [], False
    for line in meta.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not line[0].isspace():
            inside = stripped.startswith("move-folders:")
            continue
        if inside and ":" in stripped:
            names.append(stripped.split(":", 1)[1].strip())
    return names


def tag_tree(tag: str) -> list[str] | None:
    """Every path in the tag's tree, or None when the tag is not here."""
    result = subprocess.run(
        [GIT, "-C", str(REPO), "ls-tree", "-r", "--name-only", tag],
        capture_output=True, text=True)
    return result.stdout.split() if result.returncode == 0 else None


def compare_to_tag(package: dict[str, bytes], tag: str) -> list[str]:
    """The zip must match the git tag in both directions.

    Content: every addon file in the zip must equal the tag's blob.  The
    repository root ships as ``Polestar/`` inside the zip (package-as), so the
    prefix comes off before the blob is looked up; the sibling folders the
    packager moves up keep their own names, which are their paths in the
    repository too.

    Presence: every .toc at the tag must be in the zip, so a whole module
    dropped by the packager cannot pass just because nothing else noticed.
    """
    tree = tag_tree(tag)
    if tree is None:
        return [f"tag {tag} is not in this repository: --compare-tag verified "
                "nothing"]

    problems = []
    mismatched = []
    for name, data in sorted(package.items()):
        if name.startswith(".") or name.startswith("translations/"):
            continue
        path = name[len("Polestar/"):] if name.startswith("Polestar/") else name
        result = subprocess.run(
            [GIT, "-C", str(REPO), "cat-file", "blob", f"{tag}:{path}"],
            capture_output=True)
        if result.returncode:
            continue  # generated by the packager, e.g. CHANGES.txt
        if not same_bytes(data, result.stdout):
            mismatched.append(name)
    if mismatched:
        problems.append(f"{len(mismatched)} file(s) differ from git tag {tag}: "
                        + ", ".join(mismatched[:5])
                        + (" ..." if len(mismatched) > 5 else ""))

    # Expected layout comes from the tag's own tree, not from .pkgmeta: every
    # .toc under a sibling module folder (Polestar_*) stays at the zip root,
    # every other .toc lives under Polestar/.  A module the packager forgot to
    # list in move-folders therefore shows up as missing at the expected path,
    # instead of being excused by the same list that misplaced it.
    expected = {path if path.split("/")[0].startswith("Polestar_") else f"Polestar/{path}"
                for path in tree if path.endswith(".toc")}
    absent = sorted(entry for entry in expected if entry not in package)
    if absent:
        problems.append(f"{len(absent)} file(s) at tag {tag} missing from the "
                        "zip: " + ", ".join(absent[:5])
                        + (" ..." if len(absent) > 5 else ""))
    return problems


def check_ci_copy(name: str) -> None:
    """The tools/ script and its CI copy must stay byte-identical.

    tools/ is not in git, so CI runs a copy under .github/ci/pack/. Editing one
    and forgetting the other would package with stale logic.
    """
    me = Path(__file__).resolve()
    ci = REPO / ".github" / "ci" / "pack" / name
    if me.parent == ci.parent or not ci.is_file():
        return
    if me.read_bytes() != ci.read_bytes():
        raise SystemExit(f"{name} differs from {ci}\n"
                         f"copy it over: Copy-Item \"{me}\" \"{ci}\" -Force")


def main() -> None:
    check_ci_copy("verify_package.py")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="downloaded CurseForge zip")
    parser.add_argument("--compare-official", type=Path,
                        help="official upstream zip for byte comparison")
    parser.add_argument("--compare-tag", metavar="TAG",
                        help="git tag the package was built from")
    args = parser.parse_args()

    if not args.package.is_file():
        raise SystemExit(f"not a file: {args.package}")
    files = read_zip(args.package)
    print(f"{args.package.name}: {len(files)} files")

    problems, ok, failed = check_payloads(files)
    print(f"navigation payloads: {ok} inflate OK, {failed} fail")
    if args.compare_official:
        problems += compare_to_official(files, read_zip(args.compare_official))
    if args.compare_tag:
        problems += compare_to_tag(files, args.compare_tag)

    if problems:
        print(f"FAILED: {len(problems)} problem(s)")
        for problem in problems[:20]:
            print(f"  - {problem}")
        if len(problems) > 20:
            print(f"  ... and {len(problems) - 20} more")
        raise SystemExit(1)
    print("OK: every navigation payload inflates; no UTF-8 replacement damage")


if __name__ == "__main__":
    main()
