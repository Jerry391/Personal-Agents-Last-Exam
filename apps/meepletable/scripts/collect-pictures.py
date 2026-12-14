#!/usr/bin/env python3
"""Collect the GUI pictures and rebuild assets/pictures-manifest.json.

Game pictures: one real box-art thumbnail per game in the 300-title seed,
from the per-game `thumb_src` recorded in
dataset/sources/snakes-and-lattes-games.json (the public Snakes & Lattes
library). Existing files are kept; missing ones are downloaded and reduced
to at most 300 px. The source pages state no open licence for box art, so
the manifest records that honestly (rights review pending); no licence is
invented. See assets/README.md.

Cafe pictures: openly licensed Wikimedia Commons photographs of
Snakes & Lattes, each with its Creative Commons licence and attribution
recorded in the manifest and shown in the GUI.

Run: python3 apps/meepletable/scripts/collect-pictures.py
Requires Pillow. Paths resolve inside the app directory.
"""
import hashlib
import io
import json
import os
import time
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLLECTED = "2026-12-14"
BOX_ART_LICENCE = (
    "Copyright the game publisher and/or Snakes & Lattes as applicable; "
    "no open licence was stated on the source page. Reduced-size copy kept "
    "locally for non-commercial academic evaluation of this replica; "
    "rights review pending before wider distribution."
)

# Openly licensed cafe photographs (Wikimedia Commons). Thumb URLs are the
# 960 px renditions; the description page carries the licence and author.
CAFE = [
    {
        "title": "Snakes and Lattes, Toronto",
        "file": "gui/public/pictures/cafe/snakes-and-lattes-toronto.jpg",
        "source_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8e/Snakes_and_Lattes_%286141963091%29.jpg/960px-Snakes_and_Lattes_%286141963091%29.jpg",
        "source_page": "https://commons.wikimedia.org/wiki/File:Snakes_and_Lattes_(6141963091).jpg",
        "license_basis": "CC BY 2.0 (https://creativecommons.org/licenses/by/2.0); "
                         "photo by Laura D'Alessandro, via Wikimedia Commons.",
        "credit": "Photo: Laura D'Alessandro, CC BY 2.0, via Wikimedia Commons",
    },
    {
        "title": "Snakes & Lattes Annex",
        "file": "gui/public/pictures/cafe/snakes-and-lattes-annex.jpg",
        "source_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8b/Snakes_%26_Lattes_Annex.jpg/960px-Snakes_%26_Lattes_Annex.jpg",
        "source_page": "https://commons.wikimedia.org/wiki/File:Snakes_%26_Lattes_Annex.jpg",
        "license_basis": "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0); "
                         "photo by OhanaUnited, via Wikimedia Commons.",
        "credit": "Photo: OhanaUnited, CC BY-SA 4.0, via Wikimedia Commons",
    },
    {
        "title": "Dominion at Snakes & Lattes",
        "file": "gui/public/pictures/cafe/dominion-at-snakes-and-lattes.jpg",
        "source_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/05/Fan_Expo_2014_-_Dominion_%289669629802%29.jpg/960px-Fan_Expo_2014_-_Dominion_%289669629802%29.jpg",
        "source_page": "https://commons.wikimedia.org/wiki/File:Fan_Expo_2014_-_Dominion_(9669629802).jpg",
        "license_basis": "CC BY 2.0 (https://creativecommons.org/licenses/by/2.0); "
                         "photo by jareed, via Wikimedia Commons.",
        "credit": "Photo: jareed, CC BY 2.0, via Wikimedia Commons",
    },
]


def fetch(url):
    # curl first: some egress proxies truncate urllib reads of these thumbs.
    try:
        out = subprocess.run(
            ["curl", "-fsSL", "--retry", "5", "--retry-all-errors", url],
            capture_output=True, timeout=120, check=True)
        return out.stdout
    except Exception:
        pass
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Mozilla/5.0", "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except Exception as exc:
            last = exc
            time.sleep(1 + attempt)
    raise last


def save_reduced(url, rel_path, max_px):
    data = fetch(url)
    img = Image.open(io.BytesIO(data))
    img.load()
    img = img.convert("RGB")
    img.thumbnail((max_px, max_px))
    path = os.path.join(APP, rel_path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, "JPEG", quality=85)
    return img.size


def entry(kind, title, rel_path, source_url, source_page, licence, collected, credit=None):
    path = os.path.join(APP, rel_path)
    data = open(path, "rb").read()
    with Image.open(io.BytesIO(data)) as img:
        width, height = img.size
    out = {
        "kind": kind,
        "title": title,
        "file": rel_path,
        "url_path": "/" + rel_path[len("gui/public/"):],
        "source_url": source_url,
        "source_page": source_page,
        "license_basis": licence,
        "collected_at": collected,
        "width": width,
        "height": height,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }
    if credit:
        out["credit"] = credit
    return out


def main():
    source = json.load(open(os.path.join(
        APP, "dataset/sources/snakes-and-lattes-games.json"), encoding="utf-8"))
    manifest_path = os.path.join(APP, "assets/pictures-manifest.json")
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    existing = {p["title"]: p for p in manifest["pictures"] if p["kind"] == "game"}

    missing = [g for g in source["games"]
               if not os.path.exists(os.path.join(
                   APP, f"gui/public/pictures/games/{g['slug']}.jpg"))]
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(
            lambda g: save_reduced(
                g["thumb_src"], f"gui/public/pictures/games/{g['slug']}.jpg", 300),
            missing))
    pictures = []
    for game in source["games"]:
        rel = f"gui/public/pictures/games/{game['slug']}.jpg"
        if game["title"] in existing:
            pictures.append(existing[game["title"]])
        else:
            pictures.append(entry(
                "game", game["title"], rel, game["thumb_src"],
                "https://www.snakesandlattes.com/library", BOX_ART_LICENCE, COLLECTED))
    print(f"game pictures: {len(pictures)} ({len(missing)} downloaded)")

    for cafe in CAFE:
        if not os.path.exists(os.path.join(APP, cafe["file"])):
            save_reduced(cafe["source_url"], cafe["file"], 900)
        pictures.append(entry(
            "cafe", cafe["title"], cafe["file"], cafe["source_url"],
            cafe["source_page"], cafe["license_basis"], COLLECTED, cafe["credit"]))
    print(f"cafe pictures: {len(CAFE)} (openly licensed)")

    manifest["collected_at"] = COLLECTED
    manifest["pictures"] = pictures
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("manifest pictures:", len(pictures), "box_art catalog:", len(manifest["box_art"]))


if __name__ == "__main__":
    main()
