from rest_framework import serializers

from .models import ProjectPlace, TravelProject
from .services.artic import ArticAPIError, fetch_artwork


class ProjectPlaceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = [
            "id",
            "external_id",
            "title",
            "notes",
            "is_visited",
            "visited_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "is_visited",
            "visited_at",
            "created_at",
            "updated_at",
        ]

    def validate_external_id(self, value: int) -> int:
        if value <= 0:
            raise serializers.ValidationError("external_id must be a positive integer.")
        return value


class ProjectPlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = [
            "id",
            "external_id",
            "title",
            "notes",
            "is_visited",
            "visited_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "external_id",
            "visited_at",
            "created_at",
            "updated_at",
        ]


class TravelProjectSerializer(serializers.ModelSerializer):
    places = ProjectPlaceSerializer(many=True, read_only=True)

    class Meta:
        model = TravelProject
        fields = [
            "id",
            "name",
            "description",
            "start_date",
            "is_completed",
            "completed_at",
            "created_at",
            "updated_at",
            "places",
        ]
        read_only_fields = [
            "id",
            "is_completed",
            "completed_at",
            "created_at",
            "updated_at",
        ]


class TravelProjectCreateSerializer(serializers.ModelSerializer):
    places = ProjectPlaceCreateSerializer(many=True, required=False)

    class Meta:
        model = TravelProject
        fields = ["id", "name", "description", "start_date", "places"]
        read_only_fields = ["id"]

    def validate_places(self, places):
        if places is None:
            return places
        if len(places) < 1:
            raise serializers.ValidationError("Project must contain at least 1 place.")
        if len(places) > 10:
            raise serializers.ValidationError("Project cannot contain more than 10 places.")
        ext_ids = [p["external_id"] for p in places]
        if len(ext_ids) != len(set(ext_ids)):
            raise serializers.ValidationError("Duplicate external_id in places payload.")
        return places

    def create(self, validated_data):
        places_data = validated_data.pop("places", None)
        project = TravelProject.objects.create(**validated_data)

        if places_data:
            for p in places_data:
                external_id = p["external_id"]

                try:
                    artwork = fetch_artwork(external_id)
                except ArticAPIError as e:
                    raise serializers.ValidationError({"places": str(e)})

                if artwork is None:
                    raise serializers.ValidationError(
                        {"places": f"Place external_id={external_id} does not exist in Art Institute API."}
                    )

                title = p.get("title") or (artwork.get("title") if isinstance(artwork, dict) else "")
                ProjectPlace.objects.create(
                    project=project,
                    external_id=external_id,
                    title=title or "",
                    notes=p.get("notes", ""),
                )

        return project
