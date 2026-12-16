r"""Build the CurseForge upload zip locally, byte for byte.

Why this exists
---------------
CurseForge's GitHub auto-packager reads every .lua/.toc/.xml as UTF-8 text (to
expand ``@project-version@`` style tokens) and writes it back.  Polestar stores
raw zlib bytes inside Lua string literals in ``Polestar_Nav*/Nav*.lua``, so those
files are not valid UTF-8: the packager replaces every invalid byte with U+FFFD,
the zlib header ``78 da`` becomes ``78 ef bf bd`` and the game reports
``DecompressString(): internal decompression error``.

Uploading a zip built here skips that step: files are copied verbatim, nothing is
decoded or re-encoded.  This mirrors how the official Polestar package is
produced.

Layout produced (same as the official zip)
------------------------------------------
    Polestar/                  <- repository root, minus ignored entries
    Polestar_Codex/            <- sibling folders the packager moves up
    Polestar_Guides*/ Polestar_ItemDB/ Polestar_Nav*/
    Polestar_QuestDB/ Polestar_zhCN/ Polestar_zhTW/

Usage
-----
  python tools\package.py                    # -> .release\Polestar-<version>.zip
  python tools\package.py --out DIR          # custom directory
  python tools\package.py --name custom.zip  # custom file name
"""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

def find_repo() -> Path:
    """The plugin repository, wherever this script sits.

    ``tools/package.py`` at the repository root: the repository is itself.
    The copy CI runs from inside the repository
    (``.github/ci/pack/package.py``): the repository is an ancestor.
    """
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "Polestar_Chinese"
        if (candidate / ".pkgmeta").is_file() and (candidate / "Polestar.toc").is_file():
            return candidate
        if (parent / ".pkgmeta").is_file() and (parent / "Polestar.toc").is_file():
            return parent
    raise SystemExit(f"cannot find the Polestar_Chinese repository above {here}")


REPO = find_repo()
RELEASE = REPO.parent / ".release"
# The changelog lives beside the repository (workspace docs/), or inside it
# when the release is packaged by CI from a plain checkout.
DOCS = next((p for p in (REPO / "docs", REPO.parent / "docs") if p.is_dir()), None)

# .pkgmeta: package-as Polestar + the folders moved to the zip root.
PKG_AS = "Polestar"


def move_folders() -> list[str]:
    """The sibling folders .pkgmeta lifts to the zip root, in file order.

    Read from .pkgmeta so the packaging list and the CurseForge metadata cannot
    drift apart when upstream adds or drops an addon.
    """
    meta = REPO / ".pkgmeta"
    if not meta.is_file():
        raise SystemExit(f"missing {meta}")
    names: list[str] = []
    inside = False
    for line in meta.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not line[0].isspace():
            inside = stripped.startswith("move-folders:")
            continue
        if inside and ":" in stripped:
            names.append(stripped.split(":", 1)[1].strip())
    if not names:
        raise SystemExit(f"{meta} lists no move-folders")
    return names


MOVE_FOLDERS = move_folders()

# Directories dropped at the repository root (.pkgmeta ignore + VCS/agent data).
SKIP_DIRS = {
    ".git",
    ".github",
    ".trae",
    ".vscode",
    ".codebuddy",
    ".workbuddy",
    ".temp",
    ".test",
    ".release",
    "__pycache__",
    "translations",  # .pkgmeta ignore
    "docs",          # .pkgmeta ignore
    "tools",         # .pkgmeta ignore
}
# Files dropped at the repository root.
SKIP_FILES = {
    ".pkgmeta",
    ".gitignore",
    ".gitattributes",
    "README.md",       # .pkgmeta ignore
    "THIRD_PARTY.md",  # .pkgmeta ignore
    "Thumbs.db",
    ".DS_Store",
}
# Junk filtered everywhere.
SKIP_ANY = {"Thumbs.db", ".DS_Store"}
SKIP_ANY_SUFFIX = {".tmp"}


def read_version() -> str:
    toc = (REPO / f"{PKG_AS}.toc").read_text(encoding="utf-8")
    match = re.search(r"^##\s*Version:\s*(\S+)", toc, re.M)
    return match.group(1) if match else "unversioned"


def addons() -> list[tuple[Path, str]]:
    """(source directory, prefix inside the zip) for every shipped addon."""
    return [(REPO, f"{PKG_AS}/")] + [(REPO / name, f"{name}/") for name in MOVE_FOLDERS]


def iter_files() -> list[tuple[Path, str]]:
    out: list[tuple[Path, str]] = []
    for root, prefix in addons():
        if not root.is_dir():
            raise SystemExit(f"missing folder: {root}")
        is_repo_root = root == REPO
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            parts = rel.parts
            if path.name in SKIP_ANY or path.suffix.lower() in SKIP_ANY_SUFFIX:
                continue
            # Skip agent/VCS output at any depth, not only at the root.
            if any(part in SKIP_DIRS for part in parts[:-1]):
                continue
            # move-folders: these ship from the zip root, not from inside Polestar/.
            if is_repo_root and parts[0] in MOVE_FOLDERS:
                continue
            if is_repo_root and len(parts) == 1 and parts[0] in SKIP_FILES:
                continue
            out.append((path, prefix + rel.as_posix()))
    return out


def check_ci_copy(name: str) -> None:
    """The tools/ script and its CI copy must stay byte-identical.

    CI runs .github/ci/pack/package.py, not tools/package.py.  Editing one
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
    check_ci_copy("package.py")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default=str(RELEASE), help="output directory")
    parser.add_argument("--name", help="output file name (default: Polestar-<version>.zip)")
    args = parser.parse_args()

    version = read_version()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / (args.name or f"{PKG_AS}-v{version}.zip")

    files = iter_files()
    raw = sum(p.stat().st_size for p, _ in files)

    counts: dict[str, int] = {}
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path, arcname in files:
            zf.write(path, arcname)  # verbatim bytes, no decode/encode
            top = arcname.split("/")[0]
            counts[top] = counts.get(top, 0) + 1

    size = target.stat().st_size
    print(f"wrote {target}")
    print(f"  version {version} | {len(files)} files | {raw / 2**20:.1f} MiB raw"
          f" -> {size / 2**20:.1f} MiB zip")
    for name in sorted(counts):
        print(f"  {name:30s} {counts[name]:4d}")

    # A changelog is expected for every release: docs/changelog/<tag>.md, where
    # <tag> is the file name without the Polestar- prefix, e.g. v0.3.7.2-zh.2.
    tag = target.stem[len(PKG_AS) + 1:] if target.stem.startswith(f"{PKG_AS}-") else target.stem
    changelog = DOCS / "changelog" / f"{tag}.md" if DOCS else None
    if changelog and changelog.is_file():
        copy = out_dir / f"{target.stem}-changelog.txt"
        copy.write_bytes(changelog.read_bytes())
        print(f"changelog: {copy}")
    elif changelog:
        print(f"changelog: MISSING -> write {changelog}")
    else:
        print("changelog: MISSING -> no docs/ folder in this checkout")

    print("\nUpload this file at https://www.curseforge.com/wow/addons/polestar/files")


if __name__ == "__main__":
    try:
        from flowlock import run_guarded
    except ImportError:
        # CI's copy (.github/ci/pack/package.py) has no flowlock.py beside it.
        main()
    else:
        run_guarded(main, "package.py")
