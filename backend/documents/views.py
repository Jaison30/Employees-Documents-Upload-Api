from django.http import FileResponse, Http404
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from .models import Document
from .permissions import IsOwnerOrAdmin
from .serializers import DocumentSerializer


class DocumentViewSet(viewsets.ModelViewSet):
    """CRUD endpoints for employee documents with role-based access control.

    - Employees can list/retrieve/update/delete ONLY their own documents.
    - Admins can list/retrieve/update/delete ALL documents.
    - Any authenticated user can upload (creates a document owned by them).
    """

    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    lookup_field = "id"

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Document.objects.none()
        qs = Document.objects.select_related("owner").all()
        if getattr(user, "is_admin_role", False):
            owner_param = self.request.query_params.get("owner")
            if owner_param:
                qs = qs.filter(owner_id=owner_param)
            return qs
        return qs.filter(owner=user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["get"], url_path="download")
    def download(self, request, id=None):
        document = self.get_object()  # enforces IsOwnerOrAdmin
        try:
            file_handle = document.file.open("rb")
        except FileNotFoundError as exc:  # pragma: no cover - defensive
            raise Http404("File not found") from exc
        response = FileResponse(
            file_handle,
            as_attachment=True,
            filename=document.original_name or document.file.name.split("/")[-1],
        )
        if document.content_type:
            response["Content-Type"] = document.content_type
        return response

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        # Best-effort delete of the underlying file
        try:
            if instance.file:
                instance.file.delete(save=False)
        except Exception:  # pragma: no cover - storage may be remote
            pass
        instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
