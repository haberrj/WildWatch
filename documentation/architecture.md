# Architecture

## 1. Architectural style

WildWatch will begin as a **modular Django monolith**.

This keeps deployment, testing, database transactions, and development straightforward while preserving clear internal boundaries between the main domains. Microservices are intentionally deferred until a proven scaling or ownership need exists.

The backend will be fully containerized, including Django, PostgreSQL/PostGIS, and later any worker or object-storage service.

## 2. System context

```text
                    ┌──────────────────────────┐
                    │       Web client         │
                    │   React + MapLibre       │
                    └────────────┬─────────────┘
                                 │ HTTP / JSON / tiles
                                 ▼
┌───────────────────────────────────────────────────────────┐
│                    Django application                     │
│                                                           │
│  Study Areas  Species  Earth Observation  Observations   │
│                        Predictions                         │
│                                                           │
│  Django Admin   REST API   Management Commands   Jobs     │
└──────────────┬──────────────────────────┬─────────────────┘
               │                          │
               ▼                          ▼
┌────────────────────────┐    ┌─────────────────────────────┐
│ PostgreSQL + PostGIS   │    │ Raster / object storage     │
│                        │    │                             │
│ Boundaries             │    │ Sentinel source products   │
│ Species                │    │ NDVI / NDMI / water COGs   │
│ Observations           │    │ Encounter-score rasters    │
│ Processing metadata    │    │ Preview images and tiles   │
│ Prediction metadata    │    │                             │
└────────────────────────┘    └─────────────────────────────┘
                                         ▲
                                         │
                             ┌───────────┴────────────┐
                             │ Python processing code │
                             │ Rasterio / Xarray      │
                             │ Sentinel catalogue     │
                             └────────────────────────┘
```

## 3. Major components

### Django application

Django owns the domain model, migrations, administrative interface, API endpoints, authentication, and orchestration entry points.

GeoDjango is used from the beginning because spatial data is central to the product rather than an optional extension.

### PostgreSQL and PostGIS

PostGIS is the canonical store for structured and vector geospatial data, including:

- study-area boundaries;
- wildlife observations;
- spatial extents and footprints;
- analysis grids, where appropriate;
- processing and prediction metadata;
- model versions and provenance.

Large raster files will not initially be stored inside PostGIS. The database stores their metadata, location, footprint, time range, resolution, and processing provenance.

### Raster storage

Raster outputs will be written as GeoTIFFs, preferably Cloud Optimized GeoTIFFs. During local development they may be stored on a Docker volume. The storage interface should permit a later move to S3-compatible object storage without changing domain logic.

### Processing layer

Satellite and model processing will be implemented as ordinary Python modules independent of HTTP views and Django model methods.

The processing code should accept typed inputs and return explicit result objects. Django management commands, background workers, admin actions, and API endpoints may all call the same services.

### Frontend

The frontend is deliberately deferred until the first backend pipeline works. The likely stack is React with MapLibre for interactive maps and raster/vector overlays.

## 4. Django app boundaries

### `study_areas`

Owns named geographic areas such as Moremi Game Reserve.

Responsibilities:

- canonical boundary geometry;
- country and region metadata;
- analysis CRS;
- processing extent;
- default grid resolution;
- source and provenance information.

### `species`

Owns taxonomic identity and species-specific model configuration.

Responsibilities:

- common and scientific names;
- applicable study areas;
- model features and assumptions;
- seasonal behaviour configuration;
- model-version associations.

### `earth_observation`

Owns source satellite products, processing runs, and derived environmental layers.

Responsibilities:

- catalogue search results;
- source-scene metadata;
- processing status and logs;
- NDVI, NDMI, water, flood, and change layers;
- raster provenance and freshness.

### `observations`

Owns evidence of animal presence or encounter.

Possible sources include GPS collars, camera traps, ranger reports, surveys, and verified citizen-science records.

### `predictions`

Owns model definitions and generated encounter layers.

Earth-observation layers describe the environment. Prediction layers interpret that environment for a particular species and model version.

## 5. Application services

Business logic should live in service classes or focused domain functions, not in views, serializers, management commands, or model `save()` methods.

Example:

```python
class EarthObservationProcessingService:
    def process(self, study_area, period):
        ...
```

Management commands should only parse arguments, resolve dependencies, call a service, and report the result.

## 6. Processing workflow

```text
Load study area from PostGIS
        ↓
Search Sentinel catalogue
        ↓
Select usable source scenes
        ↓
Read required spectral bands
        ↓
Mask clouds and invalid pixels
        ↓
Create aligned temporal composite
        ↓
Calculate NDVI / NDMI / water indices
        ↓
Write Cloud Optimized GeoTIFFs
        ↓
Persist layer metadata and provenance
        ↓
Generate species-specific encounter layer
```

## 7. Encounter-score semantics

WildWatch must distinguish between:

- **animal-use likelihood:** where the animal may preferentially use habitat;
- **human encounter likelihood:** where a visitor is comparatively more likely to observe the animal.

The second may incorporate visibility, accessibility, roads, trails, and time-of-day effects.

Scores are initially relative rankings within a study area. A score of 80 does not mean an 80% chance of seeing the animal unless the model has been calibrated with suitable observation-effort data.

## 8. Background jobs

The first pipeline will run synchronously through Django management commands. This provides the simplest debuggable path to an end-to-end result.

Celery, Redis, and scheduled processing may be introduced after synchronous processing is reliable. Their addition should not require rewriting the core processing services.

## 9. Docker architecture

The whole application will be containerized.

Initial services:

```text
compose.yaml
├── web       Django development server
└── db        PostgreSQL with PostGIS
```

Likely later additions:

```text
├── worker    background processing worker
├── redis     task broker and cache
├── minio     local S3-compatible object storage
├── frontend  React development/build service
└── tile      optional raster/vector tile service
```

The Django image should include the required native geospatial libraries, including GDAL and GEOS, while Python dependencies remain managed by uv.

## 10. Go

Go is not required for the initial architecture. Introducing it now would add a second language, build system, test toolchain, and service boundary before there is a demonstrated need.

Potential later uses include:

- a high-throughput tile or file gateway;
- a lightweight ingestion agent deployed near field sensors;
- a concurrent downloader for large catalogues;
- a standalone command-line utility.

Any Go component must solve a measured bottleneck or deployment problem. Python remains the correct initial choice because the geospatial and scientific-processing ecosystem is strongest there.
