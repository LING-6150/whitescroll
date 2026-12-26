"""Check all proofs and emitted code, or regenerate from the specifications."""
import argparse

from ..settings import LEAN
from .linglib import project
from .worker import GENERATORS, SOURCE, LeanError, prepare, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "write"))
    args = parser.parse_args()
    if not LEAN:
        parser.error("Install Lean on PATH or set WHITESCROLL_LEAN to the Lean executable.")
    flag = "--" + args.command
    try:
        project(args.command == "write")
        run("--run", SOURCE / "Runtime.lean", flag, env=prepare())
        for module in GENERATORS:
            run("--run", SOURCE / (module + ".lean"), flag)
    except LeanError as exc:
        raise SystemExit(str(exc)) from None
    print("Lean specifications and generated rules", "verified." if flag == "--check" else "updated.")


if __name__ == "__main__":
    main()
