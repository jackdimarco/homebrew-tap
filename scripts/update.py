import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.request import urlopen

REPO = "jackdimarco/harpoon"
BASE = f"https://github.com/{REPO}/releases/download"
FORMULA = Path(__file__).resolve().parents[1] / "Formula/harpoon.rb"
PLATFORMS = ("macos-arm64", "linux-x86_64")
VERSION = r"v(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"


def fetch(url):
    with urlopen(url, timeout=30) as response:
        return response.read()


def version(tag):
    if not re.fullmatch(VERSION, tag, re.ASCII):
        raise ValueError(f"Invalid stable release tag: {tag!r}")
    return tuple(map(int, tag[1:].split(".")))


def formula_tag(source):
    tag, = set(re.findall(r"/download/(v[^/]+)/", source))
    return tag


def get_release(tag, download=fetch):
    endpoint = "latest"
    if tag:
        version(tag)
        endpoint = f"tags/{tag}"
    release = json.loads(download(f"https://api.github.com/repos/{REPO}/releases/{endpoint}"))
    if tag and release["tag_name"] != tag:
        raise ValueError("Release does not match the requested tag")
    return release


def candidate(source, release, download=fetch):
    if release["draft"] or release["prerelease"]:
        raise ValueError("Expected a published stable release")
    tag = release["tag_name"]
    current = formula_tag(source)
    if version(tag) < version(current):
        raise ValueError("Refusing to downgrade Harpoon")

    def digest(name):
        asset, = [a for a in release["assets"] if a["name"] == name]
        if asset["state"] != "uploaded" or not re.fullmatch(r"sha256:[0-9a-f]{64}", asset["digest"]):
            raise ValueError(f"Missing GitHub digest for {name}")
        return asset["digest"].split(":")[1]

    manifest = download(f"{BASE}/{tag}/SHA256SUMS.txt")
    if hashlib.sha256(manifest).hexdigest() != digest("SHA256SUMS.txt"):
        raise ValueError("Release manifest digest mismatch")
    lines = manifest.decode("ascii").splitlines()
    result = source
    for platform in PLATFORMS:
        name = f"harpoon-{tag}-{platform}.tar.gz"
        checksum = digest(name)
        if [line for line in lines if line.endswith(name)] != [f"{checksum}  {name}"]:
            raise ValueError(f"Release checksum mismatch for {name}")
        old = f"{BASE}/{current}/harpoon-{current}-{platform}.tar.gz"
        pattern = rf'url "{re.escape(old)}"\n    sha256 "[0-9a-f]{{64}}"'
        replacement = f'url "{BASE}/{tag}/{name}"\n    sha256 "{checksum}"'
        result, count = re.subn(pattern, replacement, result)
        if count != 1:
            raise ValueError(f"Expected one URL and checksum for {platform}")
    if tag == current and result != source:
        raise ValueError("A published checksum changed without a version bump")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", help="Published stable tag, defaults to the latest stable release")
    release = get_release(parser.parse_args().tag)
    original = FORMULA.read_text(encoding="utf-8")
    updated = candidate(original, release)
    if original != updated:
        FORMULA.write_text(updated, encoding="utf-8")
        print(release["tag_name"])
