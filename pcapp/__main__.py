"""Entry point: launch the GUI, fall back to the CLI when no display exists.

    python -m pcapp            # launch the desktop control center
    python -m pcapp --cli ...  # use the headless CLI instead
"""

from __future__ import annotations

import sys


def main() -> int:
    argv = sys.argv[1:]
    if argv and argv[0] == "--cli":
        from .cli import main as cli_main
        return cli_main(argv[1:])

    try:
        from .gui import run
        run()
        return 0
    except Exception as exc:  # tkinter missing, no display, etc.
        print(f"GUI unavailable ({exc}). Use the CLI: python -m pcapp --cli --help",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
