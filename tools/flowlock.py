r"""Single-instance lock for the follow-upstream flow.

``tools\update.py`` holds this lock for its whole run (git checkout -> release
zip -> sync_base -> patches -> gen_zhTW -> build --deploy-full).  A second copy
started while one is running exits immediately instead of racing it: two flows
at once interleave the upstream checkout, the repository sync and the deploy,
and a half-synced tree can then be committed or packaged.

The same lock also guards the scripts that write into (or deploy from) the
workspace when they are run on their own (``build.py``, ``gen_zhTW.py``,
``package.py``): while a flow is running they refuse to start.  The scripts
``update.py`` runs itself are told they are inside the flow through the
``POLESTAR_FLOW_CHILD`` environment variable, so they do not deadlock on the
lock their parent already holds.

Locking mechanism: an exclusive lock on one byte of ``<workspace>/.update.lock``
(``msvcrt.locking`` on Windows, ``flock`` elsewhere).  The OS releases it when
the process ends for any reason, so a crashed flow never leaves a stale lock
to delete by hand; the file body only records which pid took it and when.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

if os.name == "nt":
    import msvcrt
else:
    import fcntl

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO.parent  # the workspace folder beside the repository
LOCK_PATH = ROOT / ".update.lock"
ENV_CHILD = "POLESTAR_FLOW_CHILD"


class FlowLocked(RuntimeError):
    """Another process (or another open of this one) holds the lock."""


class FlowLock:
    """Exclusive, non-blocking, process-lifetime lock on ``LOCK_PATH``."""

    def __init__(self, path: Path = LOCK_PATH):
        self.path = path
        self.handle = None

    def acquire(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle = open(self.path, "a+b")
        if os.name == "nt":
            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b"\n")
                handle.flush()
        try:
            self._try_lock(handle)
        except OSError:
            # The locked byte cannot be read by others, so the holder note
            # starts at offset 1; if even that is unreadable, stay generic.
            try:
                handle.seek(1)
                holder = handle.read(400).decode("utf-8", "replace").strip()
            except OSError:
                holder = ""
            handle.close()
            raise FlowLocked(holder or "another process holds the lock")
        # Byte 0 stays the locked byte; the holder note lives from offset 1 on.
        handle.seek(1)
        handle.truncate(1)
        handle.write(
            f"pid {os.getpid()} since {time.strftime('%Y-%m-%d %H:%M:%S')}\n".encode("utf-8")
        )
        handle.flush()
        self.handle = handle

    @staticmethod
    def _try_lock(handle) -> None:
        if os.name == "nt":
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)

    def release(self) -> None:
        handle, self.handle = self.handle, None
        if handle is None:
            return
        try:
            if os.name == "nt":
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()

    def __enter__(self) -> "FlowLock":
        self.acquire()
        return self

    def __exit__(self, *exc) -> bool:
        self.release()
        return False


def run_guarded(func, what: str) -> None:
    """Run ``func`` under the flow lock unless already inside the flow."""
    if os.environ.get(ENV_CHILD):
        func()
        return
    try:
        with FlowLock():
            func()
    except FlowLocked as error:
        raise SystemExit(
            f"{what}: another Polestar update flow is running ({error}); "
            f"wait for it to finish and try again"
        )