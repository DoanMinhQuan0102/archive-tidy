"""Command line: archive-tidy extract | clean"""

import argparse
import getpass
import shutil
import sys
from pathlib import Path

from .cleanup import find_old_copies
from .extract import extract_all


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="archive-tidy", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    extract = commands.add_parser("extract", help="extract every archive in a folder")
    extract.add_argument("folder", type=Path)
    extract.add_argument("--ask-password", action="store_true", help="type a password (hidden)")
    extract.add_argument("--delete-archives", action="store_true", help="delete each archive once extracted")

    clean = commands.add_parser("clean", help="list older copies of the same folder")
    clean.add_argument("folder", type=Path)
    clean.add_argument("--delete", action="store_true", help="permanently delete them")
    return parser


def run_extract(args) -> int:
    if not shutil.which("unrar"):
        sys.exit("unrar is not installed. On Ubuntu: sudo apt install unrar")
    passwords = [getpass.getpass("Archive password: ")] if args.ask_password else []
    failed = extract_all(args.folder, passwords, args.delete_archives)
    print(f"Done, {len(failed)} failed." if failed else "Done.")
    return 1 if failed else 0


def run_clean(args) -> int:
    old = find_old_copies(args.folder)
    for path in old:
        if args.delete:
            shutil.rmtree(path)
        print(f"{'deleted' if args.delete else 'older copy'}: {path.name}")
    if not old:
        print("No older copies.")
    elif not args.delete:
        print("Nothing was deleted. Add --delete to remove them.")
    return 0


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if not args.folder.is_dir():
        sys.exit(f"No such folder: {args.folder}")
    return run_extract(args) if args.command == "extract" else run_clean(args)


if __name__ == "__main__":
    sys.exit(main())
