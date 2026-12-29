#!/usr/bin/env python3
"""
Generates Dalamud's pluginmaster.json from GitHub Releases of all repositories
configured in plugins.json. Uses only Python 3 standard library modules.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS_CONFIG = ROOT / "plugins.json"
OUTPUT_FILE = ROOT / "pluginmaster.json"


def fetch_json(url: str, token: str | None) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "schallblick-DalamudPlugins-Generator/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def find_asset(release: dict, name: str) -> dict | None:
    for asset in release.get("assets", []):
        if asset.get("name", "").lower() == name.lower():
            return asset
    return None


def parse_epoch(iso_ts: str | None) -> int:
    if not iso_ts:
        return int(datetime.now(timezone.utc).timestamp())
    dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
    return int(dt.timestamp())


def build_plugin_entry(cfg: dict, token: str | None) -> dict | None:
    owner = cfg["owner"]
    repo = cfg["repo"]
    manifest_name = cfg["manifestAsset"]
    zip_name = cfg["zipAsset"]

    releases_url = f"https://api.github.com/repos/{owner}/{repo}/releases?per_page=30"
    try:
        releases = fetch_json(releases_url, token)
    except urllib.error.HTTPError as exc:
        print(f"[WARN] Could not fetch releases for {owner}/{repo}: HTTP {exc.code}", file=sys.stderr)
        return None

    if not isinstance(releases, list) or not releases:
        print(f"[WARN] No releases found for {owner}/{repo}", file=sys.stderr)
        return None

    stable_release = None
    testing_release = None
    total_downloads = 0

    for rel in releases:
        if rel.get("draft"):
            continue

        zip_asset = find_asset(rel, zip_name)
        manifest_asset = find_asset(rel, manifest_name)
        if zip_asset:
            total_downloads += int(zip_asset.get("download_count", 0))

        if not zip_asset or not manifest_asset:
            continue

        if rel.get("prerelease"):
            if testing_release is None:
                testing_release = (rel, zip_asset, manifest_asset)
        else:
            if stable_release is None:
                stable_release = (rel, zip_asset, manifest_asset)

    if stable_release is None and testing_release is None:
        print(f"[WARN] No release with both {zip_name} and {manifest_name} for {owner}/{repo}", file=sys.stderr)
        return None

    primary_rel, primary_zip, primary_manifest_asset = stable_release or testing_release
    manifest = fetch_json(primary_manifest_asset["browser_download_url"], token)
    if not isinstance(manifest, dict):
        return None

    is_testing_only = stable_release is None
    primary_epoch = parse_epoch(primary_rel.get("published_at") or primary_rel.get("created_at"))
    primary_zip_url = primary_zip["browser_download_url"]

    entry: dict = {
        "Author": manifest.get("Author", owner),
        "Name": manifest.get("Name", cfg["internalName"]),
        "InternalName": manifest.get("InternalName", cfg["internalName"]),
        "Punchline": manifest.get("Punchline", ""),
        "Description": manifest.get("Description", ""),
        "AssemblyVersion": manifest.get("AssemblyVersion", "1.0.0.0"),
        "ApplicableVersion": manifest.get("ApplicableVersion", "any"),
        "DalamudApiLevel": manifest.get("DalamudApiLevel", 15),
        "RepoUrl": manifest.get("RepoUrl", f"https://github.com/{owner}/{repo}"),
        "Tags": manifest.get("Tags", []),
        "CategoryTags": manifest.get("CategoryTags", []),
        "LoadRequiredState": manifest.get("LoadRequiredState", 0),
        "LoadSync": manifest.get("LoadSync", False),
        "CanUnloadAsync": manifest.get("CanUnloadAsync", False),
        "LoadPriority": manifest.get("LoadPriority", 0),
        "AcceptsFeedback": manifest.get("AcceptsFeedback", True),
        "IsHide": False,
        "IsTestingExclusive": is_testing_only,
        "DownloadCount": total_downloads,
        "LastUpdate": primary_epoch,
        "DownloadLinkInstall": primary_zip_url,
        "DownloadLinkUpdate": primary_zip_url,
        "DownloadLinkTesting": primary_zip_url,
    }

    if manifest.get("IconUrl"):
        entry["IconUrl"] = manifest["IconUrl"]
    if manifest.get("ImageUrls"):
        entry["ImageUrls"] = manifest["ImageUrls"]
    if primary_rel.get("body"):
        entry["Changelog"] = primary_rel["body"].strip()

    # Attach newer pre-release as Testing track when both stable and testing releases exist
    if stable_release is not None and testing_release is not None:
        test_rel, test_zip, test_manifest_asset = testing_release
        test_epoch = parse_epoch(test_rel.get("published_at") or test_rel.get("created_at"))
        if test_epoch >= primary_epoch:
            test_manifest = fetch_json(test_manifest_asset["browser_download_url"], token)
            if isinstance(test_manifest, dict):
                entry["TestingAssemblyVersion"] = test_manifest.get("AssemblyVersion", entry["AssemblyVersion"])
                entry["TestingDalamudApiLevel"] = test_manifest.get("DalamudApiLevel", entry["DalamudApiLevel"])
                entry["DownloadLinkTesting"] = test_zip["browser_download_url"]
                entry["LastUpdate"] = max(primary_epoch, test_epoch)
    elif is_testing_only:
        entry["TestingAssemblyVersion"] = entry["AssemblyVersion"]
        entry["TestingDalamudApiLevel"] = entry["DalamudApiLevel"]

    return entry


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or None
    configs = json.loads(PLUGINS_CONFIG.read_text(encoding="utf-8"))
    entries: list[dict] = []

    for cfg in configs:
        entry = build_plugin_entry(cfg, token)
        if entry is not None:
            entries.append(entry)

    entries.sort(key=lambda e: e["InternalName"].lower())
    OUTPUT_FILE.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(entries)} plugin(s) to {OUTPUT_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
