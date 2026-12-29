"""Build the installable ZIP from the runtime files, with no external packages."""
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

NAME = "end-to-end-performance-tuning"
FILES = (
    "SKILL.md", "VERSION", "LICENSE-APACHE", "LICENSE-MIT",
    "references/measure.md", "references/patterns.md",
    "references/profiles.md", "scripts/measure.py",
)


def build(root, destination):
    root = root.resolve()
    data = {}
    for name in FILES:
        path = root / name
        if path.resolve() != path or not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing, empty or linked file: {name}")
        data[name] = path.read_bytes()
    version = data["VERSION"].decode().strip()
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("VERSION must be major.minor.patch")

    destination.mkdir(parents=True, exist_ok=True)
    target = destination / f"{NAME}-{version}-skill.zip"
    with ZipFile(target, "w") as archive:
        for name, content in data.items():
            entry = ZipInfo(f"{NAME}/{name}")
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content, compress_type=ZIP_DEFLATED)
    return target


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[1]
    print(build(base, base / "dist"))
