"""Tkinter desktop GUI for the Cursed Island Control Center.

Tkinter ships with the Python standard library, so no extra install is needed.
If no display is available the GUI raises a clear error; use the CLI instead
(``python -m pcapp.cli``).
"""

from __future__ import annotations

import threading
from typing import Dict

from . import config as config_module
from .i18n import LANGUAGES, t
from .repo_manager import RepoManager, RepoManagerError
from .toolkit import Toolkit


def run() -> None:
    # Imported lazily so the rest of the package works in headless environments.
    import tkinter as tk
    from tkinter import messagebox, ttk

    toolkit = Toolkit()
    config = toolkit.config
    manager = RepoManager()
    lang = config.get("language", "en")

    root = tk.Tk()
    root.title(t("title", lang))
    root.geometry("640x520")

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=8, pady=8)

    # --- Dashboard tab: module toggles -----------------------------------
    dashboard = ttk.Frame(notebook)
    notebook.add(dashboard, text=t("tab_dashboard", lang))

    module_vars: Dict[str, tk.BooleanVar] = {}

    def on_toggle(key: str) -> None:
        toolkit.set_enabled(key, module_vars[key].get())
        toolkit.save()

    for module in toolkit.list_modules():
        var = tk.BooleanVar(value=module.enabled)
        module_vars[module.key] = var
        row = ttk.Frame(dashboard)
        row.pack(fill="x", padx=12, pady=4)
        ttk.Checkbutton(
            row, text=module.name, variable=var,
            command=lambda k=module.key: on_toggle(k),
        ).pack(side="left")
        ttk.Label(row, text=module.description, foreground="#666").pack(
            side="left", padx=8
        )

    def set_all(value: bool) -> None:
        for key, var in module_vars.items():
            var.set(value)
            toolkit.set_enabled(key, value)
        toolkit.save()

    btns = ttk.Frame(dashboard)
    btns.pack(fill="x", padx=12, pady=12)
    ttk.Button(btns, text=t("enable_all", lang), command=lambda: set_all(True)).pack(
        side="left", padx=4
    )
    ttk.Button(btns, text=t("disable_all", lang), command=lambda: set_all(False)).pack(
        side="left", padx=4
    )

    # --- Settings tab -----------------------------------------------------
    settings = ttk.Frame(notebook)
    notebook.add(settings, text=t("tab_settings", lang))

    ttk.Label(settings, text=t("language", lang)).pack(anchor="w", padx=12, pady=(16, 4))
    lang_var = tk.StringVar(value=LANGUAGES.get(lang, "English"))
    lang_box = ttk.Combobox(
        settings, textvariable=lang_var, values=list(LANGUAGES.values()),
        state="readonly",
    )
    lang_box.pack(anchor="w", padx=12)

    def save_settings() -> None:
        for code, name in LANGUAGES.items():
            if name == lang_var.get():
                config["language"] = code
                break
        config_module.save(config)
        messagebox.showinfo(t("title", lang), t("saved", lang))

    ttk.Button(settings, text=t("save", lang), command=save_settings).pack(
        anchor="w", padx=12, pady=12
    )

    # --- Repositories tab -------------------------------------------------
    repos = ttk.Frame(notebook)
    notebook.add(repos, text=t("tab_repos", lang))

    form = ttk.Frame(repos)
    form.pack(fill="x", padx=12, pady=8)
    ttk.Label(form, text=t("repo_name", lang)).pack(side="left")
    name_var = tk.StringVar()
    ttk.Entry(form, textvariable=name_var, width=28).pack(side="left", padx=6)
    private_var = tk.BooleanVar(value=bool(config.get("github", {}).get("default_private", True)))
    ttk.Checkbutton(form, text=t("private", lang), variable=private_var).pack(side="left")

    listing = tk.Text(repos, height=14, state="disabled")
    listing.pack(fill="both", expand=True, padx=12, pady=8)

    def write_listing(text: str) -> None:
        listing.configure(state="normal")
        listing.delete("1.0", "end")
        listing.insert("1.0", text)
        listing.configure(state="disabled")

    def refresh_repos() -> None:
        if not manager.authenticated:
            write_listing(t("no_token", lang))
            return

        def worker() -> None:
            try:
                items = manager.list_repos()
                lines = [
                    f"{r.full_name}  ({'private' if r.private else 'public'})"
                    for r in items
                ]
                root.after(0, lambda: write_listing("\n".join(lines) or "—"))
            except RepoManagerError as exc:
                root.after(0, lambda: write_listing(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def create_repo() -> None:
        name = name_var.get().strip()
        if not name:
            return

        def worker() -> None:
            try:
                repo = manager.create_repo(name, private=private_var.get())
                root.after(0, lambda: messagebox.showinfo(t("title", lang), repo.html_url))
                root.after(0, refresh_repos)
            except RepoManagerError as exc:
                root.after(0, lambda: messagebox.showerror(t("title", lang), str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    repo_btns = ttk.Frame(repos)
    repo_btns.pack(fill="x", padx=12, pady=4)
    ttk.Button(repo_btns, text=t("create_repo", lang), command=create_repo).pack(
        side="left", padx=4
    )
    ttk.Button(repo_btns, text=t("refresh", lang), command=refresh_repos).pack(
        side="left", padx=4
    )

    refresh_repos()
    root.mainloop()


if __name__ == "__main__":  # pragma: no cover
    run()
