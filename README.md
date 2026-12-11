# Terenga

Lightweight FastAPI microservice built as the reference workload for the **Prox-K8S GitOps CI/CD pipeline** (`amyloth-lab/homelab-gitops`).

## Endpoints

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/` | `GET` | Service metadata (`service`, `environment`, `version`, `git_sha`) |
| `/healthz` | `GET` | Kubernetes liveness probe (`{"status": "alive"}`) |
| `/readyz` | `GET` | Kubernetes readiness probe (`{"status": "ready"}`) |

## Architecture & Security Highlights

- **Non-Root Multi-Stage Container:** Built from `python:3.12-slim` via `Containerfile` and runs as unprivileged `appuser` (`UID 10001`) on port `8080`.
- **Daemonless CI Builds:** Built and tested on an Oracle Linux 9 Jenkins runner using **Podman 5.x**, rootless **`pasta`** networking, and **systemd Quadlets**.
- **Immutable GitOps Promotion:** Jenkins pushes SHA-tagged OCI images to `ghcr.io/amyloth-lab/terenga` and updates Kustomize image tags in `amyloth-lab/homelab-gitops` for ArgoCD reconciliation.

## Local Build & Verification (Podman)

```bash
# Build image with current short Git SHA
SHORT_SHA=$(git rev-parse --short HEAD)
podman build --build-arg GIT_SHA="${SHORT_SHA}" -t localhost/terenga:${SHORT_SHA} -f Containerfile .

# Run unit tests inside the built container
podman run --rm localhost/terenga:${SHORT_SHA} pytest -v

# Smoke-test HTTP endpoints
podman run -d --name terenga-smoke -p 18080:8080 localhost/terenga:${SHORT_SHA}
curl -s http://localhost:18080/healthz
podman rm -f terenga-smoke

Repository Structure

terenga/
├── app/
│   ├── __init__.py
│   └── main.py          # FastAPI application & health endpoints
├── tests/
│   └── test_main.py     # Pytest endpoint tests
├── Containerfile        # Multi-stage non-root OCI image definition
├── pyproject.toml       # Pytest pythonpath and /tmp cache config
├── requirements.txt     # Pinned Python dependencies
└── README.md
