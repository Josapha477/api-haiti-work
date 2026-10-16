from django.shortcuts import get_object_or_404
from rest_framework import views, permissions, response, status
from account.models import CustomUser
from api.models.contract import Contract
from api.models.delivry import Delivry
from api.models.litiges import Litiges
from api.permissions.permission_actions import PermissionAction
from api.serializers.litiges import Litigeserializer


class LitigeView(views.APIView):

    permission_classes = [permissions.IsAuthenticated, PermissionAction]

    def post(self, request, contract_id):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if is_freelance:
            contract = get_object_or_404(
                Contract, 
                pk=contract_id, 
                freelance=request.user
            )
        else:
            contract = get_object_or_404(
                Contract, 
                client=request.user, 
                pk=contract_id
            )
        serializer = Litigeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        litiges = serializer.save(
            opened_by=request.user,
            contract=contract,
        )
        return response.Response(Litigeserializer(litiges).data, status=status.HTTP_201_CREATED)
    
    
    def get(self, request, contract_id):
        user = request.user
        is_freelance = user.role == CustomUser.Roles.FREELANCE
        if is_freelance:
            contract = get_object_or_404(Contract, freelance=user, pk=contract_id)
            litige = get_object_or_404(Litiges, contract=contract)
        else:
            contract = get_object_or_404(Contract, client=user, pk=contract_id)
            litige = get_object_or_404(Litiges, contract=contract)
        return response.Response(Litigeserializer(litige).data, status=status.HTTP_200_OK)
    


class MessageLitigeView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        pass

    def get(self, request):
        pass




class PieceJointeView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, reques):
        pass
    
    def get(self, request):
        pass
