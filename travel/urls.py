from django.urls import path

from .views import (
    ProjectDetailView,
    ProjectListCreateView,
    ProjectPlaceDetailView,
    ProjectPlaceListCreateView,
)

urlpatterns = [
    path("projects/", ProjectListCreateView.as_view(), name="project-list-create"),
    path("projects/<int:pk>/", ProjectDetailView.as_view(), name="project-detail"),
    path(
        "projects/<int:project_id>/places/",
        ProjectPlaceListCreateView.as_view(),
        name="place-list-create",
    ),
    path(
        "projects/<int:project_id>/places/<int:pk>/",
        ProjectPlaceDetailView.as_view(),
        name="place-detail",
    ),
]
