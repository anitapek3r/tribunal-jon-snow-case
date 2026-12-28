"""Command line: python -m tribunal --mode single-model"""

import argparse
from pathlib import Path

from tribunal.engine import MODELS_IN_MODE
from tribunal.runner import offline_run


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="tribunal", description="Starts a free offline run with prepared answers."
    )
    parser.add_argument("--mode", choices=sorted(MODELS_IN_MODE), required=True)
    parser.add_argument("--run", type=int, default=1, help="number of the run in its mode")
    parser.add_argument("--out", type=Path, default=Path("offline-runs"))
    options = parser.parse_args()
    folder = offline_run(Path(__file__).parent.parent, options.mode, options.run, options.out)
    print(f"Saved: {folder / 'protocol.md'} and {folder / 'budget.json'}")


if __name__ == "__main__":
    main()
