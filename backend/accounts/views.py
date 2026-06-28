from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RegisterSerializer, UserSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Public endpoint to register a new employee account."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        # Only admins can create admin users; everyone else gets employee role
        data = request.data.copy()
        requested_role = data.get("role")
        if requested_role == User.Role.ADMIN:
            if not (request.user.is_authenticated and request.user.is_admin_role):
                data["role"] = User.Role.EMPLOYEE
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class MeView(APIView):
    """Return the currently authenticated user."""

    def get(self, request):
        return Response(UserSerializer(request.user).data)
