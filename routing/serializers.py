from rest_framework import serializers

from routing.constants import MAX_RANGE_MILES


class LocationSerializer(serializers.Serializer):
    lat = serializers.FloatField(required=False)
    lng = serializers.FloatField(required=False)
    query = serializers.CharField(required=False, allow_blank=False)

    def validate(self, attrs):
        has_coords = "lat" in attrs and "lng" in attrs
        has_query = bool(attrs.get("query"))
        if has_coords == has_query:
            raise serializers.ValidationError(
                "Provide either lat+lng or query, not both or neither."
            )
        if has_coords:
            lat, lng = attrs["lat"], attrs["lng"]
            if not (-90 <= lat <= 90 and -180 <= lng <= 180):
                raise serializers.ValidationError("lat/lng out of range.")
        return attrs


class RouteRequestSerializer(serializers.Serializer):
    start = LocationSerializer()
    finish = LocationSerializer()
    starting_miles_to_travel = serializers.FloatField(
        required=False,
        default=MAX_RANGE_MILES,
    )

    def validate_starting_miles_to_travel(self, value):
        if not 0 <= value <= MAX_RANGE_MILES:
            raise serializers.ValidationError(
                f"Must be between 0 and {MAX_RANGE_MILES}."
            )
        return value
