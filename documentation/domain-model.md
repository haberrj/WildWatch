# Domain Model

This document describes the initial domain concepts. Fields are illustrative and should be refined during implementation rather than copied blindly into migrations.

## 1. Study area

A `StudyArea` is a named geographic region analysed by WildWatch.

Examples:

- Moremi Game Reserve;
- Algonquin Provincial Park;
- Vancouver Island.

Candidate fields:

```text
id
slug
name
country_code
boundary                MultiPolygon, EPSG:4326
analysis_crs            local projected EPSG code
default_grid_size_m
source_name
source_identifier
metadata
created_at
updated_at
```

PostGIS is the canonical source for the boundary. A file may be used during import, but it is not the authoritative runtime representation.

## 2. Species

A `Species` represents a taxonomic entity used in observations and prediction models.

Candidate fields:

```text
id
slug
common_name
scientific_name
conservation_status
metadata
```

A species can have different model definitions for different study areas and seasons.

## 3. Source product

A `SourceProduct` represents an external Earth-observation item, such as a Sentinel scene.

Candidate fields:

```text
id
provider
collection
external_id
acquired_at
footprint
cloud_cover
assets
metadata
```

This record preserves catalogue provenance even if the source data is not permanently downloaded.

## 4. Processing run

A `ProcessingRun` records one attempt to create environmental layers.

Candidate fields:

```text
id
study_area
status
period_start
period_end
started_at
finished_at
software_version
parameters
error_message
```

Status values may include pending, running, succeeded, failed, and cancelled.

## 5. Environmental layer

An `EnvironmentalLayer` is a derived description of the current landscape.

Initial layer types:

- NDVI;
- NDMI;
- MNDWI or another water index;
- water extent;
- flood extent;
- vegetation change.

Candidate fields:

```text
id
study_area
processing_run
layer_type
period_start
period_end
observed_at_latest
raster_uri
footprint
crs
resolution_m
minimum_value
maximum_value
valid_pixel_fraction
metadata
```

The raster is stored externally. The database stores its metadata and relationship to source products.

## 6. Wildlife observation

A `WildlifeObservation` represents evidence that an animal was present or encountered.

Candidate fields:

```text
id
species
study_area
location
observed_at
source
observation_method
confidence
observer_effort
metadata
```

Observation effort is important. A failure to see an animal is not equivalent to confirmed absence.

## 7. Prediction model

A `PredictionModel` describes a versioned method for generating encounter scores.

Candidate fields:

```text
id
species
study_area
name
version
model_type
feature_definition
parameters
training_period
validation_metrics
is_active
created_at
```

The first implementation may be a transparent rule-based model. Later models may use statistical resource-selection techniques or machine learning.

## 8. Prediction run

A `PredictionRun` applies one model version to a specific set of environmental inputs.

Candidate fields:

```text
id
prediction_model
study_area
status
generated_at
valid_for
input_layers
parameters
error_message
```

## 9. Encounter layer

An `EncounterLayer` is the spatial output of a prediction run.

Candidate fields:

```text
id
prediction_run
raster_uri
footprint
resolution_m
score_min
score_max
confidence
explanation_metadata
```

The continuous score should be retained even when the user interface later displays only values above selected thresholds.

## 10. Key relationships

```text
StudyArea 1 ─── * EnvironmentalLayer
StudyArea 1 ─── * WildlifeObservation
StudyArea 1 ─── * PredictionModel

Species 1 ─── * WildlifeObservation
Species 1 ─── * PredictionModel

ProcessingRun 1 ─── * EnvironmentalLayer
PredictionModel 1 ─── * PredictionRun
PredictionRun 1 ─── * EncounterLayer
```

## 11. Provenance requirements

Every derived layer should be traceable to:

- its study area;
- source products;
- processing time window;
- software or model version;
- processing parameters;
- output CRS and resolution;
- data-freshness information.
