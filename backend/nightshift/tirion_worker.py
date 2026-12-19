"""Headless Sonar Tirion worker wrapper for Night Shift agent handoffs.

Calls `tirion --prompt <task>` when Tirion CLI is installed on the host.
Never invents execution results when the CLI is absent.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional

REPO_ROOT = Path(__file__).resolve().parents[2]


def run_tirion_prompt(
    prompt: str,
    cwd: Optional[Path] = None,
    timeout_seconds: int = 300,
) -> Dict[str, Any]:
    """Invoke headless Tirion CLI for a bounded maintenance/remediation task."""
    tirion_bin = shutil.which("tirion")
    if not tirion_bin:
        return {
            "executed": False,
            "status": "skipped_cli_missing",
            "reason": "Tirion CLI is not installed on PATH. Install from https://www.tirioncode.com/docs/.",
        }

    work_dir = cwd or REPO_ROOT
    try:
        completed = subprocess.run(
            [tirion_bin, "--prompt", prompt],
            cwd=str(work_dir),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        return {
            "executed": True,
            "status": "ok" if completed.returncode == 0 else "failed",
            "returncode": completed.returncode,
            "stdout_tail": completed.stdout[-2000:],
            "stderr_tail": completed.stderr[-1000:],
        }
    except subprocess.TimeoutExpired:
        return {
            "executed": True,
            "status": "timeout",
            "reason": f"Tirion timed out after {timeout_seconds}s.",
        }
    except OSError as exc:
        return {
            "executed": False,
            "status": "error",
            "reason": str(exc),
        }
