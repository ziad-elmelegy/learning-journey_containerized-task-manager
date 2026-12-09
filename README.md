# Docker Task Manager

A containerized 3-tier Task Management application orchestrated with **Docker** and **Docker Compose**, integrating **Nginx**, **Flask (Gunicorn)**, and **PostgreSQL**.

## Project Scope & Role

> **Note:** The core application source code (Frontend static files, Flask Backend logic, and PostgreSQL initialization schema) was provided as a pre-built application baseline.  
> **My work in this repository focuses exclusively on the DevOps, containerization, and infrastructure orchestration layer**, including writing production-ready `Dockerfile`s, managing environment variables, setting up network isolation, healthchecks, resource limits, and persistent storage via `docker-compose.yml`.

## Architecture

The system is structured into three isolated containerized services:

* **Frontend (`nginx`):** Serves the static UI and acts as a reverse proxy, forwarding `/api/*` requests to the backend service on port `5000`.
* **Backend (`Flask` + `Gunicorn`):** Built using a multi-stage `Dockerfile`, running on Gunicorn as a non-root system user (`appuser`) with CPU/memory limits and `stdout`/`stderr` logging.
* **Database (`PostgreSQL`):** Persists data via a named Docker volume and automatically initializes tables/seed data from `/docker-entrypoint-initdb.d/` on first startup.

