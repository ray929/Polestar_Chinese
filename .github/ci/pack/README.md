# CI packaging

`package.py` and `verify_package.py` here are **byte copies** of
`<workspace>/tools/package.py` and `tools/verify_package.py`.  The workspace
`tools/` folder is not in git, and CI only sees this repository, so the copies
live here for `.github/workflows/release.yml` to run.

Both scripts refuse to run when the copy beside them differs (the check is in
`check_ci_copy`), so a forgotten copy fails loudly instead of packaging with
stale logic.  Keep them identical when the scripts change:

```powershell
Copy-Item ..\tools\package.py  .github\ci\pack\package.py  -Force
Copy-Item ..\tools\verify_package.py .github\ci\pack\verify_package.py -Force
```

Both scripts find the repository themselves (an ancestor holding `.pkgmeta` and
`Polestar.toc`), so the same file works from `tools/` and from here; `git` is
looked up on PATH, falling back to the portable Git on this machine.

`.github/` is in `package.py`'s `SKIP_DIRS`, so nothing here ships in the zip.
