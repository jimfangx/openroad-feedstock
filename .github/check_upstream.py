#!/usr/bin/env python3
"""Bump recipe/recipe.yaml to the newest OpenROAD quarterly release tag, if there is one.

OpenROAD tags releases quarterly (26Q1, 26Q2, ...). Each release pins the OR-Tools, CUDD
and LEMON versions it builds against in etc/DependencyInstaller.sh, so a bump also updates
those (and the OR-Tools download checksum) from the new tag.

Run nightly by .github/workflows/check-upstream.yml. Uses only the Python standard
library. Writes `updated` and `version` to $GITHUB_OUTPUT when run in GitHub Actions.
"""

import hashlib
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

UPSTREAM_REPO = "The-OpenROAD-Project/OpenROAD"
TAG_PATTERN = re.compile(r"^(\d{2})Q([1-4])$")
DEPENDENCY_INSTALLER = "https://raw.githubusercontent.com/" + UPSTREAM_REPO + "/{tag}/etc/DependencyInstaller.sh"
ORTOOLS_URL = (
    "https://github.com/google/or-tools/releases/download/v{big}/"
    "or-tools_amd64_almalinux-9_cpp_v{big}.{build}.tar.gz"
)
RECIPE = Path(__file__).resolve().parents[1] / "recipe" / "recipe.yaml"


def fetch(url: str, api: bool = False) -> bytes:
    request = urllib.request.Request(url)
    if api:
        request.add_header("Accept", "application/vnd.github+json")
        if os.environ.get("GITHUB_TOKEN"):
            request.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def version_key(version: str):
    match = TAG_PATTERN.match(version)
    if not match:
        raise ValueError(f"unrecognized version {version!r}")
    return tuple(int(part) for part in match.groups())


def latest_upstream() -> str:
    tags = []
    page = 1
    while True:
        batch = json.loads(fetch(f"https://api.github.com/repos/{UPSTREAM_REPO}/tags?per_page=100&page={page}", api=True))
        if not batch:
            break
        tags += [tag["name"] for tag in batch if TAG_PATTERN.match(tag["name"])]
        page += 1
    if not tags:
        raise ValueError("no YYQn release tags found upstream")
    return max(tags, key=version_key)


def dependency_versions(tag: str) -> dict:
    """OR-Tools, CUDD and LEMON versions pinned by the release's dependency installer."""
    script = fetch(DEPENDENCY_INSTALLER.format(tag=tag)).decode()

    def value(name: str) -> str:
        match = re.search(rf'^{name}="([^"]+)"', script, re.MULTILINE)
        if not match:
            raise ValueError(f"{name} not found in etc/DependencyInstaller.sh at {tag}")
        return match.group(1)

    big = value("OR_TOOLS_VERSION_BIG")
    small = value("OR_TOOLS_VERSION_SMALL").replace("${OR_TOOLS_VERSION_BIG}", big)
    if not small.startswith(big + "."):
        raise ValueError(f"unexpected OR-Tools version {small!r} for {big!r}")
    return {
        "ortools_version": big,
        "ortools_build": small[len(big) + 1:],
        "cudd_version": value("CUDD_VERSION"),
        "lemon_version": value("LEMON_VERSION"),
    }


def sha256_of(url: str) -> str:
    digest = hashlib.sha256()
    with urllib.request.urlopen(url, timeout=600) as response:
        for chunk in iter(lambda: response.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def context_value(recipe: str, key: str) -> str:
    return re.search(rf'^  {key}: "([^"]+)"', recipe, re.MULTILINE).group(1)


def replace_once(text: str, pattern: str, replacement: str) -> str:
    new_text, count = re.subn(pattern, replacement, text, count=1, flags=re.MULTILINE)
    if count != 1:
        raise ValueError(f"pattern {pattern!r} not found in {RECIPE}")
    return new_text


def set_output(**values: str) -> None:
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a") as stream:
            for key, value in values.items():
                stream.write(f"{key}={value}\n")


def main() -> int:
    recipe = RECIPE.read_text()
    current = context_value(recipe, "version")
    latest = latest_upstream()
    print(f"recipe version: {current}, latest upstream release tag: {latest}")

    if version_key(latest) <= version_key(current):
        set_output(updated="false", version=current)
        return 0

    deps = dependency_versions(latest)
    print(f"{latest} dependencies: {deps}")
    ortools_changed = (deps["ortools_version"], deps["ortools_build"]) != (
        context_value(recipe, "ortools_version"),
        context_value(recipe, "ortools_build"),
    )

    recipe = replace_once(recipe, r'^  version: "[^"]+"', f'  version: "{latest}"')
    for key, value in deps.items():
        recipe = replace_once(recipe, rf'^  {key}: "[^"]+"', f'  {key}: "{value}"')
    if ortools_changed:
        url = ORTOOLS_URL.format(big=deps["ortools_version"], build=deps["ortools_build"])
        recipe = replace_once(recipe, r"^    sha256: [0-9a-f]{64}", f"    sha256: {sha256_of(url)}")
    recipe = replace_once(recipe, r"^  number: \d+", "  number: 0")
    RECIPE.write_text(recipe)
    print(f"updated {RECIPE.name} to {latest}")
    set_output(updated="true", version=latest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
