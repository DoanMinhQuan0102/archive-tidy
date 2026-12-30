"""Extract RAR archives, including multi-part sets, into dated folders."""

import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path

PART = re.compile(r"(?P<name>.+)\.part(?P<number>\d+)\.rar", re.IGNORECASE)


@dataclass(frozen=True)
class Archive:
    name: str
    files: tuple[Path, ...]  # in part order; unrar only needs the first


def find_archives(folder: Path) -> tuple[list[Archive], list[str]]:
    """Group the RAR files in a folder. Return (complete archives, names missing a part).

    A missing last part can't be seen from file names; unrar reports that one itself.
    """
    single, sets = [], {}
    for path in sorted(folder.iterdir()):
        if not path.is_file() or path.suffix.lower() != ".rar":
            continue
        if match := PART.fullmatch(path.name):
            sets.setdefault(match["name"], {})[int(match["number"])] = path
        else:
            single.append(Archive(path.stem, (path,)))

    complete, incomplete = [], []
    for name, parts in sets.items():
        numbers = sorted(parts)
        if numbers == list(range(1, len(numbers) + 1)):
            complete.append(Archive(name, tuple(parts[n] for n in numbers)))
        else:
            incomplete.append(name)
    return sorted(single + complete, key=lambda archive: archive.name), sorted(incomplete)


def run_unrar(archive: Path, destination: Path, password: str | None) -> bool:
    # "-p-" means "no password, and don't stop to ask for one".
    switch = f"-p{password}" if password else "-p-"
    command = ["unrar", "x", switch, "-o+", "-y", "--", str(archive), f"{destination}/"]
    return subprocess.run(command, capture_output=True, stdin=subprocess.DEVNULL).returncode == 0


def extract(archive: Archive, folder: Path, passwords=(), unrar=run_unrar, today=None) -> Path | None:
    """Extract one archive, trying no password and then each one given. None if all fail."""
    for password in (None, *passwords):
        # A failed attempt leaves half-written files, so each one gets its own scratch folder.
        with tempfile.TemporaryDirectory(prefix=".extracting-", dir=folder) as scratch:
            if unrar(archive.files[0], Path(scratch), password):
                target = folder / f"{today or date.today():%Y-%m-%d}_{archive.name}"
                shutil.copytree(scratch, target, dirs_exist_ok=True)
                return target
    return None


def extract_all(folder: Path, passwords=(), delete_archives=False, log=print, unrar=run_unrar) -> list[str]:
    """Extract everything in a folder. Return the names that failed."""
    archives, failed = find_archives(folder)
    for name in failed:
        log(f"SKIPPED: {name} is missing a part")
    for number, archive in enumerate(archives, 1):
        target = extract(archive, folder, passwords, unrar)
        if target is None:
            failed.append(archive.name)
            log(f"[{number}/{len(archives)}] FAILED: {archive.name} (wrong password, or a damaged or missing part)")
            continue
        log(f"[{number}/{len(archives)}] extracted: {target.name}")
        if delete_archives:
            for path in archive.files:
                path.unlink()
    return failed
