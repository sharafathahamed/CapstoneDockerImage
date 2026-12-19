# Capstone 06 starter kit — NimbusDocs API

Capstone brief: **Capstone 06 – Multi-Region Deployment** (PDF from your trainer).

> **You do not write or change application code.** Everything under `app/` is provided. You containerise it, deploy
> it to AWS and Azure, secure it, automate it, monitor it, break it on purpose, and tear it down.

## What the application does

A small API whose /bench endpoint does a fixed amount of CPU and disk work, so every region and cloud is measured on identical work. Set CLOUD and REGION at deploy time; /version and every log line report them.

## What's in this kit

| Path | What it is |
|---|---|
| `app/` | Application source: `main.py`, `platform_lib.py` (shared logging/secrets/storage helpers) |
| `requirements.txt` | Python dependencies (pinned) |
| `scripts/` | Smoke tests, scenario tests and k6 load scripts |
| `README.md` | This file |

You add: `Dockerfile`, `.dockerignore`, `infra/aws`, `infra/azure`, `.github/workflows/`, and the evidence folders listed in your brief.

## Run it locally first (no Docker)

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
KIT=$PWD; cd app && CLOUD=aws REGION=ap-south-1 GIT_SHA=local uvicorn main:app --host 0.0.0.0 --port 8080
# new terminal, from the kit root:
./scripts/smoke.sh http://localhost:8080 ap-south-1
```

## How to run it in a container (what your Dockerfile must achieve)

- Python 3.12 base image; install `requirements.txt`; copy `app/` into the working directory.
- Start command: `uvicorn main:app --host 0.0.0.0 --port <PORT>` (use the port your trainer assigned).
- Run as a non-root user; add a `HEALTHCHECK` on the health path; pass `GIT_SHA` as a build argument → environment variable.
- Logs go to stdout as JSON — don't write log files.

## Settings (environment variables)

| Variable | Purpose | Default |
|---|---|---|
| `CLOUD / REGION` | Required for this capstone: e.g. aws / ap-south-1 | local |
| `GIT_SHA` | Short commit SHA, reported by /version | unknown |
| `IMAGE_DIGEST` | Image digest you deployed (set by your pipeline), reported by /version | unknown |
| `CLOUD / REGION` | aws or azure / region name, reported by /version and in every log line | local |
| `LOG_FORMAT` | json (one JSON object per line on stdout) or text | json |
| `SEED` | Your learner seed from the trainer; makes your synthetic data unique | 1000 |
| `FAULT_RATE` | 0.0–1.0 share of API requests that return 500 (never /health or /version) | 0 |

## Endpoints you will test (not build)

| Endpoint | Behaviour |
|---|---|
| `GET /health · GET /version` | version shows cloud + region |
| `GET /bench?work=light|standard|heavy` | fixed work; returns serverMs |
| `GET /metrics-summary` | p50/p95/p99 of the last 500 bench calls (server side) |

Seed data: No data store.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/smoke.sh BASE_URL [EXPECTED_REGION]` | checks + region assertion |
| `scripts/bench.js (k6)` | 10 / 50 / 100 req/s stages, 3 min each, CSV output |
| `scripts/summarise.py results/*.csv` | markdown table of p50/p95/p99/error per stage |

All shell scripts need `bash`, `curl` and `python3`. k6 scripts need [k6](https://k6.io). Run scripts from the kit root.

## Rules

- Never commit secrets, key files or `local-secrets/`. Run `gitleaks detect` before every push.
- Synthetic data only. Deploy only in your approved sandbox, regions and budget.
