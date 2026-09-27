from rest_framework.permissions import BasePermission
from account.models import CustomUser


class PermissionAction(BasePermission):
    
    def has_permission(self, request, view):
        return request.user.role in (
            CustomUser.Roles.CLIENT,
            CustomUser.Roles.FREELANCE
        )
        
        
        