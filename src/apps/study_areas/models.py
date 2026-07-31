from __future__ import annotations

from django.contrib.gis.db import models


class StudyArea(models.Model):
    """
    Represents a geographic region over which WildWatch performs
    Earth observation processing and wildlife encounter prediction.

    A StudyArea is the root entity for Sentinel imagery,
    environmental layers, habitat suitability, and encounter models.
    """

    slug = models.SlugField(
        max_length=100,
        unique=True,
        help_text="Stable identifier used throughout the application.",
    )

    name = models.CharField(
        max_length=255,
        unique=True,
        help_text="Human-readable name of the study area.",
    )

    country_code = models.CharField(
        max_length=2,
        help_text="ISO 3166-1 alpha-2 country code.",
    )

    boundary = models.MultiPolygonField(
        srid=4326,
        help_text="Study area boundary stored in WGS 84 (EPSG:4326).",
    )

    analysis_crs = models.PositiveIntegerField(
        help_text="Projected EPSG code used for spatial analysis.",
    )

    default_grid_size_m = models.PositiveIntegerField(
        default=100,
        help_text="Default raster grid size (metres) used for analyses.",
    )

    source_name = models.CharField(
        max_length=100,
        blank=True,
        help_text="Dataset from which the boundary was imported.",
    )

    source_identifier = models.CharField(
        max_length=255,
        blank=True,
        help_text="Identifier of the boundary in the source dataset.",
    )

    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata that does not warrant dedicated columns.",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]  # noqa: RUF012
        verbose_name = "Study Area"
        verbose_name_plural = "Study Areas"

    def __str__(self) -> str:
        return self.name
