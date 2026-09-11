from rest_framework.views import APIView
from rest_framework import permissions, status, response
from account.models import CustomUser
from api.models.contract import Contract
from api.serializers.delivry import DelivrySerializer
from api.models.delivry import Delivry
from django.shortcuts import get_object_or_404
from api.permissions.permission_actions import PermissionAction


class DelivryView(APIView):
    permission_classes = [permissions.IsAuthenticated, PermissionAction]
    serializer_class = DelivrySerializer

    def get(self, request, delivry_id=None):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if delivry_id is not None:
            if is_freelance:
                delivry = get_object_or_404(Delivry, freelance=request.user, pk=delivry_id)
            else:
                delivry = get_object_or_404(Delivry, client=request.user, pk=delivry_id)
        
        elif is_freelance:
            delivry = Delivry.objects.filter(freelance=request.user)
        else:
            delivry = Delivry.objects.filter(client=request.user)
            
        return response.Response(
                DelivrySerializer(delivry, many=True if not delivry_id else False).data,
                status=status.HTTP_200_OK
            )
    
    
    def post(self, request, contract_id):
        if  request.user.role != CustomUser.Roles.FREELANCE:
            return response.Response({
                "detail": "Seule les freelance qui delivrer un projet.",
                "status": status.HTTP_401_UNAUTHORIZED
            })
        
        contract_search = get_object_or_404(Contract, pk=contract_id)
        
        if contract_search.freelance != request.user:
            return response.Response({
                "detail": "Non autoriser.",
                "status": status.HTTP_401_UNAUTHORIZED
            })

        serializer = DelivrySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        delivry = serializer.save(
            contract=contract_search,
            project=contract_search.project,
            client=contract_search.client,
            freelance=request.user,
        )
        return response.Response(
            DelivrySerializer(delivry).data,
            status=status.HTTP_201_CREATED,
        )

