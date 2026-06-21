"""Create and manage GitHub repositories from the control center.

Uses the GitHub REST API via the standard library only (``urllib``), so there
are no third-party dependencies. Authentication uses a personal access token
read from the ``GITHUB_TOKEN`` environment variable (or passed explicitly).
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

API_ROOT = "https://api.github.com"


class RepoManagerError(RuntimeError):
    """Raised when a GitHub API call fails."""


@dataclass
class Repo:
    name: str
    full_name: str
    private: bool
    html_url: str
    description: str = ""

    @classmethod
    def from_api(cls, data: Dict[str, Any]) -> "Repo":
        return cls(
            name=data.get("name", ""),
            full_name=data.get("full_name", ""),
            private=bool(data.get("private", False)),
            html_url=data.get("html_url", ""),
            description=data.get("description") or "",
        )


class RepoManager:
    """Thin wrapper around the GitHub REST API for repository management."""

    def __init__(self, token: Optional[str] = None, *, api_root: str = API_ROOT):
        self.token = token or os.environ.get("GITHUB_TOKEN", "")
        self.api_root = api_root.rstrip("/")

    @property
    def authenticated(self) -> bool:
        return bool(self.token)

    # -- low level ---------------------------------------------------------
    def _request(self, method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Any:
        if not self.token:
            raise RepoManagerError(
                "No GitHub token configured. Set the GITHUB_TOKEN environment "
                "variable or pass a token."
            )
        url = f"{self.api_root}{path}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        request = urllib.request.Request(url, data=data, method=method)
        request.add_header("Authorization", f"Bearer {self.token}")
        request.add_header("Accept", "application/vnd.github+json")
        request.add_header("X-GitHub-Api-Version", "2022-11-28")
        request.add_header("User-Agent", "cursed-island-control-center")
        if data is not None:
            request.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(request) as response:  # noqa: S310 (trusted host)
                raw = response.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RepoManagerError(f"GitHub API {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise RepoManagerError(f"Network error: {exc.reason}") from exc

    # -- high level --------------------------------------------------------
    def list_repos(self, *, per_page: int = 30) -> List[Repo]:
        """List repositories the authenticated user can access."""
        data = self._request("GET", f"/user/repos?per_page={per_page}&sort=updated")
        return [Repo.from_api(item) for item in data]

    def create_repo(
        self,
        name: str,
        *,
        description: str = "",
        private: bool = True,
        auto_init: bool = True,
        owner: str = "",
    ) -> Repo:
        """Create a repository for the user or an organisation (``owner``)."""
        if not name:
            raise RepoManagerError("Repository name must not be empty.")
        body = {
            "name": name,
            "description": description,
            "private": private,
            "auto_init": auto_init,
        }
        path = f"/orgs/{owner}/repos" if owner else "/user/repos"
        return Repo.from_api(self._request("POST", path, body))

    def delete_repo(self, owner: str, name: str) -> None:
        """Delete ``owner/name``. Requires the ``delete_repo`` token scope."""
        if not owner or not name:
            raise RepoManagerError("Both owner and repository name are required.")
        self._request("DELETE", f"/repos/{owner}/{name}")

    def set_visibility(self, owner: str, name: str, *, private: bool) -> Repo:
        """Toggle a repository between private and public."""
        return Repo.from_api(
            self._request("PATCH", f"/repos/{owner}/{name}", {"private": private})
        )
