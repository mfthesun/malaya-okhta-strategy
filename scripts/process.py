"""Воспроизвести расчетные слои стратегии из зафиксированных входов."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(script, environment=None):
    python = ROOT / environment / "bin/python" if environment else sys.executable
    subprocess.run([str(python), str(ROOT / "scripts" / script)], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-walk", action="store_true",
                        help="Повторить выделение атрибутов из исходного файла OSM")
    args = parser.parse_args()
    if args.refresh_walk:
        run("extract_walk.py")
    run("pilot_blocks.py", ".venv-blocksnet")
    run("pilot_network.py", ".venv-objectnat")


if __name__ == "__main__":
    main()
