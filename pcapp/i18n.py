"""Minimal multilingual support for the control center UI."""

from __future__ import annotations

from typing import Dict

# Supported languages mapped to their human-readable names.
LANGUAGES: Dict[str, str] = {
    "en": "English",
    "de": "Deutsch",
    "es": "Espanol",
    "fr": "Francais",
}

_STRINGS: Dict[str, Dict[str, str]] = {
    "en": {
        "title": "Cursed Island Control Center",
        "tab_dashboard": "Dashboard",
        "tab_settings": "Settings",
        "tab_repos": "Repositories",
        "enable_all": "Enable all",
        "disable_all": "Disable all",
        "save": "Save",
        "language": "Language",
        "refresh": "Refresh",
        "create_repo": "Create repository",
        "repo_name": "Repository name",
        "private": "Private",
        "no_token": "No GitHub token set (GITHUB_TOKEN).",
        "saved": "Saved.",
    },
    "de": {
        "title": "Cursed Island Steuerzentrale",
        "tab_dashboard": "Übersicht",
        "tab_settings": "Einstellungen",
        "tab_repos": "Repositories",
        "enable_all": "Alle aktivieren",
        "disable_all": "Alle deaktivieren",
        "save": "Speichern",
        "language": "Sprache",
        "refresh": "Aktualisieren",
        "create_repo": "Repository erstellen",
        "repo_name": "Repository-Name",
        "private": "Privat",
        "no_token": "Kein GitHub-Token gesetzt (GITHUB_TOKEN).",
        "saved": "Gespeichert.",
    },
    "es": {
        "title": "Centro de Control Cursed Island",
        "tab_dashboard": "Panel",
        "tab_settings": "Ajustes",
        "tab_repos": "Repositorios",
        "enable_all": "Activar todo",
        "disable_all": "Desactivar todo",
        "save": "Guardar",
        "language": "Idioma",
        "refresh": "Actualizar",
        "create_repo": "Crear repositorio",
        "repo_name": "Nombre del repositorio",
        "private": "Privado",
        "no_token": "No hay token de GitHub (GITHUB_TOKEN).",
        "saved": "Guardado.",
    },
    "fr": {
        "title": "Centre de Controle Cursed Island",
        "tab_dashboard": "Tableau de bord",
        "tab_settings": "Parametres",
        "tab_repos": "Depots",
        "enable_all": "Tout activer",
        "disable_all": "Tout desactiver",
        "save": "Enregistrer",
        "language": "Langue",
        "refresh": "Actualiser",
        "create_repo": "Creer un depot",
        "repo_name": "Nom du depot",
        "private": "Prive",
        "no_token": "Aucun jeton GitHub (GITHUB_TOKEN).",
        "saved": "Enregistre.",
    },
}


def t(key: str, language: str = "en") -> str:
    """Translate ``key`` into ``language``, falling back to English then key."""
    lang = language if language in _STRINGS else "en"
    return _STRINGS[lang].get(key) or _STRINGS["en"].get(key, key)
