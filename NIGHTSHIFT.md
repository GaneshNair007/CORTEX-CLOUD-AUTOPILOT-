# Night Shift Hackathon Integration — CORTEX Cloud Autopilot

This repository is configured for the **WeMakeDevs Night Shift** hackathon (December 17–23, 2026) sponsored by **Sonar** and **Future AGI**.

## Architecture

| Component | Location | Role |
| --- | --- | --- |
| **Future AGI Omega team** | [`nightshift/omega/src/nightshift-team.ts`](nightshift/omega/src/nightshift-team.ts) | Multi-agent SRE society (`@future-agi/omega-core`, `@future-agi/omega-sdk`, `@future-agi/omega-memory`) with deterministic `verifyNode` checks backed by CORTEX policies. |
| **Python Omega bridge** | [`backend/nightshift/omega_bridge.py`](backend/nightshift/omega_bridge.py) | Connects to `omega serve` via the zero-dependency `omega-client` Python SDK. Reports honest standby status when unconfigured. |
| **Sonar Tirion worker & rules** | [`nightshift/tirion/rules.md`](nightshift/tirion/rules.md), [`backend/nightshift/tirion_worker.py`](backend/nightshift/tirion_worker.py) | Defines overnight coding guardrails and invokes headless `tirion --prompt` for bounded maintenance tasks. |
| **SonarQube quality gate** | [`sonar-project.properties`](sonar-project.properties), [`.github/workflows/sonarqube.yml`](.github/workflows/sonarqube.yml) | Runs automated SonarQube Cloud analysis on `main` and pull requests when `SONAR_TOKEN` is configured. |
| **Crash-safe 6-hour runner** | [`backend/nightshift/runner.py`](backend/nightshift/runner.py) | Executes bounded overnight cycles with atomic step checkpoints (`runs/checkpoint.json`) and timestamped JSONL logs (`runs/run_log.jsonl`). |
| **Morning Report generator** | [`backend/nightshift/morning_report.py`](backend/nightshift/morning_report.py) | Builds a concise Markdown & JSON handover brief at `nightshift/reports/MORNING_REPORT.md`. |
| **OTel-compatible GenAI tracing** | [`backend/nightshift/telemetry.py`](backend/nightshift/telemetry.py) | Emits structured trace spans (`trace_id`, `span_id`, `duration_ms`, `gen_ai.agent.name`) to `runs/traces.jsonl`. |
| **MCP server (read-only)** | [`nightshift/mcp/cortex_mcp_server.py`](nightshift/mcp/cortex_mcp_server.py) | Stdio JSON-RPC MCP server exposing `get_nightshift_status`, `get_morning_report`, and `get_sonarqube_status` for Tirion/Omega. |
| **Open-source license** | [`LICENSE`](LICENSE) | MIT License. |

## Quickstart

### 1. Run a single verification cycle (pull-the-plug ready)

```powershell
python -m backend.nightshift.runner --cycles 1
```

Logs are written to `runs/run_log.jsonl`, checkpoints to `runs/checkpoint.json`, and the handover report to `nightshift/reports/MORNING_REPORT.md`.

### 2. Run the 6-hour unattended Night Shift

```powershell
python -m backend.nightshift.runner --duration-minutes 360 --interval-minutes 30
```

Add `--enable-tirion` when `tirion` CLI is installed on `PATH`.

### 3. Pull-the-plug crash recovery test

Stop the runner mid-cycle (e.g. close the terminal or press `Ctrl+C`), then run the same command again **without** `--reset`. It reads `runs/checkpoint.json`, skips steps that already completed, finishes the remaining steps, and appends the completed cycle to `runs/run_log.jsonl`.

### 4. Set up Future AGI Omega (Node.js >= 22.18)

```powershell
npm i -g @future-agi/omega
cd nightshift/omega
npm install
npm run dry-run
```

For live Python-to-Omega dispatch, install `omega-client` and set:

```env
OMEGA_SERVER_URL=http://127.0.0.1:4000
OMEGA_BEARER_TOKEN=your-omega-bearer-token
```

### 5. Set up Sonar Tirion

Install Tirion on Windows (PowerShell, non-admin):

```powershell
$installer = (iwr -UseBasicParsing -ErrorAction Stop 'https://raw.githubusercontent.com/tirioncode/tirion/main/install.ps1').Content; & ([scriptblock]::Create([string] $installer))
```

Then run an overnight Tirion session:

```powershell
./nightshift/tirion/run_nightshift_tirion.ps1
```

### 6. Set up SonarQube Cloud

1. Import this public GitHub repo into [SonarQube Cloud](https://www.sonarsource.com/products/sonarqube/cloud/signup-free/).
2. Add `SONAR_TOKEN` under GitHub **Settings → Secrets and variables → Actions**.
3. Confirm the **SonarQube Quality Gate** workflow passes on `main`.

## API Endpoints Added

- `GET /api/nightshift/status` — Safe integration status, cycle count, latest cycle, and active checkpoint.
- `GET /api/nightshift/morning-report` — Structured summary and Markdown Morning Report.
- `POST /api/nightshift/cycle` — Triggers one crash-safe Night Shift audit cycle.

## Submission Readiness Checklist

**Completed in code:**
- [x] MIT `LICENSE` added
- [x] `sonar-project.properties` & `.github/workflows/sonarqube.yml` added
- [x] Future AGI Omega team using `@future-agi/omega-core` (not `@omega`) + Python `omega-client` bridge
- [x] Sonar Tirion rules, PowerShell launcher, and headless `tirion --prompt` worker
- [x] Crash-safe step-checkpointed 6-hour runner (`runs/checkpoint.json`, `runs/run_log.jsonl`)
- [x] Morning Report generator (`nightshift/reports/MORNING_REPORT.md`) & API endpoints
- [x] Unit tests for Night Shift modules and crash recovery
- [x] **SonarQube Cloud** project created: `https://sonarcloud.io/project/overview?id=GaneshNair007_CORTEX-CLOUD-AUTOPILOT` (`SONAR_TOKEN` configured in GitHub Actions secrets)

**Still required before submitting (manual):**
- [ ] Confirm the **SonarQube Quality Gate** workflow turns green on `main`
- [ ] Complete the real **6-hour unattended shift** (running live now via `backend.nightshift.runner`) to capture authentic `runs/` logs
- [ ] Record a **≤ 3-minute demo video** showing Tirion, Omega agents running, the **pull-the-plug test**, and the Morning Report
- [ ] Submit the **feedback form** on the WeMakeDevs Night Shift project page
- [ ] *(Important rule note)* This repository has pre-existing commits from September–October 2026. Night Shift Rule 02 requires code, agents, and the SonarQube project to be created during December 17–23, 2026. Confirm with organizers on Discord whether using this repo as the target codebase maintained by a newly created Night Shift agent repo is preferred.

## AI Coding Tools Used

- **Tirion** (Sonar) — intended primary coding/remediation agent for Night Shift runs.
- **Google Antigravity** — used to scaffold the Night Shift integration layer, crash-safe runner, SonarQube workflow, tests, and documentation.
