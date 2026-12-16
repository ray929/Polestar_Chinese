r"""Replay this pack's recorded edits to upstream code.

The repository mirrors the official release one folder per addon, so
``tools\\sync_base.py`` overwrites every module we ship.  Any edit we make to
upstream code therefore cannot live in the tree itself: it lives as a ``git
diff`` under ``docs/upstream-patches/`` and is replayed here, right after the
sync.  The pristine base is the input, the patched tree is what gets built,
checked, packaged and deployed.  ``docs/UPSTREAM-PATCHES.md`` is the register
that says why each patch exists.

Each patch is an ordinary patch taken inside the plugin repository:
``git -C Polestar_Chinese diff -- <file>``.  Three outcomes per patch:

  applied    the patch went in now.
  already    ``--reverse --check`` passes: the change is already in the file,
             which after a sync means upstream has fixed it.  Delete the patch
             file and mark the entry FIXED-UPSTREAM in the register.
  FAILED     neither direction applies: upstream moved the code under the
             patch.  Redo the edit by hand on the new code, regenerate the
             patch, and update the register's "upstream text" column.

Usage:
  python tools\\patches.py            # apply every patch (tools/update.py runs this)
  python tools\\patches.py --check    # report only, change nothing
  python tools\\patches.py --base .upstream\\<version>   # base to compare against
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
from pathlib import Path

from build import REPO, ROOT

PATCHES = REPO / "docs" / "upstream-patches"
REGISTER = REPO / "docs" / "UPSTREAM-PATCHES.md"
BASES = ROOT / ".upstream"
GIT = shutil.which("git") or r"D:\Tools\PortableGit\bin\git.exe"


def git_apply(patch: Path, *flags: str) -> subprocess.CompletedProcess:
    return subprocess.run([GIT, "apply", *flags, str(patch)],
                          cwd=REPO, capture_output=True, text=True)


def touched(patch: Path) -> str:
    """The files a patch edits, as its +++ b/ lines name them."""
    names = []
    for line in patch.read_text(encoding="utf-8").splitlines():
        if line.startswith("+++ b/"):
            name = line[6:].strip()
            if name != "/dev/null" and name not in names:
                names.append(name)
    return ", ".join(names) if names else "?"


def version_key(name: str) -> tuple[int, ...]:
    return tuple(int(part) if part.isdigit() else 0
                 for part in re.split(r"[._-]", name))


def base_root(explicit: Path | None = None) -> Path | None:
    """The pristine upstream tree being compared against.

    ``update.py`` passes the very folder it just synced from (``--base``);
    that is the only base that makes the applied/upstream verdict meaningful.
    Run by hand without --base, fall back to the newest unpacked release.
    """
    if explicit is not None:
        if not (explicit / "Polestar" / "Polestar.toc").is_file():
            raise SystemExit(f"--base {explicit} has no Polestar/Polestar.toc")
        return explicit
    if not BASES.is_dir():
        return None
    candidates = [d for d in BASES.iterdir()
                  if d.is_dir() and (d / "Polestar" / "Polestar.toc").is_file()]
    return max(candidates, key=lambda d: version_key(d.name)) if candidates else None


def base_file(name: str, root: Path | None) -> Path | None:
    """The pristine upstream copy of a repository file, if unpacked."""
    if root is None:
        return None
    for candidate in (root / name, root / "Polestar" / name):
        if candidate.is_file():
            return candidate
    return None


def same_text(a: Path, b: Path) -> bool:
    """Equal once CRLF is folded to LF: the official zip arrives with CRLF."""
    return (a.read_bytes().replace(b"\r\n", b"\n")
            == b.read_bytes().replace(b"\r\n", b"\n"))


def patch_state(patch: Path, root: Path | None) -> str:
    """Why a patch no longer applies forward.

    ``upstream``  every file it edits is still identical to the pristine base
                  (.upstream/<version>/): the sync brought the change in, so the
                  patch is redundant.
    ``applied``   a file differs from the base: this tree already carries our
                  edit (any checkout, or a previous replay). Nothing to do.
    ``unknown``   no unpacked base to compare with. Say so, instead of advising
                  a deletion that would lose a patch the next sync still needs.
    """
    names = [n for n in touched(patch).split(", ") if n != "?"]
    copies = [(name, base_file(name, root)) for name in names]
    if not copies or any(path is None for _, path in copies):
        return "unknown"
    if all(same_text(REPO / name, path) for name, path in copies):
        return "upstream"
    return "applied"


def register_rows() -> list[tuple[str, str]] | None:
    """(patch file name, status) for every row of the register table."""
    if not REGISTER.is_file():
        return None
    rows = []
    for line in REGISTER.read_text(encoding="utf-8").splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        match = re.search(r"docs/upstream-patches/([0-9A-Za-z._-]+\.patch)", cells[1])
        if not match:
            continue
        rows.append((match.group(1), cells[4]))
    return rows


def register_problems(patch_files: list[Path]) -> list[str]:
    """The register and docs/upstream-patches/ must list the same patches."""
    rows = register_rows()
    if rows is None:
        return [f"{REGISTER.relative_to(ROOT)} is missing"]
    problems = []
    on_disk = {p.name for p in patch_files}
    listed = {name: status for name, status in rows}
    for name, status in rows:
        if status.startswith("ACTIVE") and name not in on_disk:
            problems.append(f"{name}: ACTIVE in {REGISTER.name} but the patch file is missing")
        elif status.startswith("FIXED-UPSTREAM") and name in on_disk:
            problems.append(f"{name}: FIXED-UPSTREAM in {REGISTER.name} but the patch file still exists")
        elif not status.startswith(("ACTIVE", "FIXED-UPSTREAM")):
            problems.append(f"{name}: status '{status}' in {REGISTER.name} is not ACTIVE or FIXED-UPSTREAM")
    for name in sorted(on_disk):
        if name not in listed:
            problems.append(f"{name}: patch file has no row in {REGISTER.name}")
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="only report, apply nothing")
    parser.add_argument("--base", type=Path, default=None,
                        help="pristine upstream tree this replay is compared against "
                             "(update.py passes the synced .upstream\\<version>); "
                             "default: newest under .upstream\\")
    args = parser.parse_args()

    patch_files = (sorted(p for p in PATCHES.glob("*.patch") if p.is_file())
                   if PATCHES.is_dir() else [])
    # The register is the authority on why each patch exists; a missing file,
    # a stale row or an unlisted patch must stop the replay before it starts.
    problems = register_problems(patch_files)
    if problems:
        for problem in problems:
            print(f"  register: {problem}")
        raise SystemExit(f"patches: {len(problems)} register problem(s) in "
                         f"{REGISTER.relative_to(ROOT)}; fix them first")
    if not patch_files:
        print(f"patches: none recorded ({REGISTER.relative_to(ROOT)})")
        return
    root = base_root(args.base)

    failed = []
    for patch in patch_files:
        files = touched(patch)
        if git_apply(patch, "--check").returncode == 0:
            if args.check:
                print(f"  {patch.name}  ready ({files})")
                continue
            result = git_apply(patch)
            if result.returncode:
                print(f"  {patch.name}  FAILED to apply ({files})")
                print("    " + result.stderr.strip().replace("\n", "\n    "))
                failed.append(patch)
            else:
                print(f"  {patch.name}  applied ({files})")
        elif git_apply(patch, "--check", "--reverse").returncode == 0:
            state = patch_state(patch, root)
            if state == "upstream":
                print(f"  {patch.name}  already in upstream ({files})"
                      " -> delete the patch, mark FIXED-UPSTREAM in "
                      f"{REGISTER.name}")
            elif state == "applied":
                print(f"  {patch.name}  already applied to this tree ({files})"
                      " -> nothing to do")
            else:
                print(f"  {patch.name}  already applied, or fixed upstream "
                      f"({files}): no .upstream/ base to compare with -> keep "
                      "the patch; update.py replays it on the pristine base and "
                      "tells which one it is")
        else:
            print(f"  {patch.name}  FAILED ({files}): upstream moved the code "
                  "under it; redo the edit by hand and regenerate the patch")
            probe = git_apply(patch, "--check")
            print("    " + probe.stderr.strip().replace("\n", "\n    "))
            failed.append(patch)

    print(f"patches: {len(patch_files)} recorded, "
          f"{len(patch_files) - len(failed)} fine, {len(failed)} to fix"
          + (" (check only, nothing applied)" if args.check else ""))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    from flowlock import run_guarded

    run_guarded(main, "patches.py")
