"""Translation units: one per distinct English string, with every game key that uses it.

data/bg.json and data/dialogue_static.json (the game's own text, never shipped) -> data/units.json
Unit id = first 10 hex of sha1(English). Keys are "bg:<table>/<row>" (or "bg:<table>/<row>[i]" for list
items) and "dlg:<dialogue key>".
"""
import hashlib, json, sys
from tools.paths import DATA_DIR

TABLE_ORDER = [
    "Addon_type_name_DT", "Weapon_name_DT", "Map_name_DT", "Tag_name_DT", "Stat_icon_name_DT",
    "Addon_tag_DT", "Avatar_name_DT", "Meta_upgrade_name_DT", "Relic_name_DT", "SoulCode_name_DT",
    "Addon_name_DT", "Weapon_upgradeName_DT", "GM_coworker_name_DT", "GM_enemy_name_DT",
    "GM_target_info_name_DT", "GM_mail_name_DT",
    "Tag_description_DT", "Dictionary_DT", "Stat_icon_description_DT", "Addon_hacker_tooltip_DT",
    "Weapon_info_DT", "Weapon_tooltip_description_DT", "Addon_description_DT", "Addon_tooltip_description_DT",
    "Weapon_upgradeDescription_DT", "Relic_description_DT", "Relic_sub_descripition", "SoulCode_description_DT",
    "SoulGem_description_DT", "Meta_upgrade_description_DT", "Avatar_description_DT", "Avatar_gain_condition_DT",
    "Map_description_DT", "Security_system_text_DT", "System_text_DT", "LoadingPage_tips_DT", "Loading_comment_DT",
    "NPC_comment_DT", "Boss_introduce_DT", "GM_coworker_content_DT", "GM_enemy_content_DT",
    "GM_target_info_content_DT", "GM_mail_content_DT",
]


def uid(en: str) -> str:
    return hashlib.sha1(en.encode("utf-8")).hexdigest()[:10]


def build():
    bg = json.loads((DATA_DIR / "bg.json").read_text(encoding="utf-8"))
    dl = json.loads((DATA_DIR / "dialogue_static.json").read_text(encoding="utf-8"))
    units = {}

    def add(en, key, ko, group, extra=None):
        if not en or not en.strip():
            return
        u = units.setdefault(uid(en), {"en": en, "keys": [], "ko": ko, "group": group})
        u["keys"].append(key)
        if extra and "speaker" not in u:
            u.update(extra)

    order = {t: i for i, t in enumerate(TABLE_ORDER)}
    for key in sorted(bg, key=lambda k: (order.get(k.split("/")[0], 999), k)):
        row = bg[key]
        table = key.split("/")[0]
        en, ko = row["en"], row.get("ko")
        if isinstance(en, list):
            for i, item in enumerate(en):
                add(item, f"bg:{key}[{i}]", ko[i] if isinstance(ko, list) and i < len(ko) else None, table)
        else:
            add(en, f"bg:{key}", ko, table)
    for key in sorted(dl, key=lambda k: (dl[k].get("db", ""), dl[k].get("conv", ""), dl[k].get("id", 0), k)):
        row = dl[key]
        group = "actor" if key.startswith("actor/") else "dlg:" + row.get("conv", "")
        add(row["en"], f"dlg:{key}", row.get("ko"), group, {"speaker": row.get("speaker")} if row.get("speaker") else None)
    (DATA_DIR / "units.json").write_text(json.dumps(units, ensure_ascii=False, indent=1), encoding="utf-8")
    return units


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    u = build()
    print(len(u), "units")
