"""Headless command line interface for the control center.

Lets you control everything without a display — useful on servers, in CI, or
when Tkinter is unavailable. Run ``python -m pcapp.cli --help``.
"""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from . import config as config_module
from .repo_manager import RepoManager, RepoManagerError
from .toolkit import Toolkit


def _cmd_modules(args: argparse.Namespace) -> int:
    toolkit = Toolkit()
    if args.enable_all:
        toolkit.enable_all()
        toolkit.save()
    elif args.disable_all:
        toolkit.disable_all()
        toolkit.save()
    elif args.enable:
        for key in args.enable:
            toolkit.set_enabled(key, True)
        toolkit.save()
    elif args.disable:
        for key in args.disable:
            toolkit.set_enabled(key, False)
        toolkit.save()

    for module in toolkit.list_modules():
        mark = "[x]" if module.enabled else "[ ]"
        print(f"{mark} {module.key:<14} {module.name} — {module.description}")
    return 0


def _cmd_repos(args: argparse.Namespace) -> int:
    manager = RepoManager()
    try:
        if args.create:
            repo = manager.create_repo(
                args.create,
                description=args.description or "",
                private=not args.public,
                owner=args.owner or "",
            )
            print(f"Created {repo.full_name} -> {repo.html_url}")
        else:
            for repo in manager.list_repos():
                visibility = "private" if repo.private else "public"
                print(f"{repo.full_name:<40} ({visibility})")
    except RepoManagerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def _cmd_config(args: argparse.Namespace) -> int:
    cfg = config_module.load()
    if args.set_language:
        cfg["language"] = args.set_language
        path = config_module.save(cfg)
        print(f"language set to {args.set_language} ({path})")
    else:
        print(f"language: {cfg.get('language')}")
        print(f"config file: {config_module.config_path()}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pcapp", description="Cursed Island Control Center (CLI)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_mod = sub.add_parser("modules", help="list/toggle toolkit modules")
    p_mod.add_argument("--enable", nargs="+", metavar="KEY", help="enable modules")
    p_mod.add_argument("--disable", nargs="+", metavar="KEY", help="disable modules")
    p_mod.add_argument("--enable-all", action="store_true")
    p_mod.add_argument("--disable-all", action="store_true")
    p_mod.set_defaults(func=_cmd_modules)

    p_repo = sub.add_parser("repos", help="list/create GitHub repositories")
    p_repo.add_argument("--create", metavar="NAME", help="create a repository")
    p_repo.add_argument("--description", help="repository description")
    p_repo.add_argument("--owner", help="organisation owner (default: your user)")
    p_repo.add_argument("--public", action="store_true", help="make it public")
    p_repo.set_defaults(func=_cmd_repos)

    p_cfg = sub.add_parser("config", help="view/change configuration")
    p_cfg.add_argument("--set-language", metavar="LANG", help="e.g. en, de, es, fr")
    p_cfg.set_defaults(func=_cmd_config)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
