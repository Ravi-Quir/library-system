# Library Management System (Dockerized)

IT 120 - Integrative Programming and Technologies 2, Final Project

**Members:** Jeuel Briane Tioaquen, Ravi Quir, Jastin Solis
**Section:** CSLM1

A simple web-based library system. The librarian can manage books and members, record borrowing and returning, and see overdue books with fines. It runs in two Docker containers, the Flask web app and the PostgreSQL database.

## Features

- Dashboard with totals and books that are not yet returned
- Add, edit, delete and search books
- Add, edit and delete members
- Borrow and return books, with available copies, due date and fine
- Library rules: borrowing limit, no borrowing if there is no copy left

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (must be open and running)
- Git

You do not need to install Python or PostgreSQL.

## How to run

1. Clone the repository and go inside the folder.

   ```
   git clone <repository link>
   cd <repository folder>
   ```

2. Copy `.env.example` to `.env`, then open `.env` and change `DB_PASSWORD` and `SECRET_KEY`.

   Windows PowerShell, Mac or Linux:

   ```
   cp .env.example .env
   ```

3. Build and run the containers.

   ```
   docker compose up --build -d
   ```

4. Open http://localhost:8000 in the browser.

5. To stop the system:

   ```
   docker compose down
   ```

The records are still there the next time you run it because they are saved in the `library_data` volume.

## Environment variables

| Name | Use |
|---|---|
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Database name and login |
| `SECRET_KEY` | Used by Flask for the messages saved in the session |
| `WEB_PORT` | Port opened in the browser (default 8000) |
| `LOAN_DAYS` | Number of days before a book is due |
| `MAX_BOOKS` | Maximum books a member can borrow |
| `FINE_PER_DAY` | Fine for each day late |

The `.env` file is in `.gitignore` so the real passwords are not uploaded.

## Design pattern: Repository

All SQL is inside the `repositories` folder. The rules of the library are in `services/library_service.py`, and it only calls the repository methods.

```
app.py (routes)  ->  LibraryService (rules)  ->  Repositories (SQL)  ->  PostgreSQL
```

## Folder structure

```
app.py                  routes / pages
database.py             database connection
repositories/           Repository pattern (all SQL is here)
services/               library rules
templates/, static/     HTML and CSS
db/init.sql             tables and sample records
tests/                  tests using a fake repository
Dockerfile              image of the web app
docker-compose.yml      web and database services
docs/                   documentation and screenshots
```

## Run the tests

```
docker compose exec web python -m unittest -v
```

## Useful commands

| Purpose | Command |
|---|---|
| Show running containers | `docker ps` |
| Show logs | `docker logs library_web` |
| Stop / start the web app | `docker stop library_web` / `docker start library_web` |
| Check web to database connection | open http://localhost:8000/health |
| View the records | `docker compose exec db psql -U library_user -d library_db -c "SELECT * FROM books;"` |
| Delete everything including the records | `docker compose down -v` |

## Common problems

- **Port is already used** - change `WEB_PORT` in `.env`, then run `docker compose up -d` again.
- **password authentication failed** - the password was changed after the database was created. Run `docker compose down -v` (this deletes the records), then run it again.
- **Create the .env file first** - step 2 was skipped.
