"""Offline checks for documentation and project metadata."""
import json
import re
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def check():
    errors = []
    count = 0
    for doc in [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md")]:
        for link in re.findall(r'\]\(([^)]+)\)', read(doc)):
            if link.startswith(("https://", "#")):
                continue
            target = (doc.parent / link.split("#")[0]).resolve()
            count += 1
            if not target.is_relative_to(ROOT) or not target.is_file():
                errors.append(f"{doc.name}: {link}")
    sample = read("examples/somme.lglo").strip()
    version = json.loads(read("studio/package.json"))["version"]
    lock = json.loads(read("studio/package-lock.json"))
    if not (version == lock["version"] == lock["packages"][""]["version"]):
        errors.append("Version mismatch in npm lockfile")
    for name in ("README.md", "README.fr.md"):
        if sample not in read(name) or version not in read(name):
            errors.append(f"Outdated sample or version in {name}")
    if version not in read("CHANGELOG.md"):
        errors.append("Missing release notes")
    ElementTree.parse(ROOT / "docs/assets/banner.svg")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"OK: {count} local references, examples, banner, version {version}")


if __name__ == "__main__":
    check()
