from __future__ import annotations

import json
from pathlib import Path

import pytest

from apps.study_areas.services.importer import (
    StudyAreaImporter,
    StudyAreaImportRequest,
)


@pytest.mark.django_db
def test_importer_creates_study_area(
    tmp_path: Path,
) -> None:
    boundary_path = tmp_path / "boundary.geojson"
    boundary_path.write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "features": [
                    {
                        "type": "Feature",
                        "properties": {},
                        "geometry": {
                            "type": "Polygon",
                            "coordinates": [
                                [
                                    [23.0, -20.0],
                                    [24.0, -20.0],
                                    [24.0, -19.0],
                                    [23.0, -19.0],
                                    [23.0, -20.0],
                                ]
                            ],
                        },
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    importer = StudyAreaImporter()

    result = importer.import_file(
        StudyAreaImportRequest(
            file_path=boundary_path,
            slug="test-reserve",
            name="Test Reserve",
            country_code="bw",
            analysis_crs=32734,
        )
    )

    assert result.created is True
    assert result.study_area.slug == "test-reserve"
    assert result.study_area.country_code == "BW"
    assert result.study_area.boundary.srid == 4326
    assert result.study_area.boundary.geom_type == "MultiPolygon"


@pytest.mark.django_db
def test_importer_rejects_missing_file(
    tmp_path: Path,
) -> None:
    importer = StudyAreaImporter()

    request = StudyAreaImportRequest(
        file_path=tmp_path / "missing.geojson",
        slug="missing",
        name="Missing",
        country_code="BW",
        analysis_crs=32734,
    )

    with pytest.raises(FileNotFoundError):
        importer.import_file(request)
