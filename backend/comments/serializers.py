from rest_framework import serializers

from .models import Comment


class CommentSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    user_username = serializers.SerializerMethodField()
    post = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "post", "user", "user_username", "content", "created_at")
        read_only_fields = ("id", "post", "user", "user_username", "created_at")

    def get_user_username(self, obj):
        return obj.user.username
