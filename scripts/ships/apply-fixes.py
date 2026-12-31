"""Apply src/data/ship-fixes.json to src/data/ships.json. Safe to run twice.

Usage: python3 scripts/ships/apply-fixes.py   (run after build-ships.py)
"""
import json
import re
import unicodedata

PATH = "src/data/ships.json"
fixes = json.load(open("src/data/ship-fixes.json"))
ships = [s for s in json.load(open(PATH)) if s["id"] not in fixes["remove"]]
by_id = {s["id"]: s for s in ships}
slugs = {s["slug"] for s in ships}

added = 0
for new in fixes["add"]:
    if new["id"] in by_id:
        continue
    text = unicodedata.normalize("NFKD", f"{new['name']} {new['hull_number'] or ''}").encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    ship = {**new, "slug": slug if slug not in slugs else f"{slug}-{new['id'].lower()}"}
    slugs.add(ship["slug"])
    ships.append(ship)
    by_id[ship["id"]] = ship
    added += 1
for ship_id, hull in fixes["hull"].items():
    by_id[ship_id]["hull_number"] = hull
for ship_id, stories in fixes["stories"].items():
    if stories:
        by_id[ship_id]["stories"] = stories
    else:
        by_id[ship_id].pop("stories", None)

ships.sort(key=lambda s: s["name"])
json.dump(ships, open(PATH, "w"), separators=(",", ":"))
print(f"{added} added, {len(ships)} ships")
