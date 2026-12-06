from rest_framework.permissions import BasePermission



class IsManagerRole(BasePermission):
    message = "Only building managers have access."

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.member_ships.filter(role="manager").exists()