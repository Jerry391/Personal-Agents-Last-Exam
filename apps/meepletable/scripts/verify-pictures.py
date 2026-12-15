#!/usr/bin/env python3
"""Verify the shipped pictures against assets/pictures-manifest.json.

Only openly licensed pictures ship: the 3 Wikimedia Commons cafe
photographs. Game box art carried no open licence and was removed
(2026-12-15); this script fails if any game picture, box-art asset or
unlicensed manifest entry reappears, and checks each cafe file's bytes
and SHA-256 against the manifest.
"""
import hashlib
import json
import os
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
manifest = json.load(open(os.path.join(APP, "assets/pictures-manifest.json"), encoding="utf-8"))
problems = []
if manifest.get("box_art"):
    problems.append("manifest still lists box_art entries")
for entry in manifest["pictures"]:
    if entry["kind"] != "cafe" or "CC BY" not in entry["license_basis"] or not entry.get("credit"):
        problems.append(f"unlicensed or uncredited picture entry: {entry['file']}")
    path = os.path.join(APP, entry["file"])
    if not os.path.exists(path):
        problems.append(f"missing file: {entry['file']}")
        continue
    data = open(path, "rb").read()
    if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        problems.append(f"bytes/sha256 mismatch: {entry['file']}")
for rel in ("gui/public/pictures/games", "assets/box-art"):
    folder = os.path.join(APP, rel)
    if os.path.isdir(folder) and os.listdir(folder):
        problems.append(f"removed picture folder is back: {rel}")
catalog = json.load(open(os.path.join(APP, "gui/public/catalog.json"), encoding="utf-8"))
if catalog.get("games"):
    problems.append("gui/public/catalog.json still lists game pictures")
if problems:
    print("\n".join(problems))
    sys.exit(1)
print(f"pictures ok: {len(manifest['pictures'])} openly licensed cafe photographs, no game pictures")
