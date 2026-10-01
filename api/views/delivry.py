from rest_framework.views import APIView
from rest_framework import permissions, status, response
from account.models import CustomUser
from api.models.contract import Contract
from api.serializers.delivry import DelivrySerializer
from api.models.delivry import Delivry
from django.shortcuts import get_object_or_404
from api.permissions.permission_actions import PermissionAction


class DeliveryView(APIView):
    permission_classes = [permissions.IsAuthenticated, PermissionAction]
    serializer_class = DelivrySerializer

    def get(self, request, delivery_id=None):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if delivery_id is not None:
            if is_freelance:
                delivry = get_object_or_404(Delivry, freelance=request.user, pk=delivery_id)
            else:
                delivry = get_object_or_404(Delivry, client=request.user, pk=delivery_id)
        elif is_freelance:
            delivry = Delivry.objects.filter(freelance=request.user)
        else:
            delivry = Delivry.objects.filter(client=request.user)
        return response.Response(
                DelivrySerializer(delivry, many=True if not delivery_id else False).data,
                status=status.HTTP_200_OK
            )
    
    
    def post(self, request, contract_id):
        if  request.user.role != CustomUser.Roles.FREELANCE:
            return response.Response(status=status.HTTP_404_NOT_FOUND)
        contract= get_object_or_404(Contract, pk=contract_id, freelance=request.user)
        serializer = DelivrySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        delivry = serializer.save(
            contract=contract,
            project=contract.project,
            client=contract.client,
            freelance=request.user,
        )
        return response.Response(
            DelivrySerializer(delivry).data,
            status=status.HTTP_201_CREATED,
        )

