#!/usr/bin/env python3
"""Print the lightnet image of the newest released daemon of a version.

    scripts/daemon_image.py        the version prefix is in DAEMON_VERSION
    scripts/daemon_image.py 4.0    the version prefix is 4.0

An empty argument is the same as no argument.

A version prefix is the start of a release number: 4 is every release 4.y.z,
4.0 every release 4.0.z, and 4.0.4 that release (its newest beta until the
stable release exists). A release is
stable (4.0.4) or a beta (4.1.0-beta1); a beta is older than the stable
release of the same number.

The releases are the tags <release>-lightnet of o1labs/mina-local-network on
Docker Hub. Needs only the standard library.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPOSITORY = "o1labs/mina-local-network"
PROFILE = "lightnet"

PREFIX = re.compile(r"\d+(\.\d+){0,2}(-beta\d+)?")
RELEASE = re.compile(r"(\d+)\.(\d+)\.(\d+)(?:-beta(\d+))?")


def release_key(release):
    """Return the sort key of a release, or None if it is not a release."""
    match = RELEASE.fullmatch(release)
    if match is None:
        return None
    major, minor, patch, beta = match.groups()
    stable = beta is None
    return (int(major), int(minor), int(patch), stable, 0 if stable else int(beta))


def newest(prefix, tags):
    """Return the newest release of `prefix` among the image tags, or None."""
    suffix = f"-{PROFILE}"
    best = None
    for tag in tags:
        if not tag.endswith(suffix):
            continue
        release = tag[: -len(suffix)]
        key = release_key(release)
        if key is None:
            continue
        if release != prefix and not release.startswith((prefix + ".", prefix + "-")):
            continue
        if best is None or key > best[0]:
            best = (key, release)
    return None if best is None else best[1]


def get(url, token=None):
    request = urllib.request.Request(url)
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def image_tags():
    token = get(
        "https://auth.docker.io/token?service=registry.docker.io"
        f"&scope=repository:{REPOSITORY}:pull"
    )["token"]
    return get(f"https://registry-1.docker.io/v2/{REPOSITORY}/tags/list", token)["tags"]


def main():
    if len(sys.argv) > 2:
        sys.exit(f"usage: {sys.argv[0]} [version-prefix]")
    prefix = sys.argv[1].strip() if len(sys.argv) == 2 else ""
    if not prefix:
        prefix = (ROOT / "DAEMON_VERSION").read_text().strip()
    if PREFIX.fullmatch(prefix) is None:
        sys.exit(f"'{prefix}' is not a version prefix (examples: 4, 4.0, 4.0.4, 4.1.0-beta1)")
    release = newest(prefix, image_tags())
    if release is None:
        sys.exit(f"{REPOSITORY} has no {PROFILE} image of a daemon release {prefix}")
    print(f"{REPOSITORY}:{release}-{PROFILE}")


if __name__ == "__main__":
    main()
