#!/usr/bin/env python3
"""Convenience launcher for the Cursed Island Control Center.

    python run.py            # launch the desktop GUI
    python run.py --cli ...  # use the headless CLI
"""

from pcapp.__main__ import main

if __name__ == "__main__":
    raise SystemExit(main())
