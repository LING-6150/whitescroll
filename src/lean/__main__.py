"""Check all proofs and emitted code, or regenerate from the specifications."""
import argparse

from ..settings import LEAN
from .linglib import check_pin, project
from .worker import GENERATORS, SOURCE, LeanError, prepare, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "write"))
    parser.add_argument("--check-pin", action="store_true",
                        help="Require a clean Linglib checkout at the commit pinned by HEAD.")
    args = parser.parse_args()
    if not LEAN:
        parser.error("Install Lean on PATH or set WHITESCROLL_LEAN to the Lean executable.")
    flag = "--" + args.command
    try:
        if args.check_pin:
            check_pin()
        project(args.command == "write")
        run("--run", SOURCE / "Runtime.lean", flag, env=prepare())
        for module in GENERATORS:
            run("--run", SOURCE / (module + ".lean"), flag)
    except LeanError as exc:
        raise SystemExit(str(exc)) from None
    print("Lean specifications and generated rules", "verified." if flag == "--check" else "updated.")


if __name__ == "__main__":
    main()
