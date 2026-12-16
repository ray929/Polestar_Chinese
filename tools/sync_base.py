r"""Refresh the repository from an unpacked official release.

The live AddOns folder holds our own Chinese build, so it is no longer a copy of
the official addon and cannot be used as the base.  Neither is the upstream git
checkout: ``Polestar_Codex`` and ``Polestar_QuestDB`` are build products of
``data/`` and exist only in the official release zip, while the checkout's
``addon\`` carries folders the release does not ship.  The base is therefore the
official zip unpacked under ``.upstream\<version>\`` (``update.py`` downloads
and verifies it): every shipped addon folder in that folder is copied into the
repository, which has to mirror it one folder for folder.  Folders the release
dropped are removed here, folders it added are created.  The eight non-Chinese
locale packs are skipped: the Chinese build does not carry them.  The files we
generate (Texts.lua, Names.lua and Interface.lua in Polestar_zhCN and
Polestar_zhTW) are never overwritten, and the toc title is re-applied afterwards.

Usage:
  python tools\sync_base.py --source .upstream\<version>  # required
  python tools\sync_base.py --source <dir> --dry-run
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from build import REPO, patch_toc_title

# Names of module folders this pack used to ship and dropped in some sync.
# build.py's prune_extras reads it to delete only our own stale folders from
# AddOns, never optional modules the user installed themselves.
REMOVED_LOG = REPO / "docs" / "removed-modules.txt"

SKIP_MAIN: set[str] = set()
SKIP_MODULE = {
    "Polestar_zhCN/Texts.lua",
    "Polestar_zhCN/Names.lua",
    "Polestar_zhCN/Interface.lua",
    "Polestar_zhTW/Texts.lua",
    "Polestar_zhTW/Names.lua",
    "Polestar_zhTW/Interface.lua",
}
# Locale packs the Chinese build does not ship.
SKIP_LOCALES = {"deDE", "esES", "esMX", "frFR", "koKR", "ptBR", "ruRU", "trTR"}


def copy_tree(src: Path, dest: Path, prefix: str, skip: set[str],
              dry_run: bool) -> int:
    copied = 0
    for path in sorted(src.rglob("*")):
        if not path.is_file():
            continue
        relative = f"{prefix}{path.relative_to(src).as_posix()}"
        if relative in skip:
            continue
        target = dest / path.relative_to(src)
        if not dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
        copied += 1
    return copied


def module_folders(folder: Path) -> set[str]:
    """Shipped addon folders that belong in the repository."""
    out = set()
    for path in folder.iterdir():
        if not path.is_dir() or not path.name.startswith("Polestar_"):
            continue
        if path.name[len("Polestar_"):] in SKIP_LOCALES:
            continue
        out.add(path.name)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True,
                        help="unpacked official release folder, laid out like AddOns "
                             "(e.g. .upstream\\<version>)")
    parser.add_argument("--dry-run", action="store_true", help="only report")
    args = parser.parse_args()

    if not args.source.is_dir():
        raise SystemExit(f"{args.source} is not a folder")
    if not (args.source / "Polestar").is_dir():
        raise SystemExit(f"{args.source} has no Polestar folder")

    copied = copy_tree(args.source / "Polestar", REPO, "", SKIP_MAIN,
                       args.dry_run)

    # The repository mirrors the source one folder per shipped addon, so the
    # upstream folder list decides what exists here, in both directions.
    wanted = module_folders(args.source)
    present = module_folders(REPO)
    for name in sorted(wanted):
        copied += copy_tree(args.source / name, REPO / name, f"{name}/",
                            SKIP_MODULE, args.dry_run)

    dropped = sorted(present - wanted)
    # Locale packs copied by an earlier run, or left behind by a manual sync.
    for locale in sorted(SKIP_LOCALES):
        name = f"Polestar_{locale}"
        if (REPO / name).is_dir():
            dropped.append(name)
    for name in dropped:
        if not args.dry_run:
            shutil.rmtree(REPO / name)
    if dropped and not args.dry_run:
        known = set()
        if REMOVED_LOG.is_file():
            known = {line.strip() for line in
                     REMOVED_LOG.read_text(encoding="utf-8").splitlines()
                     if line.strip()}
        known.update(dropped)
        REMOVED_LOG.parent.mkdir(parents=True, exist_ok=True)
        REMOVED_LOG.write_text("\n".join(sorted(known)) + "\n", encoding="utf-8")
    if not args.dry_run:
        patch_toc_title(REPO / "Polestar.toc")

    print(f"synced {copied} files from {args.source}"
          + (" (dry run)" if args.dry_run else ""))
    if dropped:
        verb = "would remove" if args.dry_run else "removed"
        print(f"{verb} {len(dropped)} folder(s): " + ", ".join(sorted(dropped)))
    if not wanted:
        raise SystemExit(f"no Polestar_* folders in {args.source}")


if __name__ == "__main__":
    from flowlock import run_guarded

    run_guarded(main, "sync_base.py")
