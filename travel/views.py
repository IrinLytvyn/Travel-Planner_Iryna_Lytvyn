from rest_framework import generics, status
from rest_framework.response import Response

from .models import ProjectPlace, TravelProject
from .serializers import (
    ProjectPlaceCreateSerializer,
    ProjectPlaceSerializer,
    TravelProjectCreateSerializer,
    TravelProjectSerializer,
)
from .services.artic import ArticAPIError, fetch_artwork


class ProjectListCreateView(generics.ListCreateAPIView):
    queryset = TravelProject.objects.all()
    serializer_class = TravelProjectSerializer

    def get_serializer_class(self):
        if self.request.method == "POST":
            return TravelProjectCreateSerializer
        return TravelProjectSerializer


class ProjectDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = TravelProject.objects.all()
    serializer_class = TravelProjectSerializer

    def delete(self, request, *args, **kwargs):
        project = self.get_object()
        if not project.can_be_deleted():
            return Response(
                {"detail": "Project cannot be deleted because it has visited places."},
                status=status.HTTP_409_CONFLICT,
            )
        return super().delete(request, *args, **kwargs)


class ProjectPlaceListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectPlaceSerializer

    def get_queryset(self):
        return ProjectPlace.objects.filter(project_id=self.kwargs["project_id"])

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ProjectPlaceCreateSerializer
        return ProjectPlaceSerializer

    def create(self, request, *args, **kwargs):
        project_id = self.kwargs["project_id"]
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        external_id = serializer.validated_data["external_id"]
        notes = serializer.validated_data.get("notes", "")
        title = serializer.validated_data.get("title", "")

        try:
            project = TravelProject.objects.get(pk=project_id)
        except TravelProject.DoesNotExist:
            return Response({"detail": "Project not found."}, status=status.HTTP_404_NOT_FOUND)

        if project.places.count() >= 10:
            return Response(
                {"detail": "A project cannot have more than 10 places."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if project.places.filter(external_id=external_id).exists():
            return Response(
                {"detail": "This place is already added to the project."},
                status=status.HTTP_409_CONFLICT,
            )

        try:
            artwork = fetch_artwork(external_id)
        except ArticAPIError as e:
            return Response({"detail": str(e)}, status=status.HTTP_502_BAD_GATEWAY)

        if artwork is None:
            return Response(
                {"detail": f"Place external_id={external_id} does not exist in Art Institute API."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not title and isinstance(artwork, dict):
            title = artwork.get("title") or ""

        place = ProjectPlace.objects.create(
            project=project,
            external_id=external_id,
            title=title,
            notes=notes,
        )

        out = ProjectPlaceSerializer(place)
        return Response(out.data, status=status.HTTP_201_CREATED)


class ProjectPlaceDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = ProjectPlaceSerializer

    def get_queryset(self):
        return ProjectPlace.objects.filter(project_id=self.kwargs["project_id"])

    def patch(self, request, *args, **kwargs):
        """
        Allow update:
        - notes
        - is_visited (true only)
        """
        place = self.get_object()

        notes = request.data.get("notes", None)
        is_visited = request.data.get("is_visited", None)

        if notes is not None:
            place.notes = notes

        if is_visited is True and not place.is_visited:
            place.mark_visited()

        place.save()
        return Response(ProjectPlaceSerializer(place).data, status=status.HTTP_200_OK)
