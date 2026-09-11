from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework import response, status
from rest_framework import permissions
from account.models import CustomUser
from api.models.contract import Contract
from api.permissions.permission_actions import PermissionAction
from api.serializers.messages import MessageSerializer
from api.models.messages import Message


class MessageView(APIView):
    permission_classes = [permissions.IsAuthenticated, PermissionAction]

    def post(self, request, contract_id=None):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if contract_id == None:
            return response.Response({"detail": " contract is required"}, status=status.HTTP_400_BAD_REQUEST)
        if is_freelance:
            contract = get_object_or_404(Contract, pk=contract_id, freelance=request.user)
        else:
            contract = get_object_or_404(Contract, pk=contract_id, client=request.user)
        serializer = MessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = serializer.save(
            user=request.user,
            contract=contract
        )
        return response.Response(MessageSerializer(message).data, status=status.HTTP_201_CREATED)
    

    def get(self, request, contract_id=None, message_id=None):
        if not contract_id:
            return response.Response({"detail": "the contract_id is request"}, status=status.HTTP_400_BAD_REQUEST)
        message = Message.objects.filter(user=request.user, contract=contract_id)
        return response.Response(MessageSerializer(message).data, status=status.HTTP_200_OK)