from __future__ import annotations

from django.contrib import admin
from django.contrib.gis.admin import GISModelAdmin

from apps.study_areas.models import StudyArea


@admin.register(StudyArea)
class StudyAreaAdmin(GISModelAdmin):
    list_display = (
        "name",
        "country_code",
        "analysis_crs",
        "default_grid_size_m",
        "updated_at",
    )
    list_filter = ("country_code",)
    search_fields = (
        "name",
        "slug",
        "source_name",
        "source_identifier",
    )
    prepopulated_fields = {
        "slug": ("name",),
    }
