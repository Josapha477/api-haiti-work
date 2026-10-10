from rest_framework.views import APIView
from rest_framework import permissions, status, response
from account.models import CustomUser
from api.models.contract import Contract
from api.serializers.delivry import DelivrySerializer
from api.models.delivry import Delivry
from django.shortcuts import get_object_or_404
from api.permissions.permission_actions import PermissionAction
from api.models.delivry import Delivry

class DeliveryView(APIView):
    permission_classes = [permissions.IsAuthenticated, PermissionAction]
    serializer_class = DelivrySerializer

    def get(self, request, contract_id):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if is_freelance:
                delivry = get_object_or_404(Delivry, freelance=request.user, contract_id=contract_id)
        else:
            delivry = get_object_or_404(Delivry, client=request.user, contract_id=contract_id)
        return response.Response(
                DelivrySerializer(delivry).data,
                status=status.HTTP_200_OK
            )

    def put(self, request, contract_id):
        user = request.user
        if user.role != CustomUser.Roles.FREELANCE:
            return response.Response(
                {"detail": "You don't can update a delivery."}, 
                status=status.HTTP_401_UNAUTHORIZED
                )
        delivery = get_object_or_404(Delivry, freelance=user, contract_id=contract_id)
        serializer = DelivrySerializer(delivery, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        delivery_updated = serializer.save()
        return response.Response(DelivrySerializer(delivery_updated).data, status=status.HTTP_200_OK)

    
    
    def post(self, request, contract_id):
        user = request.user
        if self.is_freelance(user):
            return response.Response({"detail": "you not can access"},status=status.HTTP_409_CONFLICT)
        if self.is_existing_delivery(user, contract_id):
            print("existing")
            return response.Response({"detail": "delivery existing"},status=status.HTTP_409_CONFLICT)
        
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
    

    def is_existing_delivery(self, user, contract_id) -> bool:
        return Delivry.objects.filter(contract_id=contract_id, freelance=user).exists()

    def is_freelance(self, user) -> bool:
        return user.role != CustomUser.Roles.FREELANCE