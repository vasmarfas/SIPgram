import csv
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

SNAPSHOT = "https://snapshot.debian.org"


def save_package(name: str, version: str, output: Path):
    endpoint = f"{SNAPSHOT}/mr/package/{quote(name, safe='')}/{quote(version, safe='')}/srcfiles?fileinfo=1"
    with urlopen(endpoint, timeout=60) as response:
        package = json.load(response)
    if package["package"] != name or package["version"] != version:
        raise ValueError(f"Unexpected source package for {name} {version}")
    files = {}
    for digest, entries in package["fileinfo"].items():
        filename = entries[0]["name"]
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9+_.~-]*", filename) or not re.fullmatch("[0-9a-f]{40}", digest):
            raise ValueError(f"Invalid source entry for {name} {version}")
        path = output / filename
        if not path.exists():
            partial = path.with_suffix(path.suffix + ".part")
            with urlopen(f"{SNAPSHOT}/file/{digest}", timeout=180) as src, partial.open("wb") as target:
                shutil.copyfileobj(src, target)
            partial.replace(path)
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha1").hexdigest() != digest:
                raise ValueError(f"Snapshot checksum mismatch for {path}")
        files[filename] = path
    (descriptor,) = (p for p in files.values() if p.suffix == ".dsc")
    checksums = descriptor.read_text(encoding="utf-8").split("Checksums-Sha256:\n", 1)[1]
    verified = {descriptor.name}
    for line in checksums.splitlines():
        if not line.startswith(" "):
            break
        sha256, size, filename = line.split()
        path = files[filename]
        with path.open("rb") as f:
            if path.stat().st_size != int(size) or hashlib.file_digest(f, "sha256").hexdigest() != sha256:
                raise ValueError(f"Source checksum mismatch for {path}")
        verified.add(filename)
    if verified != files.keys() or len(verified) < 2:
        raise ValueError(f"Incomplete source for {name} {version}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python debian_sources.py debian-packages.tsv output-directory")
    destination = Path(sys.argv[2])
    destination.mkdir(parents=True, exist_ok=True)
    with Path(sys.argv[1]).open(encoding="utf-8-sig") as inventory:
        sources = {(row["source"], row["source_version"]) for row in csv.DictReader(inventory, delimiter="\t")}
    for source, revision in sorted(sources):
        print(source, revision, flush=True)
        save_package(source, revision, destination)
