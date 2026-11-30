"""Copy a build into the game folder exactly as a player would (drop-in, nothing to run). Dev machine only.

python -m tools.build --deploy [--dump]
"""
from pathlib import Path

from tools.package import stage_release
from tools.paths import GAME_DIR


def deploy(build_dir: Path, dump: bool = False):
    print(f"deployed to {stage_release(GAME_DIR, build_dir, dump)}")
