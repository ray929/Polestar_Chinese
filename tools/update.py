r"""Follow the upstream Polestar release.

Version detection comes from git, because the installed AddOns folder is our own
Chinese build and never moves on its own.  The base, however, is NOT the git
checkout: ``Polestar_Codex`` and ``Polestar_QuestDB`` are build products of
``data/`` and only exist inside the release zip, so syncing from ``addon/``
drops them and the addon then refuses to load ("Polestar_Codex is not
installed").  This script downloads the official ``Polestar-<version>.zip`` from
GitHub Releases, checks it against the release's SHA256SUMS, unpacks it into
``.upstream/<version>/``, syncs the repository from that, and replays the
patches recorded in ``docs/upstream-patches/`` (``tools\\patches.py``), so the
tree that gets built is pristine upstream code plus this pack's own edits.

Usage:
  python tools\update.py                 # newest tag -> release zip -> rebuild -> deploy
  python tools\update.py --skip-git      # keep the current checkout, use its version
  python tools\update.py --target <dir>  # another AddOns folder to deploy into
  python tools\update.py --zip <file>    # use an already downloaded release zip
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

from build import INSTALL, REPO, ROOT, UPSTREAM
from flowlock import ENV_CHILD, FlowLock, FlowLocked, LOCK_PATH

TOOLS = REPO / "tools"
CACHE = ROOT / ".upstream"
RELEASES = "https://github.com/Polestar-Guides/polestar/releases/download"


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(UPSTREAM), *args],
                          capture_output=True, text=True)


def checked_out_version() -> str:
    """The version of the upstream checkout, which is what we build against."""
    toc = UPSTREAM / "addon" / "Polestar" / "Polestar.toc"
    if not toc.is_file():
        raise SystemExit(f"upstream checkout missing: {toc}")
    text = toc.read_text(encoding="utf-8")
    match = re.search(r"^## Version:\s*(.+)$", text, re.MULTILINE)
    if not match:
        raise SystemExit(f"no ## Version in {toc}")
    return match.group(1).strip()


def newest_tag() -> str:
    """Latest upstream release tag, by version order rather than alphabetically."""
    fetched = git("fetch", "--tags")
    if fetched.returncode:
        raise SystemExit(f"git fetch --tags failed in {UPSTREAM}: "
                         f"{fetched.stderr.strip()}\n"
                         "refusing to pick the newest tag from a stale tag list")
    tags = git("tag", "-l", "v*", "--sort=-v:refname").stdout.split()
    if not tags:
        raise SystemExit(f"{UPSTREAM} has no v* tags; check its origin")
    return tags[0]


def checkout(tag: str) -> None:
    if not UPSTREAM.is_dir():
        raise SystemExit(f"upstream checkout missing: {UPSTREAM}")
    dirty = git("status", "--porcelain").stdout.strip()
    if dirty:
        raise SystemExit(f"{UPSTREAM} has local changes; commit or stash them first")
    result = git("checkout", tag)
    if result.returncode:
        raise SystemExit(result.stderr.strip())
    print(f"upstream: checked out {tag}")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def expected_sha256(tag: str, asset: str) -> str:
    """The checksum the release publishes for this asset; fail closed without it."""
    url = f"{RELEASES}/{tag}/SHA256SUMS"
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            text = response.read().decode("utf-8", "replace")
    except OSError as error:
        raise SystemExit(f"cannot read {url}: {error}\n"
                         f"refusing to use an unverified zip; retry when online")
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*") == asset:
            return parts[0].lower()
    raise SystemExit(f"{url} has no checksum for {asset}")


def release_base(tag: str, zip_path: Path | None = None) -> Path:
    """Unpack the official release zip and return the folder to sync from."""
    version = tag.lstrip("v")
    folder = CACHE / version
    if zip_path is None and (folder / ".complete").is_file():
        print(f"release: reusing {folder}")
        return folder

    CACHE.mkdir(parents=True, exist_ok=True)
    asset = f"Polestar-{version}.zip"
    if zip_path is None:
        zip_path = CACHE / asset
        if not zip_path.is_file():
            url = f"{RELEASES}/{tag}/{asset}"
            print(f"release: downloading {url}")
            try:
                urllib.request.urlretrieve(url, zip_path)
            except OSError as error:
                raise SystemExit(f"download failed: {error}\n"
                                 f"get {asset} by hand and pass --zip <file>")

    want = expected_sha256(tag, asset)
    got = sha256(zip_path)
    if want != got:
        raise SystemExit(f"{zip_path} is not the release asset: "
                         f"sha256 {got}, expected {want}")
    print(f"release: {zip_path.name} sha256 {got}")

    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(folder)
    (folder / ".complete").write_text(f"{tag} {got}\n", encoding="utf-8")
    return folder


def run(script: str, *args: str) -> None:
    env = dict(os.environ)
    env[ENV_CHILD] = "1"
    result = subprocess.run([sys.executable, str(TOOLS / script), *args], cwd=ROOT, env=env)
    if result.returncode:
        raise SystemExit(f"{script} failed")


def moved_folders() -> set[str]:
    """The sibling folders .pkgmeta lifts to the zip root."""
    meta = REPO / ".pkgmeta"
    names: set[str] = set()
    inside = False
    for line in meta.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not line[0].isspace():
            inside = stripped.startswith("move-folders:")
            continue
        if inside and ":" in stripped:
            names.add(stripped.split(":", 1)[1].strip())
    return names


def _difference(want: set[str], got: set[str]) -> str:
    bits = []
    if want - got:
        bits.append("missing " + ", ".join(sorted(want - got)))
    if got - want:
        bits.append("extra " + ", ".join(sorted(got - want)))
    return "; ".join(bits)


def check_manifest(base: Path) -> None:
    """Release zip, repository and .pkgmeta must list the same module folders.

    The independent baseline is the official release zip unpacked in ``base``;
    neither the repository (just written by sync_base from the same source) nor
    .pkgmeta (hand-maintained) can vouch for itself.
    """
    from sync_base import SKIP_LOCALES

    official = {p.name for p in base.iterdir()
                if p.is_dir() and p.name.startswith("Polestar_")
                and p.name[len("Polestar_"):] not in SKIP_LOCALES}
    repository = {p.name for p in REPO.iterdir()
                  if p.is_dir() and p.name.startswith("Polestar_")}
    moved = moved_folders()
    problems = []
    if official != repository:
        problems.append("release zip vs repository: "
                        + (_difference(official, repository) or "same"))
    if official != moved:
        problems.append(".pkgmeta move-folders vs release zip: "
                        + (_difference(official, moved) or "same"))
    if problems:
        raise SystemExit("module manifest mismatch after sync:\n  "
                         + "\n  ".join(problems)
                         + "\nfix .pkgmeta move-folders (or sync_base.py), then run again")
    print(f"manifest: {len(official)} module folders, release zip == repository == .pkgmeta")


def update(args: argparse.Namespace) -> None:
    tag = None
    if not args.skip_git:
        tag = newest_tag()
        checkout(tag)
    version = checked_out_version()
    # One version, one identity: the tag we checked out, the toc's ## Version
    # (which names the release asset) and the build must all be the same.
    if tag is not None and tag != f"v{version}":
        raise SystemExit(f"upstream tag {tag} does not match the toc version "
                         f"{version} it checks out to; refusing to continue")
    print(f"upstream: {version} at {UPSTREAM}")

    base = release_base(f"v{version}", args.zip)
    run("sync_base.py", "--source", str(base))
    check_manifest(base)
    # The base is pristine upstream code: replay this pack's own recorded edits
    # (docs/upstream-patches/, register docs/UPSTREAM-PATCHES.md) before anything
    # is built. A patch git rejects stops here, on purpose. The base is passed
    # explicitly so the applied/upstream verdict is made against the tree that
    # was actually synced, not whichever .upstream/ folder happens to be newest.
    run("patches.py", "--base", str(base))
    run("gen_zhTW.py")
    run("build.py", "--deploy-full", str(args.target))
    # Last gate: the deployed packs must load and keep every placeholder.
    run("check.py")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=INSTALL,
                        help=f"live AddOns folder to deploy into (default: {INSTALL})")
    parser.add_argument("--skip-git", action="store_true",
                        help="keep the current upstream checkout instead of moving to the newest tag")
    parser.add_argument("--zip", type=Path,
                        help="release zip to use instead of downloading it")
    args = parser.parse_args()

    # One flow at a time per workspace.  The lock lives in tools/flowlock.py so
    # build.py / gen_zhTW.py / package.py can refuse to run on the side while
    # a flow is in progress.  It is held until this process exits.
    try:
        with FlowLock():
            update(args)
    except FlowLocked as error:
        raise SystemExit(
            f"another update flow is already running ({error}); refusing to start.\n"
            f"lock file: {LOCK_PATH} (released by the OS as soon as the running "
            f"flow's process exits)"
        )


if __name__ == "__main__":
    main()
