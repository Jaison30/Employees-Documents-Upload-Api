from rest_framework import serializers

from .models import Document


class DocumentSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source="owner.username", read_only=True)
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = (
            "id",
            "owner",
            "owner_username",
            "title",
            "description",
            "file",
            "file_url",
            "original_name",
            "content_type",
            "size",
            "uploaded_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "owner",
            "owner_username",
            "original_name",
            "content_type",
            "size",
            "uploaded_at",
            "updated_at",
            "file_url",
        )

    def get_file_url(self, obj):
        request = self.context.get("request")
        if not obj.file:
            return None
        try:
            url = obj.file.url
        except Exception:
            return None
        if request is not None and url.startswith("/"):
            return request.build_absolute_uri(url)
        return url

    def create(self, validated_data):
        request = self.context["request"]
        upload = validated_data.get("file")
        if upload is not None:
            validated_data["original_name"] = upload.name
            validated_data["content_type"] = getattr(upload, "content_type", "") or ""
            validated_data["size"] = getattr(upload, "size", 0) or 0
        validated_data["owner"] = request.user
        return super().create(validated_data)
