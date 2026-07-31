# Development Workflow

## 1. Principles

- The complete runtime stack is reproducible with Docker Compose.
- Python dependencies are declared in `pyproject.toml` and locked in `uv.lock`.
- Production code is formatted and linted with Ruff.
- Type checking uses mypy.
- Tests use pytest.
- Database schema changes are made only through Django migrations.
- Large generated data is never committed to Git.

## 2. Local prerequisites

The intended host requirements are limited to:

- Git;
- Docker Engine and Docker Compose;
- uv, for optional host-side commands and editor integration.

Django, PostgreSQL, PostGIS, GDAL, and the remaining runtime dependencies will run in containers.

## 3. Environment variables

Commit `.env.example`, but never commit `.env`.

Expected categories include:

```text
DJANGO_SECRET_KEY
DJANGO_DEBUG
DJANGO_ALLOWED_HOSTS
POSTGRES_DB
POSTGRES_USER
POSTGRES_PASSWORD
DATABASE_URL
RASTER_STORAGE_ROOT
```

External data-provider credentials should be added only when required.

## 4. Common commands

The exact commands will be added after the first Docker files exist. The intended interface is:

```bash
docker compose build
docker compose up
docker compose down
docker compose logs -f web
```

Django commands should run in the web container:

```bash
docker compose exec web uv run python manage.py migrate
docker compose exec web uv run python manage.py createsuperuser
docker compose exec web uv run python manage.py test
```

Quality checks:

```bash
docker compose exec web uv run ruff check .
docker compose exec web uv run ruff format --check .
docker compose exec web uv run mypy src
docker compose exec web uv run pytest
```

## 5. Branch and commit workflow

Use short-lived feature branches. Example:

```text
feature/project-bootstrap
feature/postgis-study-areas
feature/sentinel-catalogue
feature/environmental-indices
```

Prefer small commits that leave the project runnable. Suggested initial commit sequence:

1. `Add project documentation`
2. `Initialize Django project with uv`
3. `Add Dockerized PostGIS development stack`
4. `Configure GeoDjango`
5. `Add study area model and admin`
6. `Import Moremi study area`

## 6. Test strategy

### Unit tests

Use for pure processing code, validation, index formulas, scoring functions, and service decisions.

### Integration tests

Use for PostGIS queries, Django ORM behaviour, migrations, file-storage integration, and catalogue adapters.

### End-to-end tests

Introduce only after an API and frontend exist. The first end-to-end backend test should exercise:

```text
study area → catalogue query → environmental layer record
```

## 7. Data handling

Do not commit:

- source Sentinel imagery;
- generated GeoTIFFs;
- local database volumes;
- secrets;
- temporary processing files.

Small fixtures and simplified geometries may be committed under `tests/fixtures/` when needed for deterministic testing.

## 8. Coding conventions

- Prefer explicit, typed interfaces.
- Keep Django models focused on persistence and simple invariants.
- Keep views, serializers, commands, and tasks thin.
- Put reusable orchestration in application services.
- Keep raster calculations independent of Django wherever practical.
- Avoid abstractions until at least two implementations or callers justify them.
- Record provenance for every derived environmental or prediction layer.

## 9. Definition of done

A feature is complete when:

- tests cover its important behaviour;
- migrations are included where necessary;
- Ruff, mypy, and pytest pass;
- documentation reflects user-visible or architectural changes;
- generated data and secrets remain outside Git;
- the feature runs through Docker Compose.
