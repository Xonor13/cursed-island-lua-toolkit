"""The controllable toolkit modules — the "alles steuern" core.

Each :class:`Module` is a named, toggleable feature mirroring the capabilities
advertised in the project README. The :class:`Toolkit` ties the modules to the
persisted configuration so toggles survive across runs.

This module is intentionally UI-free: the GUI and the CLI both drive it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from . import config as config_module


@dataclass
class Module:
    """A single controllable feature."""

    key: str
    name: str
    description: str
    enabled: bool = False


# The catalogue of modules the control center can switch on/off. Keep keys
# stable — they are used as config keys.
MODULE_CATALOGUE: List[Module] = [
    Module("agility", "Agility Boost", "Improve movement and responsiveness."),
    Module("survivability", "Survivability", "Boost health regeneration and defense."),
    Module("auto_decipher", "Auto Decipher", "Automatically solve island mysteries."),
    Module("ai_hints", "AI Hints", "Natural-language strategy hints via AI."),
    Module("scenario_sim", "Scenario Simulation", "Generate custom what-if events."),
    Module("auto_collect", "Auto Collect", "Automatically gather resources."),
]


@dataclass
class Toolkit:
    """Holds the live module state and syncs it with the config."""

    config: Dict = field(default_factory=config_module.load)
    modules: Dict[str, Module] = field(default_factory=dict)

    def __post_init__(self) -> None:
        saved = self.config.setdefault("modules", {})
        for template in MODULE_CATALOGUE:
            enabled = bool(saved.get(template.key, template.enabled))
            self.modules[template.key] = Module(
                key=template.key,
                name=template.name,
                description=template.description,
                enabled=enabled,
            )
            saved[template.key] = enabled

    # -- queries -----------------------------------------------------------
    def list_modules(self) -> List[Module]:
        return [self.modules[m.key] for m in MODULE_CATALOGUE]

    def is_enabled(self, key: str) -> bool:
        return self.modules[key].enabled

    # -- mutations ---------------------------------------------------------
    def set_enabled(self, key: str, enabled: bool) -> None:
        if key not in self.modules:
            raise KeyError(f"unknown module: {key}")
        self.modules[key].enabled = enabled
        self.config["modules"][key] = enabled

    def toggle(self, key: str) -> bool:
        self.set_enabled(key, not self.is_enabled(key))
        return self.is_enabled(key)

    def enable_all(self) -> None:
        for key in self.modules:
            self.set_enabled(key, True)

    def disable_all(self) -> None:
        for key in self.modules:
            self.set_enabled(key, False)

    def save(self):
        return config_module.save(self.config)
