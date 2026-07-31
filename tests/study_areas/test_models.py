from __future__ import annotations

import pytest
from django.contrib.gis.geos import MultiPolygon, Polygon

from apps.study_areas.models import StudyArea


def make_boundary() -> MultiPolygon:
    polygon = Polygon(
        (
            (23.0, -20.0),
            (24.0, -20.0),
            (24.0, -19.0),
            (23.0, -19.0),
            (23.0, -20.0),
        ),
        srid=4326,
    )
    return MultiPolygon(polygon, srid=4326)


@pytest.mark.django_db
def test_study_area_can_store_a_boundary() -> None:
    study_area = StudyArea.objects.create(
        slug="test-reserve",
        name="Test Reserve",
        country_code="BW",
        boundary=make_boundary(),
        analysis_crs=32734,
        default_grid_size_m=100,
        source_name="Test source",
        source_identifier="123",
    )

    saved = StudyArea.objects.get(pk=study_area.pk)

    assert saved.slug == "test-reserve"
    assert saved.name == "Test Reserve"
    assert saved.boundary.srid == 4326
    assert saved.boundary.geom_type == "MultiPolygon"
    assert saved.boundary.valid


def test_study_area_string_representation() -> None:
    study_area = StudyArea(
        slug="test-reserve",
        name="Test Reserve",
        country_code="BW",
        boundary=make_boundary(),
        analysis_crs=32734,
    )

    assert str(study_area) == "Test Reserve"
