from rest_framework import serializers

from .models import Monitor

ALLOWED_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"}


class MonitorSerializer(serializers.ModelSerializer):

    class Meta:
        model = Monitor
        fields = [
            "id",
            "name",
            "url",
            "method",
            "expected_status",
            "timeout",
            "interval",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate_method(self, value):
        method = value.upper()
        if method not in ALLOWED_METHODS:
            raise serializers.ValidationError(
                "Method must be GET, POST, PUT, PATCH, DELETE, or HEAD."
            )
        return method

    def validate_expected_status(self, value):
        if value < 100 or value > 599:
            raise serializers.ValidationError(
                "Expected status must be between 100 and 599."
            )
        return value

    def validate_timeout(self, value):
        if value < 1 or value > 30:
            raise serializers.ValidationError(
                "Timeout must be between 1 and 30 seconds."
            )
        return value

    def validate_interval(self, value):
        if value < 1 or value > 1440:
            raise serializers.ValidationError(
                "Interval must be between 1 and 1440 minutes."
            )
        return value