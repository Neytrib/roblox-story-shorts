#!/usr/bin/env python3
"""Create a standalone working copy. Never merge an existing episode or install software."""
from pathlib import Path
import argparse
import shutil
import sys


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, help="New, unused episode directory")
    args = cli.parse_args()
    if sys.version_info < (3, 10):
        cli.error("Use Python 3.10 or newer.")
    skill = Path(__file__).resolve().parents[1]
    folder = args.folder.resolve()
    if folder == skill or skill in folder.parents:
        cli.error("Use a working directory outside this skill.")
    if args.folder.is_symlink() or folder.exists():
        cli.error(f"Already exists: {folder}. Choose a new name.")
    files = "stage.py cast.py village.py scene.py render.py finish.py requirements.txt".split()
    studio = skill / "assets" / "studio"
    for name in files:
        if not (studio / name).is_file():
            cli.error(f"Incomplete installation. Missing {name}.")
    folder.mkdir(parents=True)
    for name in files:
        shutil.copyfile(studio / name, folder / name)
    print(f"Created {folder}")
    for tool in ("ffmpeg", "ffprobe"):
        print(f"{tool} • {shutil.which(tool) or 'missing'}")
    print("Use a project environment with requirements.txt installed.")
    print("Run python render.py --preview --out sample.mp4 inside the copy to test graphics.")
    print("Replace scene.py, including DEMO_WORDS, before making a new episode.")


if __name__ == "__main__":
    main()
