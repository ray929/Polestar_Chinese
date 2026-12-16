"""Generate the traditional-Chinese base translation from the official packs.

Input:
  * the upstream zhTW guide locale files (official translations, many empty)
  * translations/zhCN/ (the completed simplified translation, via build.load_locale_data)
  * the upstream zhCN and zhTW name packs and Locales/zhCN.lua

Output (merged by tools/build.py, the handwritten files win over base/):
  translations/zhTW/base/guides.json
  translations/zhTW/base/pack.json
  translations/zhTW/base/ui.json
  translations/zhTW/base/names.json

Every string that the official zhTW translation already has is kept as it is.
The gaps are machine-converted from the simplified translation (OpenCC s2twp)
and then run through translations/zhTW/terms.json, a longest-first list of
whole-word fixes for the names that differ between the two clients
(奧格瑞瑪 → 奧格瑪, 潛行者 → 盜賊, ...).  Add fixes there, not here.

Requires `pip install opencc-python-reimplemented`.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

TOKEN = re.compile(r"\{(\w+):(\d+)\}")

from opencc import OpenCC

from build import (
    ADDON,
    GUIDE_LOCALES,
    TRANS,
    load_json,
    load_locale_data,
    official_texts,
    parse_names,
    parse_ui,
    source_guides,
)
from lua_data import dump_json, iter_quoted_entries

OUT = TRANS / "zhTW" / "base"


def main() -> None:
    cn = load_locale_data("zhCN")
    tw_guides, tw_pack = official_texts("zhTW")
    cn_guides = cn["guides"]
    cn_pack = cn["pack"]
    # The memory predates the 0.3.6 reflowing of long guide lines, so the
    # official zhCN pack covers most of the keys it no longer matches.
    cn_official_guides, cn_official_pack = official_texts("zhCN")
    for gid, values in cn_official_guides.items():
        slot = cn_guides.setdefault(gid, {})
        for key, value in values.items():
            if not value.strip() or value.strip() == key.strip():
                continue
            current = slot.get(key, "")
            if not current.strip() or current.strip() == key.strip():
                slot[key] = value
    for key, value in cn_official_pack.items():
        if not value.strip() or value.strip() == key.strip():
            continue
        current = cn_pack.get(key, "")
        if not current.strip() or current.strip() == key.strip():
            cn_pack[key] = value

    terms = load_json(TRANS / "zhTW" / "terms.json", {})
    ordered = sorted(terms.items(), key=lambda item: len(item[0]), reverse=True)
    cc = OpenCC("s2twp")
    cache: dict[str, str] = {}

    def convert(text: str) -> str:
        converted = cache.get(text)
        if converted is None:
            converted = cc.convert(text)
            for old, new in ordered:
                converted = converted.replace(old, new)
            cache[text] = converted
        return converted

    def pick(key: str, official: str, simplified: str) -> str:
        # The official pack sometimes carries the English text unchanged, and
        # sometimes drops a {npc:...} placeholder the English line has; neither
        # is a usable translation, so both fall through to the simplified one.
        need = Counter(TOKEN.findall(key))
        if official.strip() and official.strip() != key.strip():
            if not (need - Counter(TOKEN.findall(official))):
                return official
        if simplified.strip() and simplified.strip() != key.strip():
            return convert(simplified)
        return official

    guides: dict[str, dict[str, str]] = {}
    missing = 0
    guides_keys, pack_keys = source_guides("zhTW")
    for gid in sorted(guides_keys):
        official = tw_guides.get(gid, {})
        simplified = cn_guides.get(gid, {})
        values: dict[str, str] = {}
        for key in guides_keys[gid]:
            value = pick(key, official.get(key, ""), simplified.get(key, ""))
            if value:
                values[key] = value
            else:
                missing += 1
        if values:
            guides[gid] = values
    pack = {}
    for key in pack_keys:
        value = pick(key, tw_pack.get(key, ""), cn_pack.get(key, ""))
        if value:
            pack[key] = value

    cn_ui, _ = parse_ui(ADDON / "Polestar_zhCN" / "Interface.lua")
    for key, value in cn["ui"].items():
        if value.strip() and key not in cn_ui:
            cn_ui[key] = value
    ui = {key: convert(value) for key, value in cn_ui.items() if value.strip()}
    # Forced interface strings are written in Simplified for zhCN, so hand the
    # traditional build the converted text; {version} stays untouched.
    ui_override = {key: convert(value) for key, value in cn.get("ui_override", {}).items()
                   if value.strip()}

    _, cn_names = parse_names(ADDON / "Polestar_zhCN" / "Names.lua")
    cjk = re.compile(r"[\u4e00-\u9fff]")
    for kind, values in cn["names"].items():
        target = cn_names.setdefault(kind, {})
        for raw_id, name in values.items():
            name_id = int(raw_id)
            if not name.strip():
                continue
            existing = target.get(name_id)
            if existing is None:
                target[name_id] = name
            elif not cjk.search(existing) and cjk.search(name):
                # No Chinese upstream: ours is the only name there is.
                target[name_id] = name
    names = {
        kind: {str(i): convert(name) for i, name in sorted(values.items())}
        for kind, values in cn_names.items()
    }

    dump_json(OUT / "guides.json", guides)
    dump_json(OUT / "pack.json", pack)
    dump_json(OUT / "ui.json", ui)
    if ui_override:
        dump_json(OUT / "ui_override.json", ui_override)
    else:
        (OUT / "ui_override.json").unlink(missing_ok=True)
    dump_json(OUT / "names.json", names)

    print(f"zhTW base: {len(guides)} guides, {sum(len(v) for v in guides.values())} entries"
          + (f", {missing} MISSING" if missing else ", nothing missing"))
    print(f"zhTW base: {len(pack)} pack strings, {len(ui)} ui strings, "
          f"{len(ui_override)} forced ui strings, "
          f"{sum(len(v) for v in names.values())} names")


if __name__ == "__main__":
    from flowlock import run_guarded
    run_guarded(main, "gen_zhTW.py")
