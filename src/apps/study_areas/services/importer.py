"""
Utilities for importing StudyArea records from GIS vector datasets.

The importer is intentionally independent of Django management commands so it
can be reused by the command-line interface, automated ingestion jobs, and
future API endpoints.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from django.contrib.gis.gdal import DataSource
from django.contrib.gis.geos import GEOSGeometry, MultiPolygon, Polygon
from django.db import transaction

from apps.study_areas.models import StudyArea


@dataclass(frozen=True)
class StudyAreaImportRequest:
    """
    Input required to import or update a StudyArea.

    The request object keeps the importer interface stable as additional
    import options are introduced over time.
    """

    file_path: Path
    slug: str
    name: str
    country_code: str
    analysis_crs: int
    default_grid_size_m: int = 100
    source_name: str = ""
    source_identifier: str = ""
    metadata: dict[str, object] | None = None


@dataclass(frozen=True)
class StudyAreaImportResult:
    """
    Result returned after importing a study area.
    """

    study_area: StudyArea
    created: bool


class StudyAreaImporter:
    """
    Imports study area boundaries into the WildWatch database.

    Responsibilities:
        - Read supported GIS vector formats.
        - Validate source geometries.
        - Normalize geometries to MultiPolygon objects.
        - Create or update StudyArea records.

    This class intentionally contains no command-line or HTTP logic.
    """

    @transaction.atomic
    def import_file(
        self,
        request: StudyAreaImportRequest,
    ) -> StudyAreaImportResult:
        """
        Import a study area from a GIS vector dataset.

        Existing study areas are matched by slug and updated in place.
        """

        # Load and validate the study area boundary before modifying the database.
        boundary = self._load_boundary(request.file_path)

        study_area, created = StudyArea.objects.update_or_create(
            slug=request.slug,
            defaults={
                "name": request.name,
                "country_code": request.country_code.upper(),
                "boundary": boundary,
                "analysis_crs": request.analysis_crs,
                "default_grid_size_m": request.default_grid_size_m,
                "source_name": request.source_name,
                "source_identifier": request.source_identifier,
                "metadata": request.metadata or {},
            },
        )

        return StudyAreaImportResult(
            study_area=study_area,
            created=created,
        )

    def _load_boundary(self, file_path: Path) -> MultiPolygon:
        """
        Load a study area boundary from a supported GIS vector dataset.
        """

        # Fail early if the configured source dataset cannot be found.
        if not file_path.exists():
            raise FileNotFoundError(f"Study-area boundary file does not exist: {file_path}")

        data_source = DataSource(str(file_path))

        # WildWatch expects each import file to represent a single study area.
        if len(data_source) != 1:
            raise ValueError("Study-area boundary files must contain exactly one layer.")

        layer = data_source[0]

        # A spatial reference is required so geometries can be transformed to
        # the project's canonical coordinate system.
        if layer.srs is None:
            raise ValueError("Study-area boundary layer does not define a coordinate system.")

        geometries = [
            GEOSGeometry(feature.geom.wkt, srid=layer.srs.srid) for feature in layer if feature.geom is not None
        ]

        if not geometries:
            raise ValueError("Study-area boundary file contains no usable geometries.")

        normalized = [self._normalize_geometry(geometry) for geometry in geometries]

        combined = self._combine_geometries(normalized)

        # Study area boundaries are stored consistently in WGS84.
        if combined.srid != 4326:
            combined.transform(4326)

        if not combined.valid:
            raise ValueError("Study-area boundary geometry is invalid.")

        return combined

    def _normalize_geometry(
        self,
        geometry: GEOSGeometry,
    ) -> MultiPolygon:
        """
        Convert supported polygon geometries to a MultiPolygon.

        GeoDjango stores all study area boundaries using a single geometry
        type to simplify downstream spatial processing.
        """

        if isinstance(geometry, Polygon):
            return MultiPolygon(geometry, srid=geometry.srid)

        if isinstance(geometry, MultiPolygon):
            return geometry

        raise ValueError("Study-area boundary must contain only Polygon or MultiPolygon geometries.")

    def _combine_geometries(
        self,
        geometries: list[MultiPolygon],
    ) -> MultiPolygon:
        """
        Merge multiple MultiPolygon geometries into a single MultiPolygon.
        """

        polygons: list[Polygon] = []

        for geometry in geometries:
            polygons.extend(polygon for polygon in geometry)

        return MultiPolygon(*polygons, srid=geometries[0].srid)
