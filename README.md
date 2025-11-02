# 🧰 CraftBase Backend

CraftBase is the backend service for a modern **marketplace platform** that connects customers with local craftsmen and service providers — from electricians and plumbers to window installers and HVAC experts.

Built with **FastAPI**, **PostgreSQL**, and **Docker**, it provides a modular, scalable foundation for service listings, job management, and user authentication.

---

## 🚀 Tech Stack

| Layer | Technology                                                     |
|-------|----------------------------------------------------------------|
| **Framework** | [FastAPI](https://fastapi.tiangolo.com/)                       |
| **Database** | PostgreSQL (planned)                                            |
| **Migrations** | Alembic                                                        |
| **Cache / Queue** | Redis (planned)                                                            |
| **Environment Management** | [pyenv](https://github.com/pyenv/pyenv), [uv](https://docs.astral.sh/uv/) |
| **Containerization** | Docker & Docker Compose                                        |
| **Code Quality** | Ruff, mypy, pre-commit                                    |
| **CI/CD** | GitHub Actions (planned)                                       |

---

## 🧩 Project Setup

### 1. Clone the repository
```bash
    git clone https://github.com/<your-org>/craftbase.git
    cd craftbase
```

### 2. Run
```bash
  make build
```