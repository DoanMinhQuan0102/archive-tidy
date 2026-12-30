"""Find older copies of folders that were extracted more than once."""

import re
from datetime import date
from pathlib import Path

DATED = re.compile(r"(\d{4}-\d{2}-\d{2})_(.+)")


def find_old_copies(folder: Path) -> list[Path]:
    """Return every dated folder that has a newer copy with the same name."""
    groups: dict[str, list[tuple[date, Path]]] = {}
    for path in folder.iterdir():
        match = DATED.fullmatch(path.name)
        if not match or path.is_symlink() or not path.is_dir():
            continue
        try:
            day = date.fromisoformat(match[1])
        except ValueError:
            continue
        groups.setdefault(match[2], []).append((day, path))
    return sorted(path for copies in groups.values() for _, path in sorted(copies)[:-1])
