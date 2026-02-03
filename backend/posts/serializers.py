from rest_framework import serializers

from .models import SwapPost


class SwapPostSerializer(serializers.ModelSerializer):
    owner = serializers.PrimaryKeyRelatedField(read_only=True)
    owner_username = serializers.SerializerMethodField()

    class Meta:
        model = SwapPost
        fields = (
            "id",
            "owner",
            "owner_username",
            "current_department",
            "desired_department",
            "year",
            "semester",
            "description",
            "created_at",
        )
        read_only_fields = ("id", "owner", "owner_username", "created_at")

    def get_owner_username(self, obj):
        return obj.owner.username
