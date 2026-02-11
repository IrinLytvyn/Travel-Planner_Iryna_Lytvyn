from django.contrib import admin
from .models import ProjectPlace, TravelProject


class ProjectPlaceInline(admin.TabularInline):
    model = ProjectPlace
    extra = 0


@admin.register(TravelProject)
class TravelProjectAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "start_date", "is_completed", "created_at")
    inlines = [ProjectPlaceInline]


@admin.register(ProjectPlace)
class ProjectPlaceAdmin(admin.ModelAdmin):
    list_display = ("id", "project", "external_id", "is_visited", "created_at")
    list_filter = ("is_visited",)
    search_fields = ("external_id", "title")

