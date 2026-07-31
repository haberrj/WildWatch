# Roadmap

## Phase 0 — Project bootstrap

Goal: establish a reproducible, fully containerized development environment.

Deliverables:

- uv-managed Django project;
- Dockerfile for Django and geospatial native dependencies;
- Docker Compose with Django and PostGIS;
- environment-variable configuration;
- Ruff, mypy, and pytest;
- CI-ready commands;
- architectural documentation.

Exit criteria:

- a fresh clone can start the stack with Docker Compose;
- Django connects to PostGIS;
- migrations and tests run inside the container.

## Phase 1 — Moremi study area

Goal: establish the first canonical spatial domain record.

Deliverables:

- `study_areas` Django app;
- GeoDjango `StudyArea` model;
- admin registration;
- boundary importer;
- Moremi boundary stored in PostGIS;
- area and intersection tests.

Exit criteria:

- Moremi appears in Django Admin;
- its boundary is valid;
- PostGIS calculates a plausible area;
- the importer records source provenance.

## Phase 2 — Sentinel catalogue discovery

Goal: find recent source products intersecting Moremi without yet performing raster analysis.

Deliverables:

- `earth_observation` app;
- catalogue adapter;
- source-product model;
- search by study area and date range;
- cloud-cover and coverage metadata;
- management command for discovery.

Exit criteria:

- a command finds and persists relevant source products;
- repeated runs are idempotent;
- source IDs and footprints are preserved.

## Phase 3 — Environmental layers

Goal: generate aligned, cloud-masked environmental rasters.

Initial outputs:

- NDVI;
- NDMI;
- water index;
- RGB preview;
- freshness and valid-pixel metadata.

Deliverables:

- source-asset reader;
- cloud and invalid-pixel masking;
- temporal compositing;
- index calculators;
- COG output;
- environmental-layer records.

Exit criteria:

- all output rasters share CRS, bounds, transform, and resolution;
- water and vegetation patterns are visually plausible;
- provenance is reproducible.

## Phase 4 — First encounter model

Goal: generate a transparent continuous encounter score for one species.

Deliverables:

- first species record;
- versioned rule-based model;
- feature extraction from current environmental layers;
- continuous score raster;
- explanation metadata;
- documented limitations.

Exit criteria:

- the same inputs produce the same output;
- each high-scoring area has an inspectable explanation;
- the score is described as relative, not a calibrated probability.

## Phase 5 — API and map

Goal: make the results explorable.

Deliverables:

- Django REST Framework API;
- study-area and layer endpoints;
- React and MapLibre frontend;
- environmental and encounter overlays;
- date, species, and threshold controls;
- click-to-explain panel.

Exit criteria:

- a user can select Moremi, a date, and a species;
- continuous results can be filtered by a display threshold;
- freshness and confidence remain visible.

## Phase 6 — Automation and validation

Goal: update outputs repeatedly and evaluate whether they are useful.

Deliverables:

- background jobs;
- scheduled catalogue searches;
- incremental processing;
- observation ingestion;
- model-validation reports;
- monitoring and failure notifications.

## Deferred ideas

These should not block the MVP:

- multiple study areas;
- multiple species;
- mobile application;
- user-submitted sightings;
- calibrated sighting probabilities;
- Go microservices;
- Kubernetes;
- real-time streaming;
- complex machine-learning models.
