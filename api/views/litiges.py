from django.shortcuts import get_object_or_404
from rest_framework import views, permissions, response, status
from account.models import CustomUser
from api.models.contract import Contract
from api.models.litiges import Litiges
from api.permissions.permission_actions import PermissionAction
from api.serializers.litiges import Litigeserializer


class LitigeView(views.APIView):

    permission_classes = [permissions.IsAuthenticated, PermissionAction]

    def post(self, request, contract_id=None):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if contract_id == None:
            return response.Response({"detail": "contract_id contract is required"}, status=status.HTTP_400_BAD_REQUEST)
        if is_freelance:
            contract = get_object_or_404(Contract, pk=contract_id, freelance=request.user)
        else:
            contract = get_object_or_404(Contract, client=request.user, pk=contract_id)

        serializer = Litigeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        litiges = serializer.save(
            user=request.user,
            contract=contract,
        )

        return response.Response(Litigeserializer(litiges).data, status=status.HTTP_201_CREATED)
    
    def get(self, request, litige_id=None):

        is_freelance = request.user.role == CustomUser.Roles.FREELANCE

        if litige_id is not None:
            if is_freelance:
                litiges = get_object_or_404(Litiges, pk=litige_id, freelance=request.user)
            else:
                litiges = get_object_or_404(Litiges, pk=litige_id, client=request.user)
        elif is_freelance:
            litiges = Litiges.objects.filter(freelance=request.user)
        else:
            litiges = Litiges.objects.filter(client=request.user)
        return response.Response(Litigeserializer(litiges, many=True if not litige_id else False).data, status=status.HTTP_200_OK)


