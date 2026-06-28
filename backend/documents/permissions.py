from rest_framework import permissions


class IsOwnerOrAdmin(permissions.BasePermission):
    """Object-level permission: only the owner or an admin can access."""

    message = "You do not have permission to access this document."

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if getattr(user, "is_admin_role", False):
            return True
        return obj.owner_id == user.id
