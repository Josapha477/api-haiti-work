from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework import response, status
from rest_framework import permissions
from account.models import CustomUser
from api.models.contract import Contract
from api.permissions.permission_actions import PermissionAction
from api.serializers.messages import MessageSerializer
from api.models.messages import Message
from django.db.models import Q
from api.services.message import mark_contract_message_as_read
from django.db import reset_queries, connection


class MessageView(APIView):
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
                pk=contract_id, 
                client=request.user
            )
        serializer = MessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = serializer.save(
            sender=request.user,
            contract=contract,
            recipient=contract.client if is_freelance else contract.freelance
        )
        return response.Response(MessageSerializer(message).data, status=status.HTTP_201_CREATED)
    

    def get(self, request, contract_id):
        is_freelance = request.user.role == CustomUser.Roles.FREELANCE
        if is_freelance:
            contract =get_object_or_404(Contract, pk=contract_id, freelance=request.user)
        else:
            contract = get_object_or_404(Contract, pk=contract_id, client=request.user)
        messages = Message.objects.filter(
            Q(sender=request.user) | Q(recipient=request.user),
            contract_id=contract,
            ).order_by("created_at")
        serializer = MessageSerializer(messages, many=True).data
        mark_contract_message_as_read(request.user, contract_id)
        return response.Response(serializer, status=status.HTTP_200_OK)