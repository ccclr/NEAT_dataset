"""Restore and verify all compressed CSVs in the NEAT dataset."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def verify(path, expected):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")


def archives(target):
    archive = target.with_suffix(".csv.zst")
    if archive.is_file():
        return [archive]
    parts = sorted(target.parent.glob(archive.name + ".part-*"))
    if not parts:
        raise FileNotFoundError(f"Missing archive or parts for {target}")
    for index, part in enumerate(parts):
        expected = f"{archive.name}.part-{index:03d}"
        if part.name != expected:
            raise ValueError(f"Expected {expected}, found {part.name}")
    return parts


def restore(target, checksum):
    if target.exists():
        verify(target, checksum)
        return "Verified existing"

    parts = archives(target)
    with tempfile.TemporaryDirectory(dir=target.parent) as directory:
        temporary = Path(directory) / target.name
        with temporary.open("wb") as output:
            with subprocess.Popen(["zstd", "-dc"], stdin=subprocess.PIPE, stdout=output) as decoder:
                with decoder.stdin:
                    for part in parts:
                        with part.open("rb") as source:
                            shutil.copyfileobj(source, decoder.stdin, 1024 * 1024)
                if decoder.wait():
                    raise ValueError(f"Decompression failed for {target}")
        verify(temporary, checksum)
        os.link(temporary, target)
    return "Restored"


def main():
    if not shutil.which("zstd"):
        sys.exit("Install the zstd command first. See README.md.")
    records = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for index, record in enumerate(records, 1):
        checksum, name = record.split("  ", 1)
        target = ROOT / name
        if not name.startswith("raw/") or ".." in target.parts or target.suffix != ".csv":
            raise ValueError(f"Unexpected manifest path: {name}")
        print(f"[{index}/{len(records)}] {name}", flush=True)
        print(restore(target, checksum), flush=True)
    print(f"Verified all {len(records)} CSVs.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Restore failed: {error}")
