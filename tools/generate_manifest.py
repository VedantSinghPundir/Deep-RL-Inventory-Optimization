"""Generate or verify the submission manifest from the Git index.

Usage, from the repository root:

    git add -A
    python tools/generate_manifest.py
    git add FILE_MANIFEST.sha256
    python tools/generate_manifest.py --check

The manifest deliberately excludes itself because a file cannot contain its own
stable checksum. Paths are repository-relative POSIX paths, independent of the
host operating system. Ignored and untracked files cannot enter the manifest.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path, PurePosixPath
import subprocess
import sys


REPOSITORY = Path(__file__).resolve().parents[1]
MANIFEST_NAME = "FILE_MANIFEST.sha256"
MANIFEST = REPOSITORY / MANIFEST_NAME


def indexed_entries() -> list[tuple[str, str]]:
    result = subprocess.run(
        ["git", "ls-files", "-s", "-z", "--cached"],
        cwd=REPOSITORY,
        check=True,
        stdout=subprocess.PIPE,
    )
    entries: list[tuple[str, str]] = []
    for item in result.stdout.split(b"\0"):
        if not item:
            continue
        metadata, raw_path = item.split(b"\t", 1)
        _mode, object_id, stage = metadata.decode("ascii").split()
        if stage != "0":
            raise RuntimeError("the index contains unresolved merge entries")
        path = raw_path.decode(sys.getfilesystemencoding(), errors="surrogateescape")
        if path != MANIFEST_NAME:
            entries.append((path, object_id))
    return sorted(entries)


def check_portable(path: str) -> None:
    portable = PurePosixPath(path)
    if portable.is_absolute() or ".." in portable.parts or "\\" in path:
        raise ValueError(f"non-portable indexed path: {path!r}")


def expected_lines() -> list[str]:
    entries = indexed_entries()
    process = subprocess.Popen(
        ["git", "cat-file", "--batch"],
        cwd=REPOSITORY,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    assert process.stdin is not None
    assert process.stdout is not None
    lines: list[str] = []
    try:
        for path, object_id in entries:
            check_portable(path)
            process.stdin.write(object_id.encode("ascii") + b"\n")
            process.stdin.flush()
            header = process.stdout.readline().decode("ascii").split()
            if len(header) != 3 or header[1] != "blob":
                raise RuntimeError(f"cannot read indexed blob for {path}")
            content = process.stdout.read(int(header[2]))
            if process.stdout.read(1) != b"\n":
                raise RuntimeError(f"malformed cat-file response for {path}")
            lines.append(f"{hashlib.sha256(content).hexdigest()}  {path}")
    finally:
        process.stdin.close()
        process.wait()
    if process.returncode:
        raise subprocess.CalledProcessError(process.returncode, process.args)
    return lines


def generate() -> int:
    lines = expected_lines()
    temporary = MANIFEST.with_suffix(MANIFEST.suffix + ".tmp")
    temporary.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    temporary.replace(MANIFEST)
    print(f"wrote {MANIFEST_NAME}: {len(lines)} indexed files")
    return 0


def check() -> int:
    expected = expected_lines()
    actual = MANIFEST.read_text(encoding="utf-8").splitlines()
    if actual != expected:
        print(
            f"manifest mismatch: expected {len(expected)} entries, found {len(actual)}",
            file=sys.stderr,
        )
        return 1
    print(f"verified {MANIFEST_NAME}: {len(expected)} indexed files")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the manifest instead of rewriting it",
    )
    arguments = parser.parse_args()
    return check() if arguments.check else generate()


if __name__ == "__main__":
    raise SystemExit(main())
