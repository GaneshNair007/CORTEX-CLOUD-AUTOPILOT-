"""Bridge between CORTEX Cloud Autopilot and Future AGI Omega (`omega-client`).

Follows the official `omega-client` thread/run protocol (`omega serve`).
Never logs or returns bearer tokens, and reports unavailability honestly when
`OMEGA_SERVER_URL` / `OMEGA_BEARER_TOKEN` or `omega-client` is not installed.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Any, Dict, Optional

REPO_ROOT = Path(__file__).resolve().parents[2]


def _omega_client_installed() -> bool:
    try:
        import omega_client  # type: ignore  # noqa: F401

        return True
    except ImportError:
        return False


def get_integration_status() -> Dict[str, Any]:
    """Return safe, secret-free readiness status for Night Shift components."""
    omega_url = os.getenv("OMEGA_SERVER_URL", "").strip()
    omega_token_set = bool(os.getenv("OMEGA_BEARER_TOKEN", "").strip())
    sonar_host = os.getenv("SONAR_HOST_URL", "https://sonarcloud.io").strip()
    sonar_token_set = bool(os.getenv("SONAR_TOKEN", "").strip())

    return {
        "omega": {
            "sdk_installed": _omega_client_installed(),
            "server_url_configured": bool(omega_url),
            "bearer_token_configured": omega_token_set,
            "cli_available": shutil.which("omega") is not None,
            "team_definition_present": (REPO_ROOT / "nightshift" / "omega" / "src" / "nightshift-team.ts").exists(),
            "mode": "connected" if (_omega_client_installed() and omega_url and omega_token_set) else "standby",
        },
        "tirion": {
            "cli_available": shutil.which("tirion") is not None,
            "rules_present": (REPO_ROOT / "nightshift" / "tirion" / "rules.md").exists(),
            "script_present": (REPO_ROOT / "nightshift" / "tirion" / "run_nightshift_tirion.ps1").exists(),
        },
        "sonarqube": {
            "properties_present": (REPO_ROOT / "sonar-project.properties").exists(),
            "workflow_present": (REPO_ROOT / ".github" / "workflows" / "sonarqube.yml").exists(),
            "scanner_cli_available": shutil.which("sonar-scanner") is not None,
            "host_url": sonar_host,
            "token_configured": sonar_token_set,
        },
    }


class OmegaNightShiftBridge:
    """Thin wrapper over Future AGI's zero-dependency `omega-client` SDK."""

    def __init__(
        self,
        server_url: Optional[str] = None,
        bearer_token: Optional[str] = None,
        entry_id: Optional[str] = None,
        timeout: int = 45,
    ):
        self.server_url = (server_url if server_url is not None else os.getenv("OMEGA_SERVER_URL", "")).strip()
        self.bearer_token = (bearer_token if bearer_token is not None else os.getenv("OMEGA_BEARER_TOKEN", "")).strip()
        self.entry_id = (entry_id if entry_id is not None else os.getenv("OMEGA_ENTRY_ID", "")).strip()
        self.timeout = timeout

    @property
    def is_configured(self) -> bool:
        return bool(self.server_url and self.bearer_token)

    def dispatch_cycle(self, goal: str, thread_id: Optional[str] = None) -> Dict[str, Any]:
        """Dispatch a Night Shift goal to an Omega deployment if configured.

        Returns a structured status dict without throwing when Omega is absent.
        """
        if not self.is_configured:
            return {
                "dispatched": False,
                "status": "skipped_unconfigured",
                "reason": "OMEGA_SERVER_URL and OMEGA_BEARER_TOKEN are not set.",
            }

        try:
            from omega_client import connect  # type: ignore
        except ImportError:
            return {
                "dispatched": False,
                "status": "skipped_sdk_missing",
                "reason": "Install `omega-client` (pip install omega-client) to dispatch live Omega runs.",
            }

        try:
            client = connect(self.server_url, self.bearer_token, timeout=self.timeout)
            entry_id = self.entry_id
            if not entry_id:
                entries = client.entries()
                if not entries:
                    return {
                        "dispatched": False,
                        "status": "error_no_entries",
                        "reason": "Omega deployment returned no runnable entries.",
                    }
                entry_id = entries[0]["id"] if isinstance(entries[0], dict) else str(entries[0])

            if not thread_id:
                thread = client.threads.create({"entryId": entry_id})
                thread_id = thread["id"]

            result = client.runs.wait({"input": goal}, thread_id=thread_id)
            return {
                "dispatched": True,
                "status": "completed",
                "entry_id": entry_id,
                "thread_id": thread_id,
                "result": result,
            }
        except Exception as exc:
            return {
                "dispatched": False,
                "status": "error",
                "reason": str(exc),
            }
