"""Import the existing zhCN translation memory into the new repository.

Sources:
  * D:\\Work\\wow-addon\\Polestar_zhCN_Enhanced\\Polestar_zhCN_Enhanced
  * E:\\Games\\Wow\\_forever_\\Interface\\AddOns\\Polestar_zhCN

Output (inside the repo, CF ignores it):
  translations/zhCN/guides.json
  translations/zhCN/pack.json
  translations/zhCN/ui.json
  translations/zhCN/names.json
  translations/zhCN/meta.json
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from lua_data import (
    dump_json,
    iter_pack_entries,
    iter_quoted_entries,
    parse_enhanced_guides,
    parse_enhanced_names,
    parse_enhanced_pack,
    parse_enhanced_ui,
    parse_texts,
    read_bracket_key,
    read_string,
)

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO.parent  # workspace scratch: .upstream, .release, .update.lock
ENHANCED = Path(r"D:\Work\wow-addon\Polestar_zhCN_Enhanced\Polestar_zhCN_Enhanced")
INSTALL = Path(r"E:\Games\Wow\_forever_\Interface\AddOns")
UPSTREAM = Path(r"D:\Work\wow-addon\polestar")
OUT = REPO / "translations" / "zhCN"


def guide_id_from_path(path: Path) -> str:
    parts = path.relative_to(UPSTREAM / "guides" / "locales" / "zhCN")
    return "/".join(parts.with_suffix("").parts)


def parse_pack_locale(path: Path) -> dict[str, str]:
    return dict(iter_pack_entries(path.read_text(encoding="utf-8").splitlines()))


def parse_guide_locale(path: Path) -> dict[str, str]:
    return dict(iter_quoted_entries(path.read_text(encoding="utf-8").splitlines()))


def main() -> None:
    enhanced_guides = parse_enhanced_guides(sorted(ENHANCED.glob("Data_Texts_*.lua")))
    enhanced_pack = parse_enhanced_pack(ENHANCED / "Data_Texts_Shared.lua")
    enhanced_ui = parse_enhanced_ui(ENHANCED / "Data_UI.lua")
    enhanced_names = parse_enhanced_names(ENHANCED / "Data_Names.lua")

    official = parse_texts(INSTALL / "Polestar_zhCN" / "Texts.lua")
    official_pack = official["pack"]
    official_guides = official["guides"]

    # The enhanced pack was built to include the official texts; keep the
    # official value where the two disagree so the official wording wins.
    guides: dict[str, dict[str, str]] = {}
    for gid, values in enhanced_guides.items():
        guides[gid] = dict(values)
    for gid, values in official_guides.items():
        target = guides.setdefault(gid, {})
        for key, value in values.items():
            target.setdefault(key, value)

    pack = dict(enhanced_pack)
    for key, value in official_pack.items():
        pack.setdefault(key, value)

    # The current source key set, from the upstream checkout.  Stale keys are
    # commented out in these files and are ignored by the parser.
    source_cache = UPSTREAM / "guides" / "locales" / "zhCN"
    current_pack = parse_pack_locale(source_cache / "_pack.lua")
    current_guides: dict[str, dict[str, str]] = {}
    for path in sorted(source_cache.rglob("*.lua")):
        if path.name == "_pack.lua":
            continue
        current_guides[guide_id_from_path(path)] = parse_guide_locale(path)

    missing = []
    missing_count = 0
    for gid, values in current_guides.items():
        tm = guides.get(gid, {})
        for key in values:
            if not tm.get(key):
                missing_count += 1
                missing.append({"guide": gid, "text": key})
    missing_pack = [key for key in current_pack if not pack.get(key)]

    dump_json(OUT / "guides.json", guides)
    dump_json(OUT / "pack.json", pack)
    dump_json(OUT / "ui.json", enhanced_ui)
    dump_json(OUT / "names.json", enhanced_names)

    meta = {
        "source": {
            "enhanced": str(ENHANCED),
            "official": str(INSTALL / "Polestar_zhCN"),
            "upstream": str(UPSTREAM),
        },
        "counts": {
            "enhanced_guides": len(enhanced_guides),
            "official_guides": len(official_guides),
            "translated_guides": len(guides),
            "guide_entries": sum(len(v) for v in guides.values()),
            "current_guide_keys": sum(len(v) for v in current_guides.values()),
            "missing_current_keys": missing_count,
            "missing_pack_keys": len(missing_pack),
            "ui_entries": len(enhanced_ui),
            "name_kinds": {k: len(v) for k, v in sorted(enhanced_names.items())},
        },
        "missing_preview": missing[:40],
        "missing_pack_preview": missing_pack[:20],
    }
    dump_json(OUT / "meta.json", meta)

    print(json.dumps(meta["counts"], ensure_ascii=False, indent=2))
    if missing_count:
        print(f"WARNING: {missing_count} current guide keys are still missing")
    for item in missing[:10]:
        print(f"  {item['guide']}: {item['text'][:100]}")
    if missing_pack:
        print(f"WARNING: {len(missing_pack)} pack keys are still missing")
        for key in missing_pack[:10]:
            print(f"  {key}")


if __name__ == "__main__":
    main()
