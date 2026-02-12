# AI Loan Application – Deployment Guide

This guide covers how to deploy the AI Loan Application Processor (multi-agent loan processing system) in local, Docker, and cloud environments.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Environment Variables](#environment-variables)
3. [Local Deployment](#local-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Cloud Deployment Options](#cloud-deployment-options)
6. [Running Tests](#running-tests)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

- **Python**: 3.10 or higher (3.11+ recommended)
- **pip**: Latest version
- **Optional**: Docker and Docker Compose (for containerized deployment)
- **Optional**: Google Gemini API key (for enhanced AI analysis)
- **Optional**: SMTP credentials (for email notifications)

---

## Environment Variables

Create a `.env` file in the `Project` directory (or set these in your environment). The application loads from `Project/.env` by default.

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `GEMINI_API_KEY` | Google Gemini API key for AI analysis | No (optional) | — |
| `GEMINI_MODEL` | Gemini model name | No | — |
| `SMTP_SERVER` | SMTP server host | No (for email) | smtp.gmail.com |
| `SMTP_PORT` | SMTP port | No | 587 |
| `SMTP_USERNAME` | SMTP username | No | — |
| `SMTP_PASSWORD` | SMTP password / app password | No | — |
| `FROM_EMAIL` | Sender email for notifications | No | noreply@loanprocessor.com |
| `LOG_LEVEL` | Logging level (DEBUG, INFO, WARNING, ERROR) | No | INFO |
| `MAX_WORKERS` | Max parallel workers for workflow | No | 5 |

**Example `.env` (Project/.env):**

```env
# Optional: Gemini AI
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash

# Optional: Email notifications
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=noreply@yourdomain.com

# Application
LOG_LEVEL=INFO
MAX_WORKERS=5
```

> **Security:** Never commit `.env` or real API keys to version control. Use secrets management in production.

---

## Local Deployment

### 1. Clone and enter project

```bash
cd d:\Wiley\AI_loan_application
cd Project
```

### 2. Create virtual environment

```bash
python -m venv venv
```

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

Copy or create `Project/.env` with the variables above. You can run without Gemini/SMTP; those features are optional.

### 5. Run the application

From the **Project** directory (so `config.py` and `.env` are found):

```bash
python main.py
```

**CLI options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--scenario` | Test scenario: `excellent`, `moderate`, `high-risk` | excellent |
| `--log-level` | DEBUG, INFO, WARNING, ERROR | INFO |
| `--log-file` | Optional log file path | None |
| `--workers` | Max parallel workers | 5 |

**Examples:**

```bash
# Default (excellent applicant scenario)
python main.py

# Moderate risk scenario
python main.py --scenario moderate

# High-risk scenario with debug logging
python main.py --scenario high-risk --log-level DEBUG

# Write logs to file
python main.py --log-file logs/app.log --log-level INFO
```

**Exit codes:** `0` = success, `1` = error, `130` = interrupted (e.g. Ctrl+C).

---

## Docker Deployment

### Using the included Dockerfile

From the repository root (`AI_loan_application`):

**Build:**
```bash
docker build -t ai-loan-app -f Dockerfile .
```

**Run:**
```bash
docker run --env-file Project/.env ai-loan-app
```

With scenario and log level:
```bash
docker run --env-file Project/.env ai-loan-app python main.py --scenario moderate --log-level INFO
```

### Using Docker Compose

From the repository root:

```bash
docker-compose up --build
```

To run a specific scenario:
```bash
docker-compose run --rm app python main.py --scenario high-risk
```

To pass env vars without a file (e.g. in CI):
```bash
docker run -e GEMINI_API_KEY=your_key -e LOG_LEVEL=INFO ai-loan-app
```

---

## Cloud Deployment Options

### Azure (App Service / Container Apps)

1. Build and push image to Azure Container Registry (ACR).
2. Create App Service or Container Apps from the image.
3. Set environment variables (and secrets) in the service configuration.
4. Ensure Python 3.10+ base image if building from the provided Dockerfile.

### AWS (ECS / Lambda)

- **ECS:** Use the same Docker image; run as a task with env vars from Secrets Manager or Parameter Store.
- **Lambda:** Package the app and dependencies (e.g. with a Lambda layer); expose via API Gateway if you add an HTTP interface. Not required for current CLI-only usage.

### Google Cloud (Cloud Run)

1. Build and push to Artifact Registry.
2. Deploy to Cloud Run with env vars or Secret Manager.
3. Set memory/CPU as needed for LangGraph and optional Gemini calls.

### General production checklist

- Use a secrets manager (e.g. Azure Key Vault, AWS Secrets Manager) for `GEMINI_API_KEY`, `SMTP_PASSWORD`, etc.
- Set `LOG_LEVEL=INFO` or `WARNING` in production.
- Run tests in CI before deploy (see [Running Tests](#running-tests)).
- Consider resource limits (CPU/memory) when running in containers.

---

## Running Tests

From the repository root:

```bash
# Install dev dependencies if not already
pip install pytest pytest-cov

# Run tests
pytest pytest/ -v

# With coverage
pytest pytest/ -v --cov=Project --cov-report=term-missing
```

**Linux/macOS (if using run script):**
```bash
cd pytest && bash run.sh
```

Ensure the virtual environment is activated and that `Project` is on `PYTHONPATH` or run from the repo root so imports resolve.

---

## Troubleshooting

| Issue | What to check |
|-------|----------------|
| **ModuleNotFoundError** | Run from repo root or `Project`; ensure `venv` is activated and `pip install -r Project/requirements.txt` was run. |
| **Config / .env not found** | Run from `Project` directory or set `WORKING_DIR` so the process’s cwd contains `.env` (or set all variables in the environment). |
| **Gemini errors** | Verify `GEMINI_API_KEY` and `GEMINI_MODEL`; the app can run without Gemini (optional). |
| **Email not sending** | Check `SMTP_*` and `FROM_EMAIL`; use app passwords for Gmail. Email is optional. |
| **Docker: .env not loaded** | Use `--env-file Project/.env` or pass variables with `-e`. |
| **High memory usage** | Reduce `--workers` (e.g. `--workers 2`) or container memory limits. |

---

## Summary

- **Local:** `cd Project` → `python -m venv venv` → activate → `pip install -r requirements.txt` → configure `.env` → `python main.py [options]`.
- **Docker:** Build with the provided Dockerfile, run with `--env-file Project/.env` (or equivalent env).
- **Cloud:** Use the same image or package; configure env/secrets in your platform and follow the production checklist above.

For configuration details, see `Project/config.py` and the [Environment Variables](#environment-variables) section.
