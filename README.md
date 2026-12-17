# 📚 ShelfWise: Library Management System (Dockerized)

**IT 120 – Integrative Programming and Technologies 2 · Final Project · 1st Semester 2026–2027**

ShelfWise is a web-based Library Management System built with **Flask (Python)** and **PostgreSQL**. It runs as a **multi-container application with Docker Compose**. Its data-access layer uses the **Repository Pattern**.

| | |
|---|---|
| **Features** | Book catalog (add, view, edit, delete, search) · Member registration · Borrowing and returning with due dates · Overdue tracking · Dashboard |
| **Design Pattern** | Repository Pattern (with a Service Layer, in an MVC-style structure) |
| **Containers** | `web` (Flask + Gunicorn) and `db` (PostgreSQL 16) |
| **Group Members** | Psahmm Gabriel Jonio · James Roland Salar · Jesriel T. Valeroso |

---

## 1. Prerequisites

| Tool | Version | Check with |
|---|---|---|
| Docker Desktop (Windows/macOS) or Docker Engine (Linux) | 24 or newer | `docker --version` |
| Docker Compose v2 (included in Docker Desktop) | 2.20 or newer | `docker compose version` |
| Git | any | `git --version` |

> Windows users: start **Docker Desktop** and wait until it says *"Engine running"* before running any commands.

## 2. Quick Start

```bash
# 1. Get the code
git clone https://github.com/<your-username>/shelfwise-library.git
cd shelfwise-library

# 2. Create your environment file from the template (then edit the passwords)
cp .env.example .env          # Windows PowerShell: copy .env.example .env

# 3. Build the image and start both containers in the background
docker compose up --build -d

# 4. Check that both services are running (db should say "healthy")
docker compose ps
```

Open **http://localhost:8000** in your browser.
Check the database connection at **http://localhost:8000/health**.

To stop everything:

```bash
docker compose down        # stops and removes containers, KEEPS the data
docker compose down -v     # also deletes the database volume (fresh start)
```

## 3. Project Structure

```
shelfwise-library/
├── app/
│   ├── __init__.py                 # App factory: registers controllers
│   ├── config.py                   # Reads settings from environment variables
│   ├── db.py                       # PostgreSQL connection helper
│   ├── models/__init__.py          # MODEL: Book, Member, Loan data classes
│   ├── repositories/               # ★ REPOSITORY PATTERN
│   │   ├── base_repository.py      #   Abstract contract (interface)
│   │   ├── postgres_repositories.py#   PostgreSQL implementations (all SQL lives here)
│   │   └── memory_repositories.py  #   In-memory implementations (used by tests)
│   ├── services/
│   │   ├── __init__.py             #   Wires the concrete repositories in (one place)
│   │   └── library_service.py      #   Business rules: borrow, return, limits
│   ├── controllers/                # CONTROLLER: Flask blueprints (routes)
│   ├── templates/                  # VIEW: HTML (Jinja2)
│   └── static/style.css
├── db/init.sql                     # Schema + sample data (runs on first start)
├── tests/test_library_service.py   # Unit tests using in-memory repositories
├── Dockerfile                      # Builds the web application image
├── compose.yaml                    # Defines the web + db services
├── .env.example                    # Template for environment variables
├── .dockerignore / .gitignore
├── requirements.txt
└── wsgi.py                         # Entry point for Gunicorn
```

## 4. Docker Architecture

```
 Web Browser ──► localhost:8000 ──► [ web container :5000 ] ──► [ db container :5432 ]
                 (port mapping)      Flask + Gunicorn            PostgreSQL 16
                                            └──── library_net (Compose network) ────┘
                                                                       │
                                                             pgdata (named volume)
```

| Requirement | How it is done |
|---|---|
| **Dockerfile** | `python:3.12-slim` base, installs requirements, copies code, runs as a non-root user, starts Gunicorn |
| **Port mapping** | `8000:5000`: host port 8000 → container port 5000 (change with `APP_PORT` in `.env`) |
| **Environment variables** | DB credentials and `SECRET_KEY` come from `.env` (not committed; see `.gitignore`) |
| **Named volume** | `pgdata` → `/var/lib/postgresql/data` keeps database data after containers are removed |
| **Bind mount** | `./db/init.sql` → `/docker-entrypoint-initdb.d/init.sql` creates tables and sample data on first run |
| **Network** | `library_net`: the web app reaches the database using the hostname `db` |
| **Health checks** | `db` uses `pg_isready`; `web` waits for `db` to be healthy (`depends_on: condition: service_healthy`) |
| **Database security** | The `db` service publishes **no** ports, so only the web container can reach it |

## 5. Docker Command Reference (used in the demo)

```bash
# Versions
docker --version
docker compose version

# Build an image only (without Compose)
docker build -t shelfwise-web:1.0 .
docker images

# Compose: build and run both services
docker compose up --build -d
docker compose ps
docker compose logs            # all services
docker compose logs -f web     # follow web logs (Ctrl+C to exit)

# Containers
docker ps
docker ps -a
docker logs shelfwise_web
docker inspect shelfwise_web
docker inspect -f "{{json .NetworkSettings.Ports}}" shelfwise_web
docker stop shelfwise_web
docker start shelfwise_web
docker rm -f shelfwise_web     # remove (then: docker compose up -d to recreate)

# Volumes
docker volume ls
docker volume inspect shelfwise_pgdata

# Prove the web container can talk to the database container
docker compose exec web python -c "import urllib.request;print(urllib.request.urlopen('http://localhost:5000/health').read().decode())"
docker compose exec db psql -U library_user -d library_db -c "SELECT title, available_copies FROM books;"

# Stop everything
docker compose down
```

## 6. Testing Data Persistence (Volume Demo)

1. Add a new book in the browser (for example, *"Persistence Test Book"*).
2. Run `docker compose down`. The containers are removed.
3. Run `docker compose up -d`. New containers are created.
4. Refresh the Books page. The book is **still there**, because it was saved in the `pgdata` volume.
5. (Optional) `docker compose down -v` deletes the volume, and the next start begins with only the sample data.

## 7. Running the Unit Tests

The tests use the **in-memory repositories**, so no database is needed:

```bash
docker compose exec web python -m pytest -v
```

## 8. Troubleshooting

| Problem | Fix |
|---|---|
| `port is already allocated` | Change `APP_PORT=8080` in `.env`, then `docker compose up -d` and open http://localhost:8080 |
| `/health` shows `unreachable` | Run `docker compose ps`; wait until `db` is **healthy**; check `docker compose logs db` |
| Password changes in `.env` don't work | The DB user is created only on the first run. Run `docker compose down -v` then `docker compose up -d` |
| Sample data not showing | Same as above: `init.sql` only runs when the volume is empty |
| `docker: command not found` / cannot connect to daemon | Start Docker Desktop and wait for "Engine running" |

## 9. Technologies Used

Python 3.12 · Flask 3.1 · Gunicorn · psycopg2 · PostgreSQL 16 · HTML/CSS (Jinja2) · pytest · Docker · Docker Compose
