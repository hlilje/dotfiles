"""Interactively link dotfiles, including .gitconfig, into the user's home."""

import os
from pathlib import Path


def choose_destination(source):
    default = Path.home() / source.name
    print(f"\n{default} -> {source}")
    while True:
        choice = input("[C]reate, [S]kip, or [L]ocation (default skip)? ").strip().lower()
        if choice in ("", "s", "skip"):
            return None
        if choice in ("c", "create"):
            return default
        if choice in ("l", "location"):
            folder = input("Destination folder (blank to skip): ").strip().strip('"')
            if not folder:
                return None
            return Path(os.path.expandvars(folder)).expanduser() / source.name
        print("Please enter C, S, or L.")


def main():
    script = Path(__file__).resolve()
    created = []
    for source in sorted(script.parent.iterdir(), key=lambda p: p.name.casefold()):
        name = source.name.casefold()
        if name.startswith(".git") and source.name != ".gitconfig":
            continue
        if source == script or name.partition(".")[0] == "readme":
            continue
        try:
            link = choose_destination(source)
            if link is None:
                continue
            if os.path.lexists(link):
                print(f"Error: {link} already exists. Skipping.")
                continue
            link.symlink_to(source, target_is_directory=source.is_dir())
            created.append((link, source))
            print(f"Created {link} -> {source}")
        except (KeyboardInterrupt, EOFError):
            print("\nCancelled.")
            break
        except (OSError, RuntimeError, ValueError) as error:
            print(f"Error linking {source.name}: {error}")

    print(f"\nSymbolic links created: {len(created)}")
    for link, source in created:
        print(f"  {link} -> {source}")


if __name__ == "__main__":
    main()
