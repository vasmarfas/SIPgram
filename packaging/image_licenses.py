import hashlib
import shutil
import subprocess
import sys
from importlib.metadata import distributions, version
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

RELEASE = "https://github.com/vasmarfas/SIPgram/releases/download/ntgcalls-3.0.2"
SOURCE = "ntgcalls-3.0.2-source.tar.gz"
WHEELS = {
    "amd64": "ntgcalls-3.0.2-cp312-cp312-manylinux_2_28_x86_64.whl",
    "arm64": "ntgcalls-3.0.2-cp312-cp312-manylinux_2_28_aarch64.whl",
}
SHA256 = {
    SOURCE: "570724e91dbaa817e667353c6e94f96c9848a7ce00bebedf5aa96fe06206e463",
    WHEELS["amd64"]: "77cc5a129390347f94515b3c8d7e9aa982a40a5d7d8db8246caad078798ad675",
    WHEELS["arm64"]: "f8460c755188fbaa4aa9ce2fff878a13d316f2f74f442b2e476d31cf2a1a23b3",
}


def fetch(arch: str):
    output = Path("/out")
    output.mkdir(exist_ok=True)
    for name in (SOURCE, WHEELS[arch]):
        local = Path(__file__).parent / "cache" / name
        target = output / name
        source = local.open("rb") if local.is_file() else urlopen(f"{RELEASE}/{name}", timeout=120)
        with source as src, target.open("wb") as out:
            shutil.copyfileobj(src, out)
        with target.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256[name]:
                raise ValueError(f"SHA256 mismatch for {name}")


def inventory():
    if version("ntgcalls") != "3.0.2":
        raise ValueError("Check the NTgCalls version and corresponding source")
    licenses = Path("licenses")
    (licenses / "ntgcalls-source.txt").write_text(f"{RELEASE}/{SOURCE}\n{SHA256[SOURCE]}  {SOURCE}\n")
    with (licenses / "python-packages.tsv").open("w") as out:
        out.write("package\tversion\tmetadata\n")
        for dist in sorted(distributions(), key=lambda d: d.name.lower()):
            metadata = next(p for p in dist.files if p.name == "METADATA" and p.parent.name.endswith(".dist-info"))
            out.write(f"{dist.name}\t{dist.version}\t{dist.locate_file(metadata)}\n")
    fields = r"${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n"
    packages = subprocess.check_output(["dpkg-query", "-W", "-f", fields], text=True)
    with (licenses / "debian-packages.tsv").open("w") as out:
        out.write("package\tversion\tsource\tsource_version\tsource_url\n")
        for line in packages.splitlines():
            package, _, name, revision = line.split("\t")
            if not (Path("/usr/share/doc") / package.partition(":")[0] / "copyright").is_file():
                raise FileNotFoundError(f"Missing Debian copyright for {package}")
            out.write(f"{line}\thttps://snapshot.debian.org/package/{quote(name)}/{quote(revision)}/\n")
    with (licenses / "debian-packages.tsv").open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    (licenses / "debian-source.txt").write_text(f"{RELEASE}/debian-{digest}.tar\n")


if __name__ == "__main__":
    if sys.argv[1:] == ["inventory"]:
        inventory()
    elif len(sys.argv) == 3 and sys.argv[1] == "fetch":
        fetch(sys.argv[2])
    else:
        raise SystemExit("Use inventory or fetch amd64|arm64")
