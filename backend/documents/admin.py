from django.contrib import admin

from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "original_name", "size", "uploaded_at")
    list_filter = ("uploaded_at", "owner")
    search_fields = ("title", "description", "original_name", "owner__username")
    readonly_fields = ("id", "uploaded_at", "updated_at", "size", "content_type", "original_name")
