"""Cursed Island Control Center.

A central PC app to control the Cursed Island toolkit (modules + settings)
and to create / manage further repositories from one place.

The package is split into UI-free logic modules (so they can be tested and
scripted without a display) and a Tkinter GUI on top:

- ``config``       persistent JSON configuration
- ``toolkit``      the controllable modules ("alles steuern")
- ``repo_manager`` create / list / manage GitHub repositories
- ``i18n``         multilingual UI strings
- ``cli``          headless command line interface
- ``gui``          Tkinter desktop control center
"""

__version__ = "0.1.0"
__all__ = ["config", "toolkit", "repo_manager", "i18n"]
